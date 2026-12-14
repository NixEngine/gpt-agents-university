"""One finite reference run; refuses to overwrite the output directory."""
from pathlib import Path
import datetime, hashlib, json, platform, subprocess, sys
from evaluator import evaluate_case

ROOT=Path(__file__).parent
if len(sys.argv)!=2:raise SystemExit('usage: python3 run_suite.py NEW_OUTPUT_DIRECTORY')
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
def reject_duplicates(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate_json_key:'+k)
        d[k]=v
    return d
pre=json.loads((ROOT/'PRE_REGISTRO.json').read_text(),object_pairs_hook=reject_duplicates)
results=[]
for f in pre['fixtures']:
    b=(ROOT/f['path']).read_bytes()
    if hashlib.sha256(b).hexdigest()!=f['sha256']:raise ValueError('fixture_hash_mismatch:'+f['path'])
    case=json.loads(b,object_pairs_hook=reject_duplicates)
    actual=evaluate_case(case)
    row={'case_id':case['case_id'],'input_sha256':f['sha256'],'expected':case['expected'],'actual':actual,
         'matched':actual==case['expected']}
    results.append(row)
    (out/(case['case_id']+'.result.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n')
summary={'schema':'GPT2031.R040.freshness-reference-result.v1',
    'created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'python':platform.python_version(),'cases':len(results),'matched_cases':sum(r['matched'] for r in results),
    'sample_judgments':sum(len(r['actual']) for r in results),
    'matched_sample_judgments':sum(a==e for r in results for a,e in zip(r['actual'],r['expected'])),
    'all_matched':all(r['matched'] for r in results),'new_physical_measurements':0,'new_x9_executions':0,
    'preregistration_sha256':hashlib.sha256((ROOT/'PRE_REGISTRO.json').read_bytes()).hexdigest(),
    'evaluator_sha256':hashlib.sha256((ROOT/'evaluator.py').read_bytes()).hexdigest(),
    'fixture_preservation':'Every fixture SHA256 matched its preregistered value before evaluation.'}
(out/'SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
raise SystemExit(0 if summary['all_matched'] else 1)
