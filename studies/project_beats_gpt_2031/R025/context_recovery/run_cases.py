#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,struct
from context_recovery import ContextAdapter,snapshot
from vendor.event_control_r022 import command,encode

def run():
    out=Path(__file__).parent/'results';out.mkdir(exist_ok=True)
    checks=[];instances=[];splits=[]
    def ck(case,name,value,expected):
        checks.append(dict(case=case,name=name,actual=value,expected=expected,passed=value==expected))
    def fresh(case):
        a=ContextAdapter();instances.append((case,a))
        a.receive_snapshot(snapshot(),0);a.grant_for_model(0);return a
    wire=encode(command())
    # Every interior split: old-generation suffix never touches the new parser.
    for cut in range(1,len(wire)):
        name=f'cut_{cut}';a=fresh(name);a.feed('link1',wire[:cut],1,context_generation=0)
        first=a.change_context(2,config='c2');a.change_context(3,config='c1')
        a.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=4,acquired_hi_ns=4),4)
        a.grant_for_model(4);p,r=a.feed('link1',wire[cut:],5,context_generation=0)
        outcome=dict(cut=cut,discarded=first['discarded_bytes'],admitted=len(p),
            reason=r['reason'],buffer_bytes=len(a.framer.buffer),parser_failed=a.framer.failed,
            generation=a.context_generation,events=a.plant.events_applied)
        splits.append(outcome)
        ck(name,'old_suffix_rejected_without_poison',[len(p),r['reason'],len(a.framer.buffer),a.framer.failed],[0,'INGRESS_GENERATION_MISMATCH',0,False])
        ck(name,'discarded_exact_prefix',first['discarded_bytes'],cut)
        p,_=a.feed('link1',encode(command(acquired_lo_ns=6,acquired_hi_ns=6)),6,context_generation=2)
        rr=a.apply(p[0] if p else None,7)
        ck(name,'fresh_complete_frame_works',rr['reason'],'APPLIED_IN_MODEL')
    for field,value in [('source_epoch','s2'),('config','c2'),('clock_epoch','clk2'),('reference_epoch','r2')]:
        case='dimension_'+field;a=fresh(case);old,_=a.receive(command(),1)
        a.feed('link1',wire[:19],1,context_generation=0);r=a.change_context(2,**{field:value})
        ck(case,'barrier_clears_all',[len(a.framer.buffer),len(a.pending),a.logical_grant,a.needs_snapshot,a.context_generation],[0,0,False,True,1])
        ck(case,'old_pending_rejected',a.apply(old,3)['reason'],'PENDING_NOT_CURRENT')
        ck(case,'base_still_required',a.grant_for_model(3)['reason'],'SNAPSHOT_REQUIRED')
    a=fresh('same_label');a.feed('link1',wire[:11],1,context_generation=0);a.change_context(2,config='c1')
    ck('same_label','new_epoch_even_same_value',[a.context_generation,len(a.framer.buffer),a.needs_snapshot],[1,0,True])
    a=fresh('invalid_change');a.feed('link1',wire[:11],1,context_generation=0)
    for n,changes in enumerate([{}, {'config':''},{'unknown':'x'},{'config':True}]):
        r=a.change_context(2+n,**changes)
        ck('invalid_change',str(n),[r['reason'],len(a.framer.buffer),a.context_generation],['INVALID_CONTEXT_CHANGE',11,0])
    a=fresh('invalid_generation')
    for gen in [None,True,-1,'0',1]:
        p,r=a.feed('link1',wire,1,context_generation=gen)
        ck('invalid_generation',repr(gen),[len(p),len(a.framer.buffer),a.framer.failed],[0,0,False])
    a=fresh('direct_mutation');a.feed('link1',wire[:19],1,context_generation=0);a.config='c2'
    p,r=a.feed('link1',wire[19:],2,context_generation=0)
    ck('direct_mutation','unregistered_context_latches',[r['reason'],len(a.framer.buffer),a.context_fault,a.needs_snapshot,a.logical_grant],['BUFFER_CONTEXT_MISMATCH_LATCHED',0,True,True,False])
    a.config='c1';p,r=a.feed('link1',wire[19:],3,context_generation=0)
    ck('direct_mutation','label_return_does_not_resume',[len(p),r['reason']],[0,'CONTEXT_FAULT_LATCHED'])
    ck('direct_mutation','grant_blocked',a.grant_for_model(3)['reason'],'CONTEXT_FAULT_LATCHED')
    a.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=4,acquired_hi_ns=4),4)
    ck('direct_mutation','new_snapshot_alone_not_recovery',a.grant_for_model(4)['reason'],'CONTEXT_FAULT_LATCHED')
    a.change_context(5,config='c1')
    ck('direct_mutation','explicit_barrier_still_needs_snapshot',[a.context_fault,a.needs_snapshot,a.context_generation],[False,True,1])
    a.receive_snapshot(snapshot(snapshot_seq=2,acquired_lo_ns=6,acquired_hi_ns=6),6);a.grant_for_model(6)
    p,_=a.feed('link1',encode(command(acquired_lo_ns=6,acquired_hi_ns=6)),7,context_generation=1)
    ck('direct_mutation','explicit_recovery_works',a.apply(p[0] if p else None,8)['reason'],'APPLIED_IN_MODEL')
    a=fresh('poison');a.feed('link1',struct.pack('!I',0),1,context_generation=0)
    ck('poison','fault_latched',a.framer.failed,True);a.change_context(2,config='c2')
    ck('poison','explicit_context_barrier_resets',[a.framer.failed,a.needs_snapshot,a.logical_grant],[False,True,False])
    a=fresh('reconnect');a.feed('link1',wire[:19],1,context_generation=0);a.disconnect(2);a.reconnect('link2',3)
    ck('reconnect','new_binding',[a.context_generation,a.buffer_context[0],len(a.framer.buffer)],[1,'link2',0])
    a.receive_snapshot(snapshot(session_epoch='link2',acquired_lo_ns=4,acquired_hi_ns=4),4);a.grant_for_model(4)
    p,r=a.feed('link2',encode(command(session_epoch='link2',acquired_lo_ns=4,acquired_hi_ns=4)),5,context_generation=1)
    ck('reconnect','new_session_works',a.apply(p[0] if p else None,6)['reason'],'APPLIED_IN_MODEL')
    ck('reconnect','old_session_reuse_rejected',a.reconnect('link1',7)['reason'],'SESSION_REUSE_REJECTED')
    a=fresh('nominal')
    p,_=a.feed('link1',wire[:19],1,context_generation=0);q,_=a.feed('link1',wire[19:],2,context_generation=0)
    ck('nominal','same_generation_fragment_works',[len(p),len(q)],[0,1])
    ck('nominal','apply_once',a.apply(q[0],3)['reason'],'APPLIED_IN_MODEL')
    ck('nominal','duplicate_not_reapplied',a.apply(q[0],4)['reason'],'ALREADY_APPLIED')
    # Declared limit: a caller can lie about generation; the token is not authentication.
    a=fresh('label_not_authentication');a.change_context(1,config='c2');a.change_context(2,config='c1')
    a.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=3,acquired_hi_ns=3),3);a.grant_for_model(3)
    p,r=a.feed('link1',wire,4,context_generation=2)
    ck('label_not_authentication','old_complete_frame_relabelled_can_enter',len(p),1)
    events=[dict(case=c,ordinal=i,**r) for c,a in instances for i,r in enumerate(a.log)]
    (out/'events_all.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in events))
    (out/'split_cases_all.json').write_text(json.dumps(splits,indent=2)+'\n')
    result={'kind':'sequential_synthetic_context_binding','checks':checks,'checks_passed':sum(x['passed'] for x in checks),'checks_total':len(checks),'split_positions':len(splits),'instances':len(instances),'receipt_rows':len(events),'hardware_authority':False,'source_sha256':hashlib.sha256(Path(__file__).with_name('context_recovery.py').read_bytes()).hexdigest(),'limits':['No sockets, physical clock, actuator, authentication or concurrency','Generation is caller-declared at ingress; dishonest relabeling remains possible','Direct receive API is outside byte-generation binding','State snapshot remains external claim, not physical proof','Generations and used session names persist within this process only']}
    (out/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    return all(x['passed'] for x in checks)

if __name__=='__main__':raise SystemExit(0 if run() else 1)
