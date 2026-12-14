"""Run the fixed independent R037 oracle via the preserved CLI. No producer generator imports."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,json,hashlib,subprocess,sys,shutil
P=Path(__file__).resolve().parent

def H(b):return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--validator',type=Path,default=P/'vendor'/'validator.py');ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 if args.output.exists():raise RuntimeError('New output directory required; preserve old results')
 args.output.mkdir(parents=True)
 expected=json.loads((P/'EXPECTED_PRE_EXECUTION.json').read_text())
 out={'started_at_utc':datetime.now(timezone.utc).isoformat(),'validator_sha256':H(args.validator.read_bytes()),'expected_sha256':H((P/'EXPECTED_PRE_EXECUTION.json').read_bytes()),'new_pipe_campaigns':0,'cases':[]}
 for c in expected['cases']:
  q=args.output/c['id'];q.mkdir()
  cmd=[sys.executable,str(args.validator),str(P/c['path'])]
  run=subprocess.run(cmd,capture_output=True,timeout=10)
  (q/'stdout.bin').write_bytes(run.stdout);(q/'stderr.bin').write_bytes(run.stderr)
  receipt={'argv':cmd,'returncode':run.returncode,'stdout_bytes':len(run.stdout),'stderr_bytes':len(run.stderr),'stdout_sha256':H(run.stdout),'stderr_sha256':H(run.stderr)}
  (q/'COMMAND.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
  checks={};decoded=None
  try:decoded=json.loads(run.stdout);checks['json_object']=type(decoded) is dict
  except Exception as e:checks['json_object']=False;receipt['decode_error']=repr(e)
  checks['no_stderr']=run.stderr==b''
  checks['cli_exit']=run.returncode==(0 if c['accepted'] else 2)
  if type(decoded) is dict:
   checks['verdict']=decoded.get('accepted') is c['accepted']
   checks['failure_consistency']=(decoded.get('failure') is None) if c['accepted'] else (type(decoded.get('failure')) is dict)
   if c['accepted']:
    state=decoded.get('final',{});checks['expected_state']=all(type(state.get(k)) is type(v) and state.get(k)==v for k,v in c['expected_state'].items())
    checks['snapshot_count']=len(decoded.get('snapshots',[]))==len(json.loads((P/c['path']).read_text())['events'])+1
    checks['physical_unknown_all_prefixes']=all(s.get('physical_consumed_bytes','MISSING') is None for s in decoded['snapshots'])
    if c['id']=='P01':checks['no_ack_absent_not_zero']=state['evidence_status']['direct_ack']=={'status':'absent','covered_bytes':None,'coverage_count':0}
    if c['id'] in ['P21','P22']:
     channel='inferred_coverage_bytes' if c['id']=='P21' else 'retrospective_coverage_bytes'
     checks['prefix_immutable']=all(s[channel]==0 for s in decoded['snapshots'][:-1]) and decoded['snapshots'][-1][channel]==256
     checks['not_direct_ack']=state['direct_ack_count_unique']==0
    if c['id']=='P19':checks['union_oracle']=state['direct_ack_coverage_bytes']==len(set(range(256))|set(range(128,384)))
   else:
    checks['prefix_reported']=type(decoded.get('accepted_events')) is int
  passed=all(checks.values())
  out['cases'].append({'id':c['id'],'expected_accepted':c['accepted'],'actual_accepted':decoded.get('accepted') if type(decoded) is dict else None,'passed':passed,'checks':checks,'failure':decoded.get('failure') if type(decoded) is dict else None,'command':receipt})
 out['finished_at_utc']=datetime.now(timezone.utc).isoformat();out['passed']=sum(r['passed'] for r in out['cases']);out['total']=len(out['cases']);out['all_passed']=out['passed']==out['total']
 (args.output/'JULGAMENTO_REVISAO.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'passed':out['passed'],'total':out['total'],'failures':[r for r in out['cases'] if not r['passed']],'validator_sha256':out['validator_sha256']},ensure_ascii=False,indent=2))
 return 0 if out['all_passed'] else 1
if __name__=='__main__':sys.exit(main())
