from pathlib import Path
import copy, datetime, hashlib, json

ROOT=Path(__file__).parent
ROOT.joinpath('fixtures').mkdir(exist_ok=True)
def interval(a,b,domain='mono-A',epoch='boot-A'):
    return {'clock_domain':domain,'clock_epoch':epoch,'start_ns':a,'end_ns':b}
def base():
    payload='{"x":0,"y":0,"z":0}'
    return {'source_id':'fixture-source','channel_id':'imu-foot-left','acquisition_epoch':'boot-A',
            'sample_id':'sample-10','sequence':10,'envelope_id':'envelope-1',
            'object_id':'left-foot','object_revision':'fixture-r1',
            'payload_encoding':'utf-8','payload':payload,'payload_sha256':hashlib.sha256(payload.encode()).hexdigest(),
            'acquisition':interval(920,940),'receipt':interval(990,995)}
def changed(**kwargs):
    x=base();x.update(kwargs);return x
def expect(*,accepted=True,identity='new_reported_identity',content='fresh',arrival='fresh',causal='ordered',
           content_age=(60,80),arrival_age=(5,10),before=0,after=1,rejection=None):
    return {'record_accepted':accepted,'rejection':rejection,'identity_status':identity,
            'counts_as_new_reported_sample':accepted and identity=='new_reported_identity',
            'content_freshness':content,'arrival_freshness':arrival,'causal_order':causal,
            'content_age_ns':list(content_age) if content_age is not None else None,
            'arrival_age_ns':list(arrival_age) if arrival_age is not None else None,
            'ledger_entries_before':before,'ledger_entries_after':after,
            'physical_confirmation':False,'physical_consumed_bytes':None,
            'independent_observation':None,'measurement_validity':'not_assessed',
            'claim_scope':'declared_metadata_and_local_ledger_only'}
def rejection(code,before=0):
    return expect(accepted=False,identity='not_committed',content='not_evaluated',arrival='not_evaluated',
                  causal='not_evaluated',content_age=None,arrival_age=None,before=before,after=before,rejection=code)

cases=[]
def add(name,purpose,samples,expected):
    cases.append({'case_id':name,'purpose':purpose,'ledger_scope':'case-local-empty-at-start',
      'judgment':{'clock_domain':'mono-A','clock_epoch':'boot-A','now_ns':1000},
      'policy':{'max_content_age_ns':100,'max_arrival_age_ns':20},'samples':samples,'expected':expected})
add('C01_fresh_baseline','Both complete age intervals are within the declared limits.',[base()],[expect()])
add('C02_new_arrival_old_content','Recent arrival does not refresh acquisition time.',
    [changed(acquisition=interval(800,850))],[expect(content='stale',content_age=(150,200))])
add('C03_content_boundary_inclusive','Upper age bound equal to the limit is fresh.',
    [changed(acquisition=interval(900,920))],[expect(content_age=(80,100))])
add('C04_content_stale_strict','Lower age bound strictly above the limit is stale.',
    [changed(acquisition=interval(870,899))],[expect(content='stale',content_age=(101,130))])
add('C05_content_boundary_crossing','An age interval crossing the policy limit is indeterminate.',
    [changed(acquisition=interval(880,920))],[expect(content='indeterminate',content_age=(80,120))])
add('C06_old_arrival','Content and arrival ages are evaluated separately.',
    [changed(receipt=interval(960,970))],[expect(arrival='stale',arrival_age=(30,40))])
add('C07_equal_values_distinct_acquisitions','Equal payload bytes do not imply a frozen sample.',
    [base(),changed(sample_id='sample-11',sequence=11,envelope_id='envelope-2',
                    acquisition=interval(960,970),receipt=interval(996,998))],
    [expect(),expect(content_age=(30,40),arrival_age=(2,4),before=1,after=2)])
add('C08_retransmitted_identity','New envelope and receipt do not create a new sample identity.',
    [base(),changed(envelope_id='envelope-2',receipt=interval(997,999))],
    [expect(),expect(identity='repeated_reported_identity',arrival_age=(1,3),before=1,after=1)])
p=changed(envelope_id='envelope-2',payload='{"x":1,"y":0,"z":0}')
p['payload_sha256']=hashlib.sha256(p['payload'].encode()).hexdigest()
add('C09_identity_payload_conflict','A previously bound identity cannot change payload.',
    [base(),p],[expect(),rejection('identity_binding_conflict',1)])
add('C10_identity_object_revision_conflict','A sample identity cannot silently move to another object revision.',
    [base(),changed(envelope_id='envelope-2',object_revision='fixture-r2')],
    [expect(),rejection('identity_binding_conflict',1)])
add('C11_sequence_alias','Within an acquisition epoch the same sequence cannot name a different sample.',
    [base(),changed(envelope_id='envelope-2',sample_id='different-sample')],
    [expect(),rejection('sequence_identity_conflict',1)])
add('C12_incomparable_acquisition_clock','Clock-domain mismatch is not repaired by invented offsets.',
    [changed(acquisition=interval(920,940,domain='remote-clock'))],
    [expect(content='indeterminate',content_age=None,causal='incomparable')])
add('C13_new_epoch_without_clock_map','New acquisition epoch can distinguish identity while age remains incomparable.',
    [base(),changed(envelope_id='envelope-2',acquisition_epoch='boot-B',
                    acquisition=interval(1,2,epoch='boot-B'))],
    [expect(),expect(content='indeterminate',content_age=None,causal='incomparable',before=1,after=2)])
add('C14_definitely_future_acquisition','Entire acquisition interval after judgment is inconsistent.',
    [changed(acquisition=interval(1001,1002))],
    [expect(accepted=False,identity='not_committed',content='inconsistent',causal='inconsistent',
            content_age=(-2,-1),before=0,after=0,rejection='acquisition_definitely_future')])
add('C15_acquisition_straddles_judgment','Future-overlapping uncertainty is preserved, never clamped to zero.',
    [changed(acquisition=interval(990,1010),receipt=interval(995,1000))],
    [expect(content='indeterminate',causal='overlap_indeterminate',content_age=(-10,10),arrival_age=(0,5))])
add('C16_definitely_future_receipt','Entire receipt interval after judgment is inconsistent.',
    [changed(receipt=interval(1001,1002))],
    [expect(accepted=False,identity='not_committed',arrival='inconsistent',causal='inconsistent',
            arrival_age=(-2,-1),before=0,after=0,rejection='receipt_definitely_future')])
add('C17_impossible_acquisition_receipt_order','Acquisition certainly after receipt is a causal inconsistency.',
    [changed(acquisition=interval(970,980),receipt=interval(950,960))],
    [expect(accepted=False,identity='not_committed',arrival='stale',causal='inconsistent',
            content_age=(20,30),arrival_age=(40,50),before=0,after=0,rejection='acquisition_after_receipt')])
add('C18_payload_hash_mismatch','Hash mismatch cannot be counted as a new record.',
    [changed(payload_sha256='0'*64)],[rejection('payload_hash_mismatch')])

for c in cases:
    ROOT.joinpath('fixtures',c['case_id']+'.json').write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n')
manifest=[{'path':'fixtures/'+c['case_id']+'.json',
           'sha256':hashlib.sha256(ROOT.joinpath('fixtures',c['case_id']+'.json').read_bytes()).hexdigest()}
          for c in cases]
pre={'schema':'GPT2031.R040.freshness-preregistration.v1','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
     'contract_status':'candidate_not_deployed','execution_status':'not_executed','case_count':len(cases),
     'sample_judgments':sum(len(c['samples']) for c in cases),'fixture_expectations_written_before_evaluator':True,
     'scope':'Integer interval arithmetic and local identity ledger under declared metadata. No physical acquisition, GPU or X9 run.',
     'clock_assumption':'Equality of domain and epoch is a supplied protocol assertion, not independent clock calibration.',
     'limits':'Synthetic nanosecond values exercise branches; thresholds do not calibrate any real sensor.',
     'oracle':'Hand-defined expected outputs in each fixture; reference evaluator will be written afterwards.',
     'failure_policy':'Preserve all results and errors. Do not edit these fixtures to obtain a pass.',
     'ordered_rejection_checks':['invalid_shape','payload_hash_mismatch','identity_binding_conflict',
       'sequence_identity_conflict','acquisition_definitely_future','receipt_definitely_future','acquisition_after_receipt'],
     'fixtures':manifest}
ROOT.joinpath('PRE_REGISTRO.json').write_text(json.dumps(pre,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'cases':len(cases),'sample_judgments':sum(len(c['samples']) for c in cases),
  'prereg_sha256':hashlib.sha256(ROOT.joinpath('PRE_REGISTRO.json').read_bytes()).hexdigest()}))
