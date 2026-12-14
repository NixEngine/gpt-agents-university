"""R033 integration review: archived-record boundaries and one complete raw run.
No producer subprocess is launched and no numerical model is executed.
"""
from pathlib import Path
from collections import Counter
from decimal import Decimal as D
import base64, copy, csv, hashlib, importlib.util, json, sys

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent/'adaptador';ROOT=HERE.parents[2]
sys.path.insert(0,str(BASE))
spec=importlib.util.spec_from_file_location('reviewed_adapter',BASE/'adapter_ledger.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
PLAN=json.loads((BASE/'DESENHO.json').read_text());ORACLE=json.loads((BASE/'ORACULO_PRECOMPROMETIDO.json').read_text())
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def stamp(n):return {'ns':n,'clock_id':'review-parent','epoch_id':'review-epoch'}
def start_data(aid='P02'):
    q=next(q for q in PLAN['requests'] if q['attempt_id']==aid)
    return {'attempt_id':aid,'configuration_id':'review-config','request_time':stamp(10),'deadline':stamp(100),'horizon':stamp(200),'selector':{'case_id':q['case_id'],'k':q['k']},'source_sha256':q['source']['sha256'],'record_reference':copy.deepcopy(ORACLE['attempts'][aid]),'physical_current_state':None,'fresh_physical_observation':'not_demonstrated'}
def packet(st):
    ref=st['record_reference'];q=next(q for q in PLAN['requests'] if q['attempt_id']==st['attempt_id'])
    line=(ROOT/q['source']['relative_path']).read_bytes().splitlines(keepends=True)[q['k']+1]
    return {'schema':'R033.archived-record.v1','attempt_id':st['attempt_id'],'packet_id':st['attempt_id']+'-R1','case_id':q['case_id'],'k':q['k'],'source_sha256':st['source_sha256'],'row_sha256':ref['row_sha256'],'raw_row_base64':base64.b64encode(line).decode(),'record':copy.deepcopy(ref['record']),'signal':{'name':'outlet_increment_kg','value':ref['record']['outlet_increment_kg'],'unit':'kg_per_archived_step'},'packet_creation_claim':{'ns':987654321,'clock_id':'child-foreign-domain','epoch_id':'child-foreign-epoch'},'producer_pid_claim':12345,'scope':'immutable_simulation_record','physical_current_state':None,'fresh_physical_observation':'not_demonstrated'}
def event(h,kind,t,data,aid='P02'):
    e={'seq':len(h),'kind':kind,'attempt_id':aid,'recorded_time':stamp(t),'data':data,'prev_hash':h[-1]['hash'] if h else '0'*64};e['hash']=sha(canonical(e));h.append(e);return e
def rawfields(b):return {'raw_base64':base64.b64encode(b).decode(),'raw_bytes':len(b),'raw_sha256':sha(b)}
def history(st):
    h=[];event(h,'config',0,{'configuration_id':'review-config','deadline_policy':'inclusive_scalar'},None);event(h,'started',10,st,st['attempt_id']);event(h,'process_started',20,{'observation_time':stamp(20),'pid':12345},st['attempt_id']);return h
def receive(h,raw,observation,known,validation=None):
    aid=h[1]['attempt_id'];st=h[1]['data'];event(h,'stdout_chunk',observation,{'observation_time':stamp(observation),'stream_offset':0,**rawfields(raw)},aid)
    event(h,'received',known,{'receipt_time':stamp(observation),**rawfields(raw),'validation':mod.validate_response(raw,st) if validation is None else validation,'physical_current_state':None},aid)
def validate_history(h):
    for i,e in enumerate(h):mod.validate_adapter(e,h[:i])

def probes():
    checks=[]
    def check(name,expected,fn):
        try:actual=fn();error=None;ok=actual==expected
        except Exception as e:actual=None;error=type(e).__name__+': '+str(e);ok=False
        checks.append({'name':name,'expected':expected,'actual':actual,'passed':ok,'unexpected_error':error})
    st=start_data();p=packet(st);raw=canonical(p)
    check('valid zero is a known archived signal',(True,'0'),lambda:(mod.validate_response(raw,st)['valid'],mod.validate_response(raw,st)['signal']['value']))
    for label,mutate in [
        ('null signal',lambda p:p['signal'].update(value=None)),
        ('missing signal',lambda p:p.pop('signal')),
        ('null record field',lambda p:p['record'].update(outlet_increment_kg=None)),
        ('wrong source hash',lambda p:p.update(source_sha256='0'*64)),
        ('wrong selector',lambda p:p.update(k=p['k']+1)),
        ('wrong row bytes',lambda p:p.update(raw_row_base64=base64.b64encode(b'wrong').decode())),
        ('physical state promotion',lambda p:p.update(physical_current_state=1)),
        ('fresh physical observation promotion',lambda p:p.update(fresh_physical_observation='confirmed')),
        ('unqualified child stamp',lambda p:p['packet_creation_claim'].update(clock_id='')),
        ('model seconds used as stamp shape',lambda p:p.update(packet_creation_claim=st['record_reference']['model_event_time'])),
    ]:
        v=copy.deepcopy(p);mutate(v);test_raw=canonical(v)
        check(label,False,lambda test_raw=test_raw:mod.validate_response(test_raw,st)['valid'])
    for label,b in [('malformed JSON',b'{malformed'),('invalid UTF8',b'\xff'),('empty output',b''),('nonfinite JSON',b'NaN')]:
        check(label,False,lambda b=b:mod.validate_response(b,st)['valid'])
    check('foreign child clock retained without age conversion',(True,False,False),lambda:(mod.validate_response(raw,st)['valid'],mod.validate_response(raw,st)['child_clock_calibrated_to_observer'],mod.validate_response(raw,st)['model_record_reacquired']))
    h=history(st);receive(h,raw,90,110);validate_history(h)
    d=mod.snapshot_adapter(h,'P02',stamp(100),len(h)-1);z=mod.snapshot_adapter(h,'P02',stamp(200),len(h)-1)
    check('known-after-deadline never becomes consumed at horizon',(None,None,1,0),lambda:(d['consumed_signal'],z['consumed_signal'],len(z['valid_receipt_known_after_deadline_seqs']),len(z['valid_on_time_receipt_seqs'])))
    h=history(st);receive(h,raw,100,100);validate_history(h);s=mod.snapshot_adapter(h,'P02',stamp(100),len(h)-1)
    check('inclusive deadline admits zero but never physical freshness',('0',None,'not_demonstrated',False,False),lambda:(s['consumed_signal']['value'],s['physical_current_state'],s['fresh_physical_observation'],s['child_claim_used_for_age'],s['physical_age_estimated']))
    check('model event time remains exact archived object',st['record_reference']['model_event_time'],lambda:s['model_event_time'])
    h=history(st);receive(h,raw,110,110);validate_history(h);s=mod.snapshot_adapter(h,'P02',stamp(200),len(h)-1)
    check('late archived signal preserved without deadline admission',(1,None),lambda:(len(s['valid_late_receipt_seqs']),s['consumed_signal']))
    withheld=start_data('P06');h=history(withheld);rr=canonical(packet(withheld));receive(h,rr,50,50);validate_history(h);s=mod.snapshot_adapter(h,'P06',stamp(100),len(h)-1)
    check('withheld oracle label not inferred from valid signal',(None,True),lambda:(s['declared_record_state'],s['consumed_signal'] is not None))
    h=history(st);receive(h,b'{malformed',40,40,{'valid':True,'scope':'immutable_simulation_record','signal':{'value':'123'}})
    def rejects_forged():
        try:validate_history(h)
        except ValueError:return True
        return False
    check('ledger rederives validation instead of trusting true flag',True,rejects_forged)
    return {'scope':'directed integrated boundaries, no process/model execution','adapter_sha256':sha((BASE/'adapter_ledger.py').read_bytes()),'checks':checks,'passed':sum(c['passed'] for c in checks),'total':len(checks),'all_passed':all(c['passed'] for c in checks)}

def raw_recount():
    run=BASE/'run_001';raw=(run/'ledger.jsonl').read_bytes();events=[json.loads(x) for x in raw.splitlines()];checks=[]
    def check(name,value):checks.append({'name':name,'passed':bool(value)})
    starts={e['attempt_id']:e for e in events if e['kind']=='started'};kinds=Counter(e['kind'] for e in events)
    check('all predeclared attempts retained once',set(starts)=={q['attempt_id'] for q in PLAN['requests']} and len(starts)==kinds['started']==12)
    check('complete envelope hashes sequence and order',all(e['seq']==i and e['prev_hash']==(events[i-1]['hash'] if i else '0'*64) and e['hash']==sha(canonical({k:v for k,v in e.items() if k!='hash'})) and (i==0 or e['recorded_time']['ns']>=events[i-1]['recorded_time']['ns']) for i,e in enumerate(events)))
    source_rows={};source_info={}
    for q in PLAN['requests']:
        rel=q['source']['relative_path']
        if rel not in source_info:
            sr=(ROOT/rel).read_bytes();lines=sr.splitlines(keepends=True);source_info[rel]={'sha256':sha(sr),'bytes':len(sr),'rows':len(lines)-1}
            for r in PLAN['requests']:
                if r['source']['relative_path']==rel:
                    line=lines[r['k']+1];source_rows[r['attempt_id']]={'line':line,'record':next(csv.DictReader([lines[0].decode(),line.decode()]))}
    check('all sources and selected records match precommit',all(source_info[q['source']['relative_path']]['sha256']==q['source']['sha256'] and source_info[q['source']['relative_path']]['bytes']==q['source']['bytes'] and source_rows[q['attempt_id']]['record']==ORACLE['attempts'][q['attempt_id']]['record'] and sha(source_rows[q['attempt_id']]['line'])==ORACLE['attempts'][q['attempt_id']]['row_sha256'] for q in PLAN['requests']))
    check('durable start precedes recorded process and stdin actions',all(e['seq']>starts[e['attempt_id']]['seq'] for e in events if e['kind'] in ['process_started','request_written','stdout_chunk','stderr_chunk','received','process_exited']))
    check('start reference fixed to plan and oracle, never physical state',all(e['data']['record_reference']==ORACLE['attempts'][aid] and e['data']['physical_current_state'] is None and e['data']['fresh_physical_observation']=='not_demonstrated' for aid,e in starts.items()))
    check('observer clocks one qualified domain',len({(e['recorded_time']['clock_id'],e['recorded_time']['epoch_id']) for e in events})==1)
    process_checks=[];receipts=[];snapshot_errors=[];table=[]
    for aid,start in starts.items():
        group=[e for e in events if e['attempt_id']==aid];st=start['data'];work=run/'processes'/aid
        stdin=(work/'stdin.bin').read_bytes();stdout=(work/'stdout.bin').read_bytes();stderr=(work/'stderr.bin').read_bytes();result=json.loads((work/'PROCESS_RESULT.json').read_text())
        written=[e for e in group if e['kind']=='request_written'];received=[e for e in group if e['kind']=='received'];exited=[e for e in group if e['kind']=='process_exited'];spawn=[e for e in group if e['kind']=='process_started']
        process_checks.append(len(written)==len(received)==len(exited)==len(spawn)==1 and base64.b64decode(written[0]['data']['raw_base64'])==stdin and base64.b64decode(received[0]['data']['raw_base64'])==stdout and b''.join(base64.b64decode(e['data']['raw_base64']) for e in group if e['kind']=='stdout_chunk')==stdout and b''.join(base64.b64decode(e['data']['raw_base64']) for e in group if e['kind']=='stderr_chunk')==stderr and result['stdout_sha256']==sha(stdout) and result['stderr_sha256']==sha(stderr) and result['returncode']==exited[0]['data']['returncode'] and result['pid']==spawn[0]['data']['pid'])
        er=received[0];receipts.append(er);r=er['data'];deadline=st['deadline']['ns'];horizon=st['horizon']['ns']
        parsed=None;valid=False
        try:
            parsed=json.loads(stdout)
            rec=source_rows[aid]['record'];line=source_rows[aid]['line']
            valid=isinstance(parsed,dict) and parsed.get('schema')=='R033.archived-record.v1' and parsed.get('attempt_id')==aid and parsed.get('packet_id')==aid+'-R1' and parsed.get('source_sha256')==st['source_sha256'] and parsed.get('record')==rec and base64.b64decode(parsed['raw_row_base64'])==line and parsed.get('row_sha256')==sha(line) and parsed.get('signal')=={'name':'outlet_increment_kg','value':rec['outlet_increment_kg'],'unit':'kg_per_archived_step'} and parsed.get('scope')=='immutable_simulation_record' and parsed.get('physical_current_state') is None and parsed.get('fresh_physical_observation')=='not_demonstrated'
        except (ValueError,KeyError,TypeError,UnicodeError):pass
        if valid!=r['validation']['valid']:snapshot_errors.append({'attempt':aid,'issue':'raw validity differs'})
        row={'attempt_id':aid,'declared_record_state':st['record_reference']['state'],'valid_record':valid,'stdout_bytes':len(stdout),'stderr_bytes':len(stderr),'returncode':result['returncode'],'receipt_after_deadline':r['receipt_time']['ns']>deadline,'known_after_deadline':er['recorded_time']['ns']>deadline,'known_after_horizon':er['recorded_time']['ns']>horizon,'physical_current_state':None}
        for kind,boundary in [('decision',deadline),('horizon',horizon)]:
            ss=[e for e in group if e['kind']==kind]
            if len(ss)!=1:snapshot_errors.append({'attempt':aid,'issue':'snapshot count'});continue
            ee=ss[0];snap=ee['data']['snapshot'];visible=[e for e in group if e['seq']<=ee['data']['prefix_seq'] and e['recorded_time']['ns']<=boundary]
            isvisible=er in visible and r['receipt_time']['ns']<=boundary
            ontime=isvisible and valid and r['receipt_time']['ns']<=deadline and er['recorded_time']['ns']<=deadline
            expected_signal=parsed['signal'] if ontime else None
            if snap['consumed_signal']!=expected_signal or snap['physical_current_state'] is not None or snap['fresh_physical_observation']!='not_demonstrated' or snap['declared_record_state']!=st['record_reference']['state'] or snap['model_event_time']!=st['record_reference']['model_event_time'] or snap['child_claim_used_for_age'] or snap['physical_age_estimated'] or snap['known_event_seqs']!=[e['seq'] for e in visible]:snapshot_errors.append({'attempt':aid,'kind':kind,'issue':'as-of signal/state/model-time/freshness mismatch'})
            if ee['data']['cutoff_time']['ns']!=boundary or ee['data']['used_time']['ns']<boundary:snapshot_errors.append({'attempt':aid,'kind':kind,'issue':'cutoff or use'})
            row[kind+'_admitted']=bool(ontime);row[kind+'_outcome']=snap['deadline_outcome']
        table.append(row)
    check('all process bytes stdin stdout stderr and returns retained',all(process_checks))
    check('all 24 snapshots obey independent raw as-of oracle',not snapshot_errors and kinds['decision']==kinds['horizon']==12)
    check('each receipt raw hash and observation precede record',all(len(base64.b64decode(e['data']['raw_base64']))==e['data']['raw_bytes'] and sha(base64.b64decode(e['data']['raw_base64']))==e['data']['raw_sha256'] and e['data']['receipt_time']['ns']<=e['recorded_time']['ns'] for e in receipts))
    check('complete late and malformed data remain present',any(r['valid_record'] and r['receipt_after_deadline'] for r in table) and any(r['stdout_bytes']>0 and not r['valid_record'] for r in table))
    check('P06 withholding remains declared not inferred',all(e['data']['snapshot']['declared_record_state'] is None for e in events if e['attempt_id']=='P06' and e['kind'] in ['decision','horizon']))
    check('zero does not imply geometrical narrowing',starts['P02']['data']['record_reference']['state']==0 and starts['P03']['data']['record_reference']['state']==1 and source_rows['P02']['record']['outlet_increment_kg']==source_rows['P03']['record']['outlet_increment_kg']=='0')
    denom={str(v):{'N':0,'K_admitted_by_deadline':0} for v in [0,1,None]}
    for r in table:denom[str(r['declared_record_state'])]['N']+=1;denom[str(r['declared_record_state'])]['K_admitted_by_deadline']+=r['decision_admitted']
    return {'scope':'one run read in full; no child execution and no simulation rerun','ledger_sha256':sha(raw),'event_count':len(events),'event_kinds':dict(kinds),'attempt_count':len(starts),'valid_complete_responses':sum(r['valid_record'] for r in table),'invalid_or_empty_complete_responses':sum(not r['valid_record'] for r in table),'admitted_at_deadline':sum(r['decision_admitted'] for r in table),'denominators':denom,'attempts':table,'snapshot_errors':snapshot_errors,'checks':checks,'groups_passed':sum(c['passed'] for c in checks),'groups_total':len(checks),'all_passed':all(c['passed'] for c in checks)}

if __name__=='__main__':
    p=probes();(HERE/'PROBES_INTEGRACAO.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
    r=raw_recount();(HERE/'RECONTAGEM_INTEGRAL.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'probes':[p['passed'],p['total']],'raw':[r['groups_passed'],r['groups_total']],'events':r['event_count'],'attempts':r['attempt_count'],'valid':r['valid_complete_responses'],'admitted':r['admitted_at_deadline'],'denominators':r['denominators'],'failures':[x for x in p['checks']+r['checks'] if not x['passed']],'snapshot_errors':r['snapshot_errors']},ensure_ascii=False,indent=2))
