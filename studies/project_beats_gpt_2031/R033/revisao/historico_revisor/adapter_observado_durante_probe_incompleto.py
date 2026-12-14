"""R033 schema extension; R032 validation/snapshot are NOT silently reused."""
import base64, hashlib, json, os
from pathlib import Path
from vendor.r032_ledger import Clock, Ledger, canonical, digest, compatible, classify_interval

KINDS={'config','started','process_started','request_written','stdout_chunk','stderr_chunk','process_exited','received','cancelled','producer_error','termination_requested','decision','horizon'}

def validate_response(raw,start_data):
    ref=start_data['record_reference'];selector=start_data['selector']
    if not raw:return {'valid':False,'reason':'empty_stdout','signal':None,'scope':'immutable_simulation_record'}
    try:
        def reject_constant(value):raise ValueError('nonfinite JSON constant '+value)
        p=json.loads(raw,parse_constant=reject_constant)
        if p['schema']!='R033.archived-record.v1' or p['attempt_id']!=start_data['attempt_id'] or p['packet_id']!=start_data['attempt_id']+'-R1':raise ValueError('packet identity')
        if p['case_id']!=selector['case_id'] or p['k']!=selector['k']:raise ValueError('record selector')
        if p['source_sha256']!=start_data['source_sha256'] or p['row_sha256']!=ref['row_sha256']:raise ValueError('source/row hash')
        rowraw=base64.b64decode(p['raw_row_base64'],validate=True)
        if hashlib.sha256(rowraw).hexdigest()!=ref['row_sha256'] or len(rowraw)!=ref['row_bytes']:raise ValueError('row bytes')
        if p['record']!=ref['record']:raise ValueError('complete record differs from committed oracle record')
        signal=p['signal']
        if signal!={'name':'outlet_increment_kg','value':ref['record']['outlet_increment_kg'],'unit':'kg_per_archived_step'}:raise ValueError('signal mismatch')
        if not compatible(p['packet_creation_claim']):raise ValueError('unsupported child claim stamp')
        if p['scope']!='immutable_simulation_record' or p['physical_current_state'] is not None or p['fresh_physical_observation']!='not_demonstrated':raise ValueError('physical promotion')
        return {'valid':True,'reason':'complete_record_matches_precommit','signal':signal,'scope':p['scope'],'packet_creation_claim':p['packet_creation_claim'],'child_clock_calibrated_to_observer':False,'model_record_reacquired':False}
    except (ValueError,KeyError,TypeError,UnicodeError) as error:
        return {'valid':False,'reason':type(error).__name__+': '+str(error),'signal':None,'scope':'immutable_simulation_record'}

def snapshot_adapter(events,attempt_id,cutoff,prefix_seq):
    if not events or type(prefix_seq) is not int or not 0<=prefix_seq<len(events):raise ValueError('invalid prefix')
    if not compatible(cutoff,events[0]['recorded_time']):raise ValueError('foreign cutoff')
    visible=[e for e in events[:prefix_seq+1] if e['attempt_id']==attempt_id and e['recorded_time']['ns']<=cutoff['ns']]
    starts=[e for e in visible if e['kind']=='started']
    if len(starts)!=1:raise ValueError('start not known at cutoff')
    st=starts[0]['data'];deadline=st['deadline'];reference=st['record_reference']
    receipts=[e for e in visible if e['kind']=='received' and e['data']['receipt_time']['ns']<=cutoff['ns']]
    valid=[e for e in receipts if e['data']['validation']['valid']]
    ontime=[e for e in valid if e['recorded_time']['ns']<=deadline['ns'] and classify_interval(e['data']['receipt_time'],e['data']['receipt_time'],deadline)=='on_time']
    late=[e for e in valid if classify_interval(e['data']['receipt_time'],e['data']['receipt_time'],deadline)=='late']
    invalid=[e for e in receipts if not e['data']['validation']['valid']]
    deferred=[e for e in valid if e['data']['receipt_time']['ns']<=deadline['ns']<e['recorded_time']['ns']]
    cancelled=[e['seq'] for e in visible if e['kind']=='cancelled' and e['recorded_time']['ns']<=deadline['ns']]
    errors=[e['seq'] for e in visible if e['kind']=='producer_error' and e['recorded_time']['ns']<=deadline['ns']]
    invalid_by_deadline=[e for e in invalid if e['recorded_time']['ns']<=deadline['ns'] and e['data']['receipt_time']['ns']<=deadline['ns']]
    if ontime:outcome='valid_record_by_deadline'
    elif cancelled:outcome='cancelled'
    elif errors:outcome='producer_error'
    elif any(e['data']['raw_bytes']>0 for e in invalid_by_deadline):outcome='malformed_or_invalid_response'
    elif invalid_by_deadline:outcome='empty_stdout_completed'
    else:outcome='no_valid_record_known_by_deadline'
    admitted=ontime[0]['data']['validation']['signal'] if ontime else None
    return {'attempt_id':attempt_id,'record_reference_scope':reference['scope'],
        'declared_record_state':reference['state'],'state_missing_reason':reference['missing_reason'],
        'physical_current_state':None,'fresh_physical_observation':'not_demonstrated',
        'deadline_outcome':outcome,'valid_on_time_receipt_seqs':[e['seq'] for e in ontime],
        'valid_late_receipt_seqs':[e['seq'] for e in late],'valid_receipt_known_after_deadline_seqs':[e['seq'] for e in deferred],'invalid_receipt_seqs':[e['seq'] for e in invalid],
        'cancelled_seqs':cancelled,'producer_error_seqs':errors,
        'any_stdout_complete_observed':bool(receipts),'valid_records_observed':len(valid),
        'consumed_signal':admitted,'action':'consume_archived_signal' if ontime else 'no_valid_timely_signal',
        'model_event_time':reference['model_event_time'],'child_claim_used_for_age':False,
        'physical_age_estimated':False,'cutoff_time':cutoff,
        'known_event_seqs':[e['seq'] for e in visible]}

def validate_adapter(e,history):
    if e['kind'] not in KINDS or e['seq']!=len(history):raise ValueError('kind/sequence')
    if e['prev_hash']!=(history[-1]['hash'] if history else '0'*64):raise ValueError('chain')
    if e['hash']!=digest({k:v for k,v in e.items() if k!='hash'}):raise ValueError('hash')
    stamp=e['recorded_time'];data=e['data'];kind=e['kind'];aid=e['attempt_id']
    if not compatible(stamp):raise ValueError('invalid observer stamp')
    if history and (not compatible(stamp,history[0]['recorded_time']) or stamp['ns']<history[-1]['recorded_time']['ns']):raise ValueError('observer domain/order')
    if kind=='config':
        if history or aid is not None or data.get('deadline_policy')!='inclusive_scalar':raise ValueError('configuration')
        return
    if not history or history[0]['kind']!='config' or not isinstance(aid,str) or not aid:raise ValueError('configuration/attempt absent')
    starts=[x for x in history if x['kind']=='started' and x['attempt_id']==aid]
    if kind=='started':
        if starts:raise ValueError('duplicate attempt')
        if data['configuration_id']!=history[0]['data']['configuration_id']:raise ValueError('configuration changed')
        r,d,h=[data[k] for k in ['request_time','deadline','horizon']]
        if not compatible(r,d,h,stamp) or not r['ns']<=stamp['ns']<=d['ns']<=h['ns']:raise ValueError('invalid start/deadline/horizon')
        ref=data['record_reference']
        if ref['scope']!='immutable_simulation_record':raise ValueError('wrong reference scope')
        if ref['state'] is not None and (type(ref['state']) is not int or ref['state'] not in (0,1)):raise ValueError('wrong state label')
        if ref['state'] is None and not ref['missing_reason']:raise ValueError('missing unknown reason')
        if data['physical_current_state'] is not None or data['fresh_physical_observation']!='not_demonstrated':raise ValueError('physical promotion prohibited')
        return
    if len(starts)!=1:raise ValueError('event before durable start')
    st=starts[0]['data'];request=st['request_time']
    for key in ['observation_time','receipt_time','used_time','cutoff_time']:
        if key in data and (not compatible(data[key],stamp) or not request['ns']<=data[key]['ns']<=stamp['ns']):raise ValueError('foreign/future/pre-request observation')
    if kind=='process_started' and any(x['kind']==kind and x['attempt_id']==aid for x in history):raise ValueError('duplicate process start')
    if kind in {'request_written','stdout_chunk','stderr_chunk','process_exited','received','termination_requested'} and not any(x['kind']=='process_started' and x['attempt_id']==aid for x in history):raise ValueError('process event before process start')
    if kind in {'request_written','stdout_chunk','stderr_chunk','received'}:
        raw=base64.b64decode(data['raw_base64'],validate=True)
        if len(raw)!=data['raw_bytes'] or hashlib.sha256(raw).hexdigest()!=data['raw_sha256']:raise ValueError('raw bytes/hash')
    if kind=='received':
        if any(x['kind']=='received' and x['attempt_id']==aid for x in history):raise ValueError('duplicate stdout completion')
        chunks=[base64.b64decode(x['data']['raw_base64']) for x in history if x['kind']=='stdout_chunk' and x['attempt_id']==aid]
        if b''.join(chunks)!=raw:raise ValueError('stdout completion differs from chunks')
        v=data['validation']
        if v!=validate_response(raw,st):raise ValueError('response validation differs from raw/precommit')
        if type(v['valid']) is not bool:raise ValueError('validity is not boolean')
        if v['valid'] and (v['scope']!='immutable_simulation_record' or v['signal'] is None):raise ValueError('invalid signal scope')
        if data['physical_current_state'] is not None:raise ValueError('physical state promotion')
    if kind in {'decision','horizon'}:
        expected=st['deadline' if kind=='decision' else 'horizon']
        if data['cutoff_time']!=expected or data['used_time']['ns']<expected['ns']:raise ValueError('wrong cutoff/use')
        if data['prefix_seq']!=len(history)-1:raise ValueError('prefix mismatch')
        if any(x['kind']==kind and x['attempt_id']==aid for x in history):raise ValueError('snapshot already frozen')
        if data['snapshot']!=snapshot_adapter(history,aid,expected,data['prefix_seq']):raise ValueError('snapshot mismatch')

class AdapterLedger(Ledger):
    """Inherits only initialization, close and defensive events from vendor."""
    def append(self,kind,attempt_id,data):
        owned=json.loads(canonical(data))
        event={'seq':len(self._events),'kind':kind,'attempt_id':attempt_id,'recorded_time':self.clock.now(),'data':owned,'prev_hash':self._events[-1]['hash'] if self._events else '0'*64}
        event['hash']=digest(event);validate_adapter(event,self._events)
        self.file.write(canonical(event).decode()+'\n');self.file.flush();os.fsync(self.file.fileno());self._events.append(event)
        return json.loads(canonical(event))

def replay_adapter(path):
    events=[]
    with Path(path).open() as f:
        for line in f:
            if not line.endswith('\n'):raise ValueError('partial final JSONL line')
            event=json.loads(line);validate_adapter(event,events);events.append(event)
    if not events:raise ValueError('empty ledger')
    return events

def raw_fields(raw):return {'raw_base64':base64.b64encode(raw).decode(),'raw_bytes':len(raw),'raw_sha256':hashlib.sha256(raw).hexdigest()}
