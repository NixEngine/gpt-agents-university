"""Confronto independente de um bruto existente; não importa/executa o produtor."""
import datetime
import errno
import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENS = HERE.parent / 'ensaio'
RUN = ENS / 'run_001'

def sha(b):
    return hashlib.sha256(b).hexdigest()

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()

raws = {str(p.relative_to(RUN)): p.read_bytes() for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
config = json.loads(raws['CONFIG.json'])
run_id = config['run_id']
oracle = json.loads((HERE / 'ORACULO_BYTES_PREVIO.json').read_bytes())
checks, tables, write_table = [], [], []

def check(name, condition, details):
    checks.append({'name': name, 'passed': bool(condition), 'details': details})

def journal(path, component, cid=None):
    raw = raws[path]
    events = [json.loads(line) for line in raw.splitlines()]
    previous = '0' * 64
    stamp = -1
    valid = raw.endswith(b'\n')
    for i, e in enumerate(events):
        body = {k: v for k, v in e.items() if k != 'sha256'}
        valid &= e['seq'] == i and e['prev_sha256'] == previous and e['sha256'] == sha(canonical(body))
        valid &= e['schema'] == 'R036.pipe-observation.v1' and e['component'] == component
        valid &= e['run_id'] == run_id and e['epoch'] == run_id and e['clock_id'] == config['clock_id']
        valid &= type(e['recorded_monotonic_ns']) is int and e['recorded_monotonic_ns'] >= stamp
        if cid is not None:
            valid &= e['case_id'] == cid
        previous, stamp = e['sha256'], e['recorded_monotonic_ns']
    check(path + ':integrity_identity_local_order', valid,
          {'events': len(events), 'bytes': len(raw), 'sha256': sha(raw), 'last_chain_hash': previous})
    return events

obs = journal('observer.jsonl', 'observer')

def take(events, kind):
    return [e for e in events if e['kind'] == kind]

def data(events, kind):
    return [e['data'] for e in take(events, kind)]

precommit = json.loads((ENS / 'PRECOMMIT_CODE.json').read_bytes())
source_ok = all(sha((ENS / item['path']).read_bytes()) == item['sha256'] for item in precommit['sources'])
source_ok &= config['script_sha256'] == sha((ENS / 'pipe_experiment.py').read_bytes())
source_ok &= config['contract_sha256'] == sha((ENS / 'CONTRATO_R036.md').read_bytes())
source_ok &= config['pre_registration_sha256'] == sha((ENS / 'PRE_REGISTRO.json').read_bytes())
check('executed_source_matches_precommit', source_ok, {'script_sha256': config['script_sha256'], 'precommit_created_utc': precommit['created_utc']})

for item in oracle['cases']:
    cid = item['case_id']
    parent = [e for e in obs if e['case_id'] == cid]
    child = journal(cid + '/child.jsonl', 'child', cid)
    snap_raw = raws[cid + '/CONTROLLER_SNAPSHOT.json']
    snap = json.loads(snap_raw)
    intended = raws[cid + '/intended.bin']
    period = bytes((37 * k + 53 * item['case_index']) % 256 for k in range(256))
    expected = (period * ((item['payload_bytes'] + 255) // 256))[:item['payload_bytes']]
    starts = data(parent, 'case_started')
    check(cid + ':payload_predeclared', intended == expected and sha(intended) == item['payload_sha256'] and len(starts) == 1 and starts[0]['payload_sha256'] == sha(intended), {'bytes': len(intended), 'sha256': sha(intended)})
    pipe = data(parent, 'pipe_created')[0]
    check(cid + ':nonblocking_pipe_condition', pipe['write_nonblocking'] is True and bool(pipe['write_flags'] & os.O_NONBLOCK) and pipe['capacity_modified'] is False and len(take(parent, 'parent_read_fd_closed')) == 1, pipe)

    intents = take(parent, 'data_write_intent')
    results = take(parent, 'data_write_result')
    accepted = b''
    writes_ok = len(intents) == len(results) == (3 if cid == 'C01' else 1)
    for intent, result in zip(intents, results):
        di, dr = intent['data'], result['data']
        requested = raws[di['raw_path']]
        writes_ok &= di['write_id'] == dr['write_id'] and intent['seq'] < result['seq']
        writes_ok &= di['offset'] == dr['offset'] == len(accepted)
        writes_ok &= requested == intended[len(accepted):] and di['raw_sha256'] == sha(requested)
        writes_ok &= di['requested'] == dr['requested'] == len(requested)
        writes_ok &= intent['recorded_monotonic_ns'] <= dr['intent_fsync_returned_ns'] <= dr['call_begin_ns'] <= dr['call_end_ns'] <= result['recorded_monotonic_ns']
        if dr['status'] == 'accepted':
            n = dr['returned']
            writes_ok &= type(n) is int and 0 < n <= len(requested) and dr['errno'] is None
            fragment = raws[cid + '/writes/' + dr['write_id'] + '.accepted.bin']
            writes_ok &= fragment == requested[:n] and len(fragment) == n
            accepted += fragment
        else:
            writes_ok &= dr['status'] == 'os_error' and dr['returned'] is None and type(dr['errno']) is int
            tb = raws[cid + '/writes/' + dr['write_id'] + '.traceback.txt'].decode()
            writes_ok &= dr['exception_type'] in tb and ('Errno ' + str(dr['errno'])) in tb
        write_table.append({'case_id': cid, **dr, 'accepted_total_after_call': len(accepted), 'observer_result_seq': result['seq']})
    check(cid + ':all_data_calls_reconciled', writes_ok, {'calls': len(results), 'accepted_bytes': len(accepted), 'unaccepted_bytes': len(intended) - len(accepted)})

    read_intents, reads = take(child, 'read_intent'), take(child, 'read_result')
    consumed = b''
    read_ok = len(read_intents) == len(reads)
    for intent, result in zip(read_intents, reads):
        di, dr = intent['data'], result['data']
        block = raws[cid + '/' + dr['raw_path']]
        read_ok &= di['command_id'] == dr['command_id'] and di['offset'] == dr['offset'] == len(consumed)
        read_ok &= di['requested'] == dr['requested'] and 0 < dr['returned'] <= dr['requested']
        read_ok &= len(block) == dr['returned'] and sha(block) == dr['raw_sha256']
        read_ok &= intent['recorded_monotonic_ns'] <= dr['intent_fsync_returned_ns'] <= dr['call_begin_ns'] <= dr['call_end_ns'] <= result['recorded_monotonic_ns']
        consumed += block
    read_ok &= consumed == raws[cid + '/consumed.bin'] == accepted == intended[:len(accepted)]
    completed = data(child, 'read_command_completed')
    for rc in completed:
        bs = consumed[rc['start_offset']:rc['cumulative_bytes']]
        read_ok &= len(bs) == rc['command_bytes'] and sha(consumed[:rc['cumulative_bytes']]) == rc['cumulative_sha256']
    check(cid + ':read_bytes_reconstructed_independently', read_ok, {'read_calls': len(reads), 'read_bytes': len(consumed), 'read_sha256': sha(consumed)})

    commands = raws[cid + '/commands.bin']
    parent_commands = data(parent, 'command_write_intent')
    cmdlist = [json.loads(line) for line in commands.splitlines()]
    cmd_ok = commands == raws[cid + '/child_commands.bin'] == b''.join(canonical(x['command']) + b'\n' for x in parent_commands)
    cmd_ok &= cmdlist == [x['command'] for x in data(child, 'command_observed')]
    cmd_results = take(parent, 'command_write_result')
    for intent, result in zip(take(parent, 'command_write_intent'), cmd_results):
        di, dr = intent['data'], result['data']; bs = canonical(di['command']) + b'\n'
        cmd_ok &= dr['command_id'] == di['command']['id'] and dr['returned'] == dr['requested'] == di['requested'] == len(bs) and sha(bs) == di['raw_sha256']
        cmd_ok &= intent['recorded_monotonic_ns'] <= dr['intent_fsync_returned_ns'] <= dr['call_begin_ns'] <= dr['call_end_ns'] <= result['recorded_monotonic_ns']
    cmd_ok &= len(parent_commands) == len(cmd_results) == len(cmdlist)
    for cmd in cmdlist:
        if cmd['op'] == 'READ':
            matches = [x for x in completed if x['command_id'] == cmd['id']]
            cmd_ok &= len(matches) == 1 and matches[0]['command_bytes'] == cmd['bytes'] and matches[0]['ack_requested'] is cmd['ack']
    check(cid + ':commands_complete_and_bound', cmd_ok, {'commands': cmdlist, 'bytes': len(commands)})

    stdout = raws[cid + '/stdout.bin']
    ack_intents = data(child, 'ack_intent')
    ack_messages = [json.loads(line) for line in stdout.splitlines()]
    observed_messages = [e['data']['message'] for e in take(parent, 'ack_observed')]
    ack_ok = stdout == b''.join(canonical(x['message']) + b'\n' for x in ack_intents)
    ack_ok &= ack_messages == observed_messages == [x['message'] for x in ack_intents]
    ack_results = data(child, 'ack_write_result')
    ack_ok &= len(ack_results) == len(ack_intents)
    for ai, ar in zip(ack_intents, ack_results):
        msg = ai['message']; bs = canonical(msg) + b'\n'
        ack_ok &= ar['command_id'] == msg['command_id'] and ar['returned'] == ar['requested'] == len(bs)
        ack_ok &= msg['run_id'] == msg['epoch'] == run_id and msg['case_id'] == cid and msg['clock_id'] == config['clock_id']
        if msg['type'] == 'drained':
            rc = next(x for x in completed if x['command_id'] == msg['command_id'])
            ack_ok &= msg['read_bytes'] == rc['command_bytes'] and msg['cumulative_bytes'] == rc['cumulative_bytes'] and msg['cumulative_sha256'] == sha(consumed[:msg['cumulative_bytes']])
    cursor = 0
    chunks = take(parent, 'stdout_read')
    for event in chunks:
        d = event['data']; block = stdout[cursor:cursor + d['bytes']]
        ack_ok &= d['offset'] == cursor and len(block) == d['bytes'] and sha(block) == d['raw_sha256']
        ack_ok &= d['eof'] is (d['bytes'] == 0) and d['observed_monotonic_ns'] <= event['recorded_monotonic_ns']
        cursor += len(block)
    ack_ok &= cursor == len(stdout) and chunks[-1]['data']['eof'] is True
    line_end = 0
    for line, event in zip(stdout.splitlines(keepends=True), take(parent, 'ack_observed')):
        line_end += len(line)
        chunk = next(x for x in chunks if x['data']['offset'] < line_end <= x['data']['offset'] + x['data']['bytes'])
        ack_ok &= event['data']['observed_monotonic_ns'] == chunk['data']['observed_monotonic_ns']
    drained = [m for m in ack_messages if m['type'] == 'drained']
    check(cid + ':ack_and_stdout_bytes_reconciled', ack_ok, {'stdout_bytes': len(stdout), 'ack_count': len(ack_messages), 'consumption_ack_count': len(drained), 'consumption_bytes_explicitly_acked': sum(m['read_bytes'] for m in drained)})

    started, reaped = data(parent, 'process_started'), data(parent, 'process_reaped')
    snapshots = data(parent, 'controller_snapshot_saved')
    close_ok = len(started) == len(reaped) == len(snapshots) == 1
    close_ok &= started[0]['pid'] == reaped[0]['pid'] == snap['child_pid'] and reaped[0]['returncode'] == snap['child_returncode'] == 0
    close_ok &= snap['owned_child_reaped'] is True and snap['stdout_eof_observed'] is True and snap['failure'] is None
    close_ok &= snap['consumed_file_examined_by_controller'] is False and snapshots[0]['consumed_file_examined'] is False
    close_ok &= snap['physical_external_state'] is None and snapshots[0]['snapshot_sha256'] == sha(snap_raw)
    close_ok &= snap['accepted_bytes'] == len(accepted) and snap['not_accepted_bytes'] == len(intended) - len(accepted)
    close_ok &= snap['write_results'] == data(parent, 'data_write_result') and snap['acks_observed'] == ack_messages
    close_ok &= len(raws[cid + '/stderr.bin']) == 0 and len(data(child, 'exit_command')) == 1 and data(child, 'exit_command')[0]['consumed_bytes'] == len(consumed)
    check(cid + ':snapshots_and_observed_reap', close_ok, {'pid': snap['child_pid'], 'returncode': snap['child_returncode'], 'stdout_eof': snap['stdout_eof_observed'], 'consumed_examined_by_controller': False})
    tables.append({'case_id': cid, 'payload_bytes': len(intended), 'data_write_calls': len(results), 'accepted_bytes': len(accepted), 'read_bytes_from_child_files': len(consumed), 'consumption_ack_count': len(drained), 'explicitly_acked_read_bytes': sum(m['read_bytes'] for m in drained), 'not_accepted_bytes': len(intended) - len(accepted), 'owned_child_reaped': snap['owned_child_reaped'], 'returncode': snap['child_returncode'], 'pipe_capacity_bytes': pipe['capacity_bytes'], 'pipe_buf': pipe['pipe_buf']})

c1 = [e for e in obs if e['case_id'] == 'C01']; c2 = [e for e in obs if e['case_id'] == 'C02']; c3 = [e for e in obs if e['case_id'] == 'C03']
w1 = take(c1, 'data_write_result'); read_commands = [e for e in take(c1, 'command_write_intent') if e['data']['command']['op'] == 'READ']; drained1 = [e for e in take(c1, 'ack_observed') if e['data']['message']['type'] == 'drained']
check('C01:partial_EAGAIN_drain_progress_order', 0 < w1[0]['data']['returned'] < w1[0]['data']['requested'] and w1[1]['data']['errno'] == errno.EAGAIN and w1[0]['seq'] < w1[1]['seq'] < read_commands[0]['seq'] < drained1[0]['seq'] < w1[2]['seq'] and w1[2]['data']['offset'] == w1[0]['data']['returned'] and w1[2]['data']['returned'] > 0, {'observer_sequences': [w1[0]['seq'], w1[1]['seq'], read_commands[0]['seq'], drained1[0]['seq'], w1[2]['seq']]})
closed_ack = next(e for e in take(c2, 'ack_observed') if e['data']['message']['type'] == 'reader_closed'); w2 = take(c2, 'data_write_result')[0]
check('C02:reader_closed_ACK_before_EPIPE', take(c2, 'parent_read_fd_closed')[0]['seq'] < closed_ack['seq'] < w2['seq'] and w2['data']['errno'] == errno.EPIPE, {'closed_ack_seq': closed_ack['seq'], 'write_result_seq': w2['seq'], 'errno': w2['data']['errno']})
cmd3 = [e['data']['command'] for e in take(c3, 'command_write_intent')]
check('C03:no_specific_consumption_ACK_not_total_ignorance', tables[2]['read_bytes_from_child_files'] == 4096 and tables[2]['consumption_ack_count'] == 0 and cmd3[0]['op'] == 'READ' and cmd3[0]['ack'] is False and cmd3[1]['op'] == 'EXIT' and tables[2]['returncode'] == 0, {'direct_consumption_ack': False, 'ordered_protocol_and_successful_exit_evidence': True, 'retrospective_child_file_bytes': 4096})
receipt = json.loads(raws['RUN_RECEIPT.json'])
check('campaign_denominator_and_receipt', len(take(obs, 'case_started')) == receipt['started_cases'] == receipt['planned_cases'] == 3 and receipt['owned_children_reaped'] == 3 and len(write_table) == 5 and not take(obs, 'planned_case_not_started') and receipt['duration_ns'] >= data(obs, 'campaign_controller_finished')[0]['duration_ns'], receipt)
unchanged = all((RUN / p).read_bytes() == bs for p, bs in raws.items())
check('raw_sources_unchanged', unchanged, {'files': len(raws), 'bytes': sum(len(v) for v in raws.values())})

report = {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'run_id': run_id,
          'observer_events': len(obs), 'child_events': {c['case_id']: len(raws[c['case_id'] + '/child.jsonl'].splitlines()) for c in tables},
          'checks': checks, 'passed': sum(c['passed'] for c in checks), 'total': len(checks),
          'cases': tables, 'write_calls': write_table, 'executed_diary_effects': 0, 'new_process_campaigns_by_reviewer': 0,
          'new_physical_or_simulation_trials': 0, 'physical_external_state': None,
          'limits': ['finite archived run only', 'kernel acceptance distinguished from child read and observed ACK', 'periodic byte pattern does not uniquely identify position by content alone', 'cleanup success observed here; no universal guarantee'],
          'raw_inventory': [{'path': p, 'bytes': len(b), 'sha256': sha(b)} for p, b in sorted(raws.items())]}
with (HERE / 'RECONTAGEM_R036.json').open('x') as f:
    f.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'passed': report['passed'], 'total': report['total'], 'cases': tables, 'failures': [c for c in checks if not c['passed']]}, ensure_ascii=False))
