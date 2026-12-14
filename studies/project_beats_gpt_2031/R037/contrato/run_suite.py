#!/usr/bin/env python3
"""Run the declared finite fixture suite; preserve every CLI byte and exit code."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parent

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args()
 out=ROOT/args.output
 if out.exists():raise SystemExit('Refusing to overwrite previous run')
 out.mkdir(parents=True)
 expected=json.loads((ROOT/'EXPECTED.json').read_text())['cases']
 report={'started_at_utc':datetime.now(timezone.utc).isoformat(),'suite':'20 predeclared offline cases','validator_sha256':hashlib.sha256((ROOT/'validator.py').read_bytes()).hexdigest(),'cases':[],'new_process_campaigns':0,'new_simulation_steps':0}
 for item in expected:
  command=[sys.executable,str(ROOT/'validator.py'),str(ROOT/item['file'])]
  run=subprocess.run(command,capture_output=True,timeout=5)
  name=item['case']
  (out/(name+'.stdout.json')).write_bytes(run.stdout)
  (out/(name+'.stderr.bin')).write_bytes(run.stderr)
  (out/(name+'.exit.json')).write_text(json.dumps({'command':command,'returncode':run.returncode,'stdout_bytes':len(run.stdout),'stderr_bytes':len(run.stderr)},indent=2)+'\n')
  actual=json.loads(run.stdout)
  code=actual['failure']['code'] if actual['failure'] else None
  failures=[]
  if actual['accepted'] != item['accepted']:failures.append('accepted mismatch')
  if code != item['failure_code']:failures.append('failure code mismatch')
  if run.returncode != (0 if item['accepted'] else 2):failures.append('CLI exit mismatch')
  if run.stderr:failures.append('unexpected stderr')
  for k,v in item['checks'].items():
   if actual['final'].get(k)!=v:failures.append(k+' mismatch')
  if actual['final'] and actual['final']['physical_consumed_bytes'] is not None:failures.append('physical count invented')
  report['cases'].append({'case':name,'expected':item,'actual_accepted':actual['accepted'],'actual_failure_code':code,'returncode':run.returncode,'passed':not failures,'failures':failures,'accepted_events':actual['accepted_events'],'final':actual['final']})
 report['passed']=sum(x['passed'] for x in report['cases']);report['total']=len(report['cases']);report['finished_at_utc']=datetime.now(timezone.utc).isoformat()
 (out/'JULGAMENTO.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'passed':report['passed'],'total':report['total'],'output':str(out),'validator_sha256':report['validator_sha256'],'failures':[x['case'] for x in report['cases'] if not x['passed']]},indent=2))
 return 0 if report['passed']==report['total'] else 1
if __name__=='__main__':sys.exit(main())
