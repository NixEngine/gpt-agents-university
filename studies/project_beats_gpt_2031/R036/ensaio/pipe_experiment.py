"""One finite Linux pipe experiment. Actual local effects only; no historical replay.

The child never reads the data pipe without an explicit READ command. Control
messages use a distinct pipe. All intended/read bytes are retained as files.
"""
import argparse
import base64
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import platform
import select
import signal
import subprocess
import sys
import time
import traceback
import uuid

SCHEMA = 'R036.pipe-observation.v1'
CLOCK = 'declared_local_host:CLOCK_MONOTONIC'


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, raw):
    with open(path, 'xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())


def save_json(path, value):
    save(path, json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False).encode() + b'\n')


class Journal:
    def __init__(self, path, run_id, component):
        self.file = open(path, 'xb', buffering=0)
        self.run_id = run_id
        self.component = component
        self.seq = 0
        self.previous = '0' * 64

    def append(self, kind, case_id, data):
        event = {'schema': SCHEMA, 'seq': self.seq, 'kind': kind,
                 'case_id': case_id, 'run_id': self.run_id,
                 'component': self.component, 'clock_id': CLOCK,
                 'epoch': self.run_id, 'recorded_monotonic_ns': time.monotonic_ns(),
                 'data': data, 'prev_sha256': self.previous}
        event['sha256'] = sha(canonical(event))
        raw = canonical(event) + b'\n'
        written = self.file.write(raw)
        if written != len(raw):
            raise IOError('Short journal write; preserve file and stop')
        os.fsync(self.file.fileno())
        fsync_return = time.monotonic_ns()
        self.seq += 1
        self.previous = event['sha256']
        return fsync_return

    def close(self):
        self.file.close()


def child_main(a):
    root = a.case_dir
    j = Journal(root / 'child.jsonl', a.run_id, 'child')
    consumed = open(root / 'consumed.bin', 'xb', buffering=0)
    commands = open(root / 'child_commands.bin', 'xb', buffering=0)
    fd = a.read_fd
    total = 0
    digest = hashlib.sha256()
    read_count = 0
    (root / 'reads').mkdir()

    def ack(kind, command_id, details):
        msg = {'type': kind, 'command_id': command_id, 'case_id': a.case_id,
               'run_id': a.run_id, 'clock_id': CLOCK, 'epoch': a.run_id,
               'child_message_created_ns': time.monotonic_ns(), **details}
        j.append('ack_intent', a.case_id, {'message': msg})
        raw = canonical(msg) + b'\n'
        before = time.monotonic_ns()
        n = os.write(1, raw)
        after = time.monotonic_ns()
        j.append('ack_write_result', a.case_id,
                 {'command_id': command_id, 'requested': len(raw), 'returned': n,
                  'call_begin_ns': before, 'call_end_ns': after})
        if n != len(raw):
            raise IOError('Partial control ACK; no automatic continuation')

    try:
        j.append('reader_ready', a.case_id, {'read_fd': fd, 'reads_only_on_command': True})
        ack('ready', None, {'data_read_bytes': 0})
        while True:
            line = sys.stdin.buffer.readline()
            if not line:
                j.append('control_eof', a.case_id, {})
                break
            commands.write(line)
            os.fsync(commands.fileno())
            cmd = json.loads(line)
            j.append('command_observed', a.case_id, {'command': cmd})
            if cmd['op'] == 'READ':
                remaining = cmd['bytes']
                start = total
                if type(remaining) is not int or not 0 <= remaining <= 262144 or fd is None:
                    raise ValueError('Invalid READ')
                while remaining:
                    read_count += 1
                    intent_done = j.append('read_intent', a.case_id,
                                          {'command_id': cmd['id'], 'offset': total, 'requested': remaining})
                    before = time.monotonic_ns()
                    raw = os.read(fd, remaining)
                    after = time.monotonic_ns()
                    p = root / 'reads' / ('read_%03d.bin' % read_count)
                    save(p, raw)
                    n = consumed.write(raw)
                    if n != len(raw):
                        raise IOError('Short consumed-file write')
                    os.fsync(consumed.fileno())
                    j.append('read_result', a.case_id,
                             {'command_id': cmd['id'], 'offset': total, 'requested': remaining,
                              'returned': len(raw), 'raw_path': str(p.relative_to(root)),
                              'raw_sha256': sha(raw), 'call_begin_ns': before, 'call_end_ns': after,
                              'intent_fsync_returned_ns': intent_done})
                    if not raw:
                        raise EOFError('Data pipe EOF before requested byte count')
                    total += len(raw)
                    remaining -= len(raw)
                    digest.update(raw)
                j.append('read_command_completed', a.case_id,
                         {'command_id': cmd['id'], 'start_offset': start,
                          'command_bytes': total - start, 'cumulative_bytes': total,
                          'cumulative_sha256': digest.hexdigest(), 'ack_requested': cmd['ack']})
                if cmd['ack']:
                    ack('drained', cmd['id'], {'read_bytes': total - start,
                        'cumulative_bytes': total, 'cumulative_sha256': digest.hexdigest()})
            elif cmd['op'] == 'CLOSE_READER':
                j.append('close_reader_intent', a.case_id, {'read_fd': fd})
                if fd is not None:
                    os.close(fd)
                    fd = None
                j.append('reader_closed', a.case_id, {})
                ack('reader_closed', cmd['id'], {})
            elif cmd['op'] == 'EXIT':
                j.append('exit_command', a.case_id, {'consumed_bytes': total})
                break
            else:
                raise ValueError('Unsupported command')
    except BaseException:
        raw = traceback.format_exc().encode()
        save(root / 'child_traceback.txt', raw)
        sys.stderr.buffer.write(raw)
        sys.stderr.buffer.flush()
        raise
    finally:
        if fd is not None:
            os.close(fd)
        consumed.close()
        commands.close()
        j.close()


class Capture:
    def __init__(self, process, case_dir, journal, case_id, deadline):
        self.p = process
        self.file = open(case_dir / 'stdout.bin', 'xb', buffering=0)
        self.buffer = b''
        self.offset = 0
        self.messages = []
        self.eof = False
        self.j = journal
        self.case_id = case_id
        self.deadline = deadline
        os.set_blocking(process.stdout.fileno(), False)

    def pump(self, timeout):
        if self.eof:
            return
        ready, _, _ = select.select([self.p.stdout.fileno()], [], [], timeout)
        if not ready:
            raise TimeoutError('No stdout observation before wait limit')
        raw = os.read(self.p.stdout.fileno(), 65536)
        observed = time.monotonic_ns()
        self.file.write(raw)
        os.fsync(self.file.fileno())
        self.j.append('stdout_read', self.case_id,
                      {'offset': self.offset, 'bytes': len(raw), 'raw_sha256': sha(raw),
                       'observed_monotonic_ns': observed, 'eof': not raw})
        self.offset += len(raw)
        if not raw:
            self.eof = True
            if self.buffer:
                self.j.append('incomplete_ack_tail', self.case_id,
                              {'raw_base64': base64.b64encode(self.buffer).decode()})
            return
        self.buffer += raw
        while b'\n' in self.buffer:
            line, self.buffer = self.buffer.split(b'\n', 1)
            message = json.loads(line)
            if message.get('run_id') != self.j.run_id or message.get('case_id') != self.case_id:
                raise ValueError('Foreign ACK identity')
            self.messages.append(message)
            self.j.append('ack_observed', self.case_id,
                          {'message': message, 'observed_monotonic_ns': observed,
                           'scope': 'userspace complete ACK line'})

    def wait(self, kind, command_id):
        while True:
            for m in self.messages:
                if m['type'] == kind and m['command_id'] == command_id:
                    return m
            if self.eof:
                raise EOFError('stdout ended before expected ACK')
            remaining = min(3.0, self.deadline - time.monotonic())
            if remaining <= 0:
                raise TimeoutError('Campaign budget exhausted')
            self.pump(remaining)

    def drain(self):
        while not self.eof:
            self.pump(1.0)


def run_case(case, index, out, j, run_id, deadline):
    cid = case['id']
    root = out / cid
    root.mkdir()
    payload = bytes((i * 37 + index * 53) % 256 for i in range(case['payload_bytes']))
    save(root / 'intended.bin', payload)
    (root / 'writes').mkdir()
    read_fd = write_fd = None
    proc = capture = stderr_file = commands_file = None
    accepted = 0
    write_results = []
    complete = False
    failure = None
    child_reaped = False
    command_count = 0
    j.append('case_started', cid, {'plan': case, 'payload_bytes': len(payload), 'payload_sha256': sha(payload)})

    def command(op, **kwargs):
        nonlocal command_count
        command_count += 1
        cmd = {'id': '%s-C%02d' % (cid, command_count), 'op': op, **kwargs}
        raw = canonical(cmd) + b'\n'
        commands_file.write(raw)
        os.fsync(commands_file.fileno())
        done = j.append('command_write_intent', cid,
                        {'command': cmd, 'raw_sha256': sha(raw), 'requested': len(raw)})
        before = time.monotonic_ns()
        n = os.write(proc.stdin.fileno(), raw)
        after = time.monotonic_ns()
        j.append('command_write_result', cid,
                 {'command_id': cmd['id'], 'requested': len(raw), 'returned': n,
                  'call_begin_ns': before, 'call_end_ns': after, 'intent_fsync_returned_ns': done})
        if n != len(raw):
            raise IOError('Partial command write; no ambiguous automatic replay')
        return cmd['id']

    def data_write():
        nonlocal accepted
        wid = '%s-W%02d' % (cid, len(write_results) + 1)
        raw = payload[accepted:]
        raw_path = root / 'writes' / (wid + '.requested.bin')
        save(raw_path, raw)
        done = j.append('data_write_intent', cid,
                        {'write_id': wid, 'offset': accepted, 'requested': len(raw),
                         'raw_path': str(raw_path.relative_to(out)), 'raw_sha256': sha(raw)})
        before = time.monotonic_ns()
        try:
            n = os.write(write_fd, raw)
            after = time.monotonic_ns()
            result = {'write_id': wid, 'offset': accepted, 'requested': len(raw),
                      'returned': n, 'errno': None, 'status': 'accepted',
                      'call_begin_ns': before, 'call_end_ns': after,
                      'intent_fsync_returned_ns': done}
            save(root / 'writes' / (wid + '.accepted.bin'), raw[:n])
            accepted += n
        except OSError as error:
            after = time.monotonic_ns()
            tb = traceback.format_exc().encode()
            save(root / 'writes' / (wid + '.traceback.txt'), tb)
            result = {'write_id': wid, 'offset': accepted, 'requested': len(raw),
                      'returned': None, 'errno': error.errno, 'exception_type': type(error).__name__,
                      'message': str(error), 'status': 'os_error',
                      'call_begin_ns': before, 'call_end_ns': after,
                      'intent_fsync_returned_ns': done}
        write_results.append(result)
        j.append('data_write_result', cid, result)
        return result

    signal.setitimer(signal.ITIMER_REAL, max(0.001, deadline - time.monotonic()))
    try:
        j.append('pipe_create_intent', cid, {})
        read_fd, write_fd = os.pipe()
        os.set_blocking(write_fd, False)
        capacity = fcntl.fcntl(write_fd, fcntl.F_GETPIPE_SZ)
        j.append('pipe_created', cid,
                 {'capacity_bytes': capacity, 'pipe_buf': os.fpathconf(write_fd, 'PC_PIPE_BUF'),
                  'write_flags': fcntl.fcntl(write_fd, fcntl.F_GETFL),
                  'write_nonblocking': not os.get_blocking(write_fd), 'capacity_modified': False})
        stderr_file = open(root / 'stderr.bin', 'xb', buffering=0)
        commands_file = open(root / 'commands.bin', 'xb', buffering=0)
        argv = [sys.executable, str(Path(__file__).resolve()), '--child', '--read-fd', str(read_fd),
                '--case-dir', str(root.resolve()), '--case-id', cid, '--run-id', run_id]
        done = j.append('spawn_intent', cid, {'argv': argv, 'pass_fds': [read_fd]})
        before = time.monotonic_ns()
        proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr_file,
                                pass_fds=(read_fd,), close_fds=True, bufsize=0)
        after = time.monotonic_ns()
        j.append('process_started', cid,
                 {'pid': proc.pid, 'call_begin_ns': before, 'call_end_ns': after,
                  'intent_fsync_returned_ns': done})
        os.close(read_fd)
        read_fd = None
        j.append('parent_read_fd_closed', cid, {'remaining_read_descriptor_owner': 'child'})
        capture = Capture(proc, root, j, cid, deadline)
        capture.wait('ready', None)
        if cid == 'C01':
            first = data_write()
            if first['status'] != 'accepted' or not 0 < first['returned'] < first['requested']:
                raise AssertionError('Expected partial not observed; preserve and do not rerun')
            full = data_write()
            if full['errno'] not in (errno.EAGAIN, errno.EWOULDBLOCK):
                raise AssertionError('Expected EAGAIN not observed; preserve and do not rerun')
            cmd = command('READ', bytes=first['returned'], ack=True)
            capture.wait('drained', cmd)
            third = data_write()
            if third['status'] != 'accepted' or third['returned'] <= 0:
                raise AssertionError('Progress after drain not observed')
            cmd = command('READ', bytes=third['returned'], ack=True)
            capture.wait('drained', cmd)
        elif cid == 'C02':
            cmd = command('CLOSE_READER')
            capture.wait('reader_closed', cmd)
            result = data_write()
            if result['errno'] != errno.EPIPE:
                raise AssertionError('Expected EPIPE not observed')
        elif cid == 'C03':
            result = data_write()
            if result['status'] != 'accepted' or result['returned'] <= 0:
                raise AssertionError('No bytes accepted for no-consumption-ACK case')
            command('READ', bytes=result['returned'], ack=False)
        command('EXIT')
        complete = True
    except BaseException as error:
        failure = {'type': type(error).__name__, 'message': str(error)}
        save(root / 'observer_traceback.txt', traceback.format_exc().encode())
        j.append('case_exception', cid, failure)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        for fd in (read_fd, write_fd):
            if fd is not None:
                os.close(fd)
        if proc is not None:
            if proc.stdin:
                proc.stdin.close()
            try:
                rc = proc.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                j.append('cleanup_intent', cid, {'pid': proc.pid, 'method': 'terminate'})
                proc.terminate()
                try:
                    rc = proc.wait(timeout=1.0)
                except subprocess.TimeoutExpired:
                    j.append('cleanup_intent', cid, {'pid': proc.pid, 'method': 'kill'})
                    proc.kill()
                    rc = proc.wait(timeout=1.0)
            child_reaped = True
            j.append('process_reaped', cid, {'pid': proc.pid, 'returncode': rc})
            if capture is not None:
                try:
                    capture.drain()
                except BaseException as error:
                    save(root / 'stdout_drain_traceback.txt', traceback.format_exc().encode())
                    j.append('stdout_drain_error', cid, {'type': type(error).__name__, 'message': str(error)})
                capture.file.close()
                proc.stdout.close()
        if stderr_file is not None:
            stderr_file.close()
        if commands_file is not None:
            commands_file.close()
    summary = {'case_id': cid, 'script_steps_completed': complete, 'failure': failure,
               'payload_bytes': len(payload), 'accepted_bytes': accepted,
               'not_accepted_bytes': len(payload) - accepted, 'write_results': write_results,
               'child_pid': proc.pid if proc is not None else None,
               'child_returncode': proc.returncode if proc is not None else None,
               'owned_child_reaped': child_reaped,
               'acks_observed': capture.messages if capture is not None else [],
               'stdout_eof_observed': capture.eof if capture is not None else False,
               'consumed_file_examined_by_controller': False,
               'specific_consumption_ack_absent': not any(m['type'] == 'drained' for m in capture.messages) if capture else True,
               'indirect_evidence_note': 'Ordered EXIT and successful process completion can support consumption indirectly; absence of drained ACK is not absence of all evidence.',
               'physical_external_state': None}
    save_json(root / 'CONTROLLER_SNAPSHOT.json', summary)
    j.append('controller_snapshot_saved', cid,
             {'consumed_file_examined': False, 'snapshot_sha256': sha((root / 'CONTROLLER_SNAPSHOT.json').read_bytes())})
    return summary


def parent_main(a):
    out = a.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    plan = json.loads((here / 'PRE_REGISTRO.json').read_bytes())
    run_id = a.run_id or ('R036-' + str(uuid.uuid4()))
    start = time.monotonic_ns()
    environment = {'python': sys.version, 'executable': sys.executable, 'platform': platform.platform(),
                   'uname': list(platform.uname()), 'pid': os.getpid(), 'run_id': run_id,
                   'clock_id': CLOCK, 'epoch': run_id, 'monotonic_clock': vars(time.get_clock_info('monotonic')),
                   'sigpipe_handler': str(signal.getsignal(signal.SIGPIPE)),
                   'script_sha256': sha(Path(__file__).read_bytes()),
                   'contract_sha256': sha((here / 'CONTRATO_R036.md').read_bytes()),
                   'pre_registration_sha256': sha((here / 'PRE_REGISTRO.json').read_bytes()),
                   'started_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                   'plan': plan, 'physical_external_state': None}
    save_json(out / 'CONFIG.json', environment)
    j = Journal(out / 'observer.jsonl', run_id, 'observer')
    j.append('campaign_configured', None, environment)
    def budget_timeout(signum, frame):
        raise TimeoutError('Campaign 20-second effect budget expired')
    signal.signal(signal.SIGALRM, budget_timeout)
    deadline = time.monotonic() + 20.0
    summaries = []
    for i, case in enumerate(plan['cases'], 1):
        if time.monotonic() >= deadline:
            j.append('planned_case_not_started', case['id'], {'reason': 'campaign budget exhausted'})
            continue
        summaries.append(run_case(case, i, out, j, run_id, deadline))
    j.append('campaign_controller_finished', None,
             {'planned_cases': len(plan['cases']), 'started_cases': len(summaries),
              'duration_ns': time.monotonic_ns() - start})
    j.close()
    receipt = {'run_id': run_id, 'planned_cases': len(plan['cases']), 'started_cases': len(summaries),
               'duration_ns': time.monotonic_ns() - start,
               'steps_completed': sum(s['script_steps_completed'] for s in summaries),
               'owned_children_reaped': sum(s['owned_child_reaped'] for s in summaries),
               'no_automatic_rerun': True, 'consumption_not_derived_from_write_count': True}
    save_json(out / 'RUN_RECEIPT.json', receipt)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--child', action='store_true')
    p.add_argument('--output-dir', type=Path)
    p.add_argument('--run-id')
    p.add_argument('--read-fd', type=int)
    p.add_argument('--case-dir', type=Path)
    p.add_argument('--case-id')
    args = p.parse_args()
    if args.child:
        child_main(args)
    elif args.output_dir is None:
        p.error('--output-dir is required; it must not exist')
    else:
        parent_main(args)
