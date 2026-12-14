"""Deterministic fixtures only; does not run the producer or numerical model."""
import base64,copy,json,tempfile
from pathlib import Path
from adapter_ledger import *
B=Path(__file__).resolve().parent;oracle=json.loads((B/'ORACULO_PRECOMPROMETIDO.json').read_text())['attempts'];plan=json.loads((B/'DESENHO.json').read_text())['requests'];checks=[]
def check(name,condition):checks.append({'name':name,'passed':bool(condition)})
s=lambda n:{'ns':n,'clock_id':'observer.fixture','epoch_id':'fixture'}
ref=copy.deepcopy(oracle['P02']);item=next(x for x in plan if x['attempt_id']=='P02')
start={'attempt_id':'P02','configuration_id':'fixture','request_time':s(90),'deadline':s(200),'horizon':s(300),'selector':{'case_id':32,'k':14931},'source_sha256':item['source']['sha256'],'record_reference':ref,'physical_current_state':None,'fresh_physical_observation':'not_demonstrated'}
# Exact row bytes are fetched for this fixture without executing the child.
source=B.parents[1]/item['source']['relative_path'];rowraw=source.read_bytes().splitlines(keepends=True)[14931+1]
packet={'schema':'R033.archived-record.v1','attempt_id':'P02','packet_id':'P02-R1','case_id':32,'k':14931,'source_sha256':item['source']['sha256'],'raw_row_base64':base64.b64encode(rowraw).decode(),'row_sha256':ref['row_sha256'],'record':ref['record'],'signal':{'name':'outlet_increment_kg','value':ref['record']['outlet_increment_kg'],'unit':'kg_per_archived_step'},'packet_creation_claim':{'ns':9_999_999,'clock_id':'unmapped.child.fixture','epoch_id':'child.fixture'},'scope':'immutable_simulation_record','physical_current_state':None,'fresh_physical_observation':'not_demonstrated'}
raw=canonical(packet)+b'\n'
def make_event(h,kind,aid,data,t):
    e={'seq':len(h),'kind':kind,'attempt_id':aid,'recorded_time':s(t),'data':copy.deepcopy(data),'prev_hash':h[-1]['hash'] if h else '0'*64};e['hash']=digest(e);return e
def append(h,kind,aid,data,t):
    e=make_event(h,kind,aid,data,t);validate_adapter(e,h);h.append(e);return e
def fixture(rawbytes=raw,reference=None):
    h=[];st=copy.deepcopy(start)
    if reference is not None:st['record_reference']=reference
    append(h,'config',None,{'configuration_id':'fixture','deadline_policy':'inclusive_scalar'},1)
    append(h,'started','P02',st,100)
    append(h,'process_started','P02',{'observation_time':s(110),'pid':1},110)
    append(h,'stdout_chunk','P02',{'observation_time':s(150),'stream_offset':0,**raw_fields(rawbytes)},150)
    return h,st
def rejected(name,e,h):
    e=copy.deepcopy(e);e['hash']=digest({k:v for k,v in e.items() if k!='hash'})
    try:validate_adapter(e,h)
    except (ValueError,KeyError,TypeError):check(name,True)
    else:check(name,False)
h,st=fixture();validation=validate_response(raw,st);check('complete_record_valid',validation['valid'])
received={'receipt_time':s(160),**raw_fields(raw),'validation':validation,'physical_current_state':None}
append(h,'received','P02',received,161);snap=snapshot_adapter(h,'P02',s(200),len(h)-1)
check('zero_consumed_as_zero',snap['consumed_signal']['value']=='0' and snap['action']=='consume_archived_signal')
check('physical_state_never_promoted',snap['physical_current_state'] is None and snap['fresh_physical_observation']=='not_demonstrated')
check('child_claim_not_used_for_age',not snap['child_claim_used_for_age'] and not snap['physical_age_estimated'])
unknown=copy.deepcopy(ref);unknown['state']=None;unknown['missing_reason']='withheld_fixture';hu,su=fixture(reference=unknown);append(hu,'received','P02',received,161)
check('withheld_oracle_remains_unknown_despite_geometry',snapshot_adapter(hu,'P02',s(200),len(hu)-1)['declared_record_state'] is None)
bad=b'{not json\n';hb,sb=fixture(bad);forged={'receipt_time':s(160),**raw_fields(bad),'validation':validation,'physical_current_state':None}
rejected('forged_valid_flag_on_malformed_raw_rejected',make_event(hb,'received','P02',forged,161),hb)
badreceived=copy.deepcopy(received);badreceived['validation']['signal']['value']='123'
hf,sf=fixture();rejected('forged_signal_rejected',make_event(hf,'received','P02',badreceived,161),hf)
wrongpacket=copy.deepcopy(packet);wrongpacket['record']['outlet_increment_kg']='1'
check('wrong_record_rejected',not validate_response(canonical(wrongpacket),st)['valid'])
check('empty_payload_observed_but_invalid',not validate_response(b'',st)['valid'])
check('scalar_equality_inclusive',classify_interval(s(200),s(200),s(200))=='on_time')
check('straddling_interval_indeterminate',classify_interval(s(199),s(201),s(200))=='indeterminate_interval')
check('foreign_epoch_indeterminate',classify_interval(s(100),s(100),{**s(200),'epoch_id':'other'})=='indeterminate_clock_or_epoch')
lateh,lst=fixture();append(lateh,'received','P02',received,210)
check('observation_before_D_but_known_after_D_not_admitted',not snapshot_adapter(lateh,'P02',s(200),len(lateh)-1)['valid_on_time_receipt_seqs'])
check('later_review_does_not_reclassify_late_knowledge',not snapshot_adapter(lateh,'P02',s(300),len(lateh)-1)['valid_on_time_receipt_seqs'])
decision={'cutoff_time':s(200),'used_time':s(201),'prefix_seq':len(h)-1,'snapshot':snap}
de=make_event(h,'decision','P02',decision,202);validate_adapter(de,h);check('declared_snapshot_valid',True)
wrong=copy.deepcopy(de);wrong['data']['cutoff_time']=s(199);rejected('wrong_cutoff_rejected',wrong,h)
wrong=copy.deepcopy(de);wrong['data']['used_time']=s(199);rejected('use_before_cutoff_rejected',wrong,h)
wrong=copy.deepcopy(de);wrong['data']['snapshot']['physical_current_state']=0;rejected('forged_physical_snapshot_rejected',wrong,h)
wrong=copy.deepcopy(h[1]);wrong['seq']=len(h);wrong['prev_hash']=h[-1]['hash'];wrong['recorded_time']=s(170);rejected('duplicate_start_rejected',wrong,h)
for boundary in ['input','return','public_history']:
    with tempfile.TemporaryDirectory() as tmp:
        c=Clock();l=AdapterLedger(Path(tmp)/'ledger.jsonl',c);l.append('config',None,{'configuration_id':'fixture','deadline_policy':'inclusive_scalar'});now=c.now();local=copy.deepcopy(start);local.update({'request_time':now,'deadline':c.at(now['ns']+1_000_000_000),'horizon':c.at(now['ns']+2_000_000_000)})
        returned=l.append('started','P02',local)
        target=local if boundary=='input' else returned['data'] if boundary=='return' else l.events[1]['data'];target['record_reference']['state']=1
        check('alias_'+boundary+'_isolated',l.events[1]['data']['record_reference']['state']==0);l.close()
result={'fixture_only_no_producer_run':True,'checks':checks,'passed':sum(x['passed'] for x in checks),'total':len(checks),'all_passed':all(x['passed'] for x in checks)}
(B/'CONTROLES_PRE_RUN.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'passed':result['passed'],'total':result['total'],'failures':[x['name'] for x in checks if not x['passed']]}))
if not result['all_passed']:raise SystemExit(1)
