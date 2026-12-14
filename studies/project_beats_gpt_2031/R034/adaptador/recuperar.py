"""Read-only prefix recovery. Never invokes a producer or repeats any effect."""
import argparse,hashlib,json,uuid,datetime
from pathlib import Path
from lifecycle import validate_lifecycle

def recover(source,output):
    source=Path(source);output=Path(output);original=source.read_bytes();before=hashlib.sha256(original).hexdigest();output.mkdir(exist_ok=False)
    h=[];offset=0;reason=None
    for line in original.splitlines(keepends=True):
        if not line.endswith(b'\n'):reason='truncated_line';break
        try:
            e=json.loads(line);validate_lifecycle(e,h)
        except (ValueError,KeyError,TypeError,UnicodeError) as error:reason=type(error).__name__+': '+str(error);break
        h.append(e);offset+=len(line)
    tail=original[offset:];(output/'PREFIX_VERIFICADO.jsonl').write_bytes(original[:offset]);(output/'TAIL_PRESERVADO.bin').write_bytes(tail)
    attempts=[]
    for start in [e for e in h if e['kind']=='started']:
        aid=start['attempt_id'];es=[e for e in h if e['attempt_id']==aid];intents=[e for e in es if e['kind']=='write_intent'];results=[e for e in es if e['kind'] in {'write_progress','write_failed'}]
        pending=[e['data']['write_id'] for e in intents if not any(r['data']['write_id']==e['data']['write_id'] for r in results)]
        attempts.append({'attempt_id':aid,'run_id':start['data']['run_id'],'source_clock_id':start['recorded_time']['clock_id'],'source_epoch_id':start['recorded_time']['epoch_id'],
            'verified_started_seq':start['seq'],'process_creation_confirmation_recorded':any(e['kind']=='process_started' for e in es),
            'spawn_failure_recorded':any(e['kind']=='spawn_failed' for e in es),'write_result_confirmed_bytes':sum(e['data']['accepted_bytes'] for e in es if e['kind']=='write_progress'),
            'write_pending_effect_unknown':pending,'absence_of_spawn_confirmation_proves_no_child':False,'absence_of_write_result_proves_no_bytes':False,
            'child_ack_recorded':any(e['kind']=='child_ack' for e in es),'write_success_proves_read':False,'recorded_decision':next((e['data']['snapshot'] for e in es if e['kind']=='decision'),None),
            'recorded_horizon':next((e['data']['snapshot'] for e in es if e['kind']=='horizon'),None),'finalization_recorded':any(e['kind']=='attempt_finalized' for e in es),
            'recovery_action':'report_only_no_effect_repeated','physical_current_state':None})
    report={'recovery_id':'recovery-'+str(uuid.uuid4()),'created_utc_documentary':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_sha256':before,'source_bytes':len(original),'verified_prefix_events':len(h),'verified_prefix_bytes':offset,'tail_bytes':len(tail),'tail_sha256':hashlib.sha256(tail).hexdigest(),'stop_reason':reason,'source_unchanged':source.read_bytes()==original,'new_clock_compared_to_original':False,'producer_invocations':0,'write_retries':0,'pid_cleanup_actions':0,'confirmed_started':len(attempts),'total_denominator_beyond_prefix_unknown':bool(tail),'attempts':attempts}
    (output/'RECUPERACAO.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if not report['source_unchanged']:raise RuntimeError('source changed concurrently')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--output-dir',required=True,type=Path);a=p.parse_args();r=recover(a.source,a.output_dir);print(json.dumps({k:v for k,v in r.items() if k!='attempts'},indent=2))
