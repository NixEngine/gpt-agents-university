#!/usr/bin/env python3
"""Finite, offline R038 capture projection. Never runs captured programs.

Input bytes are inventoried once and all parsing uses those same bytes.
The supplied manifest pins content, not authorship. A supported prefix and
capture completion are deliberately distinct return fields.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('r038_offline', HERE / 'vendor' / 'validator_r038.py')
validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validator)
VERSION = 'R039.capture-map.v1'
CAPTURE_SCHEMA = 'R038.pipe-capture.v1'
TARGET_SCHEMA = 'R038.write-contract.v1'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')


def save_json(path, obj):
    with path.open('xb') as stream:
        stream.write(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False).encode('utf-8') + b'\n')


class Refusal(Exception):
    def __init__(self, code, message, refs=()):
        self.issue = {'code': code, 'message': message, 'source_refs': list(refs)}
        super().__init__(message)


def need(condition, code, message, refs=()):
    if not condition:
        raise Refusal(code, message, refs)


def isint(value, low=0, high=2 ** 63 - 1):
    return type(value) is int and low <= value <= high


def strict_json(data, label):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate object key: ' + key)
            result[key] = value
        return result
    def nonfinite(value):
        raise ValueError('nonfinite JSON constant: ' + value)
    try:
        return json.loads(data, object_pairs_hook=pairs, parse_constant=nonfinite)
    except (ValueError, UnicodeError) as exc:
        raise Refusal('invalid_json', label + ': ' + str(exc)) from exc


def inventory(root, limits):
    """Bounded filesystem profile, no symlinks; retain one byte snapshot."""
    blobs, entries, violations = {}, [], []
    total = 0
    seen_entries = 0
    need(root.is_dir() and not root.is_symlink(), 'source_directory', 'Source must be a real directory')
    for path in sorted(root.rglob('*')):
        seen_entries += 1
        if seen_entries > 512:
            violations.append({'code': 'directory_entry_limit', 'limit': 512})
            break
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            violations.append({'code': 'symlink_not_allowed', 'path': name})
            continue
        if path.is_dir():
            continue
        if not path.is_file():
            violations.append({'code': 'nonregular_file', 'path': name})
            continue
        if len(blobs) >= limits['max_files']:
            violations.append({'code': 'file_count_limit', 'path': name})
            break
        try:
            with path.open('rb') as stream:
                data = stream.read(limits['max_file_bytes'] + 1)
        except OSError as exc:
            violations.append({'code': 'source_read_error', 'path': name, 'message': str(exc)})
            continue
        total += len(data)
        if len(data) > limits['max_file_bytes'] or total > limits['max_total_bytes']:
            violations.append({'code': 'source_byte_limit', 'path': name})
            break
        blobs[name] = data
        entries.append({'path': name, 'bytes': len(data), 'sha256': sha(data)})
    return blobs, {'files': entries, 'file_count': len(entries),
                   'total_bytes': sum(x['bytes'] for x in entries),
                   'empty_files': sum(x['bytes'] == 0 for x in entries), 'violations': violations}


def verify_manifest(actual, expected):
    need(type(expected) is dict and expected.get('schema') == 'gpt2031.capture-source-manifest.v1',
         'manifest_schema', 'Unknown source manifest schema')
    need(type(expected.get('files')) is list, 'manifest_shape', 'Manifest needs files array')
    expected_by_path = {}
    for entry in expected['files']:
        need(type(entry) is dict and type(entry.get('path')) is str and isint(entry.get('bytes'))
             and type(entry.get('sha256')) is str, 'manifest_shape', 'Invalid manifest entry')
        name = entry['path']
        need(name not in expected_by_path and not Path(name).is_absolute() and '..' not in Path(name).parts,
             'manifest_path', 'Duplicate or unsafe manifest path')
        expected_by_path[name] = entry
    actual_by_path = {x['path']: x for x in actual['files']}
    differences = list(actual['violations'])
    for name in sorted(set(actual_by_path) | set(expected_by_path)):
        a, e = actual_by_path.get(name), expected_by_path.get(name)
        if a is None:
            differences.append({'code': 'source_path_missing', 'path': name, 'expected': e})
        elif e is None:
            differences.append({'code': 'source_path_extra', 'path': name, 'actual': a})
        elif (a['bytes'], a['sha256']) != (e['bytes'], e['sha256']):
            differences.append({'code': 'source_hash_mismatch', 'path': name, 'expected': e, 'actual': a})
    return {'status': 'matched' if not differences else 'mismatch', 'differences': differences,
            'file_count': actual['file_count'], 'total_bytes': actual['total_bytes'],
            'empty_files': actual['empty_files'],
            'meaning': 'Equality to supplied content pin only; no origin authentication'}


class Sources:
    def __init__(self, blobs, record_limit):
        self.blobs = blobs
        self.record_limit = record_limit
        self.records = []

    def read(self, path):
        need(path in self.blobs, 'missing_source_content', path)
        return self.blobs[path]

    def ref(self, path, pointer=None):
        data = self.read(path)
        return {'source_path': path, 'source_sha256': sha(data), 'byte_offset': 0,
                'byte_length': len(data), 'raw_seq': None, 'json_pointer': pointer}

    def object(self, path):
        obj = strict_json(self.read(path), path)
        need(type(obj) is dict, 'object_expected', path, [self.ref(path)])
        return obj

    def lines(self, path, journal=False, run_id=None, case_id=None, component=None):
        data, offset, rows, previous_ns = self.read(path), 0, [], None
        for i, line in enumerate(data.splitlines(keepends=True)):
            ref = {'source_path': path, 'source_sha256': sha(data), 'byte_offset': offset,
                   'byte_length': len(line), 'record_sha256': sha(line), 'raw_seq': None,
                   'line': i + 1, 'json_pointer': None}
            need(i < self.record_limit, 'record_limit', path, [ref])
            need(line.endswith(b'\n'), 'incomplete_control_record' if path.endswith('.bin') else 'incomplete_journal_record',
                 'Partial final JSONL record is preserved, never completed', [ref])
            try:
                obj = strict_json(line, path)
            except Refusal as exc:
                exc.issue['source_refs'] = [ref]
                raise
            need(type(obj) is dict, 'record_shape', path, [ref])
            if journal:
                need(obj.get('schema') == CAPTURE_SCHEMA and obj.get('run_id') == run_id
                     and obj.get('case_id') == case_id and obj.get('component') == component,
                     'journal_identity', 'Mismatched journal schema/run/case/component', [ref])
                need(type(obj.get('seq')) is int and obj['seq'] == i, 'journal_sequence', 'Noncontiguous journal sequence', [ref])
                ref['raw_seq'] = obj['seq']
                stamp = obj.get('monotonic_ns')
                need(isint(stamp) and (previous_ns is None or stamp >= previous_ns),
                     'journal_clock', 'Invalid or reversed per-stream clock', [ref])
                previous_ns = stamp
                need(type(obj.get('kind')) is str and type(obj.get('data')) is dict,
                     'journal_shape', 'Missing journal kind/data', [ref])
            row = {'object': obj, 'ref': ref, 'candidate_indices': [],
                   'classification': 'retained_not_projected',
                   'reason': 'source evidence outside this contract projection'}
            rows.append(row)
            self.records.append(row)
            offset += len(line)
        return rows


def adapt_case(src, cid, config, policy, integrity):
    """Return a supported prefix and independent completeness/evidence."""
    events, provenance, issues = [], [], []
    candidate = None
    snapshot = cleanup = None
    cutoff = None
    observed = child = stdout = sent = received = []
    envelope_refs = []

    def record_issue(code, message, refs=()):
        issues.append({'code': code, 'message': message, 'source_refs': list(refs)})

    def emit(event, rows, binary_refs=(), derivations=None, rule='recorded_complete_operation'):
        index = len(events)
        proposed = dict(candidate, events=events + [event])
        judgment = validator.validate(proposed)
        if not judgment['accepted']:
            detail = judgment['failure']
            raise Refusal('target_contract_' + detail['code'], detail['message'], [r['ref'] for r in rows])
        events.append(event)
        for row in rows:
            row['candidate_indices'].append(index)
            row['classification'] = 'mapped_or_supporting'
            row['reason'] = rule
        provenance.append({'candidate_index': index, 'candidate_kind': event['kind'],
                           'candidate_event_sha256': sha(canonical(event)), 'rule_version': VERSION,
                           'rule': rule, 'source_refs': [r['ref'] for r in rows] + list(binary_refs),
                           'derivations': derivations or {}})

    try:
        run_id = config.get('run_id')
        need(type(run_id) is str and 0 < len(run_id + ':' + cid) <= 64,
             'run_identity', 'Run ID is not compatible with target identity')
        payload = src.read(cid + '/intended.bin')
        maximum = config.get('max_data_writes')
        retry_max = policy['max_retries_by_case'][cid]
        need(isint(maximum, 1, 8) and isint(retry_max, 0, maximum), 'projection_budget', 'Invalid finite projection budgets')
        candidate = {'schema': TARGET_SCHEMA, 'attempt_id': run_id + ':' + cid,
                     'payload_hex': payload.hex(), 'payload_sha256': sha(payload), 'block_bytes': 256,
                     'max_write_calls': maximum, 'max_retries': retry_max, 'events': events}
        base_judgment = validator.validate(candidate)
        need(base_judgment['accepted'], 'target_envelope', str(base_judgment['failure']))
        envelope_refs = [src.ref('CONFIG.json'), src.ref(cid + '/intended.bin')]
        snapshot = src.object(cid + '/CONTROLLER_SNAPSHOT.json')
        cleanup = src.object(cid + '/cleanup_sidecar.json')
        need(snapshot.get('case_id') == cid and cleanup.get('case_id') == cid and cleanup.get('run_id') == run_id,
             'sidecar_identity', 'Snapshot or cleanup belongs to another case')
        observed = src.lines(cid + '/observer.jsonl', True, run_id, cid, 'controller')
        child = src.lines(cid + '/child.jsonl', True, run_id, cid, 'child')
        stdout = src.lines(cid + '/stdout.bin')
        sent = src.lines(cid + '/sent_commands.bin')
        received = src.lines(cid + '/received_commands.bin')
        need(all(r['object'].get('run_id') == run_id and r['object'].get('case_id') == cid for r in stdout),
             'stdout_identity', 'Foreign stdout message')

        # Index child read evidence without importing or executing its producer.
        read_groups, active_read, read_number = {}, None, 0
        for row in child:
            obj, data = row['object'], row['object']['data']
            if obj['kind'] == 'read_intent':
                need(active_read is None, 'overlapping_child_read', 'Previous child read has no return', [row['ref']])
                active_read = row
            elif obj['kind'] == 'read_result':
                need(active_read is not None, 'orphan_child_read_result', 'Child read result lacks intent', [row['ref']])
                before = active_read['object']['data']
                need(all(data.get(k) == before.get(k) for k in ('read_id', 'offset', 'requested')),
                     'child_read_pair', 'Read result differs from its intent', [active_read['ref'], row['ref']])
                read_number += 1
                bp = cid + '/reads/' + ('%03d.bin' % read_number)
                b = src.read(bp)
                need(isint(data.get('returned'), 0, 131072) and type(data.get('saved')) is int
                     and data['returned'] == data['saved'] == len(b) and sha(b) == data.get('sha256'),
                     'child_read_binary', 'Read bytes/count/hash mismatch', [row['ref'], src.ref(bp)])
                group = read_groups.setdefault(data['read_id'], {'data': b'', 'start': data['offset'], 'rows': [], 'refs': []})
                need(data['offset'] == group['start'] + len(group['data']), 'child_read_offset', 'Read fragments not contiguous', [row['ref']])
                group['data'] += b
                group['rows'] += [active_read, row]
                group['refs'].append(src.ref(bp))
                active_read = None
        need(active_read is None, 'started_child_read_outcome_unknown', 'Child read intent has no preserved result',
             [] if active_read is None else [active_read['ref']])

        # Result indexes let an unmatched intent stop the projection at its exact cut.
        write_results, command_results = {}, {}
        for row in observed:
            obj, data = row['object'], row['object']['data']
            if obj['kind'] == 'write_result':
                write_results.setdefault(data.get('write_id'), []).append(row)
            elif obj['kind'] == 'command_result':
                command_results.setdefault(data.get('command_id'), []).append(row)
        active_write = active_command = None
        sent_index = stdout_index = 0
        reads, acks, call_rows = {}, {}, {}
        cursor = requested_read_cursor = calls = retries = 0
        blocked, permit = None, False
        observed_writes, observed_commands, observed_messages = [], [], []
        allowed_auxiliary = {'case_started', 'pipe_capacity_change_intent', 'pipe_configured',
                             'spawn_intent', 'spawn_returned', 'journal_failure_armed'}
        for row in observed:
            obj, data = row['object'], row['object']['data']
            kind = obj['kind']
            cutoff = row['ref']
            if kind == 'write_intent':
                wid = data.get('write_id')
                matches = write_results.get(wid, [])
                need(active_write is None and wid not in call_rows, 'write_identity', 'Overlapping or reused write identity', [row['ref']])
                need(len(matches) > 0, 'started_outcome_unknown', 'write_intent without a preserved write_result; later records cannot fill it', [row['ref']])
                need(len(matches) == 1 and matches[0]['object']['seq'] > obj['seq'],
                     'write_pair', 'Write result is duplicate or precedes intent', [row['ref']])
                active_write = row
            elif kind == 'write_result':
                need(active_write is not None, 'orphan_write_result', 'write_result lacks an active matching intent', [row['ref']])
                intent = active_write['object']['data']
                need(all(data.get(k) == intent.get(k) for k in ('write_id', 'offset', 'requested')),
                     'write_pair', 'Write result metadata differs from intent', [active_write['ref'], row['ref']])
                wid = data['write_id']
                offered_path = cid + '/writes/' + wid + '.requested.bin'
                accepted_path = cid + '/writes/' + wid + '.accepted.bin'
                offered, accepted = src.read(offered_path), src.read(accepted_path)
                need(sha(offered) == intent.get('sha256') and isint(intent.get('offset'))
                     and isint(intent.get('requested'), 1, 131072) and len(offered) == intent['requested']
                     and offered == payload[intent['offset']:intent['offset'] + intent['requested']],
                     'offered_binary_mismatch', 'Offered bytes differ from recorded request/payload',
                     [active_write['ref'], src.ref(offered_path)])
                need(data['offset'] == cursor, 'observed_cursor', 'Recorded offset is not the accepted prefix', [row['ref']])
                need(isint(data.get('begin_ns')) and isint(data.get('end_ns'))
                     and active_write['object']['monotonic_ns'] <= data['begin_ns'] <= data['end_ns'] <= obj['monotonic_ns'],
                     'write_clock', 'Operation timestamps contradict their journal records', [row['ref']])
                status, returned, err = data.get('status'), data.get('returned'), data.get('errno')
                if status == 'progress':
                    need(isint(returned, 1, len(offered)) and err is None and accepted == offered[:returned],
                         'accepted_binary_mismatch', 'Progress must match exact accepted prefix', [row['ref'], src.ref(accepted_path)])
                else:
                    need(status in ('would_block', 'terminal') and returned is None and type(err) is int
                         and err == (11 if status == 'would_block' else 32) and accepted == b'',
                         'unsupported_error_result', 'Only observed null EAGAIN/EPIPE with empty accepted bytes are supported', [row['ref'], src.ref(accepted_path)])
                need(blocked is None or permit, 'missing_observed_retry_permission', 'No recorded permission exists for this retry', [row['ref']])
                event = {'kind': 'write', 'call_id': wid, 'offset': data['offset'], 'requested': data['requested'],
                         'offered_hex': offered.hex(), 'status': status, 'returned': returned, 'errno': err,
                         'accepted_hex': accepted.hex()}
                emit(event, [active_write, row], [src.ref(offered_path), src.ref(accepted_path)])
                call_rows[wid] = row
                observed_writes.append(data)
                if blocked is not None:
                    retries += 1
                calls += 1
                if status == 'progress':
                    cursor += returned
                blocked = wid if status == 'would_block' else None
                permit = False
                active_write = None
            elif kind == 'command_intent':
                command = data.get('command')
                need(type(command) is dict and type(command.get('id')) is str, 'command_shape', 'Missing command identity', [row['ref']])
                matches = command_results.get(command['id'], [])
                need(active_command is None, 'overlapping_command', 'Prior command has no result', [row['ref']])
                need(len(matches) > 0, 'started_command_outcome_unknown', 'command_intent without result', [row['ref']])
                need(len(matches) == 1 and matches[0]['object']['seq'] > obj['seq'], 'command_pair', 'Duplicate or reversed command result', [row['ref']])
                active_command = row
            elif kind == 'command_result':
                need(active_command is not None, 'orphan_command_result', 'Command result lacks active intent', [row['ref']])
                intent, command = active_command['object']['data'], active_command['object']['data']['command']
                need(data.get('command_id') == command['id'], 'command_pair', 'Command result has different identity', [row['ref']])
                command_bytes = canonical(command) + b'\n'
                need(type(data.get('returned')) is int and type(data.get('requested')) is int
                     and type(intent.get('requested')) is int and data['returned'] == data['requested'] == intent['requested'] == len(command_bytes),
                     'partial_command', 'Incomplete command write cannot become a read request', [active_command['ref'], row['ref']])
                need(sent_index < len(sent) and sent[sent_index]['object'] == command,
                     'sent_command_mismatch', 'Sent command stream differs from journal', [row['ref']])
                raw_command = sent[sent_index]
                actual_slice = src.read(cid + '/sent_commands.bin')[raw_command['ref']['byte_offset']:raw_command['ref']['byte_offset'] + raw_command['ref']['byte_length']]
                need(actual_slice == command_bytes, 'sent_command_bytes', 'Command byte serialization differs', [raw_command['ref']])
                sent_index += 1
                observed_commands.append(command)
                if command.get('op') == 'READ':
                    count = command.get('bytes')
                    need(isint(count, 1, 131072) and requested_read_cursor + count <= cursor,
                         'read_request_span', 'Requested read exceeds accepted prefix', [row['ref']])
                    event = {'kind': 'read_command', 'read_id': command['id'], 'start': requested_read_cursor,
                             'count': count, 'ack_expected': True}
                    emit(event, [active_command, row, raw_command],
                         derivations={'start': 'sum of preceding completed READ requested counts, a requested coordinate',
                                      'ack_expected': 'true under fixed sequential READ mapping; not proof of ACK'},
                         rule='complete_READ_command_under_declared_mapping')
                    reads[command['id']] = event
                    requested_read_cursor += count
                else:
                    need(command.get('op') in ('CLOSE', 'EXIT'), 'unsupported_command', 'Unknown control command', [row['ref']])
                    for control in (active_command, row, raw_command):
                        control['reason'] = 'CLOSE/EXIT control retained; target has no equivalent without additional protocol assertions'
                active_command = None
            elif kind == 'ack_observed':
                msg = data.get('message')
                need(type(msg) is dict and msg.get('run_id') == run_id and msg.get('case_id') == cid,
                     'ack_identity', 'Observed message belongs to another run/case', [row['ref']])
                need(stdout_index < len(stdout) and stdout[stdout_index]['object'] == msg,
                     'stdout_observer_mismatch', 'Observed ACK cannot be found at the same stdout cut', [row['ref']])
                stdout_row = stdout[stdout_index]
                stdout_index += 1
                observed_messages.append(msg)
                if msg.get('kind') == 'ACK':
                    rid = msg.get('read_id')
                    need(rid in reads and rid in read_groups, 'ack_without_read_evidence', 'ACK has no completed read request/child read bytes', [row['ref']])
                    read, group = reads[rid], read_groups[rid]
                    need(type(msg.get('data_hex')) is str, 'ack_hex', 'ACK content missing', [row['ref']])
                    try:
                        b = bytes.fromhex(msg['data_hex'])
                    except ValueError as exc:
                        raise Refusal('ack_hex', str(exc), [row['ref']]) from exc
                    need(b.hex() == msg['data_hex'] and isint(msg.get('start')) and isint(msg.get('count'), 1, 131072)
                         and msg['start'] == read['start'] == group['start'] and msg['count'] == read['count'] == len(b)
                         and b == group['data'] == payload[read['start']:read['start'] + read['count']]
                         and sha(b) == msg.get('sha256'), 'ack_content_mismatch', 'ACK span/hash/bytes differ from source read evidence',
                         [row['ref'], stdout_row['ref']] + group['refs'])
                    event = {'kind': 'ack', 'ack_id': 'ack:' + rid, 'attempt_id': candidate['attempt_id'],
                             'read_id': rid, 'start': msg['start'], 'count': msg['count'],
                             'sha256': msg['sha256'], 'data_hex': msg['data_hex']}
                    emit(event, [row, stdout_row] + group['rows'], group['refs'],
                         {'ack_id': 'derived namespace ack:<read_id>, not a captured field',
                          'attempt_id': 'derived CONFIG.run_id:case_id namespace'}, 'ACK_observed_in_controller_cut')
                    acks[rid] = {'id': event['ack_id'], 'row': row}
                else:
                    need(msg.get('kind') in ('READY', 'CLOSED'), 'unsupported_control_message', 'Unknown control message', [row['ref']])
                    row['reason'] = stdout_row['reason'] = 'READY/CLOSED control message is not a byte ACK'
            elif kind == 'retry_permission':
                rid = data.get('basis_read_id')
                need(rid in acks, 'retry_basis_not_observed', 'Permission basis has no ACK in controller cut', [row['ref']])
                need(data.get('after_call') == blocked and type(data.get('calls_used')) is int
                     and type(data.get('retries_used')) is int and data['calls_used'] == calls
                     and data['retries_used'] == retries and type(data.get('max_write_calls')) is int
                     and type(data.get('max_retries')) is int and data['max_write_calls'] == maximum
                     and data['max_retries'] == retry_max, 'retry_counter_mismatch', 'Observed permit counters differ from prefix/policy', [row['ref']])
                emit({'kind': 'retry_permit', 'after_call': data['after_call'], 'basis_ack_id': acks[rid]['id']},
                     [row, acks[rid]['row']], derivations={'basis_ack_id': 'derived namespace of observed basis_read_id'},
                     rule='recorded_retry_permission_not_synthesized')
                permit = True
            elif kind in allowed_auxiliary:
                row['reason'] = 'setup/lifecycle/failure marker retained outside write-contract grammar'
            else:
                raise Refusal('unsupported_observer_event', 'Unrecognized observer event: ' + kind, [row['ref']])
        cutoff = None
        if sent_index != len(sent):
            record_issue('unmatched_sent_commands', 'Sent bytes exist without matching completed command records')
        if snapshot.get('writes') != observed_writes or snapshot.get('commands') != observed_commands or snapshot.get('acks_observed_before_cleanup') != observed_messages:
            record_issue('observer_snapshot_mismatch', 'Snapshot differs from controller journal; it was not used to fill missing events', [src.ref(cid + '/CONTROLLER_SNAPSHOT.json')])
        if snapshot.get('accepted_bytes') != cursor or type(snapshot.get('accepted_bytes')) is not int:
            record_issue('snapshot_cursor_mismatch', 'Snapshot accepted-byte count differs from preserved write returns', [src.ref(cid + '/CONTROLLER_SNAPSHOT.json')])
        if snapshot.get('script_steps_completed') is True and [r['object'] for r in received] != observed_commands:
            record_issue('received_command_mismatch', 'Completed-script claim differs from child command stream', [src.ref(cid + '/received_commands.bin')])
        # A complete but unobserved stdout tail remains outside the direct ACK cut.
        for row in stdout[stdout_index:]:
            row['reason'] = 'not observed in controller cut; retained as later raw stdout, not direct ACK'
    except Refusal as exc:
        issues.append(exc.issue)

    validation = validator.validate(candidate) if candidate is not None else None
    interrupted = snapshot is not None and (snapshot.get('script_steps_completed') is not True or snapshot.get('failure') is not None)
    status = 'unsupported_or_incomplete' if issues else 'interrupted_capture_projection' if interrupted else 'completed_capture_projection'
    cleanup_evidence = None if cleanup is None else {
        'source_ref': src.ref(cid + '/cleanup_sidecar.json'), 'child_reaped': cleanup.get('child_reaped'),
        'returncode': cleanup.get('returncode'), 'actions': cleanup.get('actions'), 'errors': cleanup.get('errors'),
        'emitted_as_child_exit': False, 'reason': 'Target requires a protocol declaration absent from capture; preserved only as sidecar evidence'}
    accounting = [{'source_ref': r['ref'], 'raw_kind': r['object'].get('kind', r['object'].get('op')),
                   'classification': r['classification'], 'candidate_indices': r['candidate_indices'], 'reason': r['reason']}
                  for r in src.records if r['ref']['source_path'].startswith(cid + '/')]
    return {'schema': 'GPT2031.R039.capture-projection.v1', 'case_id': cid, 'rule_version': VERSION,
            'source_integrity': integrity,
            'capture_completeness': {'status': status, 'projection_stopped_at': cutoff, 'issues': issues,
                'script_steps_completed_reported': None if snapshot is None else snapshot.get('script_steps_completed'),
                'failure_reported': None if snapshot is None else snapshot.get('failure'),
                'snapshot_source_ref': None if snapshot is None else src.ref(cid + '/CONTROLLER_SNAPSHOT.json'),
                'whole_capture_certified_by_contract': False,
                'meaning': 'Contract judgment covers only the projected byte-evidence prefix; C03 remains interrupted'},
            'candidate_contract': candidate, 'validation': validation,
            'envelope_provenance': {'source_refs': envelope_refs,
                'attempt_id': 'derived namespace CONFIG.run_id:case_id',
                'max_write_calls': 'CONFIG.max_data_writes',
                'max_retries': 'explicit POLICY mapping budget; C01 additionally matched to recorded permit'},
            'provenance': provenance, 'raw_event_accounting': accounting,
            'cleanup_evidence': cleanup_evidence, 'physical_consumed_bytes': None,
            'new_effects_executed': False}


def adapt(source, manifest_path, policy_path, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    need(source != output and source not in output.parents, 'output_in_source', 'Output must be outside immutable input directory')
    need(not output.exists(), 'output_exists', 'Refusing to overwrite any output directory')
    manifest_bytes, policy_bytes = Path(manifest_path).read_bytes(), Path(policy_path).read_bytes()
    manifest, policy = strict_json(manifest_bytes, 'manifest'), strict_json(policy_bytes, 'policy')
    need(type(policy) is dict and policy.get('schema') == 'gpt2031.capture-adapter-policy.v1'
         and policy.get('rule_version') == VERSION and policy.get('cases') == ['C01', 'C02', 'C03', 'C04'],
         'policy_schema', 'Unsupported policy/version/case set')
    limits = policy.get('limits')
    need(type(limits) is dict and all(isint(limits.get(k), 1, hi) for k, hi in
         [('max_files', 128), ('max_file_bytes', 2097152), ('max_total_bytes', 16777216), ('max_records_per_stream', 256)]),
         'policy_limits', 'Invalid/unbounded policy limits')
    blobs, observed = inventory(source, limits)
    output.mkdir(parents=True, exist_ok=False)
    # Inventory is always persisted before parsing the captured contents.
    save_json(output / 'INVENTORY.json', observed)
    integrity = verify_manifest(observed, manifest)
    integrity['manifest_sha256'] = sha(manifest_bytes)
    save_json(output / 'SOURCE_INTEGRITY.json', integrity)
    save_json(output / 'POLICY_USED.json', policy)
    run = {'schema': 'GPT2031.R039.adapter-run.v1', 'rule_version': VERSION,
           'source_integrity': integrity, 'policy_sha256': sha(policy_bytes),
           'new_capture_campaigns': 0, 'new_child_processes': 0, 'X9': False, 'GPU': False,
           'cases': [], 'status': 'source_integrity_failed'}
    if integrity['status'] == 'matched':
        src = Sources(blobs, limits['max_records_per_stream'])
        config = src.object('CONFIG.json')
        need(config.get('schema') == CAPTURE_SCHEMA, 'capture_schema', 'Unknown source capture schema')
        src.object('RUN_RECEIPT.json')  # inventoried and retained; not authority for per-case completion
        for cid in policy['cases']:
            result = adapt_case(src, cid, config, policy, integrity)
            folder = output / cid
            folder.mkdir()
            save_json(folder / 'RESULT.json', result)
            if result['candidate_contract'] is not None:
                save_json(folder / 'CANDIDATE.json', result['candidate_contract'])
            save_json(folder / 'VALIDATION.json', result['validation'])
            save_json(folder / 'PROVENANCE.json', {'events': result['provenance'], 'envelope': result['envelope_provenance'],
                                                  'raw_event_accounting': result['raw_event_accounting']})
            run['cases'].append({'case_id': cid, 'capture_status': result['capture_completeness']['status'],
                'candidate_events': None if result['candidate_contract'] is None else len(result['candidate_contract']['events']),
                'validator_accepted_prefix': None if result['validation'] is None else result['validation']['accepted'],
                'validation_final': None if result['validation'] is None else result['validation']['final'],
                'issues': result['capture_completeness']['issues']})
        run['status'] = 'projected_with_explicit_completeness'
        run['complete_capture_projections'] = sum(c['capture_status'] == 'completed_capture_projection' for c in run['cases'])
        run['interrupted_capture_projections'] = sum(c['capture_status'] == 'interrupted_capture_projection' for c in run['cases'])
        run['unsupported_or_incomplete_cases'] = sum(c['capture_status'] == 'unsupported_or_incomplete' for c in run['cases'])
    save_json(output / 'RUN_RESULT.json', run)
    return run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--policy', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = adapt(args.source, args.manifest, args.policy, args.output)
    except (Refusal, OSError) as exc:
        error = exc.issue if isinstance(exc, Refusal) else {'code': 'filesystem', 'message': str(exc)}
        print(json.dumps({'status': 'adapter_refused', 'issue': error}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['source_integrity']['status'] == 'matched' and result.get('unsupported_or_incomplete_cases') == 0 else 2


if __name__ == '__main__':
    sys.exit(main())
