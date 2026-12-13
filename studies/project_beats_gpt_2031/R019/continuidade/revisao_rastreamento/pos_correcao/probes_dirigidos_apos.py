"""Directed verification of four fixes plus instance and geometry binding."""
import copy,hashlib,inspect,json,sys,threading
from pathlib import Path
import contrato_rastreamento_v1 as module
from fixtures_independentes import frame,selected,contract,N,SCOPE

BASE=Path(__file__).resolve().parent
results=[]
def record(name,observed,passed):
 results.append({'name':name,'observed':observed,'pass':bool(passed)})

m,p,a=selected()
e=frame(2,N+1,track=json.loads('"\\ud800"'))
try:
 out=m.observe(e,N+1);after=m.snapshot(N+2)
 record('surrogate_is_rejected_without_exception',{'out':out,'after':after},
        out['continuity_claim']=='none' and after['continuity_claim']=='none')
except Exception as err:record('surrogate_is_rejected_without_exception',{'exception':type(err).__name__},False)

m,p,a=selected()
out=m.observe({'scope':copy.deepcopy(SCOPE),'event_seq':1,'association':'lost'},N+1)
record('duplicate_sequence_conflict_suspends',out,
       out['reason']=='conflicting_payload_for_event_sequence' and out['continuity_claim']=='none')

m,p,a=selected()
out=m.observe(frame(),N+1)
later=m.snapshot(N+100)
record('identical_duplicate_still_does_not_renew',{'out':out,'later':later},
       out['valid_until_ns']==N+99 and later['continuity_claim']=='none')

def interleaving(statement,callback):
 m=contract();p=m.observe(frame(),N)
 paused=threading.Event();release=threading.Event()
 attempting=threading.Event();completed=threading.Event()
 outcome={}
 inner=inspect.unwrap(module.TrackletContract.confirm_candidate)
 lines,start=inspect.getsourcelines(inner)
 line=next(start+i for i,s in enumerate(lines) if s.strip()==statement)
 def trace(f,event,arg):
  if event=='line' and f.f_code is inner.__code__ and f.f_lineno==line:
   paused.set()
   if not release.wait(5):raise RuntimeError('release timeout')
  return trace
 def confirmation():
  sys.settrace(trace)
  try:outcome['confirm']=m.confirm_candidate(p['candidate_token'],'decision-A',N)
  except Exception as err:outcome['exception_confirm']=type(err).__name__
  finally:sys.settrace(None)
 def competing():
  attempting.set()
  try:outcome['interleaved']=callback(m)
  except Exception as err:outcome['exception_competing']=type(err).__name__
  finally:completed.set()
 c=threading.Thread(target=confirmation);c.start()
 if not paused.wait(5):release.set();c.join(5);raise RuntimeError('pause not reached')
 acquired=m._lock.acquire(blocking=False)
 if acquired:m._lock.release()
 outcome['confirmation_holds_lock']=not acquired
 t=threading.Thread(target=competing);t.start();attempting.wait(5)
 outcome['competitor_completed_before_release']=completed.wait(0.05)
 release.set();c.join(5);t.join(5)
 if c.is_alive() or t.is_alive():raise RuntimeError('thread did not finish')
 outcome['final']=m.snapshot(N+1000)
 return outcome

out=interleaving("frame = self.pending['frame']",
                 lambda m:m.observe(frame(2,N+1,track='B'),N+1))
record('token_snapshot_serialized_with_new_candidate',out,
       out.get('confirm',{}).get('selected',{}).get('track_id')=='17'
       and out['confirmation_holds_lock']
       and out['competitor_completed_before_release'] is False
       and out.get('interleaved',{}).get('state')=='REASSOCIATION_PENDING')

out=interleaving('self.selection_generation += 1',lambda m:m.cancel(N+1))
record('cancel_linearizes_after_confirmation',out,
       out['confirmation_holds_lock']
       and out['competitor_completed_before_release'] is False
       and out.get('interleaved',{}).get('state')=='UNSELECTED'
       and out['final']['continuity_claim']=='none')

first=contract();second=contract()
a=first.observe(frame(),N);b=second.observe(frame(),N)
reject=second.confirm_candidate(a['candidate_token'],'old-instance-decision',N)
record('same_scope_new_instance_rejects_old_token',{'first':a,'second':b,'reject':reject},
       a['candidate_token']!=b['candidate_token'] and
       a['local_instance_id']!=b['local_instance_id'] and
       reject['reason']=='candidate_token_not_current' and
       reject['continuity_claim']=='none')

m,p,a=selected()
e=frame(2,N+1,association='continuous')
e['scope']['image_geometry_id']='rotated-and-cropped-v2'
out=m.observe(e,N+1)
record('crop_geometry_change_requires_new_scope',out,
       out['reason']=='scope_mismatch_requires_new_session'
       and out['continuity_claim']=='none')

m,p,a=selected()
out=m.observe(frame(2,N+1,association='continuous'),N+1)
record('hidden_identity_oracle_remains_unverified',
       {'oracle_before':'physical-A','oracle_after':'physical-B','oracle_not_in_input':True,'out':out},
       out['identity_verified'] is False and out['actuator_authority'] is False
       and out['continuity_claim']=='conditional_tracklet')

payload={'module_sha256':hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(),
 'dependency_sha256':hashlib.sha256((BASE/'contrato_observacao_r018.py').read_bytes()).hexdigest(),
 'cases':len(results),'passed':sum(r['pass'] for r in results),
 'failed':sum(not r['pass'] for r in results),'results':results,
 'method':'directed follow-up only; frozen prior version preserved; no actuator IO'}
(BASE/'PROBES_DIRIGIDOS_APOS.json').write_text(json.dumps(payload,ensure_ascii=True,indent=2)+'\n')
print(json.dumps({'cases':payload['cases'],'passed':payload['passed'],'failed':payload['failed'],
                  'failures':[r['name'] for r in results if not r['pass']]}))

