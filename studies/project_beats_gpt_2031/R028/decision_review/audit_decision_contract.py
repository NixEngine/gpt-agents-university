#!/usr/bin/env python3
"""Exercise public API; expectations computed independently of producer scores."""
import sys, json, hashlib, importlib.util
from pathlib import Path
from fractions import Fraction as F
from dataclasses import replace, FrozenInstanceError
from itertools import product, combinations

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'decision_contract'
mode=sys.argv[1] if len(sys.argv)>1 else 'final'
file=(HERE/'initial_snapshot'/'decision_contract.py') if mode=='initial' else SOURCE/'decision_contract.py'
sys.path.insert(0,str(SOURCE))
spec=importlib.util.spec_from_file_location('under_review',file)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
from vendor.r027.clock_contract import Calibration,ClockSidecar,SourceContext

T=lambda x:m.RefInstant('review-clock','epoch-A','ms',x)
P=(m.Policy('A',0),m.Policy('M',1),m.Policy('Q',F(3,4)))
MODEL=m.ModelSpec('law','1',m.LAW_JSON,T(0),T(0),'declared synthetic law')
LOSS=m.LossSpec('loss','1',m.LOSS_MATRIX,T(0),T(0))
B=m.DecisionBook();ROWS=[];GROUPS=[]

def record(name,passed,detail):
    ROWS.append({'name':name,'passed':bool(passed),'detail':m.wire(detail)})
    return bool(passed)

def reject(name,op):
    before=B.to_jsonl()
    try:r=op()
    except m.ContractError as e:
        return record(name,B.to_jsonl()==before,{'status':'rejected','reason':str(e),'journal_unchanged':B.to_jsonl()==before})
    except Exception as e:
        return record(name,False,{'status':'wrong_exception','type':type(e).__name__,'message':str(e)})
    return record(name,False,{'status':'unexpectedly_accepted','result':r})

def group(name,start):
    GROUPS.append({'name':name,'passed':all(x['passed'] for x in ROWS[start:]),'probes':len(ROWS)-start})

def commit(identifier,**overrides):
    kw=dict(decision_id=identifier,observer_id='observer',context_id='context',target_id='target',issued_at=T(90),evidence_cutoff=T(90),action_deadline=T(100),model=MODEL,loss=LOSS,evidence_ids=(),feasible_policies=P,chosen_policy_id='A',objective='worst_absolute_risk')
    kw.update(overrides);return B.commit(**kw)

def disclosure(name,t=F(1,50),available=91,received=93,recipient='observer',context='context'):
    return B.add_evidence(m.Evidence(name,context,recipient,'parameter_disclosure',T(80),T(available),T(received),'explicit synthetic declaration',parameter_t=t))

def independent_risk(q,t):
    marg=(F(1,10),F(1,5),F(3,10));total=F(0)
    for e in product((0,1),repeat=3):
        ones=tuple(i for i,b in enumerate(e) if b);zeros=tuple(i for i,b in enumerate(e) if not b);mass=F(0)
        for n in range(len(zeros)+1):
            for extra in combinations(zeros,n):
                ids=ones+extra;v=t if len(ids)==3 else F(1)
                if len(ids)!=3:
                    for i in ids:v*=marg[i]
                mass+=(-1)**n*v
        for truth in (0,1):
            obs=tuple(x^truth for x in e)
            loss=(1-q)*int(obs[0]!=truth)+q*int(int(sum(obs)>=2)!=truth)
            total+=mass*loss/2
    return total

start=len(ROWS);table=[]
for q in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
    for k in range(21):
        t=F(k,1000);want=independent_risk(q,t);got=m.risk(m.Policy('x',q),t)
        table.append({'q':str(q),'t':str(t),'expected_risk':str(want),'producer_risk':str(got),'passed':want==got})
record('105_expected_risks_by_joint_state_enumeration',all(x['passed'] for x in table),{'cells':len(table)})
for domain in ((F(0),F(1,50)),(F(1,200),F(1,200)),(F(1,100),F(1,50))):
    knots=set(domain)
    if domain[0]<=F(1,200)<=domain[1]:knots.add(F(1,200))
    for policy in P:
        for objective in m.OBJECTIVES:
            candidates=[]
            for t in knots:
                r=independent_risk(policy.q_majority,t)
                if objective=='worst_oracle_excess':r-=min(independent_risk(F(0),t),independent_risk(F(1),t))
                candidates.append(r)
            got=m.criterion(policy,m.Interval(*domain),objective)
            record('criterion_'+str(domain)+'_'+policy.policy_id+'_'+objective,got==max(candidates),{'expected':max(candidates),'actual':got})
group('independent_numerical_contract',start)

d=commit('D');old=d.digest;original=B.to_jsonl()
start=len(ROWS);e=disclosure('parameter')
reject('parameter_not_available_or_received_at_cutoff',lambda:commit('future_param',evidence_ids=(e.evidence_id,)))
reject('parameter_available_but_not_received_at_cutoff',lambda:commit('available_only',issued_at=T(92),evidence_cutoff=T(92),evidence_ids=(e.evidence_id,)))
d_known=commit('D_known',issued_at=T(93),evidence_cutoff=T(93),evidence_ids=(e.evidence_id,),chosen_policy_id='M')
record('exact_received_boundary_admits_parameter',d_known.admitted_t==m.Interval(F(1,50),F(1,50)) and d_known.chosen_value==F(7,100),d_known)
other=disclosure('wrong_recipient',recipient='someone_else');wrongcontext=disclosure('wrong_context',context='different')
for name,x in [('recipient',other),('context',wrongcontext)]:reject('wrong_'+name,lambda x=x:commit('bad_'+name,issued_at=T(94),evidence_cutoff=T(94),evidence_ids=(x.evidence_id,)))
reject('model_unavailable',lambda:commit('bad_model_time',model=replace(MODEL,available_at=T(91))))
reject('loss_unreceived',lambda:commit('bad_loss_time',loss=replace(LOSS,received_at=T(91))))
group('knowledge_cutoff_and_identity',start)

start=len(ROWS)
reordered=B.review('reordered','D',T(94),expanded_feasible_policies=tuple(reversed(P)))
o=json.loads(reordered.body_json)['objective_audit']
record('reordered_set_is_not_expanded',o['expanded_feasible_set'] is False,o)
limited=commit('limited',feasible_policies=(P[2],),chosen_policy_id='Q')
expanded=B.review('expanded','limited',T(94),expanded_feasible_policies=P)
record('genuine_expansion_is_recorded',json.loads(expanded.body_json)['objective_audit']['expanded_feasible_set'] is True and F(json.loads(expanded.body_json)['objective_audit']['gap'])==F(3,400),expanded)
reject('same_ID_different_policy',lambda:B.review('changed_policy','D',T(94),expanded_feasible_policies=(m.Policy('A',1),P[1],P[2])))
reject('original_policy_removed',lambda:B.review('removed_policy','D',T(94),expanded_feasible_policies=(P[0],P[1])))
q=commit('Q',chosen_policy_id='Q',objective='worst_oracle_excess')
changed=B.review('changed_objective','Q',T(94),evaluation_objective='worst_absolute_risk')
o=json.loads(changed.body_json)['objective_audit']
record('objective_change_does_not_rewrite_original_gap',q.ex_ante_suboptimality_gap==0 and o['different_objective'] and F(o['gap'])==F(3,400),changed)
group('feasible_set_and_objective_frozen',start)

start=len(ROWS)
word=B.add_evidence(m.Evidence('word','context','observer','observation_word',T(94),T(95),T(96),'synthetic word',target_id='target',observation_word=(0,1,1)))
truth=B.add_evidence(m.Evidence('truth','context','observer','outcome',T(96),T(101),T(102),'synthetic truth',target_id='target',truth=1))
reject('word_cannot_select_fixed_policy',lambda:commit('word_leak',issued_at=T(97),evidence_cutoff=T(97),evidence_ids=('word',)))
reject('truth_cannot_select_fixed_policy',lambda:commit('truth_leak',issued_at=T(103),evidence_cutoff=T(103),action_deadline=T(110),evidence_ids=('truth',)))
x=B.execute_in_model('execution','D','word',T(100))
record('inclusive_deadline_execution',x.predicted_label==0 and x.external_action_performed is False,x)
reject('execution_after_deadline',lambda:B.execute_in_model('late_execution','D','word',T(101)))
reject('randomized_execution_absent',lambda:B.execute_in_model('random_execution','Q','word',T(100)))
reject('truth_not_received_at_review',lambda:B.review('early_truth','D',T(101),evidence_ids=('truth',),execution_id='execution'))
r=B.review('outcome','D',T(103),evidence_ids=('truth','parameter'),execution_id='execution');body=json.loads(r.body_json)
record('realization_oracle_gap_original_gap_separate',F(body['realized_outcome_audit']['realized_loss'])==1 and F(body['oracle_audit']['oracle_excess'])==F(3,100) and F(body['original_ex_ante_gap'])==0,body)
outside=disclosure('outside',t=F(3,100))
r=B.review('outside_review','D',T(104),evidence_ids=('outside',));body=json.loads(r.body_json)
record('outside_model_no_oracle_extrapolation',body['certificate_applicability'].startswith('applicability_invalidated') and body['oracle_audit'] is None,body)
group('execution_review_and_oracle_asymmetry',start)

def clock_receipt(name,lo=-1,hi=1,raw_tick=100,recipient='observer',bound='D',cutoff=105,modulus=None):
    s=ClockSidecar();c=Calibration(name,'1','processor','boot','generation','ticks','review-clock','epoch-A','ms',m.Interval(1,1),m.Interval(lo,hi),0,200,T(0),T(0),'synthetic calibration',modulus=modulus);s.add_calibration(c)
    raw=m.canonical({'sequence':1,'record_type':'Observation','record':{'record_id':name,'source_trace':'synthetic','observer_id':'processor','recipient_id':recipient,'event_time':{'clock':'processor','epoch':'boot','tick':raw_tick},'available_at':{'clock':'review-clock','epoch':'epoch-A','tick':104},'received_at':{'clock':'review-clock','epoch':'epoch-A','tick':105},'reference':{'name':'decision-completion:'+bound,'version':d.digest},'value':'finished','source_kind':'physical_measurement'}})+'\n'
    receipt=s.translate(name+'-receipt',raw,SourceContext('generation','ticks',T(0),T(0),'declared context'),name,'1',T(cutoff))
    return s,receipt

start=len(ROWS)
for name,lo,hi,expected in [('crossing',-1,1,'indeterminate'),('exact_deadline',-1,0,'within_deadline'),('strictly_late',1,2,'late')]:
    s,receipt=clock_receipt(name,lo,hi);r=B.review_deadline('deadline_'+name,'D',T(106),s,receipt);body=json.loads(r.body_json)
    record(name+'_deadline_result',body['assessment']['status']==expected and body['authorizes_action'] is False and body['assessment']['authorizes_action'] is False,body)
s,receipt=clock_receipt('ambiguous',raw_tick=0,modulus=10)
r=B.review_deadline('deadline_ambiguous','D',T(106),s,receipt);record('ambiguous_cycles_stay_indeterminate',json.loads(r.body_json)['assessment']['status']=='indeterminate',r)
s,receipt=clock_receipt('valid_receipt')
reject('changed_receipt_not_registered_instance',lambda:B.review_deadline('forged_receipt','D',T(106),s,replace(receipt,reference_interval=m.Interval(99,99))))
reject('receipt_from_other_sidecar',lambda:B.review_deadline('other_sidecar','D',T(106),ClockSidecar(),receipt))
reject('review_before_receipt_cutoff',lambda:B.review_deadline('early_receipt','D',T(104),s,receipt))
reject('review_reference_mismatch',lambda:B.review_deadline('wrong_clock','D',m.RefInstant('other','epoch-A','ms',106),s,receipt))
s2,r2=clock_receipt('wrong_binding',bound='unrelated')
reject('receipt_binding_to_wrong_decision',lambda:B.review_deadline('wrong_binding','D',T(106),s2,r2))
s3,r3=clock_receipt('wrong_recipient',recipient='another')
reject('completion_recipient_mismatch',lambda:B.review_deadline('wrong_recipient','D',T(106),s3,r3))
s4,r4=clock_receipt('before_commitment',raw_tick=80,lo=0,hi=1)
reject('completion_entirely_before_commitment',lambda:B.review_deadline('before_commitment','D',T(106),s4,r4))
group('R027_receipt_identity_times_and_deadline',start)

start=len(ROWS)
try:d.chosen_policy_id='M';frozen=False
except FrozenInstanceError:frozen=True
record('decision_is_frozen',frozen and d.digest==old,{'hash':d.digest})
reject('duplicate_record_ID',lambda:commit('D'))
reject('certificate_wrong_objective',lambda:B.certificate('D','worst_oracle_excess',MODEL.digest,LOSS.digest))
record('original_journal_prefix_unchanged',B.to_jsonl().startswith(original) and d.digest==old,{'initial_prefix_bytes':len(original.encode())})
journal=B.to_jsonl();valid=True
for row in map(json.loads,journal.splitlines()):
    expected=hashlib.sha256(json.dumps(row['record'],ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    valid &= expected==row['record_sha256']
record('all_exported_record_hashes_recomputed_independently',valid,{'records':len(B.records)})
group('immutability_and_export_integrity',start)

out=HERE/mode;out.mkdir(exist_ok=True)
(out/'JOURNAL.jsonl').write_text(journal)
(out/'PROBES.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in ROWS))
(out/'INDEPENDENT_RISK_CELLS.json').write_text(json.dumps(table,indent=2)+'\n')
result={'producer_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'mode':mode,'groups':GROUPS,'groups_passed':sum(g['passed'] for g in GROUPS),'groups_total':len(GROUPS),'probes_passed':sum(x['passed'] for x in ROWS),'probes_total':len(ROWS),'failed_cases':[x['name'] for x in ROWS if not x['passed']],'records':len(B.records),'physical_validation':False}
(out/'AUDIT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
