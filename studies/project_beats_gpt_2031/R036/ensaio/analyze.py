"""Read-only reconciliation. Does not execute any command from the captured run."""
import argparse
import errno
import hashlib
import json
import os
from pathlib import Path
import time


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def jsonl(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def chain_ok(events):
    previous = '0' * 64
    last_time = -1
    for index, event in enumerate(events):
        body = {k: v for k, v in event.items() if k != 'sha256'}
        if event['seq'] != index or event['prev_sha256'] != previous or sha(canonical(body)) != event['sha256']:
            return False
        if event['recorded_monotonic_ns'] < last_time:
            return False
        previous = event['sha256']
        last_time = event['recorded_monotonic_ns']
    return bool(events)


def evaluate(run):
    started = time.monotonic_ns()
    checks = []

    def check(name, passed, evidence):
        checks.append({'name': name, 'passed': bool(passed), 'evidence': evidence})

    config = json.loads((run / 'CONFIG.json').read_bytes())
    receipt = json.loads((run / 'RUN_RECEIPT.json').read_bytes())
    events = jsonl(run / 'observer.jsonl')
    check('observer_chain_sequence_and_nondecreasing_recorded_time', chain_ok(events),
          {'events': len(events), 'sha256': sha((run / 'observer.jsonl').read_bytes())})
    started_ids = [e['case_id'] for e in events if e['kind'] == 'case_started']
    check('finite_plan_all_three_started_once', started_ids == ['C01', 'C02', 'C03'], started_ids)
    check('receipt_budget_and_counts', receipt['started_cases'] == 3 and receipt['owned_children_reaped'] == 3
          and receipt['duration_ns'] <= 30_000_000_000, receipt)
    summaries = []
    per_case = {}
    for index, case in enumerate(config['plan']['cases'], 1):
        cid = case['id']
        root = run / cid
        ev = [e for e in events if e['case_id'] == cid]
        ce = jsonl(root / 'child.jsonl')
        payload = (root / 'intended.bin').read_bytes()
        expected = bytes((i * 37 + index * 53) % 256 for i in range(case['payload_bytes']))
        consumed = (root / 'consumed.bin').read_bytes()
        snapshot = json.loads((root / 'CONTROLLER_SNAPSHOT.json').read_bytes())
        check(cid + '_payload_exact', payload == expected,
              {'bytes': len(payload), 'sha256': sha(payload)})
        check(cid + '_child_chain_and_identity', chain_ok(ce)
              and all(e['run_id'] == config['run_id'] and e['epoch'] == config['epoch']
                      and e['clock_id'] == config['clock_id'] and e['case_id'] == cid for e in ce),
              {'events': len(ce), 'sha256': sha((root / 'child.jsonl').read_bytes())})
        intent_by_id = {e['data']['write_id']: e for e in ev if e['kind'] == 'data_write_intent'}
        writes = [e for e in ev if e['kind'] == 'data_write_result']
        offset = 0
        exact = True
        before_effect = True
        accepted_parts = []
        for entry in writes:
            w = entry['data']
            intent = intent_by_id[w['write_id']]
            raw = (root / 'writes' / (w['write_id'] + '.requested.bin')).read_bytes()
            exact &= w['offset'] == offset and raw == payload[offset:] and w['requested'] == len(raw)
            exact &= intent['data']['raw_sha256'] == sha(raw) and intent['data']['offset'] == offset
            before_effect &= intent['recorded_monotonic_ns'] <= w['intent_fsync_returned_ns'] <= w['call_begin_ns'] <= w['call_end_ns'] <= entry['recorded_monotonic_ns']
            if w['status'] == 'accepted':
                n = w['returned']
                accepted_raw = (root / 'writes' / (w['write_id'] + '.accepted.bin')).read_bytes()
                exact &= 0 < n <= len(raw) and accepted_raw == raw[:n]
                accepted_parts.append(accepted_raw)
                offset += n
            else:
                exact &= w['returned'] is None and isinstance(w['errno'], int)
                exact &= (root / 'writes' / (w['write_id'] + '.traceback.txt')).stat().st_size > 0
        check(cid + '_write_segments_offsets_and_preserved_errors', exact and len(writes) == case['data_write_calls_planned'],
              {'calls': len(writes), 'confirmed_accepted_bytes': offset, 'remaining_not_accepted': len(payload) - offset})
        check(cid + '_fsync_return_precedes_every_data_call', before_effect, {'calls': len(writes)})
        read_events = [e['data'] for e in ce if e['kind'] == 'read_result']
        read_parts = []
        read_offset = 0
        read_ok = True
        for r in read_events:
            raw = (root / r['raw_path']).read_bytes()
            read_ok &= r['offset'] == read_offset and r['returned'] == len(raw) and sha(raw) == r['raw_sha256']
            read_ok &= r['intent_fsync_returned_ns'] <= r['call_begin_ns'] <= r['call_end_ns']
            read_parts.append(raw)
            read_offset += len(raw)
        check(cid + '_independent_child_read_bytes_match_accepted_prefix',
              read_ok and b''.join(read_parts) == consumed == b''.join(accepted_parts) == payload[:offset],
              {'read_calls': len(read_events), 'consumed_bytes': len(consumed), 'sha256': sha(consumed)})
        parent_commands = (root / 'commands.bin').read_bytes()
        child_commands = (root / 'child_commands.bin').read_bytes()
        check(cid + '_command_bytes_delivered_exactly', parent_commands == child_commands,
              {'bytes': len(parent_commands), 'sha256': sha(parent_commands)})
        ack_messages = [json.loads(line) for line in (root / 'stdout.bin').read_bytes().splitlines()]
        parent_messages = [e['data']['message'] for e in ev if e['kind'] == 'ack_observed']
        child_messages = [e['data']['message'] for e in ce if e['kind'] == 'ack_intent']
        drain_messages = [m for m in ack_messages if m['type'] == 'drained']
        ack_content = all(m['cumulative_sha256'] == sha(consumed[:m['cumulative_bytes']]) for m in drain_messages)
        check(cid + '_ack_bytes_identity_and_content', ack_messages == parent_messages == child_messages
              and ack_content and all(m['run_id'] == config['run_id'] and m['case_id'] == cid for m in ack_messages),
              {'all_acks': len(ack_messages), 'consumption_acks': len(drain_messages)})
        spawn = next(e for e in ev if e['kind'] == 'process_started')
        spawn_intent = next(e for e in ev if e['kind'] == 'spawn_intent')
        parent_reader_closed = next(e for e in ev if e['kind'] == 'parent_read_fd_closed')
        ready = next(e for e in ev if e['kind'] == 'ack_observed' and e['data']['message']['type'] == 'ready')
        check(cid + '_start_fsync_and_single_reader_preconditions',
              ev[0]['kind'] == 'case_started' and spawn_intent['seq'] < spawn['seq'] < parent_reader_closed['seq'] < ready['seq']
              and spawn_intent['recorded_monotonic_ns'] <= spawn['data']['intent_fsync_returned_ns'] <= spawn['data']['call_begin_ns'],
              {'pid': spawn['data']['pid']})
        pipe = next(e['data'] for e in ev if e['kind'] == 'pipe_created')
        check(cid + '_nonblocking_capacity_observed', pipe['write_nonblocking'] and pipe['write_flags'] & os.O_NONBLOCK
              and pipe['capacity_bytes'] > 0 and not pipe['capacity_modified'], pipe)
        reaped = [e for e in ev if e['kind'] == 'process_reaped']
        snapshot_event = next(e for e in ev if e['kind'] == 'controller_snapshot_saved')
        check(cid + '_cleanup_and_snapshot_before_retrospective_analysis',
              len(reaped) == 1 and reaped[0]['data']['returncode'] == 0 and snapshot['owned_child_reaped']
              and snapshot['stdout_eof_observed'] and not snapshot['consumed_file_examined_by_controller']
              and snapshot_event['recorded_monotonic_ns'] < started
              and snapshot_event['data']['snapshot_sha256'] == sha((root / 'CONTROLLER_SNAPSHOT.json').read_bytes()),
              {'child_returncode': snapshot['child_returncode'], 'snapshot_sha256': snapshot_event['data']['snapshot_sha256']})
        summaries.append({'case_id': cid, 'capacity_bytes': pipe['capacity_bytes'], 'pipe_buf': pipe['pipe_buf'],
                          'intended_bytes': len(payload), 'write_calls': len(writes),
                          'accepted_bytes': offset, 'consumed_bytes_retrospectively_verified': len(consumed),
                          'not_accepted_bytes': len(payload) - offset, 'consumption_ack_count': len(drain_messages),
                          'all_ack_count': len(ack_messages), 'read_calls': len(read_events),
                          'stderr_bytes': (root / 'stderr.bin').stat().st_size})
        per_case[cid] = {'events': ev, 'writes': writes, 'child': ce, 'acks': parent_messages, 'consumed_bytes': len(consumed)}
    c = per_case['C01']
    first, full, resumed = c['writes']
    drains = [e for e in c['events'] if e['kind'] == 'ack_observed' and e['data']['message']['type'] == 'drained']
    read_commands = [e for e in c['events'] if e['kind'] == 'command_write_intent' and e['data']['command']['op'] == 'READ']
    check('C01_partial_eagain_then_command_ack_then_progress',
          0 < first['data']['returned'] < first['data']['requested'] and full['data']['errno'] == errno.EAGAIN
          and full['seq'] < read_commands[0]['seq'] < drains[0]['seq'] < resumed['seq']
          and resumed['data']['returned'] > 0,
          {'first_return': first['data']['returned'], 'eagain_errno': full['data']['errno'], 'resumed_return': resumed['data']['returned']})
    c = per_case['C02']
    closed = next(e for e in c['events'] if e['kind'] == 'ack_observed' and e['data']['message']['type'] == 'reader_closed')
    check('C02_epipe_after_closed_reader_ack', closed['seq'] < c['writes'][0]['seq']
          and c['writes'][0]['data']['errno'] == errno.EPIPE and c['consumed_bytes'] == 0,
          {'errno': c['writes'][0]['data']['errno']})
    c = per_case['C03']
    check('C03_consumed_bytes_without_specific_consumption_ack', c['consumed_bytes'] == 4096
          and not any(m['type'] == 'drained' for m in c['acks']),
          {'consumed_bytes_retrospectively_verified': c['consumed_bytes'],
           'indirect_evidence': 'Ordered EXIT and returncode=0 were already visible; no claim of complete controller ignorance.'})
    return {'schema': 'R036.retrospective-reconciliation.v1',
            'analysis_started_monotonic_ns': started, 'read_only_analysis': True,
            'passed': sum(c['passed'] for c in checks), 'total': len(checks),
            'accepted_for_finite_contract': all(c['passed'] for c in checks),
            'observer_events': len(events), 'cases': summaries, 'checks': checks,
            'integrity_is_not_authentication': True, 'physical_external_state': None,
            'new_producer_executions_by_analysis': 0}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('run', type=Path)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    report = evaluate(args.run)
    with open(args.output, 'x') as f:
        f.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'passed': report['passed'], 'total': report['total'],
                      'accepted_for_finite_contract': report['accepted_for_finite_contract'],
                      'cases': report['cases']}, ensure_ascii=False, indent=2))
