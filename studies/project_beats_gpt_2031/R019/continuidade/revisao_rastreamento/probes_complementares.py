"""Focused follow-up probes: sequence conflicts, hidden identity, clocks."""
import copy, hashlib, json
from pathlib import Path
from probes_independentes import frame, selected, contract, N, SCOPE
import contrato_rastreamento_v1 as module
B=Path(__file__).resolve().parent
r=[]
m,p,a=selected()
conflict=m.observe({'scope':copy.deepcopy(SCOPE),'event_seq':1,'association':'lost'},N+1)
r.append({'name':'repeated_sequence_conflicting_payload','expected':'suspend or explicit conflict; no continuity claim',
          'observed':conflict,'pass':conflict['continuity_claim']=='none'})
m,p,a=selected()
e=frame(2,N+1,track='17',association='continuous')
hidden=m.observe(e,N+1)
r.append({'name':'hidden_oracle_A_to_B_same_provider_fields','expected':'physical identity unproven; contract may remain conditional',
          'oracle':{'physical_identity_before':'A','physical_identity_after':'B','visible_same_track_id':True,
                    'not_supplied_to_contract':True},
          'observed':hidden,'pass':hidden['identity_verified'] is False and hidden['actuator_authority'] is False
          and hidden['continuity_claim']=='conditional_tracklet','limitation_exposed':True})
for name,mut in [
 ('missing_mapping_evidence',lambda e:e.update(clock_mapping_evidence=False)),
 ('bool_acquired_ns',lambda e:e['components']['cx'].update(acquired_ns=True)),
 ('bool_uncertainty',lambda e:e['components']['cx'].update(uncertainty_ns=True)),
 ('far_future_timestamp',lambda e:e['components']['cx'].update(acquired_ns=N+10000)),
 ('huge_error_bound',lambda e:e['components']['cx'].update(error_bound=10**10000)),
 ('partial_bbox',lambda e:e['components'].pop('height')),
 ('unproven_atomicity',lambda e:e.update(capture_atomicity_evidence=False)),
]:
 m,p,a=selected();e=frame(2,N+1);mut(e)
 try:
  q=m.observe(e,N+1)
  r.append({'name':name,'observed':q,'pass':q['continuity_claim']=='none'})
 except Exception as err:r.append({'name':name,'exception':type(err).__name__,'pass':False})
for name,when in [('bool_now',True),('negative_now',-1),('huge_now',1<<10000)]:
 m,p,a=selected()
 try:
  q=m.snapshot(when)
  r.append({'name':name,'observed':q,'pass':q['continuity_claim']=='none'})
 except Exception as err:r.append({'name':name,'exception':type(err).__name__,'pass':False})
d={'module_sha256':hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(),
   'cases':len(r),'passed':sum(q['pass'] for q in r),'failed':sum(not q['pass'] for q in r),'results':r}
(B/'PROBES_COMPLEMENTARES_ANTES.json').write_text(json.dumps(d,ensure_ascii=True,indent=2)+'\n')
print(json.dumps({'cases':d['cases'],'passed':d['passed'],'failed':d['failed'],
                  'failures':[q['name'] for q in r if not q['pass']]}))

