#!/usr/bin/env python3
"""Finite forecast experiment with immutable information snapshots and exact scores."""
from dataclasses import dataclass,asdict,FrozenInstanceError
from pathlib import Path
from itertools import product
from fractions import Fraction as F
from collections import defaultdict
import json,csv,math,hashlib

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
WORLDS=tuple(product((0,1),repeat=4));TARGET=4
AVAILABLE={'R':1,'A':2,'E':3}
CHECKS=[]

def precursor(w):return w[1]&w[2]
def outcome(w,intervene_a_zero=False):return w[0]&(0 if intervene_a_zero else precursor(w))&w[3]
def field(w,name):return w[0] if name=='R' else precursor(w) if name=='A' else w[3]
def entropy(p):
    p=float(p)
    return 0.0 if p in (0,1) else -p*math.log2(p)-(1-p)*math.log2(1-p)
def ck(name,actual,expected):CHECKS.append(dict(name=name,actual=actual,expected=expected,passed=actual==expected))

@dataclass(frozen=True)
class Observation:
    name:str
    value:int
    acquired_epoch:int

@dataclass(frozen=True)
class Snapshot:
    issued_epoch:int
    target_epoch:int
    observations:tuple

@dataclass(frozen=True)
class Forecast:
    snapshot_sha256:str
    issued_epoch:int
    target_epoch:int
    mode:str
    possible_outcomes:tuple
    probability_one_numerator:int|None
    probability_one_denominator:int|None
    entropy_bits:float|None
    compatible_world_ids:tuple

def digest(s):return hashlib.sha256(json.dumps(asdict(s),sort_keys=True,separators=(',',':')).encode()).hexdigest()

def predict(s,mode):
    """Only s and declared model are available here, never actual world/outcome."""
    if mode not in ('probabilistic','possibilities_only'):raise ValueError('Unknown mode')
    if not isinstance(s,Snapshot) or type(s.observations) is not tuple:raise ValueError('Snapshot must contain immutable observations')
    if type(s.issued_epoch) is not int or type(s.target_epoch) is not int or not 0<=s.issued_epoch<s.target_epoch==TARGET:
        raise ValueError('Invalid issue/target epochs')
    names=[]
    for o in s.observations:
        if (not isinstance(o,Observation) or o.name not in AVAILABLE or type(o.value) is not int
            or o.value not in (0,1) or type(o.acquired_epoch) is not int
            or o.acquired_epoch!=AVAILABLE[o.name] or o.acquired_epoch>s.issued_epoch):
            raise ValueError('Unavailable or invalid observation')
        names.append(o.name)
    if len(set(names))!=len(names):raise ValueError('Duplicate observation')
    audits=[];compatible=[]
    for j,candidate in enumerate(WORLDS):
        matches=tuple(field(candidate,o.name)==o.value for o in s.observations)
        ok=all(matches)
        audits.append(dict(candidate_id=j,candidate=candidate,per_record_matches=matches,
                           compatible=ok,model_candidate_outcome=outcome(candidate)))
        if ok:compatible.append(j)
    if not compatible:raise ValueError('No compatible model worlds')
    support=tuple(sorted({outcome(WORLDS[j]) for j in compatible}))
    p=F(sum(outcome(WORLDS[j]) for j in compatible),len(compatible)) if mode=='probabilistic' else None
    return Forecast(digest(s),s.issued_epoch,s.target_epoch,mode,support,
                    p.numerator if p is not None else None,p.denominator if p is not None else None,
                    entropy(p) if p is not None else None,tuple(compatible)),audits

def make_snapshot(w,protocol,t):
    names=[name for name,available in AVAILABLE.items() if available<=t and (name!='E' or protocol=='innovation_sensor')]
    return Snapshot(t,TARGET,tuple(Observation(name,field(w,name),AVAILABLE[name]) for name in names))

def dump(name,rows):
    (OUT/(name+'.jsonl')).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows))
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader()
        for r in rows:writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,tuple,list)) else v for k,v in r.items()})

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    forecasts=[];candidate_rows=[];objects=[]
    # All forecasts are frozen BEFORE realized outcomes and score rows are constructed.
    for world_id,w in enumerate(WORLDS):
        for protocol in ('precursors_only','innovation_sensor'):
            for mode in ('probabilistic','possibilities_only'):
                for t in range(4):
                    snap=make_snapshot(w,protocol,t);fc,audits=predict(snap,mode)
                    fid=f'w{world_id}:{protocol}:{mode}:t{t}'
                    objects.append((fid,world_id,protocol,snap,fc))
                    forecasts.append(dict(forecast_id=fid,world_id_join_only=world_id,protocol=protocol,
                                          snapshot=asdict(snap),**asdict(fc)))
                    for row in audits:candidate_rows.append(dict(forecast_id=fid,**row))
    frozen_bytes=json.dumps(forecasts,sort_keys=True,separators=(',',':'))
    outcomes=[dict(world_id=j,world=w,observed_epoch=TARGET,observed_Y=outcome(w),
                   regime_R=w[0],precursor_A=precursor(w),innovation_E=w[3],
                   status='synthetic_later_outcome') for j,w in enumerate(WORLDS)]
    outcome_lookup={r['world_id']:r for r in outcomes}
    scores=[];skipped=[]
    for fid,world_id,protocol,snap,fc in objects:
        observed=outcome_lookup[world_id]
        if fc.mode=='possibilities_only':
            skipped.append(dict(forecast_id=fid,reason='no probability specified; no Brier score assigned'))
            continue
        p=F(fc.probability_one_numerator,fc.probability_one_denominator);y=observed['observed_Y'];score=(p-y)**2
        scores.append(dict(forecast_id=fid,world_id=world_id,protocol=protocol,issued_epoch=fc.issued_epoch,
                           target_epoch=fc.target_epoch,outcome_observed_epoch=observed['observed_epoch'],
                           forecast_probability_one=str(p),observed_Y=y,signed_error=str(p-y),
                           brier_score=str(score),entropy_bits=fc.entropy_bits))
    aggregates=[]
    for protocol in ('precursors_only','innovation_sensor'):
        for t in range(4):
            group=[r for r in scores if r['protocol']==protocol and r['issued_epoch']==t]
            risk=sum(F(r['brier_score']) for r in group)/16
            aggregates.append(dict(protocol=protocol,issued_epoch=t,target_epoch=TARGET,
                                   uniform_world_count=16,mean_brier_exact=str(risk),
                                   expected_entropy_bits=sum(r['entropy_bits'] for r in group)/16))
    # Historical synthetic episode: exhaust every P,Q,E under the past regime R=0.
    historical=[dict(record_id=j,past_regime_R=0,P=w[1],Q=w[2],E=w[3],past_Y=outcome(w))
                for j,w in enumerate(WORLDS) if w[0]==0]
    future_regime=[w for w in WORLDS if w[0]==1]
    future_probability=F(sum(outcome(w) for w in future_regime),len(future_regime))
    future_comparison=[]
    for j,w in enumerate(WORLDS):
        if w[0]!=1:continue
        y=outcome(w)
        future_comparison.append(dict(world_id=j,condition='future regime R=1',
                                      historical_frequency_one='0',conditional_model_probability_one=str(future_probability),
                                      later_outcome=y,historical_zero_brier=str(F(y*y)),
                                      conditional_model_brier=str((future_probability-y)**2)))
    # Separate structural intervention branch, never substituted into observational scores.
    interventions=[dict(world_id=j,action_epoch=3,target_epoch=TARGET,intervention='do(A=0)',
                         natural_A=precursor(w),natural_outcome=outcome(w),
                         interventional_prediction_Y=0,interventional_outcome=outcome(w,True),
                         assumption='intervention replaces A in Y=R*A*E; no physical efficacy established',
                         empirical_cost=None) for j,w in enumerate(WORLDS)]
    branches=[]
    for j in (0,12,14,15):
        for protocol in ('precursors_only','innovation_sensor'):
            fs=[fc for _,wid,p,_,fc in objects if wid==j and p==protocol and fc.mode=='probabilistic']
            branches.append(dict(world_id=j,world=WORLDS[j],protocol=protocol,
                                 probabilities=[str(F(fc.probability_one_numerator,fc.probability_one_denominator)) for fc in fs],
                                 entropies=[fc.entropy_bits for fc in fs],observed_Y=outcome(WORLDS[j])))
    ck('complete_denominators',[len(forecasts),len(candidate_rows),len(outcomes),len(scores),len(skipped),len(historical),len(interventions)],
       [256,4096,16,128,128,8,16])
    ck('forecast_content_unchanged_after_outcomes',json.dumps(forecasts,sort_keys=True,separators=(',',':'))==frozen_bytes,True)
    equiv=defaultdict(set)
    for _,_,_,s,fc in objects:equiv[(digest(s),fc.mode)].add(json.dumps(asdict(fc),sort_keys=True))
    ck('identical_information_identical_forecast',all(len(x)==1 for x in equiv.values()),True)
    ck('all_actual_outcomes_in_support',all(outcome_lookup[wid]['observed_Y'] in fc.possible_outcomes for _,wid,_,_,fc in objects),True)
    ck('only_probabilistic_forecasts_scored',len(scores)==sum(fc.mode=='probabilistic' for *_,fc in objects),True)
    ck('set_only_has_no_invented_probability',all(fc.probability_one_numerator is None and fc.probability_one_denominator is None and fc.entropy_bits is None for *_,fc in objects if fc.mode=='possibilities_only'),True)
    ck('all_scores_after_target',all(r['issued_epoch']<r['target_epoch']==r['outcome_observed_epoch'] for r in scores),True)
    ck('exact_Brier_by_emission',[r['mean_brier_exact'] for r in aggregates],['15/256','7/128','1/32','1/32','15/256','7/128','1/32','0'])
    ck('historical_frequency_differs_conditional_future',[sum(r['past_Y'] for r in historical),str(future_probability)],[0,'1/8'])
    ck('future_conditional_Brier_improves_on_historical_zero',
       [str(sum(F(r['historical_zero_brier']) for r in future_comparison)/8),str(sum(F(r['conditional_model_brier']) for r in future_comparison)/8)],['1/8','7/64'])
    branch=next(r for r in branches if r['world_id']==15 and r['protocol']=='precursors_only')
    ck('realized_news_can_raise_entropy',branch['entropies'][0]<branch['entropies'][1]<branch['entropies'][2]==branch['entropies'][3],True)
    ck('unobserved_innovation_keeps_ambiguity',[fc.possible_outcomes for _,wid,p,_,fc in objects if wid==15 and p=='precursors_only' and fc.mode=='probabilistic' and fc.issued_epoch==3],[(0,1)])
    ck('observed_innovation_resolves_declared_model',all(len(fc.possible_outcomes)==1 for _,_,p,_,fc in objects if p=='innovation_sensor' and fc.issued_epoch==3),True)
    ck('expected_entropy_nonincreasing',all(all(a['expected_entropy_bits']>=b['expected_entropy_bits'] for a,b in zip(g,g[1:])) for g in [[r for r in aggregates if r['protocol']==p] for p in ('precursors_only','innovation_sensor')]),True)
    ck('explicit_causal_intervention_model',all(r['interventional_outcome']==0 for r in interventions),True)
    failures_rejected=[]
    for invalid in [Snapshot(1,4,(Observation('E',1,3),)),Snapshot(1,4,(Observation('Y',1,1),)),Snapshot(4,4,()),Snapshot(0,4,[])]:
        try:predict(invalid,'probabilistic');failures_rejected.append(False)
        except ValueError:failures_rejected.append(True)
    ck('future_outcome_or_mutable_input_rejected',failures_rejected,[True,True,True,True])
    frozen_ok=[]
    for obj,attribute,value in [(objects[0][3],'issued_epoch',9),(objects[0][4],'mode','changed'),(objects[1][3].observations[0],'value',9)]:
        try:setattr(obj,attribute,value);frozen_ok.append(False)
        except FrozenInstanceError:frozen_ok.append(True)
    ck('snapshots_and_forecasts_frozen',frozen_ok,[True,True,True])
    for name,rows in [('forecasts_all',forecasts),('candidate_checks_all_including_rejected',candidate_rows),
                      ('outcomes_all',outcomes),('scores_all',scores),('unscored_possibility_forecasts',skipped),
                      ('aggregates',aggregates),('historical_records_all',historical),
                      ('future_regime_comparison_all',future_comparison),('causal_intervention_all',interventions),
                      ('illustrative_branches',branches)]:dump(name,rows)
    result=dict(round='R026',kind='finite_future_forecasts_with_snapshot_freeze',
                target_epoch=TARGET,uniform_probabilistic_model=True,physical_experiment=False,
                costs_measured=False,counts=dict(forecasts=len(forecasts),candidate_checks=len(candidate_rows),
                outcomes=len(outcomes),scores=len(scores),set_only_unscored=len(skipped),historical_records=len(historical),interventions=len(interventions)),
                checks=CHECKS,checks_passed=sum(c['passed'] for c in CHECKS),checks_total=len(CHECKS),
                code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                requirements_sha256=hashlib.sha256((HERE/'REQUIREMENTS.md').read_bytes()).hexdigest(),
                limits=['Declared finite structural model and exact sensor records','Uniform prior is assumed, not fitted from past frequencies',
                        'Scores compare synthetic forecasts and later synthetic outcomes','Causal intervention assumes manipulability and equation replacement',
                        'Candidate evaluation count is implementation work, not empirical acquisition cost or universal horizon law'])
    (OUT/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('counts','checks_passed','checks_total','code_sha256')}))
    assert all(c['passed'] for c in CHECKS),'Inspect preserved full outputs.'

if __name__=='__main__':main()
