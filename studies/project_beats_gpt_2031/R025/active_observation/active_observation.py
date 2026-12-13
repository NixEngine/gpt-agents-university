#!/usr/bin/env python3
"""Exact synthetic active-observation choices; no physical calibration."""
from pathlib import Path
from itertools import product
from collections import Counter,defaultdict
import json,csv,math,hashlib

HERE=Path(__file__).resolve().parent; OUT=HERE/'results'
WORLD=tuple(product((0,1),repeat=4)); IDS={x:i for i,x in enumerate(WORLD)}
ACTIONS=[
 dict(id='no_observation',channels=(),cost=0,delay=0,perturbation=0,cause='none'),
 dict(id='repeat_a',channels=(0,),cost=1,delay=0,perturbation=0,cause='none'),
 dict(id='observe_b',channels=(1,),cost=2,delay=0,perturbation=0,cause='none'),
 dict(id='observe_c',channels=(2,),cost=2,delay=0,perturbation=0,cause='none'),
 dict(id='observe_d',channels=(3,),cost=2,delay=0,perturbation=0,cause='none'),
 dict(id='observe_bc',channels=(1,2),cost=3,delay=0,perturbation=0,cause='none'),
 dict(id='late_b',channels=(1,),cost=1,delay=1,perturbation=0,cause='known_time_evolution'),
 dict(id='perturb_b',channels=(1,),cost=1,delay=0,perturbation=1,cause='known_intervention'),
]
POLICIES=[
 dict(id='global_budget3',target='state',budget=3,max_delay=0,max_perturbation=1,penalty=0),
 dict(id='global_budget2_freepert',target='state',budget=2,max_delay=0,max_perturbation=1,penalty=0),
 dict(id='global_budget2_nopert',target='state',budget=2,max_delay=0,max_perturbation=0,penalty=0),
 dict(id='global_budget2_penalty2',target='state',budget=2,max_delay=0,max_perturbation=1,penalty=2),
 dict(id='task_b_instant',target='b',budget=2,max_delay=0,max_perturbation=1,penalty=2),
 dict(id='task_d_instant',target='d',budget=2,max_delay=0,max_perturbation=1,penalty=2),
 dict(id='task_b_delay_allowed',target='b',budget=2,max_delay=1,max_perturbation=1,penalty=2),
 dict(id='no_budget',target='state',budget=0,max_delay=0,max_perturbation=1,penalty=0),
 dict(id='budget1_forbidpert',target='state',budget=1,max_delay=0,max_perturbation=0,penalty=0),
 dict(id='task_b_budget1_penalty2',target='b',budget=1,max_delay=0,max_perturbation=1,penalty=2),
]
CHECKS=[]

def after(x,action):
    return (x[0],x[1]^1,x[2],x[3]) if action['cause']!='none' else x

def observe(x,action):
    return tuple(x[j] for j in action['channels'])

def entropy(values):
    counts=Counter(values);n=sum(counts.values())
    return -sum(c/n*math.log2(c/n) for c in counts.values())

def target(x,name):
    return x if name=='state' else x[1] if name=='b' else x[3]

def check(name,actual,expected):
    CHECKS.append(dict(name=name,actual=actual,expected=expected,passed=actual==expected))

def dump(name,rows):
    (OUT/(name+'.jsonl')).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows))
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
        for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,tuple,list)) else v for k,v in r.items()})

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    observations=[];inferences=[];candidate_rows=[];gains=[];evaluations=[];decisions=[]
    for action in ACTIONS:
        for sid,x in enumerate(WORLD):
            post=after(x,action);y=observe(post,action)
            observations.append(dict(action=action['id'],state_before_id=sid,state_before=x,
                                     prior_a=x[0],state_after_id=IDS[post],state_after=post,
                                     observation=y,acquisition_epoch=action['delay'],
                                     acquisition_stage='after_action',cause=action['cause'],
                                     cost=action['cost'],changed_bits=sum(a!=b for a,b in zip(x,post)),
                                     attributed_intervention_bits=action['perturbation']))
            for mode in ('correct_before','ignore_change_before','correct_after'):
                candidates=set()
                for j,z in enumerate(WORLD):
                    transformed=after(z,action)
                    prediction=observe(z if mode=='ignore_change_before' else transformed,action)
                    prior_ok=z[0]==x[0]; observation_ok=prediction==y
                    compatible=prior_ok and observation_ok
                    proposed=transformed if mode=='correct_after' else z
                    if compatible:candidates.add(IDS[proposed])
                    candidate_rows.append(dict(action=action['id'],state_before_id=sid,mode=mode,
                                               hypothesized_before_id=j,prior_matches=prior_ok,
                                               predicted_observation=prediction,observation_matches=observation_ok,
                                               compatible=compatible,proposed_target_id=IDS[proposed]))
                actual_target=post if mode=='correct_after' else x
                inferences.append(dict(action=action['id'],state_before_id=sid,mode=mode,
                                       target_stage='after_action' if mode=='correct_after' else 'before_action',
                                       true_target_id=IDS[actual_target],candidate_ids=sorted(candidates),
                                       candidate_count=len(candidates),truth_retained=IDS[actual_target] in candidates))
        for prior_a in (0,1):
            xs=[x for x in WORLD if x[0]==prior_a];groups=defaultdict(list)
            for x in xs:groups[observe(after(x,action),action)].append(x)
            for task in ('state','b','d'):
                h0=entropy([target(x,task) for x in xs])
                hp=sum(len(group)/len(xs)*entropy([target(x,task) for x in group]) for group in groups.values())
                gains.append(dict(action=action['id'],prior_a=prior_a,target=task,
                                  prior_candidates=len(xs),observation_classes=len(groups),
                                  candidate_counts=sorted({len(g) for g in groups.values()}),
                                  prior_entropy_bits=h0,expected_posterior_entropy_bits=hp,
                                  expected_gain_bits=h0-hp,distribution='uniform over eight states with prior a'))
    gain_lookup={(r['action'],r['prior_a'],r['target']):r['expected_gain_bits'] for r in gains}
    for policy in POLICIES:
        for prior_a in (0,1):
            choices=[]
            for action in ACTIONS:
                reasons=[]
                if action['cost']>policy['budget']:reasons.append('cost_exceeds_budget')
                if action['delay']>policy['max_delay']:reasons.append('delay_exceeds_deadline')
                if action['perturbation']>policy['max_perturbation']:reasons.append('perturbation_exceeds_cap')
                gain=gain_lookup[action['id'],prior_a,policy['target']]
                score=gain-policy['penalty']*action['perturbation']
                row=dict(policy=policy['id'],prior_a=prior_a,target=policy['target'],action=action['id'],
                         information_gain_bits=gain,cost=action['cost'],delay=action['delay'],
                         perturbation=action['perturbation'],perturbation_penalty=policy['penalty'],
                         score=score,eligible=not reasons,rejection_reasons=reasons,selected=False)
                evaluations.append(row)
                if not reasons:choices.append(row)
            best=min(choices,key=lambda r:(-r['score'],r['cost'],r['delay'],r['action']))
            best['selected']=True
            decisions.append(dict(policy=policy['id'],prior_a=prior_a,target=policy['target'],
                                  selected_action=best['action'],score=best['score'],gain_bits=best['information_gain_bits'],
                                  cost=best['cost'],delay=best['delay'],perturbation=best['perturbation']))
    expected_choices={'global_budget3':'observe_bc','global_budget2_freepert':'perturb_b',
                      'global_budget2_nopert':'observe_b','global_budget2_penalty2':'observe_b',
                      'task_b_instant':'observe_b','task_d_instant':'observe_d',
                      'task_b_delay_allowed':'late_b','no_budget':'no_observation',
                      'budget1_forbidpert':'no_observation','task_b_budget1_penalty2':'no_observation'}
    for policy,winner in expected_choices.items():
        check(policy+'_choice',[r['selected_action'] for r in decisions if r['policy']==policy],[winner,winner])
    expected_global={'no_observation':0,'repeat_a':0,'observe_b':1,'observe_c':1,'observe_d':1,'observe_bc':2,'late_b':1,'perturb_b':1}
    check('all_global_gains',[(r['action'],r['prior_a'],r['expected_gain_bits']) for r in gains if r['target']=='state'],
          [(a['id'],prior,expected_global[a['id']]) for a in ACTIONS for prior in (0,1)])
    check('task_changes_utility_equal_global_gain',
          [gain_lookup['observe_b',0,'b'],gain_lookup['observe_d',0,'b'],gain_lookup['observe_b',0,'d'],gain_lookup['observe_d',0,'d']],[1,0,0,1])
    check('correct_inference_keeps_truth',all(r['truth_retained'] for r in inferences if r['mode']!='ignore_change_before'),True)
    check('ignoring_time_or_intervention_excludes_before_truth',
          sum(r['truth_retained'] for r in inferences if r['mode']=='ignore_change_before' and r['action'] in ('late_b','perturb_b')),0)
    check('no_change_naive_inference_keeps_truth',all(r['truth_retained'] for r in inferences if r['mode']=='ignore_change_before' and r['action'] not in ('late_b','perturb_b')),True)
    check('complete_denominators',[len(observations),len(inferences),len(candidate_rows),len(gains),len(evaluations),len(decisions)],[128,384,6144,48,160,20])
    check('eight_prior_candidates',all(r['prior_candidates']==8 for r in gains),True)
    check('one_selected_per_policy_and_prior',dict(Counter((r['policy'],r['prior_a']) for r in evaluations if r['selected'])),{(p['id'],a):1 for p in POLICIES for a in (0,1)})
    # Convert tuple-keyed check dictionaries to a serializable stable list.
    for c in CHECKS:
        for k in ('actual','expected'):
            if isinstance(c[k],dict) and any(isinstance(x,tuple) for x in c[k]):c[k]=[[list(t),v] for t,v in sorted(c[k].items())]
    for name,rows in [('observations_all',observations),('inferences_all',inferences),
                      ('candidate_checks_all_including_rejected',candidate_rows),('information_gains_all',gains),
                      ('policy_evaluations_all_including_ineligible',evaluations),('policy_decisions_all',decisions)]:dump(name,rows)
    result=dict(round='R025',kind='finite_active_observation',physical_experiment=False,empirical_parameters=False,
                uniform_distribution_declared=True,target_default='before_action_at_epoch0',
                actions=ACTIONS,policies=POLICIES,tie_break=['maximum score','minimum cost','minimum delay','lexicographic action ID'],
                counts=dict(observations=len(observations),inferences=len(inferences),candidate_checks=len(candidate_rows),
                            gain_rows=len(gains),policy_evaluations=len(evaluations),decisions=len(decisions)),
                checks=CHECKS,checks_passed=sum(r['passed'] for r in CHECKS),checks_total=len(CHECKS),
                code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                requirements_sha256=hashlib.sha256((HERE/'REQUIREMENTS.md').read_bytes()).hexdigest(),
                limitations=['Synthetic arbitrary costs and utility tradeoffs','Known reversible transformations and exact references',
                             'No calibration learning, observation noise, variable sensor availability or hardware actuation',
                             'Entropy concerns the declared pre-action variables; does not rank subjective experience'])
    (OUT/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('counts','checks_passed','checks_total','code_sha256')}))
    assert all(r['passed'] for r in CHECKS),'Preserved complete outputs; inspect failures.'

if __name__=='__main__':main()
