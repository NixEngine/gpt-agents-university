"""Finite exact enumeration and producer checks; no Monte Carlo or hardware."""
from dataclasses import FrozenInstanceError, replace
from fractions import Fraction as F
from pathlib import Path
import csv
import json
import shutil
import traceback
from information_acquisition import *

HERE=Path(__file__).resolve().parent
CHECKS=[];REJECTIONS=[];SOLUTIONS={};PROTOCOLS=[]
BASE=Scenario('central',F(1,2),F(9,10),1,1,F(1,1000))
SCENARIOS=(BASE,
 replace(BASE,scenario_id='half_on_time',on_time_theta_low=F(1,2),on_time_theta_high=F(1,2)),
 replace(BASE,scenario_id='none_on_time',on_time_theta_low=0,on_time_theta_high=0),
 replace(BASE,scenario_id='perfect_signal',signal_accuracy=1,acquisition_cost=0),
 replace(BASE,scenario_id='uninformative_signal',signal_accuracy=F(1,2)),
 replace(BASE,scenario_id='cost_exceeds_benefit',acquisition_cost=F(1,250)),
 replace(BASE,scenario_id='prior_low',p_theta_high=F(1,10)),
 replace(BASE,scenario_id='prior_high',p_theta_high=F(9,10)),
 replace(BASE,scenario_id='prior_tie',p_theta_high=F(1,4),signal_accuracy=F(1,2),acquisition_cost=0),
 replace(BASE,scenario_id='cost_tie',acquisition_cost=F(3,1000)),
 replace(BASE,scenario_id='dependent_arrival',on_time_theta_low=F(1,5),on_time_theta_high=F(9,10)),
 replace(BASE,scenario_id='dependent_arrival_extreme',on_time_theta_low=0,on_time_theta_high=1),
 replace(BASE,scenario_id='prior_zero',p_theta_high=0,acquisition_cost=0),
 replace(BASE,scenario_id='prior_one',p_theta_high=1,acquisition_cost=0))


def check(name,condition,details=None):
    CHECKS.append({'name':name,'passed':bool(condition),'details':wire(details)})
    if not condition:raise AssertionError(name)


def reject(name,operation,inputs=None):
    try:operation()
    except (ContractError,FrozenInstanceError) as e:
        REJECTIONS.append({'case':name,'status':'rejected','error_type':type(e).__name__,
            'message':str(e),'inputs':wire(inputs)})
        return True
    REJECTIONS.append({'case':name,'status':'unexpectedly_accepted','inputs':wire(inputs)})
    return False


def csv_file(name,rows):
    if not rows:return
    with (HERE/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader()
        for row in rows:writer.writerow({k:wire(v) for k,v in row.items()})


def main():
    for scenario in SCENARIOS:
        solution=solve(scenario);SOLUTIONS[scenario.scenario_id]=solution
        policies=[('selected',solution['selected']['policy'].policy_id)]
        if solution['best_buy']['policy'].policy_id!=policies[0][1]:
            policies.append(('counterfactual_best_purchase',solution['best_buy']['policy'].policy_id))
        for role,policy_id in policies:
            commitment=prepare(solution,policy_id)
            runs=trajectories(solution,commitment)
            PROTOCOLS.append({'scenario_id':scenario.scenario_id,'role':role,
                'commitment':commitment,'commitment_sha256':digest(commitment),'trajectories':runs})
    check('all_joint_cells_preserved_and_normalized',all(len(s['joint'])==8 and
        sum((r['joint_mass'] for r in s['joint']),F(0))==1 and
        all(r['joint_mass']>=0 for r in s['joint']) for s in SOLUTIONS.values()))
    check('eight_complete_purchase_maps_plus_two_baselines',len(POLICIES)==10 and
        len({(p.action_H,p.action_L,p.action_timeout) for p in POLICIES if p.purchase})==8 and
        all(len(s['evaluations'])==10 for s in SOLUTIONS.values()))
    central=SOLUTIONS['central']
    check('central_expected_loss',central['baseline']['raw_error_risk']==F(9,100) and
        central['best_buy']['raw_error_risk']==F(87,1000) and
        central['selected']['expected_total_loss']==F(88,1000) and
        central['selected_net_gain']==F(1,500),
        {k:central[k] for k in ('buy_gross_gain','buy_net_gain','selected_net_gain')})
    half=SOLUTIONS['half_on_time'];none=SOLUTIONS['none_on_time']
    check('deadline_and_paid_late_cost',half['best_buy']['raw_error_risk']==F(177,2000) and
        half['best_buy']['expected_total_loss']==F(179,2000) and
        none['best_buy']['raw_error_risk']==F(9,100) and none['best_buy']['expected_acquisition_cost']==F(1,1000)
        and none['best_buy']['expected_total_loss']==F(91,1000) and
        none['selected']['policy'].policy_id=='no_buy_M')
    check('cost_paid_in_every_purchase_world_even_zero_mass',all(
        r['cost_paid']==s['scenario'].acquisition_cost for s in SOLUTIONS.values()
        for e in s['evaluations'] if e['policy'].purchase for r in e['terms']))
    perfect=SOLUTIONS['perfect_signal']
    check('perfect_information_bound_at_declared_prior',perfect['best_buy']['raw_error_risk']==F(17,200) and
        perfect['buy_gross_gain']==F(1,200) and
        all(s['buy_gross_gain']<=s['perfect_information_maximum_gross_gain'] and s['buy_gross_gain']>=0
            for s in SOLUTIONS.values()))
    check('uninformative_and_excess_cost_no_purchase',all(not SOLUTIONS[k]['selected']['policy'].purchase
        for k in ('uninformative_signal','cost_exceeds_benefit')) and
        SOLUTIONS['uninformative_signal']['buy_gross_gain']==0)
    check('prior_changes_acquisition_value',SOLUTIONS['prior_low']['selected']['expected_total_loss']==F(62,625)
        and SOLUTIONS['prior_low']['baseline']['policy'].policy_id=='no_buy_A' and
        SOLUTIONS['prior_high']['selected']['expected_total_loss']==F(37,500) and
        not SOLUTIONS['prior_high']['selected']['policy'].purchase)
    check('tie_break_declared_and_deterministic',SOLUTIONS['prior_tie']['selected']['policy'].policy_id=='no_buy_A'
        and SOLUTIONS['cost_tie']['selected']['policy'].policy_id=='no_buy_M' and
        central['best_buy']['policy'].action_timeout=='A' and
        all(s['tie_break']==TIE_BREAK for s in SOLUTIONS.values()))
    dep=SOLUTIONS['dependent_arrival'];dep_n=next(r for r in dep['posteriors'] if r['history']=='timeout')
    check('timeout_can_be_informative_under_declared_arrival_law',dep_n['mass']==F(9,20) and
        dep_n['posterior_theta_high']==F(1,9) and dep['best_buy']['policy'].action_timeout=='A' and
        dep['best_buy']['raw_error_risk']==F(7,80) and dep['best_buy']['expected_total_loss']==F(177,2000) and
        dep['prior_fallback_buy']['raw_error_risk']==F(9,100) and
        dep['prior_fallback_buy']['expected_total_loss']==F(91,1000),dep_n)
    extreme=SOLUTIONS['dependent_arrival_extreme']
    check('availability_can_reveal_state_in_extreme_model',extreme['best_buy']['raw_error_risk']==F(17,200)
        and extreme['best_buy']['expected_total_loss']==F(43,500) and
        tuple(extreme['best_buy']['policy'].__dict__[k] for k in ('action_H','action_L','action_timeout'))==('M','M','A'))
    costs_ok=True
    for s in SOLUTIONS.values():
        for e in s['evaluations']:
            posterior_risk=F(0)
            if e['policy'].purchase:
                for h in s['posteriors']:
                    if h['reachable']:
                        posterior_risk+=h['mass']*h['conditional_risks'][e['policy'].at(h['history'])]
            else:
                posterior_risk=(1-s['scenario'].p_theta_high)*raw_risk(e['policy'].action_timeout,0)+s['scenario'].p_theta_high*raw_risk(e['policy'].action_timeout,1)
            costs_ok &= posterior_risk==e['raw_error_risk']
    check('joint_enumeration_matches_admitted_history_conditioning',costs_ok)
    frozen=prepare(half)
    timeout=action_at_deadline(half,frozen,None)
    initial_hash=digest(timeout);initial_text=canonical(timeout)
    later=review_late_signal(half,frozen,timeout,SignalReceipt('L',110))
    check('late_signal_review_preserves_action',timeout.selected_action=='M' and
        later.posterior_theta_high==F(1,10) and later.suggested_action_only_for_new_preparation=='A' and
        digest(timeout)==initial_hash and canonical(timeout)==initial_text and
        later.original_action_preserved is timeout and not later.changes_original_action)
    malformed_payload=json.loads(frozen.payload_json)
    malformed_payload['objective']='undeclared_other_objective'
    consistency_cases=[
        ('changed_policy_keeps_old_payload',lambda:action_at_deadline(half,replace(frozen,policy=POLICIES[2]))),
        ('changed_objective_in_payload',lambda:action_at_deadline(half,replace(frozen,payload_json=canonical(malformed_payload)))),
        ('changed_action_in_review',lambda:review_late_signal(half,frozen,replace(timeout,selected_action='A'),SignalReceipt('L',110))),
        ('changed_paid_cost_in_review',lambda:review_late_signal(half,frozen,replace(timeout,paid_at_request=F(0)),SignalReceipt('L',110)))]
    check('commitment_and_reviewed_action_are_internally_consistent',all(reject(n,fn) for n,fn in consistency_cases))
    check('all_late_protocol_actions_use_timeout',all(
        r['action'].available_history=='timeout' and r['action'].selected_action==p['commitment'].policy.action_timeout
        for p in PROTOCOLS if p['commitment'].policy.purchase for r in p['trajectories']
        if r['potential_arrival_class']=='late'))
    old=central['best_buy']['policy']
    rlist=[('late_receipt_before_deadline_action',lambda:action_at_deadline(half,frozen,SignalReceipt('L',110))),
        ('review_before_late_receipt',lambda:review_late_signal(half,frozen,timeout,SignalReceipt('L',110),109)),
        ('nonlate_receipt_as_late_review',lambda:review_late_signal(half,frozen,timeout,SignalReceipt('L',90))),
        ('unbought_signal',lambda:action_at_deadline(none,prepare(none),SignalReceipt('H',90))),
        ('wrong_scenario_commitment',lambda:action_at_deadline(central,frozen)),
        ('frozen_action_mutation',lambda:setattr(timeout,'selected_action','A')),
        ('frozen_commitment_mutation',lambda:setattr(frozen,'policy',old)),
        ('frozen_review_mutation',lambda:setattr(later,'changes_original_action',True)),
        ('bool_prior',lambda:replace(BASE,p_theta_high=True)),
        ('float_rho',lambda:replace(BASE,on_time_theta_high=.5)),
        ('nan_alpha',lambda:replace(BASE,signal_accuracy=float('nan'))),
        ('negative_cost',lambda:replace(BASE,acquisition_cost=-1)),
        ('rho_outside_unit_interval',lambda:replace(BASE,on_time_theta_low=2)),
        ('late_time_not_late',lambda:replace(BASE,late_tick=100)),
        ('boolean_receipt_time',lambda:SignalReceipt('H',True))]
    check('temporal_identity_immutability_numeric_rejections',all(reject(n,fn) for n,fn in rlist))
    check('zero_mass_histories_have_no_invented_posterior',all(
        (h['posterior_theta_high'] is None and h['conditional_risks'] is None) if h['mass']==0 else h['posterior_theta_high'] is not None
        for s in SOLUTIONS.values() for h in s['posteriors']))
    check('no_external_authority',all(not r['action'].external_action_performed and
        (r['late_review'] is None or not r['late_review'].authorizes_external_action)
        for p in PROTOCOLS for r in p['trajectories']))


def export(failed=False):
    joint=[];post=[];policies=[];terms=[];summary=[]
    for name,s in SOLUTIONS.items():
        joint.extend({'scenario_id':name,**r} for r in s['joint'])
        for h in s['posteriors']:
            post.append({'scenario_id':name,'history':h['history'],'mass':h['mass'],
                'posterior_theta_high':h['posterior_theta_high'],'risk_A':None if h['conditional_risks'] is None else h['conditional_risks']['A'],
                'risk_M':None if h['conditional_risks'] is None else h['conditional_risks']['M'],
                'best_action':h['best_action_A_on_tie'],'reachable':h['reachable']})
        for e in s['evaluations']:
            p=e['policy']
            policies.append({'scenario_id':name,'policy_id':p.policy_id,'purchase':p.purchase,'action_H':p.action_H,
                'action_L':p.action_L,'action_timeout':p.action_timeout,'tie_rank':p.tie_rank,
                'raw_error_risk':e['raw_error_risk'],'expected_cost':e['expected_acquisition_cost'],
                'expected_total_loss':e['expected_total_loss'],'selected':p.policy_id==s['selected']['policy'].policy_id})
            terms.extend({'scenario_id':name,**r} for r in e['terms'])
        summary.append({'scenario_id':name,'prior_p':s['scenario'].p_theta_high,'alpha':s['scenario'].signal_accuracy,
            'rho_theta_low':s['scenario'].on_time_theta_low,'rho_theta_high':s['scenario'].on_time_theta_high,
            'cost':s['scenario'].acquisition_cost,'baseline':s['baseline']['policy'].policy_id,
            'baseline_risk':s['baseline']['raw_error_risk'],'best_buy':s['best_buy']['policy'].policy_id,
            'buy_raw_risk':s['best_buy']['raw_error_risk'],'buy_total_loss':s['best_buy']['expected_total_loss'],
            'selected':s['selected']['policy'].policy_id,'selected_total_loss':s['selected']['expected_total_loss'],
            'selected_gain':s['selected_net_gain'],'perfect_information_gross_bound':s['perfect_information_maximum_gross_gain'],
            'prior_fallback_buy':s['prior_fallback_buy']['policy'].policy_id,
            'prior_fallback_total_loss':s['prior_fallback_buy']['expected_total_loss']})
    for name,data in [('JOINT_ALL_CELLS.csv',joint),('POSTERIORS.csv',post),('ALL_POLICIES.csv',policies),
                      ('ALL_RISK_TERMS.csv',terms),('SCENARIO_SUMMARY.csv',summary)]:csv_file(name,data)
    (HERE/'SCENARIOS.json').write_text(json.dumps(wire(SCENARIOS),ensure_ascii=False,indent=2)+'\n')
    (HERE/'FULL_RESULTS.json').write_text(json.dumps(wire(SOLUTIONS),ensure_ascii=False,indent=2)+'\n')
    (HERE/'PROTOCOL_RUNS.jsonl').write_text(''.join(canonical(r)+'\n' for r in PROTOCOLS))
    (HERE/'REJECTIONS.jsonl').write_text(''.join(canonical(r)+'\n' for r in REJECTIONS))
    counts={'scenarios':len(SOLUTIONS),'joint_cells':len(joint),'posterior_histories':len(post),
        'policy_evaluations':len(policies),'risk_terms':len(terms),'protocol_commitments':len(PROTOCOLS),
        'protocol_trajectories':sum(len(p['trajectories']) for p in PROTOCOLS),
        'groups_passed':sum(x['passed'] for x in CHECKS),'groups_total':len(CHECKS),
        'rejected_attempts':len(REJECTIONS),'failed':failed}
    (HERE/'PRODUCER_CHECKS.json').write_text(json.dumps(wire({'counts':counts,'checks':CHECKS}),ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(counts,indent=2))


if __name__=='__main__':
    try:main()
    except Exception:
        p=HERE/'producer_failure';p.mkdir(exist_ok=True)
        (p/'traceback.txt').write_text(traceback.format_exc())
        for n in ('information_acquisition.py','run_study.py'):shutil.copy2(HERE/n,p/n)
        export(True)
        for f in HERE.iterdir():
            if f.is_file() and f.suffix in ('.json','.jsonl','.csv'):shutil.copy2(f,p/f.name)
        raise
    else:export()
