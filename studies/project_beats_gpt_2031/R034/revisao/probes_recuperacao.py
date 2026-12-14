"""Focused recovery boundaries. Synthetic journals; never launches a child."""
from pathlib import Path
from unittest.mock import patch
import copy,hashlib,importlib.util,json,os,sys

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent/'adaptador';sys.path.insert(0,str(BASE))
spec=importlib.util.spec_from_file_location('recovery_under_review',BASE/'recuperar.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
plan=json.loads((BASE/'PLANO.json').read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def stamp(n):return {'ns':n,'clock_id':'synthetic-old-clock','epoch_id':'synthetic-old-epoch'}
def add(h,kind,t,data,aid='review-attempt'):
 e={'seq':len(h),'kind':kind,'attempt_id':aid,'recorded_time':stamp(t),'data':data,'prev_hash':h[-1]['hash'] if h else '0'*64};e['hash']=sha(canon(e));h.append(e)
def encoded(h):return b''.join(canon(e)+b'\n' for e in h)
h=[]
add(h,'config',0,{'configuration_id':'synthetic-review','run_id':'synthetic-old-run','deadline_policy':'inclusive_scalar'},None)
add(h,'started',10,{'attempt_id':'review-attempt','run_id':'synthetic-old-run','configuration_id':'synthetic-review','request_time':stamp(10),'deadline':stamp(100),'horizon':stamp(200),'record_reference':plan['record_reference'],'selector':{'case_id':32,'k':14931},'source_sha256':plan['source']['sha256'],'physical_current_state':None,'fresh_physical_observation':'not_demonstrated'})
started_only=encoded(h)
add(h,'spawn_intent',20,{'observation_time':stamp(20)})
add(h,'process_started',30,{'observation_time':stamp(30),'pid':12345})
payload=b'x'*64
import base64
add(h,'write_intent',40,{'observation_time':stamp(40),'write_id':'W01','offset':0,'raw_base64':base64.b64encode(payload).decode(),'raw_bytes':64,'raw_sha256':sha(payload)})
pending=encoded(h)
add(h,'write_progress',50,{'observation_time':stamp(50),'write_id':'W01','accepted_bytes':64})
progress=encoded(h)
bad=copy.deepcopy(h);bad[-1]['data']['accepted_bytes']=63
corrupted=encoded(bad)+b'{"synthetic_extra_untrusted":true}\n'
fixtures={'started_only':started_only,'pending_write':pending,'confirmed_write_without_ack':progress,'truncated_suffix':pending+b'{"seq":5,"kind":"write_','bad_hash_and_following':corrupted}
OUT=HERE/'probes_recuperacao';OUT.mkdir(exist_ok=False)
results={};checks=[]
def check(name,value):checks.append({'name':name,'passed':bool(value)})
with patch('subprocess.Popen',side_effect=AssertionError('Recovery attempted Popen')),patch('os.kill',side_effect=AssertionError('Recovery attempted kill')):
 for name,raw in fixtures.items():
  source=OUT/(name+'.jsonl');source.write_bytes(raw)
  result=m.recover(source,OUT/(name+'_result'));results[name]=result
  check(name+' original bytes unchanged',source.read_bytes()==raw and result['source_sha256']==sha(raw))
  check(name+' no producer retry cleanup or clock comparison',result['producer_invocations']==result['write_retries']==result['pid_cleanup_actions']==0 and result['new_clock_compared_to_original'] is False)
 a=results['started_only']['attempts'][0]
 check('started-only does not prove no child or no bytes',not a['process_creation_confirmation_recorded'] and a['absence_of_spawn_confirmation_proves_no_child'] is False and a['absence_of_write_result_proves_no_bytes'] is False)
 check('started-only cannot fabricate decisions or finalization',a['recorded_decision'] is None and a['recorded_horizon'] is None and a['finalization_recorded'] is False)
 a=results['pending_write']['attempts'][0]
 check('intent without result retains unknown effect',a['write_pending_effect_unknown']==['W01'] and a['write_result_confirmed_bytes']==0 and not a['absence_of_write_result_proves_no_bytes'])
 a=results['confirmed_write_without_ack']['attempts'][0]
 check('64 accepted bytes do not become proof of child reading',a['write_result_confirmed_bytes']==64 and not a['child_ack_recorded'] and not a['write_success_proves_read'])
 t=results['truncated_suffix'];tail=fixtures['truncated_suffix'][len(pending):]
 check('truncation retains exact verified prefix and raw suffix',t['verified_prefix_events']==5 and t['verified_prefix_bytes']==len(pending) and t['stop_reason']=='truncated_line' and (OUT/'truncated_suffix_result/TAIL_PRESERVADO.bin').read_bytes()==tail and (OUT/'truncated_suffix_result/PREFIX_VERIFICADO.jsonl').read_bytes()==pending)
 t=results['bad_hash_and_following']
 check('bad hash stops parser without later resynchronization',t['verified_prefix_events']==5 and t['verified_prefix_bytes']==len(pending) and (OUT/'bad_hash_and_following_result/TAIL_PRESERVADO.bin').read_bytes()==corrupted[len(pending):])
 again=m.recover(OUT/'started_only.jsonl',OUT/'same_prefix_second_recovery')
 check('same prefix leads to same conservative effect account',again['attempts']==results['started_only']['attempts'])
 check('recovery has new identity and retains source epoch',again['recovery_id']!=results['started_only']['recovery_id'] and again['recovery_id']!='synthetic-old-run' and all(x['source_epoch_id']=='synthetic-old-epoch' for x in again['attempts']))
report={'scope':'synthetic prefix fixtures and directed recovery tests only; no live child or model','recuperar_sha256':sha((BASE/'recuperar.py').read_bytes()),'lifecycle_sha256':sha((BASE/'lifecycle.py').read_bytes()),'checks':checks,'passed':sum(c['passed'] for c in checks),'total':len(checks),'all_passed':all(c['passed'] for c in checks),'fixture_reports':results}
(HERE/'PROBES_RECUPERACAO.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':report['passed'],'total':report['total'],'failures':[c for c in checks if not c['passed']]},indent=2))
