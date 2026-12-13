"""Independent R026 reconstruction using bit sets and exact fractions.

Does not import or execute the producer. Reads its frozen source as data for
hash/static inspection and reads every supplied JSONL/CSV result.
"""
from pathlib import Path
from fractions import Fraction as Q
from collections import defaultdict
import ast
import csv
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parent
PRODUCER = ROOT.parent
EXPECTED_SHA = '58aaf7beebe544712f94d88e5f63360798413ea8d9a0e0f13f1d179e762ee5e8'
source = (PRODUCER / 'temporal_forecasts.py').read_bytes()
producer_sha = hashlib.sha256(source).hexdigest()
tree = ast.parse(source)

def read(name):
    return [json.loads(x) for x in (PRODUCER / 'results' / (name + '.jsonl')).read_text().splitlines()]

def h(p):
    p = float(p)
    return 0.0 if p in (0.0, 1.0) else -(p * math.log2(p) + (1-p) * math.log2(1-p))

ALL = (1 << 16) - 1
MASKS = {'R': 0xff00, 'A': 0xc0c0, 'E': 0xaaaa}
AVAILABLE = {'R': 1, 'A': 2, 'E': 3}
SUCCESS = 1 << 15
checks = []
errors = []

def check(name, condition, details=None):
    checks.append({'name': name, 'passed': bool(condition), 'details': details})
    if not condition:
        errors.append({'name': name, 'details': details})

forecasts = read('forecasts_all')
candidates = read('candidate_checks_all_including_rejected')
outcomes = read('outcomes_all')
scores = read('scores_all')
unscored = read('unscored_possibility_forecasts')
aggregates = read('aggregates')
historical = read('historical_records_all')
future = read('future_regime_comparison_all')
interventions = read('causal_intervention_all')
branches = read('illustrative_branches')
check('frozen_producer_hash', producer_sha == EXPECTED_SHA, producer_sha)
expected_forecast_ids = {f'w{w}:{p}:{m}:t{t}' for w in range(16) for p in ('precursors_only','innovation_sensor') for m in ('probabilistic','possibilities_only') for t in range(4)}
check('all_record_counts', [len(x) for x in (forecasts,candidates,outcomes,scores,unscored,historical,future,interventions,branches)] == [256,4096,16,128,128,8,8,16,8] and {r['forecast_id'] for r in forecasts} == expected_forecast_ids)

reconstructed = []
lookup = {}
snap_errors = []
forecast_errors = []
equivalence = defaultdict(set)
for row in forecasts:
    wid = row['world_id_join_only']
    t = row['issued_epoch']
    protocol = row['protocol']
    mode = row['mode']
    s = row['snapshot']
    expected_names = [n for n in ('R','A','E') if AVAILABLE[n] <= t and (n != 'E' or protocol == 'innovation_sensor')]
    actual_names = [o['name'] for o in s['observations']]
    if actual_names != expected_names or not (s['issued_epoch'] == t and s['target_epoch'] == row['target_epoch'] == 4 and t in range(4)):
        snap_errors.append(row['forecast_id'])
    bits = ALL
    for o in s['observations']:
        field_mask = MASKS[o['name']]
        expected_value = int(bool(field_mask & (1 << wid)))
        if o['value'] != expected_value or o['acquired_epoch'] != AVAILABLE[o['name']] or o['acquired_epoch'] > t:
            snap_errors.append(row['forecast_id'])
        bits &= field_mask if o['value'] else ALL ^ field_mask
    ids = [j for j in range(16) if bits & (1 << j)]
    possible = ([0] if bits & (ALL ^ SUCCESS) else []) + ([1] if bits & SUCCESS else [])
    p = Q(int(bool(bits & SUCCESS)), bits.bit_count())
    digest = hashlib.sha256(json.dumps(s, sort_keys=True, separators=(',',':')).encode()).hexdigest()
    right = row['compatible_world_ids'] == ids and row['possible_outcomes'] == possible and row['snapshot_sha256'] == digest
    if mode == 'probabilistic':
        right &= Q(row['probability_one_numerator'],row['probability_one_denominator']) == p
        right &= math.isclose(row['entropy_bits'], h(p), abs_tol=1e-14)
    else:
        right &= row['probability_one_numerator'] is None and row['probability_one_denominator'] is None and row['entropy_bits'] is None
    if not right:
        forecast_errors.append(row['forecast_id'])
    normalized = (tuple(ids),tuple(possible),str(p) if mode == 'probabilistic' else None)
    equivalence[(digest,mode)].add(normalized)
    own = {'forecast_id':row['forecast_id'],'world_id_join_only':wid,'issued_epoch':t,'protocol':protocol,'mode':mode,'candidate_bitset':bits,'candidate_count':bits.bit_count(),'compatible_world_ids':ids,'possible_outcomes':possible,'p_one':str(p) if mode=='probabilistic' else None,'entropy_bits':h(p) if mode=='probabilistic' else None,'truth':int(wid==15),'truth_in_support':int(wid==15) in possible}
    reconstructed.append(own)
    lookup[row['forecast_id']] = (row,own,p)
check('four_issue_times_and_only_available_observations', not snap_errors, snap_errors)
check('all_256_forecasts_by_independent_bitset_inference', not forecast_errors, forecast_errors)
check('information_equivalence_and_truth_containment', all(len(v)==1 for v in equivalence.values()) and all(r['truth_in_support'] for r in reconstructed), {'snapshot_mode_classes':len(equivalence)})

candidate_errors = []
unique_candidate_pairs = set()
for row in candidates:
    stored, own, _ = lookup[row['forecast_id']]
    j = row['candidate_id']
    bits = [int(bool(j & k)) for k in (8,4,2,1)]
    matches = [int(bool(MASKS[o['name']] & (1 << j))) == o['value'] for o in stored['snapshot']['observations']]
    valid = row['candidate'] == bits and row['per_record_matches'] == matches and row['compatible'] == bool(own['candidate_bitset'] & (1 << j)) and row['model_candidate_outcome'] == int(j==15)
    if not valid: candidate_errors.append((row['forecast_id'],j))
    unique_candidate_pairs.add((row['forecast_id'],j))
check('all_4096_candidate_rows_including_rejections', not candidate_errors and len(unique_candidate_pairs)==4096, candidate_errors)

score_errors = []
own_scores = []
for row in scores:
    stored, own, p = lookup[row['forecast_id']]
    y = int(row['world_id']==15)
    loss = (p-y)**2
    valid = stored['mode']=='probabilistic' and row['observed_Y']==y and Q(row['forecast_probability_one'])==p and Q(row['signed_error'])==p-y and Q(row['brier_score'])==loss and row['issued_epoch'] == own['issued_epoch'] and row['issued_epoch'] < row['target_epoch']==row['outcome_observed_epoch']==4
    if not valid: score_errors.append(row['forecast_id'])
    own_scores.append({'forecast_id':row['forecast_id'],'protocol':row['protocol'],'issued_epoch':row['issued_epoch'],'brier_exact':str(loss),'signed_error':str(p-y),'entropy_bits':h(p)})
skip_ids={r['forecast_id'] for r in unscored}
check('128_exact_Brier_and128_set_only_unscored',not score_errors and skip_ids == {r['forecast_id'] for r in forecasts if r['mode']=='possibilities_only'},score_errors)

own_aggregates=[]
aggregate_errors=[]
for row in aggregates:
    group=[r for r in own_scores if r['protocol']==row['protocol'] and r['issued_epoch']==row['issued_epoch']]
    risk=sum((Q(r['brier_exact']) for r in group),Q(0))/16
    expected_h=sum(r['entropy_bits'] for r in group)/16
    if Q(row['mean_brier_exact'])!=risk or not math.isclose(row['expected_entropy_bits'],expected_h,abs_tol=1e-14):aggregate_errors.append(row)
    own_aggregates.append({'protocol':row['protocol'],'issued_epoch':row['issued_epoch'],'mean_brier_exact':str(risk),'expected_entropy_bits':expected_h})
all_outcomes=all(r['observed_Y']==int(r['world_id']==15) and r['observed_epoch']==4 and r['world']==[int(bool(r['world_id']&k)) for k in (8,4,2,1)] and r['regime_R']==int(bool(r['world_id']&8)) and r['precursor_A']==int(bool(MASKS['A']&(1<<r['world_id']))) and r['innovation_E']==int(bool(r['world_id']&1)) for r in outcomes)
check('all_outcomes_and8_aggregate_rows',all_outcomes and not aggregate_errors,aggregate_errors)

branch15=[r for r in reconstructed if r['world_id_join_only']==15 and r['protocol']=='precursors_only' and r['mode']=='probabilistic']
branch15.sort(key=lambda r:r['issued_epoch'])
Hs=[r['entropy_bits'] for r in branch15]
mean_ok=True
for protocol in ('precursors_only','innovation_sensor'):
    means=[r['expected_entropy_bits'] for r in own_aggregates if r['protocol']==protocol]
    mean_ok &= all(a>=b-1e-14 for a,b in zip(means,means[1:]))
check('individual_entropy_can_rise_while_mean_falls',Hs[0]<Hs[1]<Hs[2] and Hs[2]==Hs[3] and mean_ok,{'individual_branch15':Hs})

hist_ok=all(r['past_regime_R']==0 and r['past_Y']==0 for r in historical)
future_risks=[sum((Q(r[k]) for r in future),Q(0))/8 for k in ('historical_zero_brier','conditional_model_brier')]
future_ok=all(r['historical_frequency_one']=='0' and Q(r['conditional_model_probability_one'])==Q(1,8) and r['later_outcome']==int(r['world_id']==15) and Q(r['historical_zero_brier'])==int(r['world_id']==15) and Q(r['conditional_model_brier'])==(Q(1,8)-int(r['world_id']==15))**2 for r in future)
check('historical_frequency_and_future_model_separated',hist_ok and future_ok and future_risks==[Q(1,8),Q(7,64)],{'future_mean_losses':[str(x) for x in future_risks]})
intervention_ok=all(r['action_epoch']==3 and r['target_epoch']==4 and r['interventional_outcome']==0 and r['interventional_prediction_Y']==0 and r['natural_outcome']==int(r['world_id']==15) and r['natural_A']==int(bool(MASKS['A']&(1<<r['world_id']))) and r['empirical_cost'] is None for r in interventions)
check('16_separate_structural_interventions',intervention_ok)

predict_node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='predict')
predict_args=[a.arg for a in predict_node.args.args]
predict_names={n.id for n in ast.walk(predict_node) if isinstance(n,ast.Name)}
forbidden={'world_id','w','observed_Y','outcome_lookup','outcomes'}
dataclasses={n.name:any(isinstance(d,ast.Call) and isinstance(d.func,ast.Name) and d.func.id=='dataclass' and any(k.arg=='frozen' and isinstance(k.value,ast.Constant) and k.value.value is True for k in d.keywords) for d in n.decorator_list) for n in tree.body if isinstance(n,ast.ClassDef)}
check('static_prediction_interface_and_normal_use_freezing',predict_args==['s','mode'] and not(predict_names&forbidden) and all(dataclasses.get(n) for n in ('Observation','Snapshot','Forecast')),{'arguments':predict_args,'forbidden_names_found':sorted(predict_names&forbidden),'dataclasses_frozen':dataclasses,'scope':'Static inspection plus complete output reconstruction; not an adversarial tamper-proof or real-time preregistration guarantee.'})

csv_pairs=[]
for jp in sorted((PRODUCER/'results').glob('*.jsonl')):
    rows=[json.loads(line) for line in jp.read_text().splitlines()]
    with jp.with_suffix('.csv').open(newline='') as f: cr=list(csv.DictReader(f))
    ok=len(rows)==len(cr)
    for a,b in zip(rows,cr):
        if set(a)!=set(b):ok=False;continue
        for key,v in a.items():
            actual=b[key]
            if isinstance(v,(dict,list)):
                ok &= json.loads(actual)==v
            else:ok &= actual==('' if v is None else str(v))
    csv_pairs.append({'name':jp.stem,'rows':len(rows),'equivalent':bool(ok)})
check('all10_CSV_JSONL_pairs',len(csv_pairs)==10 and all(r['equivalent'] for r in csv_pairs),csv_pairs)

# Two genuine counterexamples to extrapolating beyond the declared assumptions.
# All three structural laws reproduce every supplied R=0 historical record.
law_rows = [{'world_id':j,'R':int(bool(j&8)),'Y_always_zero':0,'Y_declared_model':int(j==15),'Y_equals_R':int(bool(j&8))} for j in range(16)]
counterexamples={
 'historical_nonidentification':{
   'past_regime':'R=0, all eight P,Q,E combinations, all Y=0',
   'same_history_under_three_laws':all(r['Y_always_zero']==r['Y_declared_model']==r['Y_equals_R']==0 for r in law_rows if r['R']==0),
   'all_model_comparisons':law_rows,
   'laws':[{'law':'Y=0','P_one_given_R1':'0'},{'law':'Y=R*P*Q*E','P_one_given_R1':'1/8'},{'law':'Y=R','P_one_given_R1':'1'}],
   'meaning':'Past zero frequency alone cannot identify which future structural law holds.'},
 'same_possibility_support_different_positive_prior':{
   'uniform_prior_P_Y1':'1/16',
   'alternative_positive_weights':'weight9 on world15; weight1 on each other world; total24',
   'alternative_P_Y1':'3/8',
   'uniform_prior_P_Y1_given_R1':'1/8',
   'alternative_P_Y1_given_R1':'9/16',
   'support_in_both_models':[0,1],
   'meaning':'Positive weights preserve all model possibilities while changing their probabilities; the synthetic uniform prior is an explicit choice.'}
}
check('counterexamples_recomputed',Q(9,24)==Q(3,8) and Q(9,9+7)==Q(9,16) and counterexamples['historical_nonidentification']['same_history_under_three_laws'] and [Q(sum(r[k] for r in law_rows if r['R']==1),8) for k in ('Y_always_zero','Y_declared_model','Y_equals_R')]==[Q(0),Q(1,8),Q(1)])
check('producer_hash_unchanged_after_review',hashlib.sha256((PRODUCER/'temporal_forecasts.py').read_bytes()).hexdigest()==EXPECTED_SHA)

for filename,rows in [('reconstructed_forecasts_all.jsonl',reconstructed),('recomputed_scores_all.jsonl',own_scores)]:
    (ROOT/filename).write_text(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in rows))
(ROOT/'counterexamples.json').write_text(json.dumps(counterexamples,ensure_ascii=False,indent=2)+'\n')
result={'producer_sha256':producer_sha,'producer_imported_or_executed':False,'method':'Bitset intersection with explicit masks; rational counts and losses; exact file comparisons; static source inspection.','checks_passed':sum(c['passed'] for c in checks),'checks_total':len(checks),'checks':checks,'errors':errors,'counts':{'forecasts':len(forecasts),'candidate_rows':len(candidates),'scores':len(scores),'unscored':len(unscored),'outcomes':len(outcomes),'historical':len(historical),'interventions':len(interventions)},'recomputed_aggregates':own_aggregates,'individual_branch15':branch15,'counterexamples':counterexamples,'limitations':['No external physical validation.','E is a variable with delayed availability in a fixed finite world; no external ontological novelty is proved.','Frozen dataclasses and saved hashes are ordinary program invariants, not an external trusted timestamp.','Information not present in the declared world can make all declared candidates inadequate.']}
(ROOT/'INDEPENDENT_RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':result['checks_passed'],'total':result['checks_total'],'errors':errors},ensure_ascii=False))
