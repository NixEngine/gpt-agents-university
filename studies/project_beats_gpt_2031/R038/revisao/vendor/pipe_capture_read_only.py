#!/usr/bin/env python3
"""Four bounded local Linux cases; cleanup never depends on journal append."""
import argparse,errno,fcntl,hashlib,json,os,platform,select,signal,subprocess,sys,time,traceback,uuid
from pathlib import Path
SCHEMA='R038.pipe-capture.v1'

def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def save(p,b):
    with open(p,'xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def save_json(p,x):save(p,json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False).encode()+b'\n')
def payload(cid,n):
    assert n%256==0
    return b''.join(i.to_bytes(8,'big')+hashlib.shake_256(b'R038 capture block '+cid.encode('ascii')+i.to_bytes(8,'big')).digest(248) for i in range(n//256))

class InjectedJournalFailure(OSError):pass
class Journal:
    def __init__(self,path,run,cid,component):
        self.f=open(path,'xb',buffering=0);self.run=run;self.cid=cid;self.component=component;self.seq=0;self.fail=False
    def append(self,kind,data):
        if self.fail:raise InjectedJournalFailure('Injected permanent journal failure before event '+kind)
        item={'schema':SCHEMA,'run_id':self.run,'case_id':self.cid,'component':self.component,'seq':self.seq,'monotonic_ns':time.monotonic_ns(),'kind':kind,'data':data}
        b=canonical(item)+b'\n';n=self.f.write(b)
        if n!=len(b):raise OSError('Short journal write')
        os.fsync(self.f.fileno());self.seq+=1
        return item
    def close(self):self.f.close()

def child(a):
    root=a.case_dir;j=Journal(root/'child.jsonl',a.run_id,a.case_id,'child');fd=a.read_fd;offset=0;read_number=0
    consumed=open(root/'consumed.bin','xb',buffering=0);commands=open(root/'received_commands.bin','xb',buffering=0)
    def send(kind,**data):
        msg={'kind':kind,'run_id':a.run_id,'case_id':a.case_id,**data};b=canonical(msg)+b'\n'
        j.append('ack_write_intent',{'message':msg,'requested':len(b)})
        before=time.monotonic_ns();n=os.write(1,b);after=time.monotonic_ns()
        j.append('ack_write_result',{'kind':kind,'returned':n,'requested':len(b),'begin_ns':before,'end_ns':after})
        if n!=len(b):raise OSError('Partial control message; no automatic replay')
    try:
        send('READY',read_fd=fd)
        if a.hold:
            while True:signal.pause()
        for line in sys.stdin.buffer:
            commands.write(line);os.fsync(commands.fileno());cmd=json.loads(line);j.append('command_received',{'command':cmd})
            if cmd['op']=='READ':
                remaining=cmd['bytes'];start=offset;parts=[]
                if type(remaining) is not int or not 0<remaining<=131072 or fd is None:raise ValueError('READ bounds')
                while remaining:
                    read_number+=1;j.append('read_intent',{'read_id':cmd['id'],'offset':offset,'requested':remaining})
                    before=time.monotonic_ns();b=os.read(fd,remaining);after=time.monotonic_ns()
                    save(root/'reads'/('%03d.bin'%read_number),b)
                    n=consumed.write(b);os.fsync(consumed.fileno())
                    j.append('read_result',{'read_id':cmd['id'],'offset':offset,'requested':remaining,'returned':len(b),'saved':n,'sha256':sha(b),'begin_ns':before,'end_ns':after})
                    if n!=len(b) or not b:raise OSError('Short consumed write or premature EOF')
                    parts.append(b);offset+=len(b);remaining-=len(b)
                b=b''.join(parts);send('ACK',read_id=cmd['id'],start=start,count=len(b),sha256=sha(b),data_hex=b.hex())
            elif cmd['op']=='CLOSE':
                j.append('close_reader_intent',{'fd':fd});os.close(fd);fd=None;send('CLOSED',command_id=cmd['id'])
            elif cmd['op']=='EXIT':break
            else:raise ValueError('Unknown command')
    except BaseException:
        b=traceback.format_exc().encode();save(root/'child_error.txt',b);sys.stderr.buffer.write(b);sys.stderr.buffer.flush();raise
    finally:
        if fd is not None:os.close(fd)
        consumed.close();commands.close();j.close()

def run_case(cid,out,run):
    root=out/cid;root.mkdir();(root/'reads').mkdir();(root/'writes').mkdir()
    j=Journal(root/'observer.jsonl',run,cid,'controller');rfd=wfd=None;proc=None;stderr_file=None;capture=None;command_file=None
    buffer=b'';messages=[];cursor=0;calls=[];commands=[];failure=None;complete=False;capacity=None;intended=b'';live_before_injection=None
    cleanup={'case_id':cid,'run_id':run,'independent_of_main_journal':True,'actions':[],'errors':[],'child_reaped':False}
    def action(kind,**data):cleanup['actions'].append({'kind':kind,'monotonic_ns':time.monotonic_ns(),**data})
    def command(op,**data):
        if len(commands)>=8:raise RuntimeError('Command budget')
        cmd={'id':cid+'-R%02d'%(len(commands)+1),'op':op,**data};b=canonical(cmd)+b'\n'
        command_file.write(b);os.fsync(command_file.fileno());j.append('command_intent',{'command':cmd,'requested':len(b)})
        before=time.monotonic_ns();n=os.write(proc.stdin.fileno(),b);after=time.monotonic_ns()
        commands.append(cmd);j.append('command_result',{'command_id':cmd['id'],'requested':len(b),'returned':n,'begin_ns':before,'end_ns':after})
        if n!=len(b):raise OSError('Partial command; no automatic continuation')
        return cmd
    def wait(kind,read_id=None):
        nonlocal buffer
        deadline=time.monotonic()+3
        while True:
            for msg in messages:
                if msg['kind']==kind and (read_id is None or msg.get('read_id',msg.get('command_id'))==read_id):return msg
            remaining=deadline-time.monotonic()
            if remaining<=0:raise TimeoutError('ACK deadline')
            ready,_,_=select.select([proc.stdout.fileno()],[],[],remaining)
            if not ready:raise TimeoutError('ACK deadline')
            b=os.read(proc.stdout.fileno(),65536);capture.write(b);os.fsync(capture.fileno())
            if not b:raise EOFError('ACK channel closed')
            buffer+=b
            while b'\n' in buffer:
                line,buffer=buffer.split(b'\n',1);msg=json.loads(line)
                if msg['run_id']!=run or msg['case_id']!=cid:raise ValueError('Foreign ACK')
                messages.append(msg);j.append('ack_observed',{'message':msg})
    def write_data():
        nonlocal cursor
        if len(calls)>=8:raise RuntimeError('Data write budget')
        wid=cid+'-W%02d'%(len(calls)+1);b=intended[cursor:];start=cursor
        save(root/'writes'/(wid+'.requested.bin'),b)
        j.append('write_intent',{'write_id':wid,'offset':start,'requested':len(b),'sha256':sha(b)})
        before=time.monotonic_ns()
        try:
            n=os.write(wfd,b);after=time.monotonic_ns();accepted=b[:n];cursor+=n
            rec={'write_id':wid,'offset':start,'requested':len(b),'returned':n,'errno':None,'status':'progress','begin_ns':before,'end_ns':after}
        except OSError as e:
            after=time.monotonic_ns();accepted=b'';save(root/'writes'/(wid+'.error.txt'),traceback.format_exc().encode())
            rec={'write_id':wid,'offset':start,'requested':len(b),'returned':None,'errno':e.errno,'exception':type(e).__name__,'message':str(e),'status':'would_block' if e.errno in (errno.EAGAIN,errno.EWOULDBLOCK) else 'terminal' if e.errno==errno.EPIPE else 'other_error','begin_ns':before,'end_ns':after}
        save(root/'writes'/(wid+'.accepted.bin'),accepted);calls.append(rec);j.append('write_result',rec);return rec
    signal.setitimer(signal.ITIMER_REAL,15)
    try:
        j.append('case_started',{'plan_case':cid});rfd,wfd=os.pipe();os.set_blocking(wfd,False)
        natural=fcntl.fcntl(wfd,fcntl.F_GETPIPE_SZ);j.append('pipe_capacity_change_intent',{'requested':4096,'before':natural})
        returned=fcntl.fcntl(wfd,fcntl.F_SETPIPE_SZ,4096);capacity=fcntl.fcntl(wfd,fcntl.F_GETPIPE_SZ)
        j.append('pipe_configured',{'natural_capacity':natural,'requested_capacity':4096,'setter_return':returned,'effective_capacity':capacity,'pipe_buf':os.fpathconf(wfd,'PC_PIPE_BUF'),'nonblocking':not os.get_blocking(wfd)})
        if capacity%256 or not 256<=capacity<=65536:raise RuntimeError('Observed capacity outside fixed capture profile')
        intended=payload(cid,2*capacity if cid=='C01' else 256);save(root/'intended.bin',intended)
        stderr_file=open(root/'stderr.bin','xb',buffering=0);capture=open(root/'stdout.bin','xb',buffering=0);command_file=open(root/'sent_commands.bin','xb',buffering=0)
        argv=[sys.executable,str(Path(__file__).resolve()),'--child','--read-fd',str(rfd),'--case-dir',str(root.resolve()),'--case-id',cid,'--run-id',run]+(['--hold'] if cid=='C03' else [])
        j.append('spawn_intent',{'argv':argv});proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=stderr_file,pass_fds=(rfd,),close_fds=True,bufsize=0)
        j.append('spawn_returned',{'pid':proc.pid});os.close(rfd);rfd=None;os.set_blocking(proc.stdout.fileno(),False);wait('READY')
        if cid=='C01':
            first=write_data()
            if not 0<first['returned']<first['requested']:raise AssertionError('Partial progress not observed')
            second=write_data()
            if second['errno']!=errno.EAGAIN:raise AssertionError('EAGAIN not observed')
            cmd=command('READ',bytes=first['returned']);ack=wait('ACK',cmd['id'])
            if ack['count']!=first['returned'] or bytes.fromhex(ack['data_hex'])!=intended[:first['returned']]:raise AssertionError('First ACK mismatch')
            j.append('retry_permission',{'after_call':second['write_id'],'basis_read_id':cmd['id'],'calls_used':2,'max_write_calls':8,'retries_used':0,'max_retries':1,'scope':'logical admission; not a guarantee of progress'})
            third=write_data()
            if third['returned'] is None or third['returned']<=0:raise AssertionError('Retry progress not observed')
            cmd=command('READ',bytes=third['returned']);wait('ACK',cmd['id']);command('EXIT')
        elif cid=='C02':
            cmd=command('CLOSE');wait('CLOSED',cmd['id']);result=write_data()
            if result['errno']!=errno.EPIPE:raise AssertionError('EPIPE not observed')
            command('EXIT')
        elif cid=='C03':
            live_before_injection=proc.poll() is None
            if not live_before_injection:raise AssertionError('Child not alive before injection')
            j.append('journal_failure_armed',{'next_kind':'journal_failure_probe','child_pid':proc.pid,'child_alive':True})
            j.fail=True;j.append('journal_failure_probe',{'no_data_write_started':True})
        elif cid=='C04':
            result=write_data()
            if result['returned']!=256:raise AssertionError('Control block not accepted')
            cmd=command('READ',bytes=256);wait('ACK',cmd['id']);command('EXIT')
        complete=True
    except BaseException as e:
        failure={'type':type(e).__name__,'message':str(e),'observed_monotonic_ns':time.monotonic_ns()}
        save(root/'controller_error.txt',traceback.format_exc().encode())
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)
        cleanup['started_monotonic_ns']=time.monotonic_ns();cleanup['child_pid']=proc.pid if proc else None
        for label,fd in [('read_fd',rfd),('write_fd',wfd)]:
            if fd is not None:
                try:os.close(fd);action('fd_closed',label=label)
                except BaseException as e:cleanup['errors'].append({'stage':label,'type':type(e).__name__,'message':str(e)})
        if proc:
            try:
                if proc.stdin:proc.stdin.close();action('stdin_closed')
            except BaseException as e:cleanup['errors'].append({'stage':'stdin_close','message':str(e)})
            try:
                try:rc=proc.wait(timeout=.3);action('wait_returned',returncode=rc)
                except subprocess.TimeoutExpired:
                    action('terminate_intent');proc.terminate();action('terminate_returned')
                    try:rc=proc.wait(timeout=1);action('wait_after_terminate',returncode=rc)
                    except subprocess.TimeoutExpired:
                        action('kill_intent');proc.kill();rc=proc.wait(timeout=1);action('wait_after_kill',returncode=rc)
                cleanup['child_reaped']=True;cleanup['returncode']=rc
            except BaseException as e:cleanup['errors'].append({'stage':'reap','type':type(e).__name__,'message':str(e)})
            try:
                deadline=time.monotonic()+1
                while time.monotonic()<deadline:
                    ready,_,_=select.select([proc.stdout.fileno()],[],[],max(0,deadline-time.monotonic()))
                    if not ready:break
                    b=os.read(proc.stdout.fileno(),65536)
                    if not b:cleanup['stdout_eof_observed']=True;break
                    capture.write(b)
                proc.stdout.close()
            except BaseException as e:cleanup['errors'].append({'stage':'stdout_drain','message':str(e)})
        for label,f in [('capture',capture),('commands',command_file),('stderr',stderr_file)]:
            if f:
                try:f.flush();os.fsync(f.fileno());f.close();action('file_closed',label=label)
                except BaseException as e:cleanup['errors'].append({'stage':label,'message':str(e)})
        try:j.close();action('journal_closed_without_append')
        except BaseException as e:cleanup['errors'].append({'stage':'journal_close','message':str(e)})
        cleanup['finished_monotonic_ns']=time.monotonic_ns();save_json(root/'cleanup_sidecar.json',cleanup)
    summary={'case_id':cid,'script_steps_completed':complete,'failure':failure,'effective_pipe_capacity':capacity,'intended_bytes':len(intended),'accepted_bytes':cursor,'writes':calls,'commands':commands,'acks_observed_before_cleanup':messages,'child_alive_before_injection':live_before_injection,'child_reaped':cleanup['child_reaped'],'child_returncode':proc.returncode if proc else None,'cleanup_errors':cleanup['errors'],'physical_external_state':None,'consumed_file_examined_by_controller':False,'main_journal_events_after_injection':0 if cid=='C03' else None}
    save_json(root/'CONTROLLER_SNAPSHOT.json',summary);return summary

def main(a):
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);run='R038-'+str(uuid.uuid4())
    def timeout(signum,frame):raise TimeoutError('Case effect budget15s expired')
    signal.signal(signal.SIGALRM,timeout)
    save_json(out/'CONFIG.json',{'schema':SCHEMA,'run_id':run,'python':sys.version,'platform':platform.platform(),'source_sha256':sha(Path(__file__).read_bytes()),'clock':'same_host_monotonic_unreset_during_case','started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'X9':False,'network':False,'GPU':False,'automatic_rerun':False,'payload_formula':"i.to_bytes(8,'big') + SHAKE256(b'R038 capture block '+case_id.encode('ascii')+i.to_bytes(8,'big')).digest(248)",'case_effect_limit_s':15,'wait_timeout_s':3,'max_data_writes':8,'max_commands':8})
    cases=[run_case(cid,out,run) for cid in ['C01','C02','C03','C04']]
    receipt={'run_id':run,'cases_started':len(cases),'script_steps_completed':sum(x['script_steps_completed'] for x in cases),'owned_children_reaped':sum(x['child_reaped'] for x in cases),'data_write_calls':sum(len(x['writes']) for x in cases),'injected_journal_failure_observed':cases[2]['failure'] is not None and cases[2]['failure']['type']=='InjectedJournalFailure','interpretation':'Completion count excludes the deliberately interrupted C03; judgments are made separately from raw capture.'}
    save_json(out/'RUN_RECEIPT.json',receipt);print(json.dumps(receipt,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--child',action='store_true');p.add_argument('--hold',action='store_true');p.add_argument('--read-fd',type=int);p.add_argument('--case-dir',type=Path);p.add_argument('--case-id');p.add_argument('--run-id');p.add_argument('--output',type=Path);a=p.parse_args()
    if a.child:child(a)
    elif a.output:main(a)
    else:p.error('--output required')
