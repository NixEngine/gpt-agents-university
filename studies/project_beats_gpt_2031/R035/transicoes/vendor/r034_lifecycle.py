"""R034 lifecycle extension around immutable R033/R032 vendors."""
import base64,json,os
from pathlib import Path
from vendor.r033_adapter_ledger import (AdapterLedger,Clock,canonical,digest,compatible,raw_fields,
    validate_response,validate_adapter,snapshot_adapter)

NEW={'spawn_intent','spawn_failed','write_intent','write_progress','write_failed','child_ack','cleanup_intent','cleanup_result','attempt_finalized'}
def snapshot_lifecycle(events,aid,cutoff,prefix):
    s=snapshot_adapter(events,aid,cutoff,prefix)
    visible=[e for e in events[:prefix+1] if e['attempt_id']==aid and e['recorded_time']['ns']<=cutoff['ns']]
    failures=[e for e in visible if e['kind'] in {'spawn_failed','write_failed'}]
    writes=[e for e in visible if e['kind']=='write_progress']
    if not s['valid_on_time_receipt_seqs']:
        early=[e for e in failures if e['recorded_time']['ns']<=next(x for x in visible if x['kind']=='started')['data']['deadline']['ns']]
        if early:s['deadline_outcome']='process_creation_failed' if early[0]['kind']=='spawn_failed' else 'stdin_write_failed'
    s.update({'confirmed_write_return_bytes':sum(e['data']['accepted_bytes'] for e in writes),
              'write_return_is_read_evidence':False,'child_ack_seqs':[e['seq'] for e in visible if e['kind']=='child_ack'],
              'lifecycle_failure_seqs':[e['seq'] for e in failures]})
    return s

def validate_lifecycle(e,h):
    kind=e['kind'];d=e['data'];aid=e['attempt_id'];stamp=e['recorded_time']
    if kind not in NEW and kind not in {'decision','horizon'}:
        validate_adapter(e,h)
        if kind=='config' and (not isinstance(d.get('run_id'),str) or not d['run_id']):raise ValueError('run_id required')
        if kind=='started' and d.get('run_id')!=h[0]['data']['run_id']:raise ValueError('run_id mismatch')
        if kind=='process_started' and not any(x['kind']=='spawn_intent' and x['attempt_id']==aid for x in h):raise ValueError('spawn effect without intention')
        return
    if e['seq']!=len(h) or e['prev_hash']!=(h[-1]['hash'] if h else '0'*64) or e['hash']!=digest({k:v for k,v in e.items() if k!='hash'}):raise ValueError('sequence/hash')
    if not h or not compatible(stamp,h[0]['recorded_time']) or stamp['ns']<h[-1]['recorded_time']['ns']:raise ValueError('clock/order')
    starts=[x for x in h if x['kind']=='started' and x['attempt_id']==aid]
    if len(starts)!=1:raise ValueError('missing started')
    start=starts[0]['data']
    for key in ['observation_time','used_time','cutoff_time']:
        if key in d and (not compatible(d[key],stamp) or not start['request_time']['ns']<=d[key]['ns']<=stamp['ns']):raise ValueError('invalid observation')
    if kind=='spawn_failed' and not any(x['kind']=='spawn_intent' and x['attempt_id']==aid for x in h):raise ValueError('missing spawn intent')
    if kind in {'write_intent','write_progress','write_failed','child_ack','cleanup_intent','cleanup_result'} and not any(x['kind']=='process_started' and x['attempt_id']==aid for x in h):raise ValueError('missing process')
    if kind=='write_intent':
        raw=base64.b64decode(d['raw_base64'],validate=True)
        if raw_fields(raw)!={k:d[k] for k in raw_fields(raw)}:raise ValueError('write bytes')
        if any(x['kind']=='write_intent' and x['attempt_id']==aid and x['data']['write_id']==d['write_id'] for x in h):raise ValueError('duplicate write identity')
    if kind in {'write_progress','write_failed'}:
        intents=[x for x in h if x['kind']=='write_intent' and x['attempt_id']==aid and x['data']['write_id']==d['write_id']]
        if len(intents)!=1:raise ValueError('write result without intention')
        if any(x['kind'] in {'write_progress','write_failed'} and x['attempt_id']==aid and x['data']['write_id']==d['write_id'] for x in h):raise ValueError('duplicate write result')
        if kind=='write_progress' and (type(d['accepted_bytes']) is not int or not 0<=d['accepted_bytes']<=intents[0]['data']['raw_bytes']):raise ValueError('invalid write progress')
    if kind=='cleanup_result' and not any(x['kind']=='cleanup_intent' and x['attempt_id']==aid for x in h):raise ValueError('cleanup result without intention')
    if kind in {'decision','horizon'}:
        boundary=start['deadline' if kind=='decision' else 'horizon']
        if d['cutoff_time']!=boundary or not compatible(d['used_time'],boundary) or d['used_time']['ns']<boundary['ns']:raise ValueError('cutoff/use')
        if d['prefix_seq']!=len(h)-1 or d['snapshot']!=snapshot_lifecycle(h,aid,boundary,d['prefix_seq']):raise ValueError('snapshot')
        if any(x['kind']==kind and x['attempt_id']==aid for x in h):raise ValueError('duplicate snapshot')

class LifecycleLedger(AdapterLedger):
    def append(self,kind,attempt_id,data):
        owned=json.loads(canonical(data));e={'seq':len(self._events),'kind':kind,'attempt_id':attempt_id,'recorded_time':self.clock.now(),'data':owned,'prev_hash':self._events[-1]['hash'] if self._events else '0'*64}
        e['hash']=digest(e);validate_lifecycle(e,self._events)
        self.file.write(canonical(e).decode()+'\n');self.file.flush();os.fsync(self.file.fileno());self._events.append(e)
        return json.loads(canonical(e))

def replay(path):
    h=[]
    for line in Path(path).read_bytes().splitlines(keepends=True):
        if not line.endswith(b'\n'):raise ValueError('truncated final line')
        e=json.loads(line);validate_lifecycle(e,h);h.append(e)
    return h
