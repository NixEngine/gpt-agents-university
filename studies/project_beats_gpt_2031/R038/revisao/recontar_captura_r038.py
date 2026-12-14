#!/usr/bin/env python3
"""Read-only recount of preserved capture, never imports/runs capture code.
Criteria and byte oracles were sealed beforehand. This checker was written
after inspecting raw schemas; it does not constitute a new pipe experiment.
"""
import argparse, hashlib, json, sys
from pathlib import Path
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return (json.dumps(o, sort_keys=True, separators=(',', ':'))+'\n').encode()
def readj(p): return json.loads(p.read_bytes())
def lines(p): return [json.loads(x) for x in p.read_bytes().splitlines()]
def inventory(p): return [{'path':str(f.relative_to(p)), 'size':f.stat().st_size, 'sha256':sha(f.read_bytes())} for f in sorted(p.rglob('*')) if f.is_file()]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,default=HERE.parent/'execucao/capture_run_001');ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    if args.output.exists(): raise FileExistsError(args.output)
    src=args.source; before=inventory(src); config=readj(src/'CONFIG.json'); receipt=readj(src/'RUN_RECEIPT.json')
    checks=[]; results=[]; totals={'observer_events':0,'child_events':0,'data_write_calls':0,'read_calls':0,'ack_messages':0,'owned_children_reaped':0,'script_steps_completed':0}
    def ck(name, value, detail=None): checks.append({'check':name,'passed':bool(value),'detail':detail})
    ck('capture_source_precommit',config['source_sha256']==sha((HERE/'vendor/pipe_capture_read_only.py').read_bytes()))
    ck('local_scope',all(config[k] is False for k in ['X9','network','GPU','automatic_rerun']))
    for cid in ['C01','C02','C03','C04']:
        p=src/cid; obs=lines(p/'observer.jsonl'); child=lines(p/'child.jsonl'); snap=readj(p/'CONTROLLER_SNAPSHOT.json'); side=readj(p/'cleanup_sidecar.json')
        def ev(seq,kind): return [x for x in seq if x['kind']==kind]
        def one(seq,kind): return ev(seq,kind)[0]
        for component,seq in [('controller',obs),('child',child)]:
            ck(cid+':identity_order:'+component, all(x['schema']==config['schema'] and x['case_id']==cid and x['run_id']==config['run_id'] and x['component']==component and x['seq']==i for i,x in enumerate(seq)) and [x['monotonic_ns'] for x in seq]==sorted(x['monotonic_ns'] for x in seq))
        pc=one(obs,'pipe_configured')['data']; cap=pc['effective_capacity']; payload=(p/'intended.bin').read_bytes()
        oracle=(HERE/'oracle_payloads'/('C01_max_131072.bin' if cid=='C01' else cid+'_256.bin')).read_bytes()
        expected_len=2*cap if cid=='C01' else 256
        ck(cid+':configured_capacity',pc['requested_capacity']==4096 and pc['setter_return']==cap and cap>0 and cap%256==0 and cap<=65536 and pc['nonblocking'] is True)
        ck(cid+':presealed_payload',len(payload)==expected_len and payload==oracle[:expected_len] and all(int.from_bytes(payload[i:i+8],'big')==i//256 for i in range(0,len(payload),256)))
        wi=ev(obs,'write_intent'); wr=ev(obs,'write_result'); cursor=0; accepted=b''; writeok=len(wi)==len(wr)
        for intent,result in zip(wi,wr):
            d=result['data']; a=intent['data']; wid=d['write_id']; requested=(p/'writes'/(wid+'.requested.bin')).read_bytes(); actual=(p/'writes'/(wid+'.accepted.bin')).read_bytes(); n=d['returned']
            writeok &= a['write_id']==wid and a['offset']==d['offset']==cursor and a['requested']==d['requested']==len(requested) and requested==payload[cursor:] and sha(requested)==a['sha256'] and intent['monotonic_ns']<=d['begin_ns']<=d['end_ns']<=result['monotonic_ns']
            if n is None:
                err=(p/'writes'/(wid+'.error.txt')).read_text(); writeok &= actual==b'' and d['errno'] in [11,32] and d['exception'] in err
            else:
                writeok &= type(n) is int and 0<n<=len(requested) and actual==requested[:n] and d['errno'] is None
                cursor+=n;accepted+=actual
        ck(cid+':writes_cursor_bytes_errors',writeok and [x['data'] for x in wr]==snap['writes'] and cursor==snap['accepted_bytes'] and len(wr)<=config['max_data_writes'])
        ri=ev(child,'read_intent'); rr=ev(child,'read_result'); readfiles=sorted((p/'reads').glob('*.bin')); consumed=(p/'consumed.bin').read_bytes(); readcursor=0; readbytes=b''; readok=len(ri)==len(rr)==len(readfiles)
        for intent,result,f in zip(ri,rr,readfiles):
            d=result['data']; data=f.read_bytes(); readok &= d['offset']==readcursor and d['returned']==d['saved']==len(data) and d['sha256']==sha(data) and data==payload[readcursor:readcursor+len(data)] and intent['data']['read_id']==d['read_id'] and intent['monotonic_ns']<=d['begin_ns']<=d['end_ns']<=result['monotonic_ns'];readcursor+=len(data);readbytes+=data
        ck(cid+':reads_content',readok and readbytes==consumed==accepted)
        ci=ev(obs,'command_intent'); cr=ev(obs,'command_result'); cc=ev(child,'command_received'); commands=[x['data']['command'] for x in ci]; sent=(p/'sent_commands.bin').read_bytes(); received=(p/'received_commands.bin').read_bytes()
        commandok=len(ci)==len(cr)==len(cc)<=config['max_commands'] and commands==[x['data']['command'] for x in cc]==snap['commands'] and sent==received==b''.join(map(canon,commands))
        for intent,result,cmd in zip(ci,cr,commands):
            d=result['data'];commandok &= d['command_id']==cmd['id'] and d['requested']==d['returned']==len(canon(cmd)) and intent['monotonic_ns']<=d['begin_ns']<=d['end_ns']<=result['monotonic_ns']
        ck(cid+':commands_full_bytes',commandok)
        ai=ev(child,'ack_write_intent'); ar=ev(child,'ack_write_result'); ao=ev(obs,'ack_observed'); messages=[x['data']['message'] for x in ai]; stdout=(p/'stdout.bin').read_bytes(); ackok=len(ai)==len(ar)==len(ao) and stdout==b''.join(map(canon,messages)) and messages==[x['data']['message'] for x in ao]==snap['acks_observed_before_cleanup']
        for intent,result,observed,msg in zip(ai,ar,ao,messages):
            d=result['data']; ackok &= msg['run_id']==config['run_id'] and msg['case_id']==cid and intent['data']['requested']==d['requested']==d['returned']==len(canon(msg)) and intent['monotonic_ns']<=d['begin_ns']<=d['end_ns']<=observed['monotonic_ns']
            if msg['kind']=='ACK':
                data=bytes.fromhex(msg['data_hex']); start=msg['start']; matching=[x['data'] for x in rr if x['data']['read_id']==msg['read_id']]
                ackok &= msg['count']==len(data) and msg['sha256']==sha(data) and data==consumed[start:start+len(data)] and sum(x['returned'] for x in matching)==len(data) and matching[0]['offset']==start
        ck(cid+':stdout_ack_full_bytes',ackok)
        acts=side['actions']; times=[x['monotonic_ns'] for x in acts]; wait=[x for x in acts if x['kind'].startswith('wait')]; kinds=[x['kind'] for x in acts]; pid=one(obs,'spawn_returned')['data']['pid']
        cleanupok=side['child_pid']==pid and side['case_id']==cid and side['run_id']==config['run_id'] and side['child_reaped'] is True and snap['child_reaped'] is True and wait and wait[-1]['returncode']==side['returncode']==snap['child_returncode'] and side['errors']==snap['cleanup_errors']==[] and side['stdout_eof_observed'] is True and times==sorted(times) and side['started_monotonic_ns']<=times[0]<=times[-1]<=side['finished_monotonic_ns'] and all(k in kinds for k in ['fd_closed','stdin_closed','journal_closed_without_append']) and (p/'stderr.bin').read_bytes()==b''
        ck(cid+':cleanup_reap',cleanupok)
        ck(cid+':snapshot_scope',snap['physical_external_state'] is None and snap['consumed_file_examined_by_controller'] is False and snap['intended_bytes']==len(payload) and snap['effective_pipe_capacity']==cap)
        if cid=='C01':
            permit=one(obs,'retry_permission');pd=permit['data']; dataacks=[x for x in ao if x['data']['message']['kind']=='ACK']
            ck('C01:partial_block_ack_permit_resume',len(wr)==3 and 0<wr[0]['data']['returned']<wr[0]['data']['requested'] and wr[1]['data']['returned'] is None and wr[1]['data']['errno']==11 and wr[1]['monotonic_ns']<ci[0]['monotonic_ns']<dataacks[0]['monotonic_ns']<permit['monotonic_ns']<wi[2]['monotonic_ns'] and pd['calls_used']<pd['max_write_calls'] and pd['retries_used']<pd['max_retries'] and pd['basis_read_id']==dataacks[0]['data']['message']['read_id'] and wr[2]['data']['offset']==wr[1]['data']['offset'] and len(consumed)==len(payload))
        elif cid=='C02':
            closed=next(x for x in ao if x['data']['message']['kind']=='CLOSED');close=one(child,'close_reader_intent')
            ck('C02:controlled_epipe',len(wr)==1 and wr[0]['data']['errno']==32 and wr[0]['data']['returned'] is None and close['monotonic_ns']<closed['monotonic_ns']<wi[0]['monotonic_ns'] and consumed==b'' and not rr)
        elif cid=='C03':
            armed=obs[-1]; failure=snap['failure'];error=(p/'controller_error.txt').read_text()
            ck('C03:injected_failure_sidecar_cleanup',armed['kind']=='journal_failure_armed' and armed['data']['child_alive'] is True and armed['data']['child_pid']==pid and snap['child_alive_before_injection'] is True and failure['type']=='InjectedJournalFailure' and failure['type'] in error and snap['script_steps_completed'] is False and side['returncode']==-15 and all(k in kinds for k in ['terminate_intent','terminate_returned','wait_after_terminate']) and armed['monotonic_ns']<failure['observed_monotonic_ns']<side['started_monotonic_ns'] and not wr and not rr and not commands and consumed==b'' and snap['main_journal_events_after_injection']==0 and not ev(obs,'journal_failure_probe'))
        else: ck('C04:normal_control',len(wr)==len(rr)==1 and cursor==len(consumed)==256 and side['returncode']==0)
        ck(cid+':expected_script_completion',snap['script_steps_completed']==(cid!='C03') and (snap['failure'] is None)==(cid!='C03'))
        counts={'observer_events':len(obs),'child_events':len(child),'data_write_calls':len(wr),'read_calls':len(rr),'ack_messages':sum(m['kind']=='ACK' for m in messages),'owned_children_reaped':int(side['child_reaped']),'script_steps_completed':int(snap['script_steps_completed'])}
        for k,v in counts.items():totals[k]+=v
        results.append({'case':cid,'counts':counts,'capacity':pc,'intended_bytes':len(payload),'accepted_bytes':len(accepted),'consumed_bytes':len(consumed),'payload_sha256':sha(payload),'consumed_sha256':sha(consumed),'child_pid':pid,'child_returncode':side['returncode']})
    ck('receipt_reconciliation',receipt['cases_started']==len(results) and all(receipt[k]==totals[k] for k in ['data_write_calls','owned_children_reaped','script_steps_completed']) and receipt['injected_journal_failure_observed'] is True)
    after=inventory(src);ck('immutable_source_before_after',before==after)
    output={'reviewed_utc':datetime.now(timezone.utc).isoformat(),'checker_written_after_raw_schema_read':True,'presealed_criteria':'CRITERIOS_PREVIOS.md','presealed_payload_oracle':'ORACULO_CAPTURA_PREVIO.json','real_campaign_reexecuted':False,'producer_imported':False,'capture_schema':config['schema'],'run_id':config['run_id'],'passed':sum(c['passed'] for c in checks),'total':len(checks),'ok':all(c['passed'] for c in checks),'checks':checks,'counts':totals,'cases':results,'raw_files':len(before),'raw_bytes':sum(x['size'] for x in before),'empty_files':sum(x['size']==0 for x in before),'source_inventory_before':before,'source_inventory_after':after,'limits':['One local campaign, four cases, not X9/GPU/network.','JSON ACK and same-host read records do not establish external physical effects.','Injected journal failure precedes probe write; no real disk/power failure.','Sidecar shares host and storage; observed cleanup is not a universal guarantee.','Capture profile is not yet automatically adapted to offline write-contract profile.']}
    args.output.write_text(json.dumps(output,indent=2)+'\n');print(json.dumps({k:output[k] for k in ['ok','passed','total','counts','raw_files','raw_bytes','empty_files']}));return 0 if output['ok'] else 1
if __name__=='__main__':sys.exit(main())
