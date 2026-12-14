#!/usr/bin/env python3
"""Run own finite documents through preserved validator CLIs; no OS campaign."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parent

def sha(b):
    return hashlib.sha256(b).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args()
    out=ROOT/args.output
    if out.exists():raise SystemExit('Refusing to overwrite review run')
    out.mkdir(parents=True)
    expectations=json.loads((ROOT/'EXPECTED_PRE_EXECUTION.json').read_text())
    report={'round':'R038','started_at_utc':datetime.now(timezone.utc).isoformat(),
            'expected_sha256':sha((ROOT/'EXPECTED_PRE_EXECUTION.json').read_bytes()),
            'new_validator_sha256':sha((ROOT/'vendor/validator_r038.py').read_bytes()),
            'baseline_validator_sha256':sha((ROOT/'vendor/validator_r037.py').read_bytes()),
            'new_os_campaigns':0,'new_cases':[],'baseline_R037':[]}
    for group,validator in [('new_cases','validator_r038.py'),('baseline_R037','validator_r037.py')]:
        for e in expectations[group]:
            p=ROOT/e['file'];doc=json.loads(p.read_text())
            assert sha(p.read_bytes())==e['input_sha256'],'Fixture changed before run'
            dest=out/e['id'];dest.mkdir()
            command=[sys.executable,str(ROOT/'vendor'/validator),str(p)]
            run=subprocess.run(command,capture_output=True,timeout=10)
            (dest/'stdout.bin').write_bytes(run.stdout);(dest/'stderr.bin').write_bytes(run.stderr)
            command_receipt={'argv':command,'returncode':run.returncode,
                             'stdout_bytes':len(run.stdout),'stderr_bytes':len(run.stderr),
                             'stdout_sha256':sha(run.stdout),'stderr_sha256':sha(run.stderr)}
            (dest/'COMMAND.json').write_text(json.dumps(command_receipt,indent=2)+'\n')
            actual=json.loads(run.stdout)
            code=actual['failure']['code'] if actual.get('failure') else None
            checks={'stdout_json':type(actual) is dict,'stderr_empty':run.stderr==b'',
                    'cli_exit':run.returncode==(0 if e['expected_accepted'] else 2),
                    'accepted':actual.get('accepted') is e['expected_accepted'],
                    'failure_code':code==e['expected_failure_code']}
            final=actual.get('final')
            for key,value in e['expected_final'].items():
                checks['final_'+key]=type(final) is dict and final.get(key)==value
            snaps=actual.get('snapshots',[])
            checks['physical_unknown_in_preserved_prefixes']=all(s.get('physical_consumed_bytes') is None for s in snaps)
            checks['direct_absent_not_zero']=all(s['evidence_status']['direct_ack']['status']=='absent' and s['evidence_status']['direct_ack']['covered_bytes'] is None
                                               for s in snaps if s['direct_ack_coverage_bytes']==0)
            if e['expected_accepted']:
                checks['all_events_accepted']=actual.get('accepted_events')==len(doc['events'])
                checks['all_prefixes_preserved']=len(snaps)==len(doc['events'])+1
            elif 'no_final' not in e['extra_checks']:
                checks['last_event_rejected_without_application']=actual.get('accepted_events')==len(doc['events'])-1 and len(snaps)==len(doc['events'])
            if 'no_final' in e['extra_checks']:
                checks['no_initialized_state']=final is None and snaps==[] and actual.get('accepted_events')==0
            if 'evidence_snapshots' in e['extra_checks']:
                checks['earlier_evidence_unchanged']=len(snaps)==6 and all(s['inferred_coverage_bytes']==0 and s['retrospective_coverage_bytes']==0 for s in snaps[:4])
                checks['inferred_own_cut']=len(snaps)==6 and snaps[4]['inferred_coverage_bytes']==256 and snaps[4]['retrospective_coverage_bytes']==0
                checks['retrospective_own_cut']=len(snaps)==6 and snaps[5]['retrospective_coverage_bytes']==256
            report[group].append({'id':e['id'],'passed':all(checks.values()),'checks':checks,
                                  'actual_accepted':actual.get('accepted'),'failure':actual.get('failure'),
                                  'final':final,'command':command_receipt})
    report['finished_at_utc']=datetime.now(timezone.utc).isoformat()
    report['summary']={g:{'passed':sum(c['passed'] for c in report[g]),'total':len(report[g]),
                          'expected_positive':sum(c['expected_accepted'] for c in expectations[g])}
                       for g in ['new_cases','baseline_R037']}
    report['all_passed']=all(c['passed'] for g in ['new_cases','baseline_R037'] for c in report[g])
    (out/'JULGAMENTO_REVISAO.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'summary':report['summary'],'all_passed':report['all_passed'],
                     'failed':[c['id'] for g in ['new_cases','baseline_R037'] for c in report[g] if not c['passed']]}))
    return 0 if report['all_passed'] else 1

if __name__=='__main__':
    sys.exit(main())
