"""Single finite lifecycle campaign; injected journal stops are explicit fixtures."""
import argparse,base64,hashlib,json,os,selectors,subprocess,sys,time,uuid
from pathlib import Path
from lifecycle import *

B=Path(__file__).resolve().parent;p=argparse.ArgumentParser();p.add_argument('--source-root',type=Path,default=B.parents[1]);p.add_argument('--output-dir',type=Path,default=B/'run_001');p.add_argument('--run-id');a=p.parse_args()
plan=json.loads((B/'PLANO.json').read_text());pre=json.loads((B/'PRECOMMIT.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for f in pre['files']:
    if sha(B/f['path'])!=f['sha256']:raise SystemExit('precommit mismatch '+f['path'])
source=a.source_root.resolve()/plan['source']['relative_path']
if sha(source)!=plan['source']['sha256']:raise SystemExit('source mismatch')
R=a.output_dir.resolve();R.mkdir(exist_ok=False);clock=Clock();run_id=a.run_id or 'R034-'+str(uuid.uuid4())
if not run_id or len(run_id)>120:raise SystemExit('invalid run id')
ledger=LifecycleLedger(R/'ledger.jsonl',clock);durable=(R/'APPEND_RETURNS.jsonl').open('x');oracle=(R/'CONTROLLER_ORACLE.jsonl').open('x')
def rec(kind,aid,data):
    e=ledger.append(kind,aid,data);receipt={'seq':e['seq'],'event_hash':e['hash'],'observed_after_append_fsync_return':clock.now()};durable.write(canonical(receipt).decode()+'\n');durable.flush();os.fsync(durable.fileno());return e
def truth(aid,data):oracle.write(canonical({'attempt_id':aid,'controller_observed':clock.now(),**data}).decode()+'\n');oracle.flush();os.fsync(oracle.fileno())
config={'configuration_id':plan['configuration_id'],'run_id':run_id,'deadline_policy':'inclusive_scalar','clock_id':clock.clock_id,'epoch_id':clock.epoch_id,'planned_attempts':[x['attempt_id'] for x in plan['cases']],'plan_sha256':sha(B/'PLANO.json'),'precommit_sha256':sha(B/'PRECOMMIT.json'),'python':sys.version,'injected_journal_stops':['S07','S08'],'physical_current_state':None}
(R/'CONFIG.json').write_text(json.dumps(config,indent=2)+'\n');rec('config',None,config)
for case in plan['cases']:
    aid=case['attempt_id'];mode=case['mode'];work=R/'processes'/aid;work.mkdir(parents=True);request_time=clock.now();D=clock.at(request_time['ns']+plan['deadline_ns']);H=clock.at(request_time['ns']+plan['horizon_ns'])
    start={'attempt_id':aid,'run_id':run_id,'configuration_id':plan['configuration_id'],'request_time':request_time,'deadline':D,'horizon':H,'selector':{'case_id':32,'k':14931},'source_sha256':plan['source']['sha256'],'record_reference':plan['record_reference'],'physical_current_state':None,'fresh_physical_observation':'not_demonstrated','controlled_mode':mode}
    rec('started',aid,start);request={'attempt_id':aid,'case_id':32,'k':14931,'mode':'normal','controlled_delay_s':0,'source_path':str(source),'expected_source_sha256':plan['source']['sha256']};requestbytes=canonical(request)+b'\n';(work/'stdin_intended.bin').write_bytes(requestbytes)
    command=[str(R/'DELIBERATELY_MISSING_EXECUTABLE')] if mode=='missing_executable' else [sys.executable,str(B/'child_control.py'),mode]
    rec('spawn_intent',aid,{'observation_time':clock.now(),'command':command});proc=None;creation_error=None
    try:proc=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    except OSError as exc:
        creation_error={'type':type(exc).__name__,'errno':exc.errno,'message':str(exc)};rec('spawn_failed',aid,{'observation_time':clock.now(),'exception':creation_error})
    buffers={'stdout':bytearray(),'stderr':bytearray()};sel=selectors.DefaultSelector();exit_logged=False;journal_active=True;decision_done=horizon_done=False
    def emit(kind,data):
        if journal_active:return rec(kind,aid,data)
    def pump(timeout=.01):
        nonlocal_dummy=None
        global exit_logged
        if proc is None:return
        for key,_ in sel.select(timeout) if sel.get_map() else []:
            stream=key.data;chunk=os.read(key.fileobj.fileno(),65536);observed=clock.now()
            if chunk:
                offset=len(buffers[stream]);buffers[stream].extend(chunk);emit(stream+'_chunk',{'observation_time':observed,'stream_offset':offset,**raw_fields(chunk)})
            else:
                sel.unregister(key.fileobj);key.fileobj.close()
                if stream=='stdout':
                    raw=bytes(buffers[stream]);emit('received',{'receipt_time':observed,**raw_fields(raw),'validation':validate_response(raw,start),'physical_current_state':None})
        code=proc.poll()
        if code is not None and not exit_logged:
            emit('process_exited',{'observation_time':clock.now(),'returncode':code});exit_logged=True
    def await_marker(marker,limit):
        while marker not in buffers['stderr'] and time.monotonic_ns()<limit and proc.poll() is None:pump(.01)
        return marker in buffers['stderr']
    def write_call(write_id,data,offset,interrupt=None):
        global journal_active
        emit('write_intent',{'observation_time':clock.now(),'write_id':write_id,'offset':offset,**raw_fields(data)})
        if interrupt=='before':
            truth(aid,{'injection':'journal_stop_before_write','write_id':write_id,'actual_write_called':False});journal_active=False;return
        try:
            n=os.write(proc.stdin.fileno(),data)
            if interrupt=='after':
                truth(aid,{'injection':'journal_stop_after_write_before_result','write_id':write_id,'actual_write_called':True,'actual_returned_bytes':n});journal_active=False;return
            emit('write_progress',{'observation_time':clock.now(),'write_id':write_id,'accepted_bytes':n,'read_by_child_demonstrated_by_this_event':False})
        except OSError as exc:emit('write_failed',{'observation_time':clock.now(),'write_id':write_id,'exception':{'type':type(exc).__name__,'errno':exc.errno,'message':str(exc)}})
    if proc is not None:
        rec('process_started',aid,{'observation_time':clock.now(),'pid':proc.pid,'command':command})
        for stream,pipe in [('stdout',proc.stdout),('stderr',proc.stderr)]:os.set_blocking(pipe.fileno(),False);sel.register(pipe,selectors.EVENT_READ,stream)
        if mode=='closed_stdin':
            ready=await_marker(b'STDIN_CLOSED\n',D['ns']);truth(aid,{'stdin_closed_marker_observed':ready});write_call('W1',requestbytes,0)
        elif mode=='prefix_then_closed':
            write_call('W1',requestbytes[:64],0);ready=await_marker(b'PREFIX_ACK ',D['ns']);pump(.01)
            line=next((x for x in bytes(buffers['stderr']).splitlines() if x.startswith(b'PREFIX_ACK ')),None)
            if line is not None:
                acknowledged=base64.b64decode(line.split(b' ',1)[1]);emit('child_ack',{'observation_time':clock.now(),'ack_scope':'child_reported_stdin_prefix','matches_intended_prefix':acknowledged==requestbytes[:64],**raw_fields(acknowledged)})
            truth(aid,{'prefix_marker_observed':ready});write_call('W2',requestbytes[64:],64)
        elif mode in {'interrupt_before_write','interrupt_after_write'}:
            await_marker(b'READY_NO_STDIN_READ\n',D['ns']);write_call('W1',requestbytes,0,'before' if mode=='interrupt_before_write' else 'after')
        else:
            if mode!='normal':await_marker(b'READY_NO_STDIN_READ\n',D['ns'])
            write_call('W1',requestbytes,0)
        try:proc.stdin.close()
        except OSError as exc:truth(aid,{'stdin_close_exception':repr(exc)})
    if journal_active:
        while not horizon_done:
            pump(.01);now=time.monotonic_ns()
            if now>=D['ns'] and not decision_done:
                prefix=len(ledger.events)-1;rec('decision',aid,{'cutoff_time':D,'used_time':clock.now(),'prefix_seq':prefix,'snapshot':snapshot_lifecycle(ledger.events,aid,D,prefix)});decision_done=True
            if now>=H['ns']:
                prefix=len(ledger.events)-1;rec('horizon',aid,{'cutoff_time':H,'used_time':clock.now(),'prefix_seq':prefix,'snapshot':snapshot_lifecycle(ledger.events,aid,H,prefix)});horizon_done=True
            if proc is None or not sel.get_map():time.sleep(.005)
    if proc is not None and proc.poll() is None:
        if journal_active:emit('cleanup_intent',{'observation_time':clock.now(),'method':'terminate','reason':'owned_live_process_end_of_scenario'})
        else:truth(aid,{'out_of_journal_cleanup_intent':'terminate','owned_pid':proc.pid})
        proc.terminate();until=time.monotonic()+plan['cleanup_grace_s']
        while proc.poll() is None and time.monotonic()<until:pump(.01)
        if proc.poll() is None:
            if journal_active:emit('cleanup_intent',{'observation_time':clock.now(),'method':'kill','reason':'terminate_grace_expired'})
            else:truth(aid,{'out_of_journal_cleanup_intent':'kill','owned_pid':proc.pid})
            proc.kill()
        proc.wait(timeout=2)
        if journal_active:emit('cleanup_result',{'observation_time':clock.now(),'returncode':proc.returncode,'owned_process_reaped':True})
        else:truth(aid,{'out_of_journal_cleanup_result':proc.returncode,'owned_process_reaped':True})
    if proc is not None:
        until=time.monotonic()+1
        while sel.get_map() and time.monotonic()<until:pump(.01)
        pump(0)
    sel.close()
    for stream in buffers:(work/(stream+'.bin')).write_bytes(buffers[stream])
    result={'attempt_id':aid,'mode':mode,'run_id':run_id,'pid':proc.pid if proc else None,'returncode':proc.returncode if proc else None,'creation_exception':creation_error,'journal_interruption_injected':not journal_active,'stdout_bytes':len(buffers['stdout']),'stderr_bytes':len(buffers['stderr']),'cleanup_child_confirmed_reaped':proc is None or proc.poll() is not None}
    (work/'PROCESS_RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    if journal_active:rec('attempt_finalized',aid,{'observation_time':clock.now(),'result':result})
    print(json.dumps(result),flush=True)
ledger.close();durable.close();oracle.close();events=replay(R/'ledger.jsonl')
summary={'run_id':run_id,'events':len(events),'started':sum(x['kind']=='started' for x in events),'finalized':sum(x['kind']=='attempt_finalized' for x in events),'deliberately_incomplete':2,'source_ledger_sha256':sha(R/'ledger.jsonl'),'chain_head':events[-1]['hash'],'one_campaign':True,'physical_observation':False}
(R/'RESUMO.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
