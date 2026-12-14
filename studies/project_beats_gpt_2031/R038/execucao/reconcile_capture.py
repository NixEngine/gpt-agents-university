#!/usr/bin/env python3
"""Read-only reconciliation of complete retained bytes; no campaign execution."""
from pathlib import Path
import argparse,datetime,hashlib,json
ROOT=Path(__file__).resolve().parent
def sh(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    source=ROOT/a.run;out=ROOT/a.output
    if out.exists():raise SystemExit('Refusing to overwrite reconciliation')
    cfg=json.loads((source/'CONFIG.json').read_text());results=[];counts=[]
    for cid in ['C01','C02','C03','C04']:
        r=source/cid;s=json.loads((r/'CONTROLLER_SNAPSHOT.json').read_text());cl=json.loads((r/'cleanup_sidecar.json').read_text())
        observer=[json.loads(x) for x in (r/'observer.jsonl').read_bytes().splitlines()];child=[json.loads(x) for x in (r/'child.jsonl').read_bytes().splitlines()]
        intended=(r/'intended.bin').read_bytes();consumed=(r/'consumed.bin').read_bytes();read_files=sorted((r/'reads').glob('*.bin'))
        checks={}
        checks['journal_identity_and_sequence']=all(e['seq']==i and e['run_id']==cfg['run_id'] and e['case_id']==cid for i,e in enumerate(observer))
        checks['child_journal_identity_and_sequence']=all(e['seq']==i and e['run_id']==cfg['run_id'] and e['case_id']==cid for i,e in enumerate(child))
        expected=b''.join(i.to_bytes(8,'big')+hashlib.shake_256(b'R038 capture block '+cid.encode()+i.to_bytes(8,'big')).digest(248) for i in range(len(intended)//256))
        checks['full_intended_bytes']=intended==expected and len(intended)==s['intended_bytes']
        blocks=[intended[i:i+256] for i in range(0,len(intended),256)]
        checks['distinct_indexed_complete_blocks']=len(set(blocks))==len(blocks) and all(b[:8]==i.to_bytes(8,'big') for i,b in enumerate(blocks))
        checks['read_files_equal_consumed']=b''.join(f.read_bytes() for f in read_files)==consumed
        checks['consumed_is_intended_prefix']=consumed==intended[:len(consumed)]
        checks['sent_commands_equal_received']=(r/'sent_commands.bin').read_bytes()==(r/'received_commands.bin').read_bytes()
        cmdbytes=[json.loads(x) for x in (r/'sent_commands.bin').read_bytes().splitlines()]
        checks['commands_match_snapshot']=cmdbytes==s['commands']
        ackbytes=[json.loads(x) for x in (r/'stdout.bin').read_bytes().splitlines()]
        checks['observed_ack_bytes_match_snapshot']=ackbytes==s['acks_observed_before_cleanup']
        acks=[x for x in ackbytes if x['kind']=='ACK']
        checks['all_ACKs_match_content']=all(bytes.fromhex(x['data_hex'])==intended[x['start']:x['start']+x['count']] and len(bytes.fromhex(x['data_hex']))==x['count'] and sh(bytes.fromhex(x['data_hex']))==x['sha256'] for x in acks)
        writes=s['writes'];cursor=0;accepted=[];consistent=True
        for w in writes:
            requested=(r/'writes'/(w['write_id']+'.requested.bin')).read_bytes();got=(r/'writes'/(w['write_id']+'.accepted.bin')).read_bytes()
            consistent &= w['offset']==cursor and requested==intended[cursor:] and len(requested)==w['requested'] and w['begin_ns']<=w['end_ns']
            if w['returned'] is None:consistent &= got==b'' and w['errno'] in [11,32]
            else:consistent &= type(w['returned']) is int and 0<w['returned']<=len(requested) and got==requested[:w['returned']];cursor+=w['returned']
            accepted.append(got)
        checks['complete_write_bytes_and_cursor']=consistent and cursor==s['accepted_bytes'] and b''.join(accepted)==intended[:cursor]
        wresults=[e['data'] for e in observer if e['kind']=='write_result'];wintents=[e['data'] for e in observer if e['kind']=='write_intent']
        checks['all_write_intents_have_results']=wresults==writes and len(wintents)==len(writes) and all(i['write_id']==w['write_id'] and i['requested']==w['requested'] and i['offset']==w['offset'] for i,w in zip(wintents,writes))
        checks['command_and_write_budgets']=len(writes)<=8 and len(s['commands'])<=8
        checks['cleanup_reaped_owned_child']=cl['child_reaped'] and s['child_reaped'] and cl['returncode']==s['child_returncode'] and not cl['errors']
        checks['cleanup_order']=cl['started_monotonic_ns']<=cl['finished_monotonic_ns'] and all(cl['actions'][i]['monotonic_ns']<=cl['actions'][i+1]['monotonic_ns'] for i in range(len(cl['actions'])-1))
        checks['captured_stderr_empty']=(r/'stderr.bin').read_bytes()==b''
        if cid=='C01':
            checks['partial_EAGAIN_then_progress']=len(writes)==3 and 0<writes[0]['returned']<writes[0]['requested'] and writes[1]['returned'] is None and writes[1]['errno']==11 and writes[2]['offset']==writes[0]['returned'] and writes[2]['returned']>0
            permits=[e for e in observer if e['kind']=='retry_permission']
            checks['permission_between_block_and_retry']=len(permits)==1 and permits[0]['data']['calls_used']==2 and permits[0]['data']['calls_used']<permits[0]['data']['max_write_calls'] and permits[0]['data']['retries_used']<permits[0]['data']['max_retries'] and writes[1]['end_ns']<permits[0]['monotonic_ns']<writes[2]['begin_ns']
            checks['new_ACK_before_permission']=len(acks)==2 and len(permits)==1 and any(e['kind']=='ack_observed' and e['data']['message'].get('read_id')==permits[0]['data']['basis_read_id'] and e['monotonic_ns']<permits[0]['monotonic_ns'] for e in observer)
            checks['full_observed_local_read']=len(consumed)==len(intended)==2*s['effective_pipe_capacity'] and s['child_returncode']==0 and s['script_steps_completed']
        elif cid=='C02':
            checks['EPIPE_after_close']=len(writes)==1 and writes[0]['returned'] is None and writes[0]['errno']==32 and any(e['kind']=='ack_observed' and e['data']['message']['kind']=='CLOSED' and e['monotonic_ns']<writes[0]['begin_ns'] for e in observer)
            checks['no_consumed_bytes_and_normal_exit']=len(consumed)==0 and s['child_returncode']==0 and s['script_steps_completed']
        elif cid=='C03':
            checks['injected_failure_preserved']=s['failure']['type']=='InjectedJournalFailure' and b'journal_failure_probe' in (r/'controller_error.txt').read_bytes()
            checks['live_child_before_injection']=s['child_alive_before_injection'] is True and observer[-1]['kind']=='journal_failure_armed' and observer[-1]['data']['child_alive'] is True
            checks['no_fabricated_post_failure_journal_event']=not any(e['kind'] in ['journal_failure_probe','cleanup','terminate_intent','process_reaped'] for e in observer) and not s['script_steps_completed']
            checks['termination_reaped_after_failure']=cl['returncode']==-15 and any(x['kind']=='terminate_intent' for x in cl['actions']) and any(x['kind']=='wait_after_terminate' for x in cl['actions']) and cl['started_monotonic_ns']>s['failure']['observed_monotonic_ns']
            checks['no_data_write_or_command_started']=not writes and not s['commands'] and len(consumed)==0
        elif cid=='C04':
            checks['normal_256_byte_control']=len(writes)==1 and writes[0]['returned']==256 and consumed==intended and len(consumed)==256 and len(acks)==1 and s['child_returncode']==0 and s['script_steps_completed']
        results.append({'case_id':cid,'checks':checks,'passed':all(checks.values()),'accepted_bytes':cursor,'consumed_file_bytes':len(consumed),'write_calls':len(writes),'direct_ACKs':len(acks),'child_returncode':s['child_returncode'],'child_reaped':s['child_reaped'],'observer_events':len(observer),'child_events':len(child)})
    allfiles=[p for p in source.rglob('*') if p.is_file()]
    report={'round':'R038','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'analysis_authored_after_capture':True,'case_expectations_predefined_in':'CONTRATO_R038.md','campaign_rerun':False,'cases':results,'all_cases_passed':all(x['passed'] for x in results),'checks_passed':sum(sum(c['checks'].values()) for c in results),'checks_total':sum(len(c['checks']) for c in results),'raw_files':len(allfiles),'raw_bytes':sum(p.stat().st_size for p in allfiles),'empty_raw_files':sum(p.stat().st_size==0 for p in allfiles),'physical_external_effect':None,'adapter_to_offline_contract_executed':False}
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='cases'},indent=2));return 0 if report['all_cases_passed'] else 1
if __name__=='__main__':raise SystemExit(main())
