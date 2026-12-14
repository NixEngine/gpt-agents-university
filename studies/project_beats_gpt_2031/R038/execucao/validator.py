#!/usr/bin/env python3
"""R038 finite OFFLINE writer/evidence contract. No command execution."""
import copy
import hashlib
import json
import sys

SCHEMA = 'R038.write-contract.v1'
PROTOCOL = 'ordered_exact_reads_before_exit.v1'

class Rejected(Exception):
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)

def require(ok, code, message):
    if not ok:
        raise Rejected(code, message)

def keys(obj, wanted):
    require(type(obj) is dict and set(obj) == set(wanted.split()), 'shape', 'Exact object keys required: '+wanted)

def integer(x, low, high, name):
    require(type(x) is int and low <= x <= high, 'integer', name+' outside declared integer range')

def ident(x, name):
    require(type(x) is str and 0 < len(x) <= 64, 'identity', name+' must be a bounded nonempty string')

def unhex(x, name):
    require(type(x) is str, 'hex', name+' must be string')
    try:
        b = bytes.fromhex(x)
    except ValueError:
        raise Rejected('hex', name+' invalid')
    require(b.hex() == x, 'hex', name+' must be lowercase canonical hex')
    return b

def digest(b):
    return hashlib.sha256(b).hexdigest()

def snapshot(s, total):
    evidence = {}
    for key, label in [('direct', 'direct_ack'), ('inferred', 'inferred_under_declared_protocol'), ('retrospective', 'retrospective_record')]:
        n = len(s[key])
        evidence[label] = {'status': 'present' if n else 'absent', 'covered_bytes': n if n else None, 'coverage_count': n}
    return {'accepted_prefix_bytes': s['cursor'], 'remaining_unaccepted_bytes': total-s['cursor'],
            'calls': s['calls'], 'retries_consumed': s['retries'],
            'terminal_write': s['terminal'], 'would_block_call': s['blocked'],
            'retry_permit_outstanding': s['permit'] is not None,
            'child_exit': copy.deepcopy(s['exit']),
            'direct_ack_count_unique': len(s['acks']), 'direct_ack_duplicates': s['duplicates'],
            'direct_ack_coverage_bytes': len(s['direct']), 'inferred_coverage_bytes': len(s['inferred']),
            'retrospective_coverage_bytes': len(s['retrospective']),
            'evidence_status': evidence, 'physical_consumed_bytes': None}

def apply(e, s, d, payload, seq):
    require(type(e) is dict and type(e.get('kind')) is str, 'shape', 'Event must name kind')
    kind = e['kind']
    if kind == 'write':
        keys(e, 'kind call_id offset requested offered_hex status returned errno accepted_hex')
        ident(e['call_id'], 'call_id')
        require(e['call_id'] not in s['call_ids'], 'call_identity', 'Call identity reused')
        require(not s['terminal'] and s['exit'] is None, 'write_closed', 'Write after terminal or child exit')
        require(s['calls'] < d['max_write_calls'], 'call_budget', 'Write budget exhausted')
        if s['blocked'] is not None:
            require(s['permit'] is not None, 'retry_without_permit', 'Would-block requires permission')
            require(s['retries'] < d['max_retries'], 'retry_budget', 'Retry budget exhausted')
        integer(e['offset'], 0, len(payload), 'offset')
        integer(e['requested'], 1, len(payload), 'requested')
        require(e['offset'] == s['cursor'], 'cursor', 'Write offset must equal accepted prefix')
        require(e['offset']+e['requested'] <= len(payload), 'request_span', 'Request exceeds payload')
        offered = unhex(e['offered_hex'], 'offered_hex')
        require(offered == payload[e['offset']:e['offset']+e['requested']], 'offered_content', 'Offered segment differs from declared offset')
        accepted = unhex(e['accepted_hex'], 'accepted_hex')
        status = e['status']
        require(type(status) is str and status in ('progress', 'would_block', 'terminal'), 'write_status', 'Unsupported write status')
        if status == 'progress':
            integer(e['returned'], 1, e['requested'], 'returned')
            require(e['errno'] is None, 'progress_errno', 'Progress requires errno null')
            require(accepted == offered[:e['returned']], 'accepted_content', 'Accepted bytes differ from offered prefix')
        else:
            expected_errno = 11 if status == 'would_block' else 32
            require(e['returned'] is None and type(e['errno']) is int and e['errno'] == expected_errno and accepted == b'', 'error_result', 'Error requires null returned, declared errno and no accepted bytes')
        if s['blocked'] is not None:
            s['retries'] += 1
        s['calls'] += 1
        s['call_ids'].add(e['call_id'])
        s['permit'] = None
        s['blocked'] = None
        s['blocked_seq'] = None
        if status == 'progress':
            s['cursor'] += e['returned']
        elif status == 'would_block':
            s['blocked'] = e['call_id']
            s['blocked_seq'] = seq
        else:
            s['terminal'] = True
    elif kind == 'retry_permit':
        keys(e, 'kind after_call basis_ack_id')
        ident(e['after_call'], 'after_call'); ident(e['basis_ack_id'], 'basis_ack_id')
        require(not s['terminal'] and s['exit'] is None, 'write_closed', 'Retry permission after closure')
        require(s['blocked'] is not None and e['after_call'] == s['blocked'] and s['permit'] is None, 'permit_state', 'Permission requires current unresolved block')
        require(s['retries'] < d['max_retries'], 'retry_budget', 'Retry budget exhausted')
        require(s['calls'] < d['max_write_calls'], 'call_budget_at_permit', 'Call budget exhausted before permission')
        require(e['basis_ack_id'] in s['acks'], 'permit_ack', 'Permission basis ACK absent')
        ack = s['acks'][e['basis_ack_id']]
        require(ack['seq'] > s['blocked_seq'] and ack['novel_bytes'] > 0, 'permit_freshness', 'ACK must follow current block and add direct coverage')
        s['permit'] = e['basis_ack_id']
    elif kind == 'read_command':
        keys(e, 'kind read_id start count ack_expected')
        ident(e['read_id'], 'read_id')
        require(e['read_id'] not in s['reads'], 'read_identity', 'Read identity reused')
        require(s['exit'] is None, 'read_after_exit', 'No new read after child exit')
        integer(e['start'], 0, len(payload), 'start'); integer(e['count'], 1, len(payload), 'count')
        require(e['start']+e['count'] <= s['cursor'], 'read_unaccepted', 'Read span beyond accepted prefix')
        require(type(e['ack_expected']) is bool, 'boolean', 'ack_expected must be boolean')
        s['reads'][e['read_id']] = copy.deepcopy(e)
    elif kind == 'ack':
        keys(e, 'kind ack_id attempt_id read_id start count sha256 data_hex')
        ident(e['ack_id'], 'ack_id'); ident(e['attempt_id'], 'attempt_id'); ident(e['read_id'], 'read_id')
        require(e['attempt_id'] == d['attempt_id'], 'ack_attempt', 'ACK belongs to another attempt')
        require(e['read_id'] in s['reads'], 'ack_read', 'ACK read identity absent')
        read = s['reads'][e['read_id']]
        require(read['ack_expected'], 'ack_unrequested', 'ACK not requested for this read')
        integer(e['start'], 0, len(payload), 'start'); integer(e['count'], 1, len(payload), 'count')
        require(e['start'] == read['start'] and e['count'] == read['count'], 'ack_span', 'ACK span differs from identified read')
        b = unhex(e['data_hex'], 'data_hex')
        require(type(e['sha256']) is str and digest(b) == e['sha256'], 'ack_hash', 'ACK hash mismatch')
        require(b == payload[e['start']:e['start']+e['count']], 'ack_content', 'ACK bytes mismatch')
        if e['ack_id'] in s['acks']:
            require(s['acks'][e['ack_id']]['event'] == e, 'ack_conflict', 'ACK identity reused with different content')
            s['duplicates'] += 1
        else:
            covered = set(range(e['start'], e['start']+e['count']))
            novel = len(covered-s['direct'])
            s['direct'].update(covered)
            s['acks'][e['ack_id']] = {'event': copy.deepcopy(e), 'seq': seq, 'novel_bytes': novel}
    elif kind == 'child_exit':
        keys(e, 'kind returncode protocol')
        require(s['exit'] is None, 'exit_duplicate', 'Only one child exit')
        require(type(e['returncode']) is int, 'integer', 'Return code must be integer')
        require(e['protocol'] == PROTOCOL, 'protocol', 'Unknown declared protocol')
        s['exit'] = copy.deepcopy(e)
    elif kind in ('inferred', 'retrospective'):
        wanted = 'kind evidence_id read_id' if kind == 'inferred' else 'kind evidence_id read_id sha256 data_hex'
        keys(e, wanted)
        ident(e['evidence_id'], 'evidence_id'); ident(e['read_id'], 'read_id')
        require(e['evidence_id'] not in s['evidence_ids'], 'evidence_identity', 'Evidence identity reused')
        require(e['read_id'] in s['reads'], 'evidence_read', 'Evidence read identity absent')
        read = s['reads'][e['read_id']]
        if kind == 'inferred':
            require(s['exit'] is not None and s['exit']['returncode'] == 0 and s['exit']['protocol'] == PROTOCOL, 'inference_basis', 'Inference requires normal exit under declared read-before-exit protocol')
        else:
            b = unhex(e['data_hex'], 'data_hex')
            require(type(e['sha256']) is str and digest(b) == e['sha256'], 'retrospective_hash', 'Retrospective hash mismatch')
            require(b == payload[read['start']:read['start']+read['count']], 'retrospective_content', 'Retrospective bytes mismatch')
        s[kind].update(range(read['start'], read['start']+read['count']))
        s['evidence_ids'].add(e['evidence_id'])
    else:
        raise Rejected('kind', 'Unknown event kind')

def validate(doc):
    snaps = []
    at = None
    try:
        keys(doc, 'schema attempt_id payload_hex payload_sha256 block_bytes max_write_calls max_retries events')
        require(doc['schema'] == SCHEMA, 'schema', 'Wrong schema')
        ident(doc['attempt_id'], 'attempt_id')
        require(type(doc['block_bytes']) is int and doc['block_bytes'] == 256, 'block_size', 'Block size must be256')
        payload = unhex(doc['payload_hex'], 'payload_hex')
        require(256 <= len(payload) <= 131072 and len(payload)%256 == 0, 'payload_size', 'Payload must contain1–512fullblocks')
        require(type(doc['payload_sha256']) is str and digest(payload) == doc['payload_sha256'], 'payload_hash', 'Payload hash mismatch')
        blocks = [payload[i:i+256] for i in range(0,len(payload),256)]
        require(len(set(blocks)) == len(blocks) and all(b[:8] == i.to_bytes(8,'big') for i,b in enumerate(blocks)), 'block_identity', 'Blocks must be distinct with positional index headers')
        integer(doc['max_write_calls'], 1, 8, 'max_write_calls'); integer(doc['max_retries'], 0, doc['max_write_calls'], 'max_retries')
        require(type(doc['events']) is list and len(doc['events']) <= 128, 'events', 'At most128events')
        s = {'cursor':0,'calls':0,'retries':0,'terminal':False,'blocked':None,'blocked_seq':None,'permit':None,'exit':None,
             'call_ids':set(),'reads':{},'acks':{},'duplicates':0,'direct':set(),'inferred':set(),'retrospective':set(),'evidence_ids':set()}
        snaps.append(snapshot(s,len(payload)))
        for at,e in enumerate(doc['events']):
            candidate = copy.deepcopy(s)
            apply(e,candidate,doc,payload,at)
            s = candidate
            snaps.append(snapshot(s,len(payload)))
        return {'schema':SCHEMA,'accepted':True,'failure':None,'accepted_events':len(doc['events']),
                'final':snaps[-1],'snapshots':snaps,'semantics':'offline consistency under declared evidence; no authentication or physical consumption certification'}
    except Rejected as exc:
        return {'schema':SCHEMA,'accepted':False,'failure':{'code':exc.code,'event_index':at,'message':str(exc)},
                'accepted_events':max(0,len(snaps)-1),'final':snaps[-1] if snaps else None,'snapshots':snaps}

def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: python validator.py CASE.json')
        with open(sys.argv[1],encoding='utf-8') as f:
            d = json.load(f)
        result = validate(d)
    except (OSError,ValueError,TypeError) as exc:
        result = {'schema':SCHEMA,'accepted':False,'failure':{'code':'input','message':str(exc)},'accepted_events':0,'final':None,'snapshots':[]}
    print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2))
    return 0 if result['accepted'] else 2

if __name__ == '__main__':
    sys.exit(main())
