#!/usr/bin/env python3
"""Exact finite examples; no animal model, network or physical actuation."""
from pathlib import Path
from itertools import product
from collections import defaultdict, Counter
from fractions import Fraction as F
import csv, hashlib, json, math

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
WORLD = list(product((0, 1), repeat=4))
CHECKS = []

def check(name, value, expected):
    CHECKS.append(dict(name=name, actual=value, expected=expected, passed=value == expected))

def entropy(counts):
    n = sum(counts)
    return -sum((c/n)*math.log2(c/n) for c in counts if c)

def partition(functions):
    groups = defaultdict(list)
    for i, x in enumerate(WORLD):
        groups[tuple(f(x) for f in functions)].append(i)
    return groups

def conditional_entropy(groups, target=lambda x: x):
    return sum(len(ids)/len(WORLD)*entropy(Counter(target(WORLD[i]) for i in ids).values())
               for ids in groups.values())

def dump_rows(name, rows):
    (OUT/(name+'.jsonl')).write_text(''.join(json.dumps(r, ensure_ascii=False, sort_keys=True)+'\n' for r in rows))
    with (OUT/(name+'.csv')).open('w', newline='') as f:
        writer=csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader()
        for r in rows:
            writer.writerow({k:json.dumps(v, ensure_ascii=False) if isinstance(v,(list,dict,tuple)) else v for k,v in r.items()})

def finite_observations():
    a,b,c,d=(lambda x:x[0]),(lambda x:x[1]),(lambda x:x[2]),(lambda x:x[3])
    cases = {
        'none':[], 'A':[a], 'A_clone':[a,a], 'A_recoded':[a,lambda x:1-x[0]],
        'A_B':[a,b], 'A_B_derived':[a,b,lambda x:x[0]^x[1]],
        'A_B_C':[a,b,c], 'A_B_C_D':[a,b,c,d],
        'one_sensor_three_settings_stationary':[lambda x:x[0],lambda x:x[1],lambda x:x[2]]}
    summaries=[]; raw=[]; sets={}
    for name, functions in cases.items():
        groups=partition(functions); residual=conditional_entropy(groups)
        summaries.append(dict(case=name, observation_classes=len(groups), prior_entropy_bits=4,
                              residual_entropy_bits=residual, information_bits=4-residual,
                              candidates_per_class=sorted({len(ids) for ids in groups.values()})))
        sets[name]={i:set(ids) for ids in groups.values() for i in ids}
        for obs, ids in groups.items():
            for i in ids:raw.append(dict(case=name, state_id=i, state=list(WORLD[i]), observation=list(obs), compatible_state_ids=ids, truth_retained=i in ids))
    expected={'none':0,'A':1,'A_clone':1,'A_recoded':1,'A_B':2,'A_B_derived':2,'A_B_C':3,'A_B_C_D':4,'one_sensor_three_settings_stationary':3}
    check('all_partition_information_values', {s['case']:s['information_bits'] for s in summaries}, expected)
    check('clone_and_recoding_preserve_equivalence_classes', sets['A']==sets['A_clone']==sets['A_recoded'],True)
    check('additional_derived_channel_is_redundant',sets['A_B']==sets['A_B_derived'],True)
    check('joint_observations_refine_classes',all(sets['A_B_C'][i]<=sets['A_B'][i]<=sets['A'][i] for i in range(16)),True)
    check('active_observer_equals_joint_under_stationarity',sets['A_B_C']==sets['one_sensor_three_settings_stationary'],True)
    check('latent_bit_remains_unresolved',all(len(v)==2 for v in sets['A_B_C'].values()),True)
    target=lambda x:x[0]^x[1]
    xor=[]
    for name,functions in [('A',[a]),('B',[b]),('A_B',[a,b])]:
        groups=partition(functions); info=1-conditional_entropy(groups,target)
        xor.append(dict(observers=name,target='a XOR b',information_bits=info))
        for obs,ids in groups.items():
            for i in ids:raw.append(dict(case='XOR_'+name,state_id=i,state=list(WORLD[i]),observation=list(obs),compatible_state_ids=ids,truth_retained=i in ids))
    check('xor_synergy', [v['information_bits'] for v in xor],[0,0,1])
    dump_rows('finite_observations_all',raw)
    return summaries,xor,len(raw)

def noise_models():
    cases=[('homogeneous_independent',[F(1,10)]*3,False),
           ('homogeneous_shared_error',[F(1,10)]*3,True),
           ('unequal_channels_independent',[F(1,10),F(4,10),F(4,10)],False)]
    raw=[]; summaries=[]
    for name, rates, shared in cases:
        rows=[]; posterior=defaultdict(lambda:defaultdict(F))
        for truth in (0,1):
            for errors in product((0,1),repeat=3):
                if shared:
                    probability=F(1,2)*(rates[0] if errors==(1,1,1) else 1-rates[0] if errors==(0,0,0) else 0)
                else:
                    probability=F(1,2)
                    for e,p in zip(errors,rates):probability*=p if e else 1-p
                observed=tuple(truth^e for e in errors)
                rows.append((truth,errors,observed,probability));posterior[observed][truth]+=probability
        check(name+'_mass_equals_one',str(sum(r[3] for r in rows)), '1')
        errors_a=F(0); errors_vote=F(0); errors_opt=F(0)
        for truth,errors,observed,prob in rows:
            vote=int(sum(observed)>=2)
            optimum=int(posterior[observed][1]>posterior[observed][0])
            errors_a+=prob*(observed[0]!=truth);errors_vote+=prob*(vote!=truth);errors_opt+=prob*(optimum!=truth)
            raw.append(dict(case=name,truth=truth,error_pattern=list(errors),observations=list(observed),
                            probability_numerator=prob.numerator,probability_denominator=prob.denominator,
                            first_channel_prediction=observed[0],majority_prediction=vote,optimal_prediction=optimum,
                            majority_wrong=vote!=truth,optimal_wrong=optimum!=truth))
        summaries.append(dict(case=name,rates=[str(p) for p in rates],dependence='fully_shared_error' if shared else 'independent_errors',
                              first_channel_error=str(errors_a),majority_error=str(errors_vote),optimal_error=str(errors_opt),
                              majority_error_percent=float(errors_vote*100),optimal_error_percent=float(errors_opt*100)))
        check(name+'_optimal_no_worse_than_first',errors_opt<=errors_a,True)
    check('independent_majority_exact',summaries[0]['majority_error'],'7/250')
    check('shared_error_unchanged',summaries[1]['majority_error'],'1/10')
    check('unweighted_unequal_majority_can_worsen',summaries[2]['majority_error'],'26/125')
    check('known_likelihood_fusion_avoids_worsening',summaries[2]['optimal_error'],'1/10')
    dump_rows('noise_all_weighted_cases',raw)
    return summaries,len(raw)

def references():
    raw=[]; summaries=[]
    for policy in ['correct_transform','wrong_transform','unknown_transform_retained']:
        included=0;sizes=[]
        for i,x in enumerate(WORLD):
            observed_a=x[0];observed_b=1-x[1]
            if policy=='correct_transform':candidates=[j for j,z in enumerate(WORLD) if z[0]==observed_a and 1-z[1]==observed_b]
            elif policy=='wrong_transform':candidates=[j for j,z in enumerate(WORLD) if z[0]==observed_a and z[1]==observed_b]
            else:candidates=[j for j,z in enumerate(WORLD) if z[0]==observed_a and any(z[1]^flip==observed_b for flip in (0,1))]
            included+=i in candidates;sizes.append(len(candidates))
            raw.append(dict(policy=policy,state_id=i,state=list(x),observation_A=observed_a,observation_B_other_reference=observed_b,
                            compatible_state_ids=candidates,truth_retained=i in candidates))
        summaries.append(dict(policy=policy,truth_covered_cases=included,total_cases=16,candidate_counts=sorted(set(sizes))))
    check('reference_truth_coverage',[s['truth_covered_cases'] for s in summaries],[16,0,16])
    check('reference_candidate_counts',[s['candidate_counts'] for s in summaries],[[4],[4],[8]])
    dump_rows('reference_all_cases',raw)
    return summaries,len(raw)

def main():
    OUT.mkdir(exist_ok=True)
    parts,xor,n1=finite_observations(); noise,n2=noise_models();refs,n3=references()
    result=dict(kind='exact_finite_observer_complementarity_examples',physical_experiment=False,
                animal_simulation=False,godel_theorem_proof=False,world_states=16,
                code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                partitions=parts,xor_target=xor,noise_models=noise,reference_models=refs,
                raw_rows=dict(finite_observations=n1,noise_weighted=n2,reference_cases=n3),
                assumptions=['uniform finite known world','explicit observation functions','stationarity for active observation',
                             'declared exact error rates and dependence','known calibration for optimal fusion',
                             'latent bit belongs only to this synthetic model'],
                checks=CHECKS,checks_passed=sum(c['passed'] for c in CHECKS),checks_total=len(CHECKS))
    (OUT/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    assert all(c['passed'] for c in CHECKS)
    print(json.dumps({'checks':len(CHECKS),'passed':result['checks_passed'],'raw_rows':result['raw_rows']}))

if __name__=='__main__': main()
