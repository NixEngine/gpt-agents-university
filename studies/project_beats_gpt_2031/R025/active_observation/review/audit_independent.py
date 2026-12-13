"""Independent audit by integer constraints and mutual-information identity.
Does not import or execute the producer.
"""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
import json,csv,math,hashlib

ROOT=Path(__file__).resolve().parents[1];OUT=Path(__file__).resolve().parent
def rows(stem):return [json.loads(x) for x in (ROOT/'results'/f'{stem}.jsonl').read_text().splitlines()]
def bits(s):return [(s>>j)&1 for j in (3,2,1,0)]
# mask of read components, state-flip mask, cost, delay, intervention count, cause
A={'no_observation':(0,0,0,0,0,'none'),'repeat_a':(8,0,1,0,0,'none'),
   'observe_b':(4,0,2,0,0,'none'),'observe_c':(2,0,2,0,0,'none'),
   'observe_d':(1,0,2,0,0,'none'),'observe_bc':(6,0,3,0,0,'none'),
   'late_b':(4,4,1,1,0,'known_time_evolution'),'perturb_b':(4,4,1,0,1,'known_intervention')}
# task, budget, delay, maximum intervention, penalty
P={'global_budget3':('state',3,0,1,0),'global_budget2_freepert':('state',2,0,1,0),
   'global_budget2_nopert':('state',2,0,0,0),'global_budget2_penalty2':('state',2,0,1,2),
   'task_b_instant':('b',2,0,1,2),'task_d_instant':('d',2,0,1,2),
   'task_b_delay_allowed':('b',2,1,1,2),'no_budget':('state',0,0,1,0),
   'budget1_forbidpert':('state',1,0,0,0),'task_b_budget1_penalty2':('b',1,0,1,2)}
def obs(s,mask):return [(s>>j)&1 for j in (3,2,1,0) if mask&(1<<j)]
def target(s,name):return s if name=='state' else (s>>2)&1 if name=='b' else s&1
def ent(weights):return -sum(float(w)*math.log2(float(w)) for w in weights if w)
def mutual(prior,name,task):
    mask,flip,*_=A[name];joint=defaultdict(F);marg_y=defaultdict(F);marg_t=defaultdict(F)
    for s,w in prior.items():
        y=(s^flip)&mask;t=target(s,task);joint[t,y]+=w;marg_y[y]+=w;marg_t[t]+=w
    mi=sum(float(w)*math.log2(float(w/(marg_t[t]*marg_y[y]))) for (t,y),w in joint.items() if w)
    return ent(marg_t.values()),mi,len(marg_y)

R=json.loads((ROOT/'results/RESULTS.json').read_text())
names=['observations_all','inferences_all','candidate_checks_all_including_rejected','information_gains_all','policy_evaluations_all_including_ineligible','policy_decisions_all']
O,I,C,G,E,D=[rows(x) for x in names]
checks=[]
def check(name,ok,detail):checks.append(dict(name=name,passed=bool(ok),detail=detail))
check('producer_identity',hashlib.sha256((ROOT/'active_observation.py').read_bytes()).hexdigest()==R['code_sha256']=='a87e200912081ad7717952a02da6542dd9d85dd08bce649778e08ad26f746855',R['code_sha256'])
check('complete_denominators',[len(x) for x in [O,I,C,G,E,D]]==[128,384,6144,48,160,20],[len(x) for x in [O,I,C,G,E,D]])

bad=[]
for r in O:
    m,f,cost,delay,n,cause=A[r['action']];s=r['state_before_id'];post=s^f
    expect=[bits(s),s>>3,post,bits(post),obs(post,m),delay,'after_action',cause,cost,f.bit_count(),n]
    actual=[r[k] for k in ['state_before','prior_a','state_after_id','state_after','observation','acquisition_epoch','acquisition_stage','cause','cost','changed_bits','attributed_intervention_bits']]
    if actual!=expect:bad.append(r)
check('all128_acquisition_records',not bad,{'violations':bad})

sets={};bad=[]
for r in I:
    m,f,*_=A[r['action']];s=r['state_before_id'];mode=r['mode'];y=(s^f)&m
    exp=sorted((z^f if mode=='correct_after' else z) for z in range(16)
               if (z&8)==(s&8) and ((z if mode=='ignore_change_before' else z^f)&m)==y)
    truth=s^f if mode=='correct_after' else s
    if exp!=r['candidate_ids'] or r['candidate_count']!=len(exp) or r['true_target_id']!=truth or r['truth_retained']!=(truth in exp) or r['target_stage']!=('after_action' if mode=='correct_after' else 'before_action'):bad.append(r)
    sets[r['action'],s,mode]=set(exp)
check('all384_inferences_by_bit_constraints',not bad and len(sets)==384,{'violations':bad})

bad=[];domain=set();unions=defaultdict(set)
for r in C:
    name=r['action'];m,f,*_=A[name];s=r['state_before_id'];z=r['hypothesized_before_id'];mode=r['mode']
    prior=(z&8)==(s&8);pred=obs(z if mode=='ignore_change_before' else z^f,m);match=pred==obs(s^f,m)
    selected=prior and match;proposed=z^f if mode=='correct_after' else z
    if [r['prior_matches'],r['predicted_observation'],r['observation_matches'],r['compatible'],r['proposed_target_id']]!=[prior,pred,match,selected,proposed]:bad.append(r)
    domain.add((name,s,mode,z))
    if selected:unions[name,s,mode].add(proposed)
check('all6144_candidates_and_complete_domains',not bad and len(domain)==6144 and all(unions[k]==v for k,v in sets.items()),{'violations':bad,'unique_rows':len(domain)})

bad=[];independent_gains={}
for r in G:
    prior={s:F(1,8) for s in range(16) if s>>3==r['prior_a']}
    h,mi,classes=mutual(prior,r['action'],r['target']);independent_gains[r['action'],r['prior_a'],r['target']]=mi
    if any(abs(a-b)>1e-12 for a,b in [(h,r['prior_entropy_bits']),(mi,r['expected_gain_bits']),(h-mi,r['expected_posterior_entropy_bits'])]) or r['observation_classes']!=classes or r['candidate_counts']!=[8//classes] or r['prior_candidates']!=8:bad.append(r)
check('all48_entropy_rows_via_mutual_information',not bad,{'violations':bad,'distribution':'independent uniform bits conditional on a; rational weights1/8'})

winners={};expected_evals={}
for policy,(task,budget,maxdelay,cap,penalty) in P.items():
    for a in [0,1]:
        eligible=[]
        for name,(m,f,cost,delay,pert,cause) in A.items():
            gain=independent_gains[name,a,task];score=gain-penalty*pert
            reasons=[]
            if cost>budget:reasons.append('cost_exceeds_budget')
            if delay>maxdelay:reasons.append('delay_exceeds_deadline')
            if pert>cap:reasons.append('perturbation_exceeds_cap')
            expected_evals[policy,a,name]=(task,gain,cost,delay,pert,penalty,score,not reasons,reasons)
            if not reasons:eligible.append((-score,cost,delay,name))
        winners[policy,a]=sorted(eligible)[0][-1]
bad=[]
for r in E:
    key=(r['policy'],r['prior_a'],r['action']);ex=expected_evals[key]
    got=tuple(r[k] for k in ['target','information_gain_bits','cost','delay','perturbation','perturbation_penalty','score','eligible','rejection_reasons'])
    if got!=ex or r['selected']!=(r['action']==winners[key[:2]]):bad.append(r)
check('all160_policy_evaluations',not bad and len({(x['policy'],x['prior_a'],x['action']) for x in E})==160,{'violations':bad})
bad=[]
for r in D:
    key=r['policy'],r['prior_a'];name=winners[key];x=expected_evals[key+(name,)]
    if [r['selected_action'],r['target'],r['score'],r['gain_bits'],r['cost'],r['delay'],r['perturbation']]!=[name,x[0],x[6],x[1],x[2],x[3],x[4]]:bad.append(r)
check('all20_decisions_and_ties',not bad and len({(x['policy'],x['prior_a']) for x in D})==20,{'violations':bad,'winners':[{ 'policy':p,'prior_a':a,'action':w} for (p,a),w in winners.items()]})

bad=[]
for stem,data in zip(names,[O,I,C,G,E,D]):
    csvrows=list(csv.DictReader((ROOT/'results'/f'{stem}.csv').open()))
    if len(csvrows)!=len(data):bad.append([stem,'count']);continue
    for i,(a,b) in enumerate(zip(csvrows,data)):
        for k,v in b.items():
            expected=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else ('' if v is None else str(v))
            if a[k]!=expected:bad.append([stem,i,k])
check('six_csv_jsonl_pairs',not bad,{'violations':bad})

# Counterexample1: same full support but nonuniform prior changes preference.
prior={s:(F(99,100) if s&4 else F(1,100))*(F(99,100) if s&2 else F(1,100))*F(1,2) for s in range(8)}
biased_gains={name:mutual(prior,name,'state')[1] for name in A}
eligible=[name for name,(_,_,cost,delay,pert,_) in A.items() if cost<=2 and delay==0 and pert==0]
choice=sorted(eligible,key=lambda n:(-biased_gains[n],A[n][2],A[n][3],n))[0]
counter_prior={'conditional_prior':'a=0; independent b,c haveP(1)=0.99; d fair','weights':{str(s):str(w) for s,w in prior.items()},'gains_bits':biased_gains,'policy':'global_budget2_nopert','selected':choice,'uniform_selected':'observe_b'}
check('counterexample_nonuniform_prior',sum(prior.values())==1 and choice=='observe_d' and abs(biased_gains['observe_b']-.08079313589591118)<1e-12,counter_prior)

# Counterexample2: irreversible reset erases the pre-action bit.
erase=[]
for s in range(8):
    post=s&~4;pre_compatible=list(range(8));post_compatible=[z for z in range(8) if not z&4]
    wrong_flip_pre=[z for z in range(8) if z&4]
    erase.append({'before_id':s,'after_id':post,'observed_b':0,'correct_before_candidates':pre_compatible,'correct_after_candidates':post_compatible,'assume_flip_before_candidates':wrong_flip_pre,'truth_retained_under_wrong_flip':s in wrong_flip_pre})
counter_reset={'actual_action':'set b to0, then observe b','prior':'uniform eight states witha=0','records':erase,'information_gain_about_before_bits':0,'before_state_entropy_bits':3,'after_state_entropy_bits':2,'entropy_drop_due_to_state_change_bits':1,'information_gain_from_constant_observation_about_after_bits':0}
check('counterexample_irreversible_intervention',sum(x['truth_retained_under_wrong_flip'] for x in erase)==4 and all(len(x['correct_before_candidates'])==8 and len(x['correct_after_candidates'])==4 for x in erase),counter_reset)

(OUT/'COUNTEREXAMPLES.json').write_text(json.dumps({'nonuniform_prior':counter_prior,'irreversible_reset':counter_reset},ensure_ascii=False,indent=2)+'\n')
result={'review_kind':'independent bitmask constraints and mutual-information reconstruction','producer_imported_or_executed':False,'code_sha256':R['code_sha256'],'checks_total':len(checks),'checks_passed':sum(x['passed'] for x in checks),'checks':checks,'physical_experiment':False}
(OUT/'AUDIT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'groups':len(checks),'passed':result['checks_passed'],'biased_choice':choice}))
assert all(x['passed'] for x in checks),'Audit outputs preserved'
