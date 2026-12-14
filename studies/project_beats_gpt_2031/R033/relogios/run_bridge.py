#!/usr/bin/env python3
"""R033: finite synthetic contract fixtures using the unchanged R027 API.

No physical measurements, no physics replay, no mapping between model time and host time.
The legacy source_kind literal is exercised only inside explicitly synthetic fixtures.
"""
from dataclasses import replace
from pathlib import Path
import hashlib
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'vendor/r027'))
sys.dont_write_bytecode=True
from clock_contract import Calibration,ClockSidecar,ContractError,Interval,RefInstant,SourceContext,canonical,wire,sha256

SCOPE='synthetic_contract_fixture'
Q=lambda tick:RefInstant('synthetic-reference','fixture-origin','synthetic-tick',tick)

def observation(name,clock='synthetic-counter',epoch='declared-fixture-epoch',kind='physical_measurement'):
    return canonical({'record_type':'Observation','fixture_scope':SCOPE,'real_measurement':False,
      'record':{'record_id':name,'source_kind':kind,'source_trace':'SYNTHETIC FIXTURE; not an instrument record',
       'observer_id':'synthetic-observer','recipient_id':'synthetic-recipient','value':'SYNTHETIC STATE LABEL',
       'event_time':{'clock':clock,'epoch':epoch,'tick':50},
       'available_at':{'clock':'synthetic-reference','epoch':'fixture-origin','tick':60},
       'received_at':{'clock':'synthetic-reference','epoch':'fixture-origin','tick':61}}})+'\n'

def main():
    source=HERE/'vendor/r027/clock_contract.py'
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    if digest!='e17989ccc8c33280ebfa85f0869b38f91215adb68f27d38d7fc98db77cdce29c':
        raise RuntimeError('Frozen R027 module does not match its expected hash')
    out=HERE/'results'
    out.mkdir(exist_ok=True)
    sidecar=ClockSidecar()
    ctx=SourceContext('synthetic-generation-1','synthetic-tick',Q(0),Q(0),
                      'SYNTHETIC declared generation; no periodic counter; known at fixture cutoff')
    c1=Calibration('synthetic-affine','1','synthetic-counter','declared-fixture-epoch',
      ctx.generation,ctx.unit,'synthetic-reference','fixture-origin','synthetic-tick',
      Interval(1,1),Interval(-2,2),0,100,Q(0),Q(0),
      'SYNTHETIC assumed affine parameters; not a calibration measurement')
    c2=replace(c1,version='2',offset=Interval(-1,1),available_at=Q(105),received_at=Q(106))
    sidecar.add_calibration(c1)
    sidecar.add_calibration(c2)
    raw={
      'baseline':observation('synthetic-event-50'),
      'wrong_domain':observation('synthetic-wrong-domain',clock='unknown-domain'),
      'wrong_epoch':observation('synthetic-wrong-epoch',epoch='other-declared-epoch'),
      'model_kind':observation('synthetic-model-kind',kind='model_time'),
    }
    attempts=[];checks=[];assessments=[]
    def check(name,condition,details=None):
        checks.append({'name':name,'passed':bool(condition),'details':wire(details)})
    def translate(case,key='baseline',version='1',cutoff=100,context=None,expect_rejection=None):
        before=len(sidecar.receipts)
        args={'receipt_id':case,'raw_observation':raw[key],
          'source_context':wire(context or ctx),'calibration_id':'synthetic-affine',
          'version':version,'query_cutoff':wire(Q(cutoff))}
        try:
            receipt=sidecar.translate(case,raw[key],context or ctx,'synthetic-affine',version,Q(cutoff))
        except ContractError as e:
            attempts.append({'case':case,'input':args,'status':'rejected','error':str(e),
                             'receipts_before':before,'receipts_after':len(sidecar.receipts)})
            check(case,expect_rejection is not None and expect_rejection in str(e) and len(sidecar.receipts)==before)
            return None
        attempts.append({'case':case,'input':args,'status':receipt.status,'receipt_sha256':receipt.digest,
                         'receipts_before':before,'receipts_after':len(sidecar.receipts)})
        check(case,expect_rejection is None)
        return receipt
    first=translate('v1_known_at_cutoff')
    if first:
        check('interval_retained',first.reference_interval==Interval(48,52),first.reference_interval)
        for t,want in [(50,'indeterminate'),(52,'within_deadline'),(47,'late')]:
            a=sidecar.assess_deadline(first,Q(t));assessments.append(a)
            check('deadline_'+str(t),a['status']==want,a)
        before_bytes=canonical(first);before_hash=first.digest
    translate('unknown_clock_rejected','wrong_domain',expect_rejection='source clock/epoch/generation/unit mismatch')
    translate('different_epoch_label_rejected','wrong_epoch',expect_rejection='source clock/epoch/generation/unit mismatch')
    translate('model_kind_not_promoted_to_physical','model_kind',expect_rejection='declared physical observation required')
    translate('calibration_unavailable_at_100',version='2',cutoff=100,expect_rejection='calibration unavailable at query cutoff')
    translate('calibration_available_but_not_received_at_105',version='2',cutoff=105,expect_rejection='calibration unavailable at query cutoff')
    translate('context_arrives_after_cutoff',context=replace(ctx,received_at=Q(101)),expect_rejection='source context reference mismatch or unavailable at cutoff')
    later=translate('v2_later_query_at_110',version='2',cutoff=110)
    if first and later:
        check('later_query_preserves_earlier_receipt',first.digest==before_hash and canonical(first)==before_bytes
          and first.raw_observation==later.raw_observation and first.calibration_sha256!=later.calibration_sha256)
        check('new_interval_is_separate_receipt',later.reference_interval==Interval(49,51),later.reference_interval)
    check('no_hardware_authority',all(r.authorizes_action is False for r in sidecar.receipts))
    inputs={'scope':SCOPE,'physical_measurements':0,'calibrations':wire([c1,c2]),'source_context':wire(ctx),
      'raw_observations':raw,'periodic_counter':False,'cycles':None,
      'legacy_kind_warning':'physical_measurement is a required R027 schema literal inside these synthetic fixtures. It does not authenticate origin or make these observations physical measurements.',
      'host_or_model_time_mapping':None}
    (out/'INPUT_FIXTURES.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+'\n')
    (out/'RAW_SYNTHETIC_OBSERVATIONS.jsonl').write_text(''.join(raw.values()))
    (out/'ATTEMPTS.jsonl').write_text(''.join(canonical(x)+'\n' for x in attempts))
    (out/'RECEIPTS.jsonl').write_text(sidecar.to_jsonl())
    (out/'DEADLINE_ASSESSMENTS.jsonl').write_text(''.join(canonical(x)+'\n' for x in assessments))
    result={'scope':SCOPE,'module_sha256':digest,'physical_measurements':0,'physics_simulations':0,
      'host_to_model_calibrations':0,'attempts':len(attempts),'receipts':len(sidecar.receipts),
      'rejected_attempts':sum(x['status']=='rejected' for x in attempts),'deadline_assessments':len(assessments),
      'checks_passed':sum(x['passed'] for x in checks),'checks_total':len(checks),'checks':checks,
      'epoch_authenticated':False,'new_hardware_authority':False}
    (out/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'},ensure_ascii=False,indent=2))
    if any(not x['passed'] for x in checks):raise SystemExit(1)

if __name__=='__main__':main()
