"""Complete all-attempt postprocessing of the one acquired run."""
import argparse,base64,csv,hashlib,json
from pathlib import Path
from adapter_ledger import replay_adapter
B=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--run-dir',type=Path,default=B/'run_001');args=p.parse_args();R=args.run_dir.resolve()
events=replay_adapter(R/'ledger.jsonl');rows=[];checks=[]
check=lambda name,ok:checks.append({'name':name,'passed':bool(ok)})
starts=[e for e in events if e['kind']=='started'];check('twelve_started',len(starts)==12)
denom={str(s):{'N':0,'K_valid_known_by_deadline':0} for s in [0,1,None]}
for start in starts:
    aid=start['attempt_id'];st=start['data'];es=[e for e in events if e['attempt_id']==aid];work=R/'processes'/aid
    proc=next(e for e in es if e['kind']=='process_started');request=next(e for e in es if e['kind']=='request_written')
    decision=next(e for e in es if e['kind']=='decision');horizon=next(e for e in es if e['kind']=='horizon');d=decision['data']['snapshot'];h=horizon['data']['snapshot']
    exit_event=next(e for e in es if e['kind']=='process_exited');receipts=[e for e in es if e['kind']=='received'];receipt=receipts[0] if receipts else None
    check(aid+'_start_before_process_and_request',start['seq']<proc['seq']<request['seq'])
    for stream in ['stdout','stderr']:
        raw=(work/(stream+'.bin')).read_bytes();chunks=[base64.b64decode(e['data']['raw_base64']) for e in es if e['kind']==stream+'_chunk']
        check(aid+'_'+stream+'_complete_bytes',b''.join(chunks)==raw)
    check(aid+'_request_bytes_complete',base64.b64decode(request['data']['raw_base64'])==(work/'stdin.bin').read_bytes())
    check(aid+'_physical_state_unknown',d['physical_current_state'] is None and h['physical_current_state'] is None and d['fresh_physical_observation']=='not_demonstrated' and not d['physical_age_estimated'])
    check(aid+'_same_declared_reference_at_horizon',d['declared_record_state']==h['declared_record_state']==st['record_reference']['state'])
    key=str(d['declared_record_state']);denom[key]['N']+=1;denom[key]['K_valid_known_by_deadline']+=bool(d['valid_on_time_receipt_seqs'])
    valid=receipt is not None and receipt['data']['validation']['valid'];observed=receipt['data']['receipt_time']['ns'] if receipt else None
    state=d['declared_record_state'];signal=d['consumed_signal']
    rows.append({'attempt_id':aid,'case_id':st['selector']['case_id'],'k':st['selector']['k'],'mode':st['controlled_mode'],'reference_scope':d['record_reference_scope'],
        'declared_record_state':state if state is not None else 'unknown_by_control','physical_current_state':'unknown','fresh_physical_observation':'not_demonstrated',
        'model_step_start_s':st['record_reference']['model_event_time']['step_start_s'],'model_step_end_s':st['record_reference']['model_event_time']['step_end_s'],
        'request_observer_ns':st['request_time']['ns'],'deadline_observer_ns':st['deadline']['ns'],'horizon_observer_ns':st['horizon']['ns'],
        'complete_stdout_observer_ns':observed if observed is not None else '',
        'receipt_recorded_known_ns':receipt['recorded_time']['ns'] if receipt else '',
        'decision_used_observer_ns':decision['data']['used_time']['ns'],
        'request_to_complete_stdout_ns':observed-st['request_time']['ns'] if observed is not None else '',
        'deadline_outcome':d['deadline_outcome'],'valid_payload_observed':valid,'valid_payload_known_by_deadline':bool(d['valid_on_time_receipt_seqs']),
        'valid_payload_seen_by_horizon':h['valid_records_observed'],'valid_late_payload_seen_by_horizon':len(h['valid_late_receipt_seqs']),
        'signal_consumed_kg_per_step':signal['value'] if signal is not None else '',
        'stdout_bytes':(work/'stdout.bin').stat().st_size,'stderr_bytes':(work/'stderr.bin').stat().st_size,'process_returncode':exit_event['data']['returncode'],
        'terminated_by_control_or_horizon':any(e['kind']=='termination_requested' for e in es),
        'child_packet_creation_claim_present':valid and 'packet_creation_claim' in receipt['data']['validation'],
        'child_to_observer_calibration':False,'model_to_observer_calibration':False})
with (R/'TODAS_TENTATIVAS.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
summary={'attempts':len(rows),'events':len(events),'decisions':sum(e['kind']=='decision' for e in events),'horizons':sum(e['kind']=='horizon' for e in events),
    'valid_payloads_observed':sum(r['valid_payload_observed'] for r in rows),'valid_payloads_known_by_deadline':sum(r['valid_payload_known_by_deadline'] for r in rows),
    'valid_late_payloads_seen_by_horizon':sum(r['valid_late_payload_seen_by_horizon'] for r in rows),'nonempty_stdout':sum(r['stdout_bytes']>0 for r in rows),
    'zero_signal_consumed':sum(r['valid_payload_known_by_deadline'] and r['signal_consumed_kg_per_step']=='0' for r in rows),
    'denominators':denom,'physical_observations':0,'new_numerical_simulations':0,'excluded_attempts':0,
    'checks_passed':sum(c['passed'] for c in checks),'checks_total':len(checks),'checks':checks,
    'raw_ledger_sha256':hashlib.sha256((R/'ledger.jsonl').read_bytes()).hexdigest()}
(R/'ANALISE_COMPLETA.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='checks'},indent=2))
if not all(c['passed'] for c in checks):raise SystemExit('Verification failure preserved')
