"""Independent directed R019 probes. Local state machine only; no device IO."""
from __future__ import annotations
import copy, hashlib, inspect, json, sys, threading, traceback
from pathlib import Path
import contrato_rastreamento_v1 as module

BASE = Path(__file__).resolve().parent
N = 1_000_000_000
SCOPE = {
    'session_id':'review-session', 'provider':'fixture-provider',
    'source_epoch':'source-epoch-1', 'camera_id':'camera-A',
    'stream_epoch':'stream-epoch-1', 'model_version':'fixture-v1',
    'clock_map':'clock-map-qualified-1',
}
def frame(seq=1, acquired=N, target='person', track='17', association='candidate'):
    capture='capture-'+str(seq)
    fr='frame-'+str(seq)
    values={'cx':0.5,'cy':0.5,'width':0.2,'height':0.3}
    c={}
    for key,value in values.items():
        c[key]={
            'component_id':'camera-A:stream-epoch-1:bbox.'+key,
            'epoch':'source-epoch-1','module_version':'fixture-v1',
            'frame':'image_normalized','unit':'1','target':'bbox.'+key,
            'clock_map':'clock-map-qualified-1','valid':True,
            'envelope_verified':True,'processing':'model','processing_evidence':True,
            'freshness_evidence':'acquisition_counter','held_last_value':False,
            'acquisition_seq':seq,'acquired_ns':acquired,'uncertainty_ns':1,
            'value':value,'error_bound':0.01,'derivative_bound':0.0,
            'bounds_qualified':True,'capture_id':capture,'frame_id':fr,
        }
    return dict(scope=copy.deepcopy(SCOPE),event_seq=seq,capture_seq=seq,
                track_id=track,target_class=target,capture_id=capture,frame_id=fr,
                capture_atomicity_evidence=True,clock_mapping_evidence=True,
                evidence_ref='fixture-evidence-'+str(seq),confidence=1.0,
                association=association,continuity_evidence=True,components=c)

def contract():
    return module.TrackletContract(copy.deepcopy(SCOPE),100)
def selected():
    m=contract()
    p=m.observe(frame(),N)
    a=m.confirm_candidate(p['candidate_token'],'explicit-local-decision',N)
    assert a['state']=='TRACKING_CONDITIONALLY',a
    return m,p,a

results=[]
def put(name,expected,observed,passed):
    results.append({'name':name,'expected':expected,'observed':observed,'pass':bool(passed)})

m,p,a=selected()
expired=m.snapshot(N+100)
put('acquisition_deadline', 'deadline N+99, expired at N+100',expired,
    a['valid_until_ns']==N+99 and expired['continuity_claim']=='none')

m,p,a=selected()
duplicate=m.observe(frame(),N+50)
expired=m.snapshot(N+100)
put('duplicate_no_renewal','duplicate preserves deadline then expires',
    {'duplicate':duplicate,'expired':expired},
    duplicate['valid_until_ns']==N+99 and expired['continuity_claim']=='none')

m,p,a=selected()
lost=m.observe({'scope':copy.deepcopy(SCOPE),'event_seq':2,'association':'lost'},N+1)
pending=m.observe(frame(3,N+2,association='continuous'),N+2)
again=m.confirm_candidate(pending['candidate_token'],'new-explicit-decision',N+2)
put('loss_same_index_high_confidence','new selection required and generation advances',
    {'lost':lost,'pending':pending,'again':again},
    lost['continuity_claim']=='none' and pending['state']=='REASSOCIATION_PENDING'
    and again['selection_generation']==2 and again['actuator_authority'] is False)

m,p,a=selected()
changed=m.observe(frame(2,N+1,target='car',association='continuous'),N+1)
put('class_switch','pending despite same index',changed,
    changed['state']=='REASSOCIATION_PENDING' and changed['continuity_claim']=='none')

m,p,a=selected()
a['selected']['track_id']='MUTATED_OUTPUT'
snapshot=m.snapshot(N+1)
put('output_snapshot_detached','caller mutation does not change internal selection',snapshot,
    snapshot['selected']['track_id']=='17')

m=contract()
e=frame()
p=m.observe(e,N)
e['track_id']='MUTATED_INPUT'
e['components']['width']['value']=0.9
confirmed=m.confirm_candidate(p['candidate_token'],'explicit',N)
put('input_snapshot_detached','selection bound to acquired input copy',confirmed,
    confirmed['selected']['track_id']=='17')

for label,mutator in [
    ('mixed_capture',lambda e:e['components']['width'].update(capture_id='other')),
    ('mixed_time',lambda e:e['components']['height'].update(acquired_ns=N-1)),
    ('bool_sequence',lambda e:e.update(event_seq=True)),
    ('huge_sequence',lambda e:e.update(event_seq=1<<10000)),
    ('unknown_association',lambda e:e.update(association='unknown')),
    ('nonfinite_confidence',lambda e:e.update(confidence=float('nan'))),
]:
    m,p,a=selected()
    e=frame(2,N+1)
    mutator(e)
    try:
        out=m.observe(e,N+1)
        put(label,'no claim; no exception',out,out['continuity_claim']=='none')
    except Exception as err:
        put(label,'no claim; no exception',{'exception':type(err).__name__},False)

# Ordinary JSON can decode an unpaired UTF-16 surrogate to Python str.
m,p,a=selected()
e=frame(2,N+1,track=json.loads('"\\ud800"'))
try:
    rejected=m.observe(e,N+1)
    exception=None
except Exception as err:
    exception={'type':type(err).__name__,'message':str(err)}
    rejected=None
after=m.snapshot(N+2)
put('unpaired_surrogate_identifier','invalid input returns no claim without exception',
    {'exception':exception,'return':rejected,'after':after},
    exception is None and after['continuity_claim']=='none')

def race_pause(statement,interleave):
    m=contract()
    p=m.observe(frame(),N)
    hit=threading.Event()
    resume=threading.Event()
    outcome={}
    lines,start=inspect.getsourcelines(module.TrackletContract.confirm_candidate)
    target=next(start+i for i,line in enumerate(lines) if line.strip()==statement)
    def trace(f,event,arg):
        if (event=='line' and f.f_code is module.TrackletContract.confirm_candidate.__code__
                and f.f_lineno==target):
            hit.set()
            if not resume.wait(5):
                raise RuntimeError('trace handoff timeout')
        return trace
    def worker():
        sys.settrace(trace)
        try:
            outcome['confirm']=m.confirm_candidate(p['candidate_token'],'explicit-A',N)
        except Exception as err:
            outcome['exception']={'type':type(err).__name__,'message':str(err)}
        finally:
            sys.settrace(None)
    t=threading.Thread(target=worker)
    t.start()
    if not hit.wait(5):
        resume.set();t.join(5)
        raise RuntimeError('probe did not reach target line')
    outcome['interleaved']=interleave(m)
    resume.set();t.join(5)
    if t.is_alive():raise RuntimeError('worker did not return')
    outcome['after']=m.snapshot(N+1000)
    return outcome

# Scheduler instrumentation only: no module function or data is monkeypatched.
out=race_pause("frame = self.pending['frame']",
    lambda m:m.observe(frame(2,N+1,track='B'),N+1))
put('race_token_A_confirms_candidate_B','token A must not select candidate B',out,
    out.get('confirm',{}).get('selected',{}).get('track_id')!='B')

out=race_pause('self.selection_generation += 1',lambda m:m.cancel(N+1))
put('race_cancel_during_confirmation','cancel must not yield permanent claim without deadline',out,
    not (out['after']['continuity_claim']=='conditional_tracklet'
         and out['after']['valid_until_ns'] is None))

payload={
    'module_sha256':hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(),
    'dependency_sha256':hashlib.sha256((BASE/'contrato_observacao_r018.py').read_bytes()).hexdigest(),
    'no_device_or_actuator_io':True,'cases':len(results),
    'passed':sum(x['pass'] for x in results),'failed':sum(not x['pass'] for x in results),
    'results':results,
}
(BASE/'PROBES_INDEPENDENTES_ANTES.json').write_text(json.dumps(payload,ensure_ascii=True,indent=2)+'\n')
print(json.dumps({'cases':payload['cases'],'passed':payload['passed'],'failed':payload['failed'],
                  'failures':[x['name'] for x in results if not x['pass']]}))

