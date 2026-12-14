"""One preregistered finite subprocess acquisition. Never reruns or tunes deadlines."""
import argparse,hashlib,json,os,selectors,subprocess,sys,time
from pathlib import Path
from adapter_ledger import AdapterLedger,Clock,canonical,raw_fields,snapshot_adapter,validate_response,replay_adapter

BASE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('--source-root',type=Path,default=BASE.parents[1]);parser.add_argument('--output-dir',type=Path,default=BASE/'run_001');args=parser.parse_args()
SOURCE_ROOT=args.source_root.resolve()
plan=json.loads((BASE/'DESENHO.json').read_text());oracle=json.loads((BASE/'ORACULO_PRECOMPROMETIDO.json').read_text())
precommit=json.loads((BASE/'PRECOMMIT_EXECUCAO.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for item in precommit['files']:
    if sha(BASE/item['path'])!=item['sha256']:raise SystemExit('Precommit file changed: '+item['path'])
for item in plan['requests']:
    if sha(SOURCE_ROOT/item['source']['relative_path'])!=item['source']['sha256']:raise SystemExit('Source changed')
RUN=args.output_dir.resolve();RUN.mkdir(exist_ok=False);clock=Clock();ledger=AdapterLedger(RUN/'ledger.jsonl',clock)
config={'configuration_id':plan['configuration_id'],'deadline_policy':'inclusive_scalar','run_id':'R033-run_001','observer_clock_id':clock.clock_id,'observer_epoch_id':clock.epoch_id,'observer_clock_scope':'single parent process; no mapping from child or model domains','time_unit':'nanoseconds','precommit_sha256':sha(BASE/'PRECOMMIT_EXECUCAO.json'),'plan_sha256':sha(BASE/'DESENHO.json'),'oracle_sha256':sha(BASE/'ORACULO_PRECOMPROMETIDO.json'),'source_root_used':str(SOURCE_ROOT),'python':sys.version,'source_hashes':{str(i['case_id']):i['source']['sha256'] for i in plan['requests']},'physical_current_state':None,'fresh_physical_observation':'not_demonstrated'}
(RUN/'CONFIG.json').write_text(json.dumps(config,indent=2)+'\n');ledger.append('config',None,config)
for item in plan['requests']:
    aid=item['attempt_id'];work=RUN/'processes'/aid;work.mkdir(parents=True)
    request_time=clock.now();deadline=clock.at(request_time['ns']+item['deadline_delay_ns']);horizon=clock.at(request_time['ns']+item['horizon_delay_ns'])
    start={'attempt_id':aid,'configuration_id':plan['configuration_id'],'request_time':request_time,'deadline':deadline,'horizon':horizon,'selector':{'case_id':item['case_id'],'k':item['k']},'source_sha256':item['source']['sha256'],'record_reference':oracle['attempts'][aid],'physical_current_state':None,'fresh_physical_observation':'not_demonstrated','controlled_mode':item['mode']}
    ledger.append('started',aid,start) # fsync before Popen or stdin action
    command=[sys.executable,str(BASE/'producer_child.py')]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    ledger.append('process_started',aid,{'observation_time':clock.now(),'pid':proc.pid,'command':command,'child_source_sha256':sha(BASE/'producer_child.py')})
    request={'attempt_id':aid,'case_id':item['case_id'],'k':item['k'],'mode':item['mode'],'controlled_delay_s':item['controlled_delay_s'],'source_path':str(SOURCE_ROOT/item['source']['relative_path']),'expected_source_sha256':item['source']['sha256']}
    requestbytes=canonical(request)+b'\n';(work/'stdin.bin').write_bytes(requestbytes)
    proc.stdin.write(requestbytes);proc.stdin.flush();proc.stdin.close()
    ledger.append('request_written',aid,{'observation_time':clock.now(),**raw_fields(requestbytes)})
    sel=selectors.DefaultSelector();buffers={'stdout':bytearray(),'stderr':bytearray()};rawfiles={name:(work/(name+'.bin')).open('wb') for name in buffers}
    for name,pipe in [('stdout',proc.stdout),('stderr',proc.stderr)]:os.set_blocking(pipe.fileno(),False);sel.register(pipe,selectors.EVENT_READ,name)
    decision_done=horizon_done=exit_logged=cancel_done=False;termination_time=None;exitcode=None
    while True:
        now=time.monotonic_ns()
        cancel_at=request_time['ns']+int(item['cancel_after_s']*1e9) if item['cancel_after_s'] is not None else None
        if cancel_at is not None and now>=cancel_at and not cancel_done:
            ledger.append('cancelled',aid,{'observation_time':clock.now(),'reason':'precommitted_cancel_control','planned_after_ns':int(item['cancel_after_s']*1e9)})
            if proc.poll() is None:
                proc.terminate();termination_time=time.monotonic_ns();ledger.append('termination_requested',aid,{'observation_time':clock.now(),'method':'terminate','reason':'cancel_control'})
            cancel_done=True
        if now>=deadline['ns'] and not decision_done:
            prefix=len(ledger.events)-1;snap=snapshot_adapter(ledger.events,aid,deadline,prefix)
            ledger.append('decision',aid,{'cutoff_time':deadline,'used_time':clock.now(),'prefix_seq':prefix,'snapshot':snap});decision_done=True
        if now>=horizon['ns'] and not horizon_done:
            prefix=len(ledger.events)-1;snap=snapshot_adapter(ledger.events,aid,horizon,prefix)
            ledger.append('horizon',aid,{'cutoff_time':horizon,'used_time':clock.now(),'prefix_seq':prefix,'snapshot':snap});horizon_done=True
            if proc.poll() is None:
                proc.terminate();termination_time=time.monotonic_ns();ledger.append('termination_requested',aid,{'observation_time':clock.now(),'method':'terminate','reason':'fixed_horizon_reached'})
        if termination_time is not None and time.monotonic_ns()-termination_time>500_000_000 and proc.poll() is None:
            proc.kill();ledger.append('termination_requested',aid,{'observation_time':clock.now(),'method':'kill','reason':'termination_grace_exhausted'});termination_time=None
        ready=sel.select(.01) if sel.get_map() else []
        for key,_ in ready:
            name=key.data;chunk=os.read(key.fileobj.fileno(),65536);observed=clock.now()
            if chunk:
                offset=len(buffers[name]);buffers[name].extend(chunk);rawfiles[name].write(chunk)
                ledger.append(name+'_chunk',aid,{'observation_time':observed,'stream_offset':offset,**raw_fields(chunk)})
            else:
                sel.unregister(key.fileobj);key.fileobj.close();rawfiles[name].flush();os.fsync(rawfiles[name].fileno());rawfiles[name].close()
                if name=='stdout':
                    raw=bytes(buffers[name]);validation=validate_response(raw,start)
                    ledger.append('received',aid,{'receipt_time':observed,'observation_kind':'complete_stdout_at_userspace_EOF',**raw_fields(raw),'validation':validation,'physical_current_state':None,'child_generation_known_only_from_received_payload':True})
        code=proc.poll()
        if code is not None and not exit_logged:
            exitcode=code;ledger.append('process_exited',aid,{'observation_time':clock.now(),'returncode':code});exit_logged=True
            if code!=0 and item['mode'] not in {'cancel','silent'}:ledger.append('producer_error',aid,{'observation_time':clock.now(),'reason':'observed_child_nonzero_exit','returncode':code,'controlled':item['mode']=='error'})
        if horizon_done and exit_logged and not sel.get_map():break
        if not sel.get_map():time.sleep(.005)
    sel.close();proc.wait()
    (work/'PROCESS_RESULT.json').write_text(json.dumps({'attempt_id':aid,'pid':proc.pid,'returncode':exitcode,'stdout_bytes':len(buffers['stdout']),'stderr_bytes':len(buffers['stderr']),'stdout_sha256':hashlib.sha256(buffers['stdout']).hexdigest(),'stderr_sha256':hashlib.sha256(buffers['stderr']).hexdigest(),'mode':item['mode']},indent=2)+'\n')
    print(json.dumps({'completed_attempt':aid,'returncode':exitcode,'stdout_bytes':len(buffers['stdout']),'mode':item['mode']}),flush=True)
ledger.close();events=replay_adapter(RUN/'ledger.jsonl')
for filename,kinds in [('REQUESTS.jsonl',{'started','process_started','request_written'}),('OBSERVATIONS.jsonl',{'stdout_chunk','stderr_chunk','received','process_exited'}),('SNAPSHOTS.jsonl',{'decision','horizon'}),('CONTROLS.jsonl',{'cancelled','producer_error','termination_requested'})]:
    (RUN/filename).write_bytes(b''.join(canonical(e)+b'\n' for e in events if e['kind'] in kinds))
summary={'attempts_started':sum(e['kind']=='started' for e in events),'events':len(events),'decisions':sum(e['kind']=='decision' for e in events),'horizons':sum(e['kind']=='horizon' for e in events),'hash_chain_head':events[-1]['hash'],'raw_ledger_sha256':sha(RUN/'ledger.jsonl'),'no_new_simulation':True,'physical_observation_performed':False,'run_repeated':False}
(RUN/'RESUMO_INTEGRIDADE.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
