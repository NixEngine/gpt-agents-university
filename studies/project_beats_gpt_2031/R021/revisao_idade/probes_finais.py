from pathlib import Path
import importlib.util,sys,json,hashlib,csv
from dataclasses import replace
BASE=Path(__file__).resolve().parent
SOURCE=BASE/'message_age_review_final_snapshot.py'
spec=importlib.util.spec_from_file_location('reviewed_age',SOURCE)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
D=1602000; expected=('sensor','epoch1','config1','clock1'); out=[]
def check(name,actual,wanted,category='analytic'):
 out.append({'name':name,'category':category,'actual':actual,'expected':wanted,'passed':actual==wanted})
rec,segments=m.simulate([m.Message(i,i*100000,i*100000,71170) for i in range(200)],[(5000000,7000000)],D)
for i,done,age,ok in [(50,7071170,2071170,False),(66,8209890,1609890,False),(67,8281060,1581060,True)]:
 check('analytical_message_'+str(i),[rec[i]['done_ns'],rec[i]['age_use_ns'],rec[i]['qualifies_at_use']],[done,age,ok])
t=m.timeline(rec,segments,[7000000,7071169,7071170])
check('peak_workload_at_reopening',t[0]['workload_ns_of_service'],1494570)
check('AoI_one_ns_before_completion',t[1]['reception_information_age_ns'],2171169)
check('AoI_after_completion',t[2]['reception_information_age_ns'],2071170)
f,seg=m.simulate([m.Message(1,4950000,4950000,100000)],[(5000000,7000000)],D)
check('interrupted_service_segments',[[s['start_ns'],s['end_ns']] for s in seg],[[4950000,5000000],[7000000,7050000]])
check('interrupted_service_age',f[0]['age_use_ns'],2100000)
obs=m.Observation(*expected,10,0,0,100000,'a')
for now,status in [(1602000,'WITHIN_BOUND'),(1602001,'EXPIRED')]:
 check('deadline_boundary_'+str(now),m.temporal_gate(obs,now,D,expected)['reason'],status)
uncertain=replace(obs,acquired_lo_ns=-20000,acquired_hi_ns=20000)
check('clock_uncertainty_straddles_deadline',m.temporal_gate(uncertain,1590000,D,expected)['reason'],'DEADLINE_UNRESOLVED')
cross=replace(obs,acquired_lo_ns=950000,acquired_hi_ns=1050000,received_ns=1000000)
g=m.temporal_gate(cross,1100000,D,expected)
check('causal_intersection',[g['original_acquisition_interval'],g['effective_acquisition_interval'],g['age_lower_ns'],g['age_upper_ns']],[[950000,1050000],[950000,1000000],100000,150000])
check('causal_false_is_not_true',m.temporal_gate(obs,1000000,D,expected,False)['temporally_qualified'],False,'schema')
check('string_false_must_not_enable_causality',m.temporal_gate(obs,1000000,D,expected,'false')['temporally_qualified'],False,'schema')
check('nan_bounds_rejected',m.temporal_gate(replace(obs,acquired_hi_ns=float('nan')),1000000,D,expected)['temporally_qualified'],False,'schema')
check('bool_time_rejected',m.temporal_gate(obs,True,D,expected)['temporally_qualified'],False,'schema')
store=m.EvidenceStore();store.receive(obs)
newer=replace(obs,seq=11,acquired_lo_ns=500000,acquired_hi_ns=500000,received_ns=700000,payload_digest='b')
store.receive(newer);store.receive(replace(obs,received_ns=1600000));selected,status=store.select(1610000,D,expected)
check('out_of_order_duplicate_selection',None if selected is None else selected.seq,11,'selection')
check('first_receipt_preserved',store.items[store.key(obs)].received_ns,100000,'selection')
check('selected_expires_by_use',store.qualify_use(selected,2200000,D,expected)['reason'],'EXPIRED','selection')
store.receive(replace(newer,payload_digest='conflict'))
check('quarantine_excludes_future_selection',store.select(1620000,D,expected)[0],None,'selection')
check('qualify_use_rechecks_new_quarantine',store.qualify_use(selected,1620000,D,expected)['temporally_qualified'],False,'integration')
badstore=m.EvidenceStore(); one=replace(obs,seq=1);badstore.receive(one)
try: bad_result=badstore.receive(replace(one,seq=True,payload_digest='other'))
except (ValueError,TypeError):bad_result='REJECTED_INVALID_INPUT'
check('invalid_bool_sequence_does_not_quarantine_valid_key',badstore.key(one) in badstore.quarantine,False,'schema')
check('invalid_bool_sequence_rejected',bad_result,'INVALID_OBSERVATION_SCHEMA','schema')
heart=m.EvidenceStore();heart.receive(obs);heart.heartbeat(1600000)
check('heartbeat_does_not_refresh_data',heart.select(1610000,D,expected)[0],None,'selection')
existing=Path('/workspace/scratch/6cf1ec619e6f/work/R021/message_age/results/timeline_complete.csv')
with existing.open() as h:
 rows=list(csv.DictReader(h));ages=[int(r['reception_information_age_ns']) for r in rows if r['reception_information_age_ns'] not in ('','None')]
report={'snapshot_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'snapshot_only':True,'historical_code_executed':False,'prototype_functions_executed':True,'tests':out,'passed':sum(x['passed'] for x in out),'total':len(out),'existing_timeline_snapshot_max_AoI_ns':max(ages),'continuous_AoI_left_limit_ns':2171170,'note':'Final probes use qualify_use for store-level admissibility; temporal_gate alone remains a pure conditional temporal calculation. Initial failures remain preserved in their separate snapshot and report. No hardware or CAN protocol simulated.'}
(BASE/'RESULTADOS_PROBES_FINAIS.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'sha256':report['snapshot_sha256'],'passed':report['passed'],'total':report['total'],'failed':[x for x in out if not x['passed']],'timeline_max':max(ages)},indent=2))
