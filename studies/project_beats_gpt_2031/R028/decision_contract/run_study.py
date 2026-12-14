"""Exact finite producer checks. No external data, hardware or policy sampler."""
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import csv
import hashlib
import json
import shutil
import traceback
from decision_contract import *
from vendor.r027.clock_contract import Calibration, ClockSidecar, SourceContext

HERE=Path(__file__).resolve().parent
BOOK=DecisionBook()
CHECKS=[];ATTEMPTS=[];SUMMARY=[]
T=lambda x:RefInstant("observer-clock","epoch-0","ms",x)
MODEL=ModelSpec("R396-fixed-risk","1",LAW_JSON,T(0),T(0),"Coordenação R396; exact R027 reproduction")
LOSS=LossSpec("symmetric-0-1","1",LOSS_MATRIX,T(0),T(0))
A=Policy("A",0);M=Policy("M",1);Q=Policy("q_3_4",F(3,4));POLICIES=(A,M,Q)


def check(name,condition,detail=None):
    CHECKS.append({"name":name,"passed":bool(condition),"detail":wire(detail)})
    if not condition:raise AssertionError(name)


def reject(name,operation,inputs=None):
    before=len(BOOK.records)
    try:operation()
    except ContractError as e:
        ATTEMPTS.append({"case":name,"status":"rejected","reason":str(e),
            "inputs":wire(inputs),"records_before":before,"records_after":len(BOOK.records)})
        return before==len(BOOK.records)
    ATTEMPTS.append({"case":name,"status":"unexpectedly_accepted","inputs":wire(inputs)})
    return False


def commit(name,chosen="A",objective="worst_absolute_risk",**overrides):
    args=dict(decision_id=name,observer_id="GPT-study",context_id="law-context-1",
        target_id="future-case-1",issued_at=T(90),evidence_cutoff=T(90),action_deadline=T(100),
        model=MODEL,loss=LOSS,evidence_ids=(),feasible_policies=POLICIES,
        chosen_policy_id=chosen,objective=objective)
    args.update(overrides)
    d=BOOK.commit(**args)
    ATTEMPTS.append({"case":name,"status":"committed","inputs":wire(args),"decision_sha256":d.digest})
    return d


def disclose(name,t,available=110,received=120,context="law-context-1",recipient="GPT-study"):
    return BOOK.add_evidence(Evidence(name,context,recipient,"parameter_disclosure",T(110),
        T(available),T(received),"synthetic explicit disclosure; not inferred from one outcome",parameter_t=t))


def main():
    original=commit("D_absolute_A")
    old_hash=original.digest;old_text=canonical(original)
    mix=commit("D_regret_q",chosen=Q.policy_id,objective="worst_oracle_excess")
    restricted=commit("D_restricted_q",chosen=Q.policy_id,feasible_policies=(Q,))
    clock_decision=commit("D_clock_audit",target_id="clock-case")
    check("distinct_declared_objectives",original.ex_ante_suboptimality_gap==0 and
        original.chosen_value==F(1,10) and mix.ex_ante_suboptimality_gap==0 and mix.chosen_value==F(3,400))
    parameter=disclose("late_t_002",F(1,50))
    late_ok=reject("late_parameter_cannot_enter_old_cutoff",
        lambda:commit("D_illegal_retroactive",evidence_ids=(parameter.evidence_id,)),parameter)
    late_ok &= reject("available_but_not_received_parameter",
        lambda:commit("D_not_received",issued_at=T(115),evidence_cutoff=T(115),action_deadline=T(130),
                      evidence_ids=(parameter.evidence_id,)),parameter)
    check("new_knowledge_temporal_gate",late_ok)
    word=BOOK.add_evidence(Evidence("word_case_1","law-context-1","GPT-study","observation_word",
        T(95),T(96),T(97),"synthetic XOR word",target_id="future-case-1",observation_word=(0,1,1)))
    execution=BOOK.execute_in_model("execution_case_1",original.decision_id,word.evidence_id,T(99))
    truth=BOOK.add_evidence(Evidence("truth_case_1","law-context-1","GPT-study","outcome",
        T(99),T(121),T(122),"synthetic later truth disclosure",target_id="future-case-1",truth=1))
    r=BOOK.review("review_A_later",original.decision_id,T(130),
        evidence_ids=(parameter.evidence_id,truth.evidence_id),execution_id=execution.execution_id)
    rd=json.loads(r.body_json)
    check("oracle_excess_is_separate_from_ex_ante_gap",F(rd['original_ex_ante_gap'])==0 and
        F(rd['oracle_audit']['oracle_excess'])==F(3,100) and
        rd['oracle_audit']['is_ex_ante_suboptimality_gap'] is False,rd)
    check("realized_loss_not_expected_risk",rd['realized_outcome_audit']['predicted_label']==0 and
        F(rd['realized_outcome_audit']['realized_loss'])==1 and
        original.chosen_value==F(1,10) and not rd['realized_outcome_audit']['is_expected_risk'])
    audit=BOOK.review("review_q_other_objective",mix.decision_id,T(130),evaluation_objective="worst_absolute_risk")
    aud=json.loads(audit.body_json)['objective_audit']
    check("changed_objective_is_explicit_counterfactual",aud['different_objective'] is True and
        F(aud['gap'])==F(3,400) and mix.ex_ante_suboptimality_gap==0,aud)
    expanded=BOOK.review("review_omitted_A",restricted.decision_id,T(130),expanded_feasible_policies=POLICIES)
    exp=json.loads(expanded.body_json)['objective_audit']
    check("restricted_feasible_set_does_not_prove_global_optimality",
        restricted.ex_ante_suboptimality_gap==0 and restricted.certificate_scope.startswith('conditional') and
        F(exp['gap'])==F(3,400) and exp['expanded_feasible_set'],exp)
    reordered=BOOK.review("review_reordered_same_set",original.decision_id,T(130),
        expanded_feasible_policies=(Q,M,A))
    reord=json.loads(reordered.body_json)['objective_audit']
    check("policy_set_membership_ignores_enumeration_order",not reord['expanded_feasible_set'] and
        {k:F(v) for k,v in reord['values']}==dict(original.objective_values) and
        F(reord['gap'])==original.ex_ante_suboptimality_gap,reord)
    new=commit("D_after_reflection_M",chosen="M",issued_at=T(125),evidence_cutoff=T(125),
        action_deadline=T(150),target_id="future-case-2",evidence_ids=(parameter.evidence_id,))
    check("reflection_prepares_a_new_distinct_decision",new.decision_id!=original.decision_id and
        new.chosen_policy_id=='M' and new.admitted_t==Interval(F(1,50),F(1,50)) and
        new.chosen_value==F(7,100) and new.ex_ante_suboptimality_gap==0)
    check("original_snapshot_not_rewritten",original.digest==old_hash and canonical(original)==old_text and
        BOOK.get(original.decision_id,Decision) is original)
    outside=disclose("outside_t_003",F(3,100))
    invalid=BOOK.review("review_outside_model",original.decision_id,T(130),evidence_ids=(outside.evidence_id,))
    iv=json.loads(invalid.body_json)
    check("outside_model_invalidates_applicability_without_new_risk",
        iv['certificate_applicability'].startswith('applicability_invalidated') and iv['oracle_audit'] is None and
        reject("outside_model_no_new_certificate",lambda:commit("D_outside",issued_at=T(125),evidence_cutoff=T(125),
            action_deadline=T(150),evidence_ids=(outside.evidence_id,)),outside),iv)
    mismatches=[
      ("wrong_objective_certificate",lambda:BOOK.certificate(original.decision_id,"worst_oracle_excess",MODEL.digest,LOSS.digest)),
      ("changed_model_identity",lambda:BOOK.certificate(original.decision_id,original.objective,replace(MODEL,version="2").digest,LOSS.digest)),
      ("changed_loss_identity",lambda:BOOK.certificate(original.decision_id,original.objective,MODEL.digest,replace(LOSS,version="2").digest)),
      ("changed_loss_definition",lambda:commit("D_wrong_loss",loss=replace(LOSS,matrix=((F(0),F(5)),(F(1),F(0)))))),
      ("changed_model_definition",lambda:commit("D_wrong_model",model=replace(MODEL,definition_json='{}'))),
      ("future_model",lambda:commit("D_future_model",model=replace(MODEL,received_at=T(91)))),
      ("future_loss",lambda:commit("D_future_loss",loss=replace(LOSS,received_at=T(91)))),
      ("unknown_objective",lambda:commit("D_unknown_objective",objective="oracle_leaking_pointwise_min")),
      ("empty_evaluation_objective",lambda:BOOK.review("R_empty_objective",original.decision_id,T(130),evaluation_objective="")),
      ("empty_feasible_set",lambda:BOOK.review("R_empty_set",original.decision_id,T(130),expanded_feasible_policies=())),
      ("altered_policy_same_ID",lambda:BOOK.review("R_changed_policy",original.decision_id,T(130),expanded_feasible_policies=(Policy('A',1),M,Q))),
      ("duplicate_decision",lambda:commit(original.decision_id)),
      ("forecast_after_deadline",lambda:commit("D_late",action_deadline=T(89))),
      ("cutoff_after_emission",lambda:commit("D_cutoff",evidence_cutoff=T(91))),
      ("deadline_reference",lambda:commit("D_frame",action_deadline=RefInstant("other","epoch-0","ms",100))),
      ("randomized_execution_not_claimed",lambda:BOOK.execute_in_model("sample_q",mix.decision_id,word.evidence_id,T(99))),
      ("execution_after_deadline",lambda:BOOK.execute_in_model("late_execution",original.decision_id,word.evidence_id,T(101))),
      ("word_leak_into_fixed_policy",lambda:commit("D_word_leak",issued_at=T(125),evidence_cutoff=T(125),action_deadline=T(150),evidence_ids=(word.evidence_id,))),
      ("outcome_leak_into_model",lambda:commit("D_outcome_leak",issued_at=T(125),evidence_cutoff=T(125),action_deadline=T(150),evidence_ids=(truth.evidence_id,))),
      ("review_before_outcome_arrives",lambda:BOOK.review("R_early_truth",original.decision_id,T(121),evidence_ids=(truth.evidence_id,),execution_id=execution.execution_id)),
      ("pointwise_min_rejected_as_objective",lambda:criterion(A,Interval(0,F(1,50)),"min_pointwise_risk")),
    ]
    check("identity_temporal_loss_model_and_oracle_leak_rejections",all(reject(n,fn) for n,fn in mismatches))
    # Original, more-informed comparator and ex-ante criterion remain separate.
    table=[]
    for t in (F(0),F(1,200),F(1,50)):
        for p in POLICIES:
            table.append({'t':str(t),'policy':p.policy_id,'risk':str(risk(p,t)),
                'oracle_risk':str(oracle(t)),'oracle_excess':str(risk(p,t)-oracle(t)),
                'J_absolute_on_original_set':str(criterion(p,original.admitted_t,OBJECTIVES[0])),
                'J_oracle_excess_on_original_set':str(criterion(p,original.admitted_t,OBJECTIVES[1]))})
    check("exact_R396_formulas_and_no_pointwise_optimization",
        risk(A,F(1,50))==F(1,10) and risk(M,F(1,50))==F(7,100) and risk(Q,0)==F(43,400) and
        criterion(A,original.admitted_t,OBJECTIVES[0])==F(1,10) and
        criterion(M,original.admitted_t,OBJECTIVES[0])==F(11,100),table)
    sidecar=ClockSidecar()
    calibration=Calibration('completion-map','1','processor-counter','boot-0','generation-0','tick',
        'observer-clock','epoch-0','ms',Interval(1,1),Interval(-1,1),0,200,T(0),T(0),'synthetic completion calibration')
    sidecar.add_calibration(calibration)
    raw=canonical({'sequence':1,'record_type':'Observation','record':{
        'record_id':'completion-D-clock','source_trace':'synthetic completion record','observer_id':'processor',
        'recipient_id':'GPT-study','event_time':{'clock':'processor-counter','epoch':'boot-0','tick':100},
        'available_at':{'clock':'observer-clock','epoch':'epoch-0','tick':104},
        'received_at':{'clock':'observer-clock','epoch':'epoch-0','tick':105},
        'reference':{'name':'decision-completion:'+clock_decision.decision_id,'version':clock_decision.digest},
        'value':'finished','source_kind':'physical_measurement'}})+'\n'
    receipt=sidecar.translate('completion-receipt',raw,SourceContext('generation-0','tick',T(0),T(0),'synthetic generation context'),
        'completion-map','1',T(105))
    clock_review=BOOK.review_deadline('deadline_review',clock_decision.decision_id,T(106),sidecar,receipt)
    cr=json.loads(clock_review.body_json)
    check("clock_uncertainty_does_not_authorize_action",cr['assessment']['status']=='indeterminate' and
        not cr['assessment']['authorizes_action'] and not cr['authorizes_action'] and
        reject('completion_receipt_wrong_decision',lambda:BOOK.review_deadline('R_wrong_receipt',original.decision_id,T(106),sidecar,receipt)) and
        reject('completion_receipt_future_at_review',lambda:BOOK.review_deadline('R_future_receipt',clock_decision.decision_id,T(104),sidecar,receipt)),cr)
    numeric=[('bool_q',lambda:Policy('bad',True)),('float_q',lambda:Policy('bad',.75)),
        ('nan_q',lambda:Policy('bad',float('nan'))),('q_outside',lambda:Policy('bad',2)),
        ('boolean_loss',lambda:replace(LOSS,matrix=((0,True),(1,0))))]
    check("strict_numeric_parameters",all(reject(n,fn) for n,fn in numeric))
    check("all_records_preserve_no_external_authority",all(not getattr(r,'authorizes_action',False) and
        not getattr(r,'external_action_performed',False) for r in BOOK.records))
    SUMMARY.extend([
        {'case':'A_original_absolute','decision':original,'oracle_excess_later_at_t_002':'3/100'},
        {'case':'q_original_oracle_regret','decision':mix,'gap_under_different_absolute_objective':'3/400'},
        {'case':'q_restricted_feasible_set','decision':restricted,'gap_with_A_M_added':'3/400'},
        {'case':'new_decision_after_disclosure','decision':new},
        {'case':'completion_deadline_indeterminate','review':clock_review}])
    with (HERE/'RISK_TABLE.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(table[0]));w.writeheader();w.writerows(table)
    (HERE/'CLOCK_RECEIPT.json').write_text(json.dumps(wire(receipt),ensure_ascii=False,indent=2)+'\n')
    (HERE/'CLOCK_RAW_OBSERVATION.jsonl').write_text(raw)


def export(failed=False):
    (HERE/'JOURNAL.jsonl').write_text(BOOK.to_jsonl())
    (HERE/'ATTEMPTS.jsonl').write_text(''.join(canonical(x)+'\n' for x in ATTEMPTS))
    (HERE/'STUDY_RESULTS.json').write_text(json.dumps(wire(SUMMARY),ensure_ascii=False,indent=2)+'\n')
    counts={'groups_total':len(CHECKS),'groups_passed':sum(c['passed'] for c in CHECKS),
        'records':len(BOOK.records),'decisions':sum(type(r) is Decision for r in BOOK.records),
        'reviews':sum(type(r) is Review for r in BOOK.records),
        'model_executions':sum(type(r) is ModelExecution for r in BOOK.records),
        'evidence_records':sum(type(r) is Evidence for r in BOOK.records),
        'rejected_attempts':sum(x['status']=='rejected' for x in ATTEMPTS),'failed':failed}
    (HERE/'PRODUCER_CHECKS.json').write_text(json.dumps({'counts':counts,'checks':CHECKS},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(counts,indent=2))


if __name__=='__main__':
    try:main()
    except Exception:
        failure=HERE/'producer_failure';failure.mkdir(exist_ok=True)
        (failure/'traceback.txt').write_text(traceback.format_exc())
        for name in ('decision_contract.py','run_study.py'):
            shutil.copy2(HERE/name,failure/name)
        export(failed=True)
        for name in ('JOURNAL.jsonl','ATTEMPTS.jsonl','STUDY_RESULTS.json','PRODUCER_CHECKS.json'):
            shutil.copy2(HERE/name,failure/name)
        raise
    else:export()
