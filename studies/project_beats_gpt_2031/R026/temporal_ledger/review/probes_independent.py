#!/usr/bin/env python3
"""Independent API review; producer tests are never imported."""
from pathlib import Path
from dataclasses import asdict,replace,is_dataclass,FrozenInstanceError
import sys,json,math,hashlib

HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE))
from temporal_ledger import (Ledger,TimePoint,Reference,Model,ActionContext,Observation,
                             Estimate,Outcome,QualifiedPolicy,ContractError)
RECEIPTS=[];LEDGERS=[]

def portable(v):
    if is_dataclass(v):return {'record_type':type(v).__name__,'record':portable(asdict(v))}
    if isinstance(v,float) and not math.isfinite(v):return {'nonfinite_float':repr(v)}
    if isinstance(v,dict):return {str(k):portable(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)):return [portable(x) for x in v]
    if v is None or isinstance(v,(str,int,float,bool)):return v
    return repr(v)

def time(n,clock='local',epoch='e1'):return TimePoint(clock,epoch,n)
REF=Reference('Y','v1');MODEL=Model('declared_model','v1',time(0))
ACTION=ActionContext('none','no_action','No intervention assumed')

def obs(rid,**changes):
    d=dict(record_id=rid,source_trace='source_record',observer_id='sensor',recipient_id='analyst',
           event_time=time(0),available_at=time(1),received_at=time(2),reference=REF,value='yes')
    d.update(changes);return Observation(**d)

def est(rid,**changes):
    d=dict(record_id=rid,observer_id='analyst',issued_at=time(10),target_time=time(20),
           evidence_cutoff=time(10),reference=REF,model=MODEL,action=ACTION,evidence_ids=(),
           possibilities=('no','yes'),probabilities=(('no',.75),('yes',.25)))
    d.update(changes);return Estimate(**d)

def ledger(case):
    l=Ledger();LEDGERS.append((case,l));return l

def probe(case,name,l,fn,*,reject=False,predicate=None):
    before=l.to_jsonl();before_n=len(l.records)
    result=None;exc=None;accepted=False
    try:result=fn();accepted=True
    except (ContractError,FrozenInstanceError) as e:exc={'type':type(e).__name__,'message':str(e)}
    except Exception as e:exc={'unexpected_type':type(e).__name__,'message':str(e)}
    after=l.to_jsonl();unchanged=before==after
    passed=(not accepted and exc is not None and 'unexpected_type' not in exc and unchanged) if reject else (accepted and (predicate(result) if predicate else True))
    RECEIPTS.append(dict(case=case,name=name,expected_rejection=reject,accepted=accepted,
                         passed=bool(passed),result=portable(result),exception=exc,
                         records_before=before_n,records_after=len(l.records),
                         journal_unchanged=unchanged,journal_sha256=hashlib.sha256(after.encode()).hexdigest()))
    return result


def main():
    l=ledger('dual_time_gates')
    probe('dual_time_gates','late_arrival_observation_can_be_stored',l,lambda:l.append(obs('late_arrival',available_at=time(3),received_at=time(8))))
    probe('dual_time_gates','arrival_after_cutoff_rejected',l,lambda:l.append(est('e1',issued_at=time(7),evidence_cutoff=time(7),evidence_ids=('late_arrival',))),reject=True)
    probe('dual_time_gates','late_availability_observation_can_be_stored',l,lambda:l.append(obs('late_available',available_at=time(9),received_at=time(3))))
    probe('dual_time_gates','availability_after_cutoff_rejected',l,lambda:l.append(est('e2',issued_at=time(7),evidence_cutoff=time(7),evidence_ids=('late_available',))),reject=True)
    probe('dual_time_gates','both_gates_at_inclusive_cutoff',l,lambda:l.append(est('e3',issued_at=time(9),evidence_cutoff=time(9),evidence_ids=('late_arrival','late_available'))))
    probe('dual_time_gates','event_after_availability_rejected',l,lambda:l.append(obs('bad_event_avail',event_time=time(5),available_at=time(4),received_at=time(6))),reject=True)
    probe('dual_time_gates','event_after_arrival_rejected',l,lambda:l.append(obs('bad_event_arrival',event_time=time(5),available_at=time(6),received_at=time(4))),reject=True)

    l=ledger('coordinates_and_classification')
    probe('coordinates_and_classification','native_foreign_event_preserved',l,lambda:l.append(obs('foreign',event_time=time(999,'source_clock','source_epoch'))),predicate=lambda r:r.event_time==time(999,'source_clock','source_epoch'))
    probe('coordinates_and_classification','foreign_event_valid_local_arrival',l,lambda:l.append(est('uses_foreign',evidence_ids=('foreign',))))
    probe('coordinates_and_classification','untranslated_availability_rejected',l,lambda:l.append(obs('bad_arrival_clock',available_at=time(1,'other'),received_at=time(2))),reject=True)
    for label,target,class_name in [('future',11,'forecast'),('present',10,'nowcast'),('past',9,'retrodiction/smoothing')]:
        probe('coordinates_and_classification',label,l,lambda label=label,target=target:l.append(est(label,target_time=time(target))),predicate=lambda r,class_name=class_name:r.temporal_class==class_name)
    probe('coordinates_and_classification','target_epoch_incomparable',l,lambda:l.append(est('bad_target_epoch',target_time=time(20,epoch='e2'))),reject=True)
    probe('coordinates_and_classification','model_not_yet_available',l,lambda:l.append(est('future_model',model=Model('m','v2',time(11)))),reject=True)
    probe('coordinates_and_classification','cutoff_after_emission',l,lambda:l.append(est('future_cutoff',evidence_cutoff=time(11))),reject=True)
    probe('coordinates_and_classification','model_wrong_clock',l,lambda:l.append(est('foreign_model',model=Model('m','v2',time(0,'other')))),reject=True)

    l=ledger('recipient_and_provenance')
    probe('recipient_and_provenance','observation_sent_elsewhere_stored',l,lambda:l.append(obs('elsewhere',observer_id='analyst',recipient_id='other')))
    probe('recipient_and_provenance','sender_not_substitute_for_recipient',l,lambda:l.append(est('wrong_recipient',evidence_ids=('elsewhere',))),reject=True)
    probe('recipient_and_provenance','estimate_cannot_enter_physical_API',l,lambda:l.append_observation(est('fake_observation')),reject=True)
    probe('recipient_and_provenance','forecast_source_kind_rejected',l,lambda:l.append(obs('fake_source',source_kind='forecast')),reject=True)
    probe('recipient_and_provenance','future_result_not_evidence',l,lambda:l.append(obs('future_result',event_time=time(20),available_at=time(20),received_at=time(21))))
    probe('recipient_and_provenance','future_result_cannot_leak',l,lambda:l.append(est('leak',evidence_ids=('future_result',))),reject=True)
    probe('recipient_and_provenance','unknown_evidence_ID',l,lambda:l.append(est('unknown',evidence_ids=('missing',))),reject=True)

    l=ledger('immutable_revisions')
    e=probe('immutable_revisions','original_estimate',l,lambda:l.append(est('e1')))
    original=l.to_jsonl()
    probe('immutable_revisions','record_id_frozen',l,lambda:setattr(e,'record_id','changed'),reject=True)
    probe('immutable_revisions','duplicate_ID_rejected',l,lambda:l.append(est('e1',probabilities=None)),reject=True)
    probe('immutable_revisions','evidence_mutable_list_rejected',l,lambda:l.append(est('list_ev',evidence_ids=[])),reject=True)
    probe('immutable_revisions','probability_mutable_pairs_rejected',l,lambda:l.append(est('list_prob',probabilities=[('no',.75),('yes',.25)])),reject=True)
    probe('immutable_revisions','revision_preserves_observer',l,lambda:l.append(est('bad_observer',observer_id='other',issued_at=time(11),revision_of='e1')),reject=True)
    probe('immutable_revisions','revision_preserves_target',l,lambda:l.append(est('bad_target',issued_at=time(11),target_time=time(21),revision_of='e1')),reject=True)
    probe('immutable_revisions','revision_preserves_reference_version',l,lambda:l.append(est('bad_reference',issued_at=time(11),reference=Reference('Y','v2'),revision_of='e1')),reject=True)
    probe('immutable_revisions','revision_requires_later_emission',l,lambda:l.append(est('same_time',revision_of='e1')),reject=True)
    probe('immutable_revisions','later_model_revision_appended',l,lambda:l.append(est('e2',issued_at=time(15),evidence_cutoff=time(15),model=Model('declared_model','v2',time(12)),probabilities=(('no',.25),('yes',.75)),revision_of='e1')))
    probe('immutable_revisions','original_unchanged_after_revision',l,lambda:l.get('e1'),predicate=lambda r:r==e and r.model.version=='v1' and r.probabilities==(('no',.75),('yes',.25)))
    probe('immutable_revisions','external_view_is_tuple',l,lambda:l.records,predicate=lambda r:type(r)is tuple)

    l=ledger('outcome_versions_and_comparison')
    l.append(est('e1'));l.append(obs('out_obs_1',event_time=time(20),available_at=time(20),received_at=time(21),value='no'))
    probe('outcome_versions_and_comparison','first_outcome',l,lambda:l.append(Outcome('out1','out_obs_1','v1')))
    c1=probe('outcome_versions_and_comparison','compare_first_version',l,lambda:l.compare('cmp1','e1','out1',time(21)),predicate=lambda r:r.assigned_probability==.75 and r.outcome_version=='v1')
    l.append(obs('out_obs_2',event_time=time(20),available_at=time(22),received_at=time(23),value='yes'))
    probe('outcome_versions_and_comparison','second_outcome_version',l,lambda:l.append(Outcome('out2','out_obs_2','v2','out1')))
    probe('outcome_versions_and_comparison','cannot_compare_before_corrected_arrival',l,lambda:l.compare('early','e1','out2',time(22)),reject=True)
    probe('outcome_versions_and_comparison','corrected_outcome_compares',l,lambda:l.compare('cmp2','e1','out2',time(23)),predicate=lambda r:r.assigned_probability==.25 and r.outcome_version=='v2')
    probe('outcome_versions_and_comparison','old_comparison_unchanged',l,lambda:l.get('cmp1'),predicate=lambda r:r==c1 and r.outcome_value=='no')
    probe('outcome_versions_and_comparison','version_reuse_rejected',l,lambda:l.append(Outcome('reuse','out_obs_2','v1','out1')),reject=True)
    l.append(obs('wrong_event',event_time=time(21),available_at=time(22),received_at=time(23)))
    probe('outcome_versions_and_comparison','outcome_revision_target_preserved',l,lambda:l.append(Outcome('wrong_event_version','wrong_event','v3','out2')),reject=True)
    l.append(obs('wrong_ref',event_time=time(20),available_at=time(22),received_at=time(23),reference=Reference('Y','v2')))
    probe('outcome_versions_and_comparison','outcome_revision_reference_preserved',l,lambda:l.append(Outcome('wrong_ref_version','wrong_ref','v3','out2')),reject=True)
    l.append(obs('recipient_B',recipient_id='other',event_time=time(20),available_at=time(24),received_at=time(24)))
    l.append(Outcome('out_B','recipient_B','v3','out2'))
    probe('outcome_versions_and_comparison','comparison_recipient_checked',l,lambda:l.compare('wrong_recipient_comparison','e1','out_B',time(24)),reject=True)
    probe('outcome_versions_and_comparison','comparison_clock_must_be_comparable',l,lambda:l.compare('wrong_clock_comparison','e1','out1',time(99,'other')),reject=True)
    l.append(obs('outside',event_time=time(20),available_at=time(25),received_at=time(25),value='unmodelled'))
    l.append(Outcome('out_outside','outside','v4','out_B'))
    probe('outcome_versions_and_comparison','outside_domain_is_not_probability_zero',l,lambda:l.compare('cmp_outside','e1','out_outside',time(25)),predicate=lambda r:not r.includes_outcome and r.assigned_probability is None and r.status=='outcome_outside_declared_domain')
    l.append(est('set_only',probabilities=None))
    probe('outcome_versions_and_comparison','set_only_stays_without_probability',l,lambda:l.compare('cmp_set','set_only','out2',time(25)),predicate=lambda r:r.includes_outcome and r.assigned_probability is None)

    l=ledger('numeric_and_domain_contracts')
    for index,value in enumerate([True,False,float('nan'),float('inf'),float('-inf'),-0.1,1.1,'0.5']):
        probe('numeric_and_domain_contracts',f'bad_probability_{index}',l,lambda index=index,value=value:l.append(est(f'bad_p_{index}',probabilities=(('no',value),('yes',0)))),reject=True)
    for index,prob in enumerate([(('no',1),), (('no',.5),('other',.5)),(('no',.5),('no',.5),('yes',0)),(('no',.6),('yes',.6)),(('no',.25),('yes',.25))]):
        probe('numeric_and_domain_contracts',f'bad_domain_or_mass_{index}',l,lambda index=index,prob=prob:l.append(est(f'bad_distribution_{index}',probabilities=prob)),reject=True)
    for index,value in enumerate([True,False,1.0,float('nan'),float('inf'),'1']):
        probe('numeric_and_domain_contracts',f'noninteger_tick_{index}',l,lambda value=value:time(value),reject=True)
    probe('numeric_and_domain_contracts','valid_deterministic_distribution',l,lambda:l.append(est('valid_det',probabilities=(('no',0),('yes',1)))))

    l=ledger('policy_no_authority')
    l.append(est('e1'))
    p=probe('policy_no_authority','policy_recorded',l,lambda:l.append(QualifiedPolicy('p1','e1','policy_v1','inputs declared','proposal_only',time(11))),predicate=lambda r:r.authorizes_action is False)
    probe('policy_no_authority','no_authority_in_serialized_record',l,lambda:json.loads(l.to_jsonl().splitlines()[-1])['record']['authorizes_action'],predicate=lambda r:r is False)
    probe('policy_no_authority','policy_cannot_precede_estimate',l,lambda:l.append(QualifiedPolicy('p0','e1','policy_v1','inputs declared','proposal_only',time(9))),reject=True)

    journal=[]
    for case,l in LEDGERS:
        for row in l.to_jsonl().splitlines():journal.append(dict(case=case,**json.loads(row)))
    (HERE/'receipts_all.jsonl').write_text(''.join(json.dumps(portable(r),ensure_ascii=False,allow_nan=False)+'\n' for r in RECEIPTS))
    (HERE/'journals_all.jsonl').write_text(''.join(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n' for row in journal))
    result=dict(kind='independent_temporal_ledger_API_review',producer_tests_imported=False,
                source_sha256=hashlib.sha256((BASE/'temporal_ledger.py').read_bytes()).hexdigest(),
                checks_passed=sum(r['passed'] for r in RECEIPTS),checks_total=len(RECEIPTS),
                ledger_instances=len(LEDGERS),receipt_rows=len(RECEIPTS),journal_rows=len(journal),
                failures=[r for r in RECEIPTS if not r['passed']])
    (HERE/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
