#!/usr/bin/env python3
"""Read-only mathematical oracles for producer outputs. Does not import producer."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter, defaultdict
import hashlib, json, math

BASE = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
checks = []
def check(name, ok, detail):
    checks.append(dict(name=name, passed=bool(ok), detail=detail))
def rows(name):
    return [json.loads(s) for s in (BASE/'results'/name).read_text().splitlines()]

result = json.loads((BASE/'results/RESULTS.json').read_text())
code_hash = hashlib.sha256((BASE/'observadores.py').read_bytes()).hexdigest()
check('source_identity', code_hash == result['code_sha256'], code_hash)

# Integer state masks provide closed equivalence-class oracles, without invoking
# producer partition or entropy routines. All these coordinates are balanced.
masks = {'none':0, 'A':8, 'A_clone':8, 'A_recoded':8, 'A_B':12,
         'A_B_derived':12, 'A_B_C':14, 'A_B_C_D':15,
         'one_sensor_three_settings_stationary':14, 'XOR_A':8,
         'XOR_B':4, 'XOR_A_B':12}
finite = rows('finite_observations_all.jsonl')
violations = []
for r in finite:
    i = r['state_id']; mask = masks[r['case']]
    expected = [j for j in range(16) if (j & mask) == (i & mask)]
    if r['compatible_state_ids'] != expected or not r['truth_retained']:
        violations.append([r['case'],i])
check('all192_compatible_sets', len(finite)==192 and not violations,
      {'rows':len(finite),'violations':violations})
check('entropy_closed_form', all(
    s['information_bits']==masks[s['case']].bit_count()
    and s['residual_entropy_bits']==4-masks[s['case']].bit_count()
    and s['observation_classes']==2**masks[s['case']].bit_count()
    for s in result['partitions']), 'Balanced coordinate classes: I=log2(number of classes).')
xor_counts=[]
for name in ('XOR_A','XOR_B','XOR_A_B'):
    groups={tuple(r['compatible_state_ids']) for r in finite if r['case']==name}
    counts=[dict(Counter(((j>>3) ^ (j>>2)) & 1 for j in g)) for g in groups]
    xor_counts.append(counts)
check('xor_target_distributions', all(c.get(0)==c.get(1) for group in xor_counts[:2] for c in group)
      and all(len(c)==1 for c in xor_counts[2])
      and [r['information_bits'] for r in result['xor_target']]==[0,0,1], xor_counts)

# Closed weights by count of errors. Shared error has only patterns000/111.
noise=rows('noise_all_weighted_cases.jsonl'); errors=[]; totals=defaultdict(lambda:F(0))
risks=defaultdict(lambda:defaultdict(lambda:F(0)));positive=Counter();zeros=Counter()
patterns=defaultdict(set)
for r in noise:
    name=r['case']; e=r['error_pattern']; k=sum(e); truth=r['truth']
    p=F(r['probability_numerator'],r['probability_denominator'])
    if name=='homogeneous_independent':
        expected=F(9**(3-k),2000)
    elif name=='homogeneous_shared_error':
        expected=F(9,20) if k==0 else F(1,20) if k==3 else F(0)
    else:
        expected=F(9 if e[0]==0 else 1,20)*F(3,5)**(2-e[1]-e[2])*F(2,5)**(e[1]+e[2])
    if p!=expected: errors.append(['weight',name,truth,e])
    obs=r['observations']; vote=int(sum(obs)>=2)
    # With equal10% noise MAP=majority. With10/40/40%, log9>2log1.5
    # makes the first channel decisive. Shared noise only has homogeneous support.
    optimal=obs[0] if name=='unequal_channels_independent' else vote
    if p>0 and r['optimal_prediction']!=optimal: errors.append(['map',name,truth,e])
    if r['majority_prediction']!=vote: errors.append(['majority',name,truth,e])
    if obs!=[truth^v for v in e]: errors.append(['xor_noise',name,truth,e])
    totals[name]+=p;patterns[name].add((truth,*e))
    positive[name]+=p>0;zeros[name]+=p==0
    for key in ('first_channel_prediction','majority_prediction','optimal_prediction'):
        risks[name][key]+=p*(r[key]!=truth)
check('all48_exact_weights_and_predictions',len(noise)==48 and not errors,
      {'rows':len(noise),'violations':errors})
check('noise_mass_and_support',all(v==1 for v in totals.values()) and
      all(len(v)==16 for v in patterns.values()) and sum(zeros.values())==12,
      {'mass':{k:str(v) for k,v in totals.items()},'positive':dict(positive),'zero':dict(zeros)})
p1,p2,p3=F(1,10),F(2,5),F(2,5)
closed_unequal=p1*p2+p1*p3+p2*p3-2*p1*p2*p3
closed_homogeneous=3*F(1,10)**2-2*F(1,10)**3
check('closed_majority_risks',closed_unequal==F(26,125) and closed_homogeneous==F(7,250)
      and risks['unequal_channels_independent']['majority_prediction']==closed_unequal
      and risks['homogeneous_independent']['majority_prediction']==closed_homogeneous,
      {'heterogeneous':str(closed_unequal),'homogeneous':str(closed_homogeneous)})
check('calibrated_optimal_dominance',math.log(9)>2*math.log(F(3,2))
      and risks['unequal_channels_independent']['optimal_prediction']==F(1,10),
      'log odds of first channel exceeds sum of both remaining log odds.')

refs=rows('reference_all_cases.jsonl');bad=[];cover=Counter()
for r in refs:
    i=r['state_id'];policy=r['policy']
    if policy=='correct_transform':expected=[j for j in range(16) if j//4==i//4]
    elif policy=='wrong_transform':expected=[j for j in range(16) if j//4==(i^4)//4]
    else:expected=[j for j in range(16) if j//8==i//8]
    if r['compatible_state_ids']!=expected or r['truth_retained']!=(i in expected):bad.append([policy,i])
    cover[policy]+=i in expected
check('all48_reference_cases',len(refs)==48 and not bad,
      {'coverage':dict(cover),'violations':bad})

counterexamples={
 'nonstationary_active_observer':{
   'worlds_at_t1_t2_t3':[[0,0,0,0],[1,1,0,0],[1,0,1,0]],
   'settings':['a','b','c'],'sequential_result':[0,1,1],
   'abc_simultaneous_at_each_time':[[0,0,0],[1,1,0],[1,0,1]],
   'conclusion':'No instant has observed tuple011; stationarity cannot be dropped.'},
 'wrong_noise_calibration':{
   'true_rates':['1/10','2/5','2/5'],'assumed_rates':['2/5','1/10','2/5'],
   'mistaken_MAP_selects':'second channel','actual_error':'2/5',
   'best_single_error':'1/10','conclusion':'Optimal under wrong model is not optimal under truth.'}}

out=dict(review_kind='independent closed-form and complete artifact audit',
         producer_code_executed=False,producer_checks_unchanged=result['checks_total'],
         audit_groups=len(checks),audit_groups_passed=sum(x['passed'] for x in checks),
         denominators={'world_states':16,'finite_rows':len(finite),'noise_rows':len(noise),
                       'noise_positive':sum(positive.values()),'noise_zero':sum(zeros.values()),'reference_rows':len(refs)},
         checks=checks,risks={k:{j:str(v) for j,v in d.items()} for k,d in risks.items()},
         counterexamples_to_unqualified_claims=counterexamples,
         reviewed_files={str(f.relative_to(BASE)):hashlib.sha256(f.read_bytes()).hexdigest()
                         for f in [BASE/'REQUIREMENTS.md',BASE/'observadores.py',BASE/'results/RESULTS.json',
                                   *[BASE/'results'/n for n in ('finite_observations_all.jsonl','noise_all_weighted_cases.jsonl','reference_all_cases.jsonl')]]})
(HERE/'AUDIT.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
assert all(c['passed'] for c in checks)
print(json.dumps({'groups':len(checks),'passed':out['audit_groups_passed'],'denominators':out['denominators']}))
