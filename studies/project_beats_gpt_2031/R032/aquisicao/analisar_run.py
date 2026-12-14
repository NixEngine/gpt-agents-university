"""All-attempt table from the one preserved run; no selection or rerun."""
import csv,json,hashlib
from pathlib import Path
from ledger import replay
B=Path(__file__).resolve().parent;R=B/'run_001';events=replay(R/'ledger.jsonl');rows=[]
for start in [e for e in events if e['kind']=='started']:
    aid=start['attempt_id'];es=[e for e in events if e['attempt_id']==aid]
    decision=next(e for e in es if e['kind']=='decision');horizon=next(e for e in es if e['kind']=='horizon')
    d=decision['data']['snapshot'];h=horizon['data']['snapshot']
    generation=next(e for e in es if e['kind']=='generated');received=[e for e in es if e['kind']=='received'];sent=[e for e in es if e['kind']=='sent'];intents=[e for e in es if e['kind']=='send_intent']
    request=start['data']['request_time']['ns'];deadline=start['data']['deadline']['ns'];gen=generation['data']['generation_time']['ns']
    first=received[0]['data']['receipt_time']['ns'] if received else None
    first_known=received[0]['recorded_time']['ns'] if received else None
    first_sent=sent[0]['data']['send_end']['ns'] if sent else None
    used=decision['data']['used_time']['ns']
    row={'attempt_id':aid,'configuration_id':start['data']['configuration_id'],'clock_id':start['recorded_time']['clock_id'],'epoch_id':start['recorded_time']['epoch_id'],
        'request_ns':request,'started_recorded_ns':start['recorded_time']['ns'],'generation_ns':gen,'deadline_ns':deadline,'horizon_ns':start['data']['horizon']['ns'],
        'first_send_intent_ns':intents[0]['data']['send_begin']['ns'] if intents else '',
        'first_send_return_ns':first_sent if first_sent is not None else '',
        'first_userspace_receipt_ns':first if first is not None else '',
        'first_receipt_recorded_known_ns':first_known if first_known is not None else '',
        'decision_used_ns':used,'state_known_at_deadline':d['state_at_request_known_by_cutoff'] if d['state_at_request_known_by_cutoff'] is not None else 'unknown',
        'state_known_at_horizon':h['state_at_request_known_by_cutoff'] if h['state_at_request_known_by_cutoff'] is not None else 'unknown',
        'deadline_outcome':d['deadline_outcome'],'received_datagrams':len(received),'unique_packets':h['unique_packets_received'],'duplicates':len(h['duplicate_receipt_seqs']),
        'late_unique_packets':len(h['late_receipt_seqs']),'no_delivery_observed_by_horizon':h['no_delivery_observed_by_cutoff'],
        'generation_to_first_userspace_receipt_ns':first-gen if first is not None else '',
        'send_return_to_first_userspace_receipt_ns':first-first_sent if first is not None and first_sent is not None else '',
        'receipt_to_known_record_ns':first_known-first if first is not None else '',
        'age_of_consumed_payload_at_decision_ns':used-gen if d['on_time_receipt_seqs'] else '',
        'simulated_payload':True,'artificial_control':True,'physical_state':False}
    rows.append(row)
with (R/'TENTATIVAS_COMPLETAS.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
receipt={'rows':len(rows),'source_ledger_sha256':hashlib.sha256((R/'ledger.jsonl').read_bytes()).hexdigest(),'first_known_is_ledger_record_time':True,'time_intervals_are_application_measurements':True,'no_omitted_attempts':True,'missing_times_empty_with_no_delivery_flag':True}
(R/'DERIVACAO.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
