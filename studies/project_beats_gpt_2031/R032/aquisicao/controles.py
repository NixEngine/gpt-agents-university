"""Finite deterministic adversarial fixtures, separate from real UDP observations."""
import copy,json,sys
from pathlib import Path
from ledger import classify_interval,compatible,digest,replay,snapshot,validate
B=Path(__file__).resolve().parent
events=replay(B/'run_001/ledger.jsonl');checks=[]
def check(name,value):checks.append({'name':name,'passed':bool(value)})
def rejects(name,e,h):
    e=copy.deepcopy(e);e['seq']=len(h);e['prev_hash']=h[-1]['hash'] if h else '0'*64;e['hash']=digest({k:v for k,v in e.items() if k!='hash'})
    try:validate(e,h)
    except (ValueError,KeyError,TypeError):check(name,True)
    else:check(name,False)
s=lambda n:{'ns':n,'clock_id':'fixture','epoch_id':'fixture-epoch'}
check('inclusive_equality',classify_interval(s(10),s(10),s(10))=='on_time')
check('crossing_deadline_indeterminate',classify_interval(s(9),s(11),s(10))=='indeterminate_interval')
foreign={**s(10),'epoch_id':'foreign'}
check('foreign_epoch_indeterminate',classify_interval(s(10),s(10),foreign)=='indeterminate_clock_or_epoch')
check('strictly_late',classify_interval(s(11),s(12),s(10))=='late')
check('empty_clock_rejected',not compatible({**s(1),'clock_id':''}))
check('undeclared_uncertainty_rejected',not compatible({**s(1),'uncertainty_ns':3}))
rejects('duplicate_attempt_rejected',events[1],events[:2])
rejects('event_before_started_rejected',events[2],events[:1])
bad=copy.deepcopy(events[1]);bad['data']['deadline']={'lower':bad['data']['deadline'],'upper':bad['data']['horizon']}
rejects('uncertain_deadline_explicitly_rejected',bad,events[:1])
bad=copy.deepcopy(events[1]);bad['data']['state_reference']['reference_time']['ns']=bad['recorded_time']['ns']+1
rejects('future_state_reference_rejected',bad,events[:1])
bad=copy.deepcopy(events[2]);bad['data']['generation_time']['ns']=events[1]['data']['request_time']['ns']-1
rejects('generation_before_request_rejected',bad,events[:2])
bad=copy.deepcopy(events[1]);bad['data']['state_reference']['value']=0.0
rejects('floating_state_label_rejected',bad,events[:1])
for e in events:
    if e['kind'] in ('decision','horizon'):
        d=e['data'];check('snapshot_replay_'+str(e['seq']),snapshot(events,e['attempt_id'],d['cutoff_time'],d['prefix_seq'])==d['snapshot'])
decision=next(e for e in events if e['kind']=='decision' and e['attempt_id']=='A12')
final=next(e for e in events if e['kind']=='horizon' and e['attempt_id']=='A12')
bad=copy.deepcopy(decision);bad['data']['cutoff_time']['ns']-=1;bad['data']['snapshot']=snapshot(events,bad['attempt_id'],bad['data']['cutoff_time'],bad['data']['prefix_seq'])
rejects('decision_wrong_cutoff_rejected',bad,events[:decision['seq']])
bad=copy.deepcopy(decision);bad['data']['used_time']['ns']=bad['data']['cutoff_time']['ns']-1
rejects('use_before_cutoff_rejected',bad,events[:decision['seq']])
check('late_disclosure_does_not_change_prior_state',decision['data']['snapshot']['state_at_request_known_by_cutoff'] is None and final['data']['snapshot']['state_at_request_known_by_cutoff']==1)
mutated=copy.deepcopy(events[2]);mutated['data']['generation_time']['ns']+=1
try:validate(mutated,events[:2])
except ValueError:check('tamper_detected_without_rehash',True)
else:check('tamper_detected_without_rehash',False)
result={'fixture_data_not_udp_measurements':True,'checks':checks,'passed':sum(c['passed'] for c in checks),'total':len(checks),'all_passed':all(c['passed'] for c in checks)}
target=B/(sys.argv[1] if len(sys.argv)>1 else 'CONTROLES_FINAIS.json')
target.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'passed':result['passed'],'total':result['total'],'failures':[c['name'] for c in checks if not c['passed']]}))
