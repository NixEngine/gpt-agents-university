"""Preserve v1, preregister the review-driven v1.1 correction before code change."""
from pathlib import Path
import copy,datetime,hashlib,json
ROOT=Path(__file__).parent
files=[]
for p in sorted(ROOT.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts or 'revision_002' in p.parts:continue
    if p.name in {'BASELINE_MANIFEST.json','prepare_revision_002.py'}:continue
    b=p.read_bytes();files.append({'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(ROOT/'BASELINE_MANIFEST.json').write_text(json.dumps({'status':'preserved_original_v1_with_known_C16_oracle_error',
 'created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files},indent=2)+'\n')
R=ROOT/'revision_002';R.mkdir(exist_ok=False);(R/'fixtures').mkdir()
for p in sorted((ROOT/'fixtures').glob('*.json')):
    data=json.loads(p.read_text())
    if data['case_id']=='C16_definitely_future_receipt':
        data['expected'][0]['causal_order']='ordered'
        data['purpose']='Receipt is wholly after judgment, while acquisition precedes receipt; reject without conflating these axes.'
    (R/'fixtures'/p.name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
case=json.loads((ROOT/'fixtures/C14_definitely_future_acquisition.json').read_text())
case['case_id']='C19_both_future_but_ordered'
case['purpose']='Both intervals are wholly in the future, but acquisition precedes receipt; preserve ordered relative chronology and reject against judgment.'
case['samples'][0]['receipt'].update(start_ns=1003,end_ns=1004)
case['expected'][0].update(causal_order='ordered',arrival_freshness='inconsistent',arrival_age_ns=[-4,-3])
(R/'fixtures'/('C19_both_future_but_ordered.json')).write_text(json.dumps(case,ensure_ascii=False,indent=2)+'\n')
fixture_list=[]
for p in sorted((R/'fixtures').glob('*.json')):
    fixture_list.append({'path':'fixtures/'+p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
pre={'schema':'GPT2031.R040.freshness-preregistration.v1.1',
 'created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'contract_status':'candidate_not_deployed','execution_status':'not_executed','case_count':19,'sample_judgments':25,
 'previous_preregistration':'../PRE_REGISTRO.json',
 'previous_preregistration_sha256':hashlib.sha256((ROOT/'PRE_REGISTRO.json').read_bytes()).hexdigest(),
 'change_reason':'Independent review found that original C16 expectation and evaluator conflated receipt-after-judgment with acquisition-after-receipt.',
 'changes':['C16 causal_order becomes ordered; receipt freshness remains inconsistent; record remains rejected; ledger remains unchanged.',
  'C19 directly exercises the acquisition-in-future branch with acquisition and receipt both future but mutually ordered.'],
 'frozen_baseline':'../BASELINE_MANIFEST.json',
 'expected_semantic_effect':'Preserve causal_order from acquisition versus receipt; future rejection against judgment does not overwrite that independent relation.',
 'scope':'One reference rerun after a concrete semantic defect. No physical measurement, X9 or GPU execution.',
 'oracle':'v1 expectations retained byte-identically except C16, plus a hand-specified C19; corroborated by the separate interval-enumeration review.',
 'failure_policy':'Preserve all outputs and errors. Do not edit this preregistration or fixtures to obtain a pass.',
 'fixtures':fixture_list}
(R/'PRE_REGISTRO.json').write_text(json.dumps(pre,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'revision':'v1.1','cases':19,'sample_judgments':25,
 'prereg_sha256':hashlib.sha256((R/'PRE_REGISTRO.json').read_bytes()).hexdigest()}))
