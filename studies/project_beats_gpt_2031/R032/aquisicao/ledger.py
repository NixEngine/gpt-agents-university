"""Finite single-writer acquisition ledger. Integrity is not authenticity."""
import base64, hashlib, json, os, time, uuid
from pathlib import Path

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()

def digest(value): return hashlib.sha256(canonical(value)).hexdigest()

class Clock:
    def __init__(self):
        self.clock_id='python.monotonic_ns.local_process'
        self.epoch_id=str(uuid.uuid4())
    def at(self,ns):return {'ns':ns,'clock_id':self.clock_id,'epoch_id':self.epoch_id}
    def now(self):return self.at(time.monotonic_ns())

def compatible(*stamps):
    return bool(stamps) and all(isinstance(s,dict) and set(s)=={'ns','clock_id','epoch_id'} and type(s.get('ns')) is int and s['ns']>=0 and isinstance(s.get('clock_id'),str) and bool(s['clock_id'].strip()) and isinstance(s.get('epoch_id'),str) and bool(s['epoch_id'].strip()) for s in stamps) and len({(s['clock_id'],s['epoch_id']) for s in stamps})==1

def classify_interval(a,b,deadline):
    if not compatible(a,b,deadline):return 'indeterminate_clock_or_epoch'
    if a['ns']>b['ns']:raise ValueError('reversed interval')
    if b['ns']<=deadline['ns']:return 'on_time'
    if a['ns']>deadline['ns']:return 'late'
    return 'indeterminate_interval'

KINDS={'config','started','generated','send_intent','sent','received','cancelled','producer_error','send_suppressed','decision','review_state','horizon'}

def validate_state(s,clock):
    if s.get('value') is not None and (type(s['value']) is not int or s['value'] not in (0,1)):raise ValueError('invalid state')
    for key in ['reference_time','valid_from','valid_to']:
        if not compatible(s[key],clock):raise ValueError('state clock mismatch')
    if s['valid_from']['ns']>s['valid_to']['ns']:raise ValueError('reversed validity')
    if s['reference_time']['ns']>clock['ns']:raise ValueError('future state reference')
    if not s.get('origin') or not s.get('confidence'):raise ValueError('state provenance required')
    if s['value'] is None and not s.get('missing_reason'):raise ValueError('unknown reason required')

def validate(event,history):
    if event['kind'] not in KINDS:raise ValueError('unknown event kind')
    if event['seq']!=len(history):raise ValueError('sequence gap')
    if event['prev_hash']!=(history[-1]['hash'] if history else '0'*64):raise ValueError('chain mismatch')
    expected=digest({k:v for k,v in event.items() if k!='hash'})
    if expected!=event['hash']:raise ValueError('event hash mismatch')
    stamp=event['recorded_time'];data=event['data'];kind=event['kind'];aid=event['attempt_id']
    if not compatible(stamp):raise ValueError('invalid timestamp')
    if history and (not compatible(stamp,history[0]['recorded_time']) or stamp['ns']<history[-1]['recorded_time']['ns']):raise ValueError('recorded time/epoch mismatch')
    if kind=='config':
        if history or aid is not None or data.get('deadline_policy')!='inclusive_scalar':raise ValueError('configuration must be first')
        return
    if not history or history[0]['kind']!='config':raise ValueError('missing configuration')
    if not isinstance(aid,str) or not aid:raise ValueError('attempt ID required')
    starts=[x for x in history if x['kind']=='started' and x['attempt_id']==aid]
    if kind=='started':
        if starts:raise ValueError('duplicate attempt ID')
        if data.get('configuration_id')!=history[0]['data']['configuration_id']:raise ValueError('unknown configuration')
        r,d,h=[data[k] for k in ['request_time','deadline','horizon']]
        if not compatible(r,d,h,stamp) or not r['ns']<=d['ns']<=h['ns'] or r['ns']>stamp['ns']:raise ValueError('invalid scalar deadline/horizon')
        validate_state(data['state_reference'],stamp)
    elif not starts:raise ValueError('event precedes started')
    for key in ['generation_time','send_begin','send_end','receipt_time','used_time','cutoff_time']:
        if key in data and (not compatible(data[key],stamp) or data[key]['ns']>stamp['ns']):raise ValueError('future/foreign observation')
        if key in data and starts and data[key]['ns']<starts[0]['data']['request_time']['ns']:raise ValueError('observation before request')
    if kind in {'generated','received'}:
        raw=base64.b64decode(data['raw_base64'],validate=True)
        if hashlib.sha256(raw).hexdigest()!=data['payload_sha256']:raise ValueError('payload hash mismatch')
        payload=json.loads(raw)
        if payload['attempt_id']!=aid or payload['packet_id']!=data['packet_id']:raise ValueError('payload identity mismatch')
        if kind=='generated' and payload['generation_time_claim']!=data['generation_time']:raise ValueError('controlled generation metadata mismatch')
    if kind=='generated' and any(x['kind']=='generated' and x['data']['packet_id']==data['packet_id'] for x in history):raise ValueError('duplicate generated packet')
    if kind in {'send_intent','sent','received'}:
        gen=[x for x in history if x['kind']=='generated' and x['attempt_id']==aid and x['data']['packet_id']==data['packet_id']]
        if not gen:raise ValueError('unknown packet')
        if kind=='received' and data['payload_sha256']!=gen[0]['data']['payload_sha256']:raise ValueError('received bytes differ from controlled producer')
    if kind=='sent' and not any(x['kind']=='send_intent' and x['attempt_id']==aid and x['data']['packet_id']==data['packet_id'] for x in history):raise ValueError('send without prior intent')
    if kind=='review_state':validate_state(data['state_reference'],stamp)
    if kind in {'decision','horizon'}:
        expected_cutoff=starts[0]['data']['deadline' if kind=='decision' else 'horizon']
        if data['cutoff_time']!=expected_cutoff:raise ValueError('cutoff differs from immutable policy boundary')
        if not compatible(data['used_time'],expected_cutoff) or data['used_time']['ns']<expected_cutoff['ns']:raise ValueError('use before cutoff or foreign use clock')
        if data['prefix_seq']!=len(history)-1:raise ValueError('wrong snapshot prefix')
        if data['snapshot']!=snapshot(history,aid,data['cutoff_time'],data['prefix_seq']):raise ValueError('snapshot mismatch')
        if kind=='decision' and any(x['kind']=='decision' and x['attempt_id']==aid for x in history):raise ValueError('decision already frozen')

def snapshot(events,attempt_id,cutoff,prefix_seq):
    if prefix_seq>=len(events) or prefix_seq<0:raise ValueError('invalid prefix')
    if not compatible(cutoff,events[0]['recorded_time']):raise ValueError('foreign cutoff')
    visible=[e for e in events[:prefix_seq+1] if e['attempt_id']==attempt_id and e['recorded_time']['ns']<=cutoff['ns']]
    starts=[e for e in visible if e['kind']=='started']
    if len(starts)!=1:raise ValueError('attempt not known at cutoff')
    start=starts[0];deadline=start['data']['deadline'];request=start['data']['request_time']
    references=[(start['seq'],start['data']['state_reference'])]+[(e['seq'],e['data']['state_reference']) for e in visible if e['kind']=='review_state']
    refseq,ref=references[-1]
    valid=compatible(ref['valid_from'],ref['valid_to'],request) and ref['valid_from']['ns']<=request['ns']<=ref['valid_to']['ns']
    state=ref['value'] if valid else None
    received=[e for e in visible if e['kind']=='received' and e['data']['receipt_time']['ns']<=cutoff['ns']]
    unique={};duplicates=[]
    for e in received:
        pid=e['data']['packet_id']
        if pid in unique:duplicates.append(e['seq'])
        else:unique[pid]=e
    timely=[e['seq'] for e in unique.values() if classify_interval(e['data']['receipt_time'],e['data']['receipt_time'],deadline)=='on_time']
    late=[e['seq'] for e in unique.values() if classify_interval(e['data']['receipt_time'],e['data']['receipt_time'],deadline)=='late']
    cancel=[e['seq'] for e in visible if e['kind']=='cancelled']
    errors=[e['seq'] for e in visible if e['kind']=='producer_error']
    outcome='received_by_deadline' if timely else 'cancelled' if cancel else 'producer_error' if errors else 'absent_by_deadline' if cutoff['ns']>=deadline['ns'] else 'pending'
    return {'attempt_id':attempt_id,'configuration_id':start['data']['configuration_id'],'state_at_request_known_by_cutoff':state,'state_reference_seq':refseq,'state_valid_at_request':valid,'deadline_outcome':outcome,'on_time_receipt_seqs':timely,'late_receipt_seqs':late,'duplicate_receipt_seqs':duplicates,'cancel_seqs':cancel,'error_seqs':errors,'unique_packets_received':len(unique),'no_delivery_observed_by_cutoff':not received,'cutoff_time':cutoff,'known_event_seqs':[e['seq'] for e in visible]}

class Ledger:
    def __init__(self,path,clock):
        self.path=Path(path);self.clock=clock;self._events=[]
        self.file=self.path.open('x',encoding='utf-8')
    @property
    def events(self):
        # The public history is a value snapshot, never the live mutable list.
        return json.loads(canonical(self._events))
    def append(self,kind,attempt_id,data):
        # Canonical round-trip detaches all nested caller-owned objects.
        owned_data=json.loads(canonical(data))
        event={'seq':len(self._events),'kind':kind,'attempt_id':attempt_id,'recorded_time':self.clock.now(),'data':owned_data,'prev_hash':self._events[-1]['hash'] if self._events else '0'*64}
        event['hash']=digest(event);validate(event,self._events)
        self.file.write(canonical(event).decode()+'\n');self.file.flush();os.fsync(self.file.fileno());self._events.append(event)
        return json.loads(canonical(event))
    def close(self):self.file.close()

def replay(path):
    history=[]
    with Path(path).open() as f:
        for line in f:
            if not line.endswith('\n'):raise ValueError('partial final line')
            event=json.loads(line);validate(event,history);history.append(event)
    if not history:raise ValueError('empty ledger')
    return history
