#!/usr/bin/env python3
"""One finite CLI pass; retain every input reference, byte and return code."""
from pathlib import Path
import argparse,datetime,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);a=ap.parse_args()
    out=ROOT/a.output;out.mkdir(parents=True,exist_ok=False)
    entries=json.loads((ROOT/'EXPECTED_OFFLINE.json').read_text())['cases'];results=[]
    began=datetime.datetime.now(datetime.timezone.utc).isoformat()
    for e in entries:
        argv=[sys.executable,str(ROOT/e['validator']),str(ROOT/e['fixture'])]
        run=subprocess.run(argv,capture_output=True,timeout=8)
        (out/(e['id']+'.stdout.json')).write_bytes(run.stdout)
        (out/(e['id']+'.stderr.bin')).write_bytes(run.stderr)
        cmd={'argv':argv,'returncode':run.returncode,'stdout_bytes':len(run.stdout),'stderr_bytes':len(run.stderr)}
        (out/(e['id']+'.command.json')).write_text(json.dumps(cmd,indent=2)+'\n')
        actual=json.loads(run.stdout);reason=actual['failure']['code'] if actual['failure'] else None
        checks={'accepted':actual['accepted']==e['accepted'],'failure_code':reason==e['failure_code'],'CLI':run.returncode==(0 if e['accepted'] else 2),'stderr_empty':not run.stderr}
        for k,v in e['checks'].items():checks['state_'+k]=actual['final'][k]==v
        results.append({'id':e['id'],'expected':e,'actual_accepted':actual['accepted'],'actual_reason':reason,'checks':checks,'passed':all(checks.values())})
    report={'started_at_utc':began,'finished_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':results,'passed':sum(x['passed'] for x in results),'total':len(results),'R038_total':8,'historical_comparisons':1,'validator_sha256':hashlib.sha256((ROOT/'validator.py').read_bytes()).hexdigest(),'actual_pipe_campaigns_by_this_runner':0}
    (out/'JULGAMENTO_OFFLINE.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='cases'},indent=2))
    return 0 if report['passed']==report['total'] else 1
if __name__=='__main__':sys.exit(main())
