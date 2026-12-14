"""Preregistered finite transformations only; no producer/process lifecycle effect."""
import copy,hashlib,json
from pathlib import Path
from vendor.r034_lifecycle import canonical,digest,raw_fields,validate_response,snapshot_lifecycle
B=Path(__file__).resolve().parent;source=(B/'inputs/R034_LEDGER_ORIGINAL.jsonl').read_bytes();original=[json.loads(x) for x in source.splitlines()];F=B/'fixtures';F.mkdir(exist_ok=True);inventory=[]
def put(name,h,expected,description,original_bytes=None):
    raw=original_bytes if original_bytes is not None else b''.join(canonical(e)+b'\n' for e in h)
    path=F/(name+'.jsonl');path.write_bytes(raw);inventory.append({'name':name,'path':'fixtures/'+path.name,'expected_new_acceptance':expected,'description':description,'events':len(h),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'fixture_not_new_measurement':original_bytes is None})
def stamp(h,n=None):
    s=copy.deepcopy(original[0]['recorded_time']);s['ns']=max(h[-1]['recorded_time']['ns']+1 if h else s['ns'],n or 0);return s
def add(h,kind,aid,data,n=None):
    t=stamp(h,n);d=copy.deepcopy(data)
    for key in ['observation_time','receipt_time','used_time']:
        if key in d:d[key]=copy.deepcopy(t)
    if kind in {'decision','horizon'}:
        st=next(e['data'] for e in h if e['kind']=='started' and e['attempt_id']==aid);cut=st['deadline' if kind=='decision' else 'horizon'];t=stamp(h,max(t['ns'],cut['ns']+1));d={'cutoff_time':cut,'used_time':t,'prefix_seq':len(h)-1,'snapshot':snapshot_lifecycle(h,aid,cut,len(h)-1)}
    e={'seq':len(h),'kind':kind,'attempt_id':aid,'recorded_time':t,'data':d,'prev_hash':h[-1]['hash'] if h else '0'*64};e['hash']=digest(e);h.append(e);return h
def prefix(n):return copy.deepcopy(original[:n])
def final(h,aid):return add(h,'attempt_finalized',aid,{'observation_time':stamp(h),'result':{'fixture_only':True,'not_an_actual_process_result':True}})
put('P01_original_84',original,True,'Unmodified complete R034 stream; six locally finalized, two incomplete',source)
put('P02_started_prefix',prefix(2),True,'Valid incomplete prefix ending in started')
put('P03_pending_write_prefix',prefix(79),True,'Valid incomplete prefix ending in S07 write intention')
h=[]
for index in [0,1,2,3,4,5,8,6,7,9,10,11]:
    e=original[index];add(h,e['kind'],e['attempt_id'],e['data'],e['recorded_time']['ns'])
put('P04_pipe_after_process_exit',h,True,'S01 process exit observed before stdout chunk/completion; buffers still admissible')
put('N01_minimal_premature_finalization',final(prefix(2),'S01'),False,'Three-event counterexample: config, started, fabricated local finalization')
put('N02_duplicate_finalization',final(prefix(12),'S01'),False,'Second finalization after genuine S01 local closure')
h=prefix(12);add(h,'write_intent','S01',{'observation_time':stamp(h),'write_id':'W2','offset':original[5]['data']['accepted_bytes'],**raw_fields(b'fixture effect not executed')});put('N03_new_write_after_finalization',h,False,'New effect intention after local closure')
put('N04_finalization_without_horizon',final(prefix(10),'S01'),False,'Decision exists but horizon is absent')
h=prefix(15);add(h,'process_started','S02',original[3]['data']);put('N05_creation_success_after_failure',h,False,'Creation success claimed after recorded spawn failure')
h=prefix(4);add(h,'spawn_failed','S01',original[14]['data']);put('N06_creation_failure_after_success',h,False,'Creation failure claimed after process handle obtained')
h=prefix(3);add(h,'spawn_intent','S01',original[2]['data']);put('N07_duplicate_spawn_intent',h,False,'Repeated creation intention')
h=prefix(9);add(h,'process_exited','S01',original[8]['data']);put('N08_duplicate_process_exit',h,False,'Duplicate exit observation')
h=prefix(9);add(h,'write_intent','S01',{'observation_time':stamp(h),'write_id':'W2','offset':original[5]['data']['accepted_bytes'],**raw_fields(b'fixture write after exit')});put('N09_new_write_after_exit',h,False,'New write after observed process exit; differs from buffered reads')
h=prefix(79);st=next(e['data'] for e in h if e['kind']=='started' and e['attempt_id']=='S07')
add(h,'process_exited','S07',{'observation_time':stamp(h),'returncode':-15});add(h,'received','S07',{'receipt_time':stamp(h),**raw_fields(b''),'validation':validate_response(b'',st),'physical_current_state':None});add(h,'decision','S07',{});add(h,'horizon','S07',{});final(h,'S07')
put('N10_finalization_with_pending_write',h,False,'Supporting terminal observations/cuts fabricated; W1 result remains absent')
h=prefix(30);add(h,'cleanup_result','S03',original[29]['data']);put('N11_duplicate_cleanup_result',h,False,'Second cleanup result before finalization')
h=[copy.deepcopy(original[0])];h[0]['data']=[];h[0]['hash']=digest({k:v for k,v in h[0].items() if k!='hash'});put('N12_config_data_array',h,False,'Structurally wrong JSON data with a coherent hash')
(B/'MATRIZ.json').write_text(json.dumps({'source_sha256':hashlib.sha256(source).hexdigest(),'scope':'4 positives and 12 preregistered directed negatives','hash_recomputation_is_not_authentication':True,'fixtures':inventory},indent=2)+'\n')
print(json.dumps({'fixtures':len(inventory),'positive':4,'negative':12}))
