#!/usr/bin/env python3
"""Finite producer tests for the declared adapter contract, not physical experiments."""
from dataclasses import replace
from pathlib import Path
import json, struct, hashlib
from session_recovery import SessionAdapter, snapshot
from vendor.event_control_r022 import command, encode

def run(out):
    out.mkdir(parents=True,exist_ok=True);checks=[];instances=[]
    def check(case,name,actual,expected):
        row=dict(case=case,name=name,actual=actual,expected=expected,passed=actual==expected)
        checks.append(row)
        if not row['passed']:raise AssertionError(row)
    def fresh(case,deadline=100):
        a=SessionAdapter(deadline_ns=deadline);instances.append((case,a))
        check(case,'initial_requires_snapshot',a.grant_for_model(0)['reason'],'SNAPSHOT_REQUIRED')
        check(case,'initial_base',a.receive_snapshot(snapshot(),0)['reason'],'SNAPSHOT_ACCEPTED_EXTERNAL_BASE')
        a.grant_for_model(0);return a
    # T01: fragment and pending cannot cross session boundary.
    a=fresh('T01');wire=encode(command());a.feed('link1',wire[:19],1)
    old,_=a.receive(command(seq=0),1)
    r=a.reconnect('link2',2)
    check('T01','fragment_discarded',r['discarded_bytes'],19)
    check('T01','pending_discarded',r['discarded_pending'],1)
    check('T01','empty_new_buffer',len(a.framer.buffer),0)
    check('T01','no_implicit_grant',a.logical_grant,False)
    check('T01','no_implicit_snapshot',a.grant_for_model(3)['reason'],'SNAPSHOT_REQUIRED')
    _,r=a.feed('link1',wire[19:],3)
    check('T01','old_session_fragment_rejected',r['reason'],'BUFFER_SESSION_MISMATCH')
    check('T01','old_fragment_did_not_touch_new_buffer',len(a.framer.buffer),0)
    check('T01','old_pending_cannot_apply',a.apply(old,3)['reason'],'PENDING_NOT_CURRENT')
    check('T01','new_base',a.receive_snapshot(snapshot(session_epoch='link2',acquired_lo_ns=3,acquired_hi_ns=3),3)['reason'],'SNAPSHOT_ACCEPTED_EXTERNAL_BASE')
    a.grant_for_model(4)
    p,_=a.feed('link2',encode(command(session_epoch='link2',acquired_lo_ns=3,acquired_hi_ns=3)),4)
    check('T01','new_message_complete',len(p),1);a.apply(p[0],5)
    check('T01','one_new_event',a.plant.events_applied,1)
    check('T01','session_cannot_return',a.reconnect('link1',6)['reason'],'SESSION_REUSE_REJECTED')
    check('T01','session_preserved',a.session_epoch,'link2')
    # T02: second packet has all the old suffix bytes but is labelled new: no completion.
    a=fresh('T02');a.feed('link1',wire[:19],1);a.reconnect('link2',2)
    p,r=a.feed('link2',wire[19:],3)
    check('T02','suffix_not_a_new_command',len(p),0)
    check('T02','suffix_does_not_advance',a.plant.events_applied,0)
    check('T02','bad_suffix_poisoned',a.framer.failed,True)
    # T03: reference and all other identity dimensions change before use.
    for field,new in [('reference_epoch','r2'),('source_epoch','s2'),('config','c2'),('clock_epoch','clk2')]:
        a=fresh('T03_'+field);p,_=a.receive(command(),1);setattr(a,field,new)
        a._receipt('test_input','EXTERNAL_CONTEXT_MUTATION_FOR_USE_RECHECK',2,changes={field:new})
        r=a.apply(p,2)
        check('T03_'+field,'identity_revalidated',r['reason'],
              'SNAPSHOT_REFERENCE_MISMATCH' if field=='reference_epoch' else 'SNAPSHOT_IDENTITY_OR_EPOCH_MISMATCH')
        check('T03_'+field,'no_event',a.plant.events_applied,0)
    # T04: snapshot age and command age independently expire.
    a=fresh('T04_snapshot',10);p,_=a.receive(command(acquired_lo_ns=5,acquired_hi_ns=5),5)
    check('T04_snapshot','base_expires_after_admission',a.apply(p,11)['reason'],'SNAPSHOT_EXPIRED')
    a=fresh('T04_command',10)
    a.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=5,acquired_hi_ns=5),5);a.grant_for_model(5)
    p,_=a.receive(command(),5)
    check('T04_command','command_expires_after_admission',a.apply(p,11)['reason'],'EXPIRED')
    # T05: sequence gap is latched; old acquisition cannot heal it, fresh snapshot can.
    a=fresh('T05');p,_=a.receive(command(seq=2),1)
    check('T05','gap_latched',a.apply(p,2)['reason'],'SEQUENCE_GAP_LATCHED')
    check('T05','grant_revoked',a.logical_grant,False)
    p,r=a.receive(command(seq=0),3)
    check('T05','late_missing_seq_not_recovery',r['reason'],'SNAPSHOT_REQUIRED')
    check('T05','duplicate_snapshot_no_recovery',a.receive_snapshot(snapshot(),3)['reason'],'SNAPSHOT_DUPLICATE_NO_RENEWAL')
    old=snapshot(snapshot_seq=1,acquired_lo_ns=1,acquired_hi_ns=1)
    check('T05','new_id_old_acquisition_rejected',a.receive_snapshot(old,3)['reason'],'SNAPSHOT_NOT_AFTER_RECOVERY_BARRIER')
    current=snapshot(snapshot_seq=2,last_command_seq=2,phase=3,acquired_lo_ns=4,acquired_hi_ns=4)
    check('T05','fresh_snapshot_can_rebase',a.receive_snapshot(current,4)['reason'],'SNAPSHOT_ACCEPTED_EXTERNAL_BASE')
    check('T05','snapshot_not_an_event',a.plant.events_applied,0)
    check('T05','snapshot_does_not_grant',a.logical_grant,False)
    a.grant_for_model(5);p,_=a.receive(command(seq=3,expected_phase=3,acquired_lo_ns=4,acquired_hi_ns=4),5)
    check('T05','after_snapshot_next_seq',a.apply(p,6)['reason'],'APPLIED_IN_MODEL')
    check('T05','snapshot_phase_then_one_event',a.plant.phase,0)
    # T06: duplicate event handle and retransmission do not apply twice.
    a=fresh('T06');p,_=a.receive(command(),1);a.apply(p,2)
    check('T06','same_handle',a.apply(p,3)['reason'],'ALREADY_APPLIED')
    _,r=a.receive(command(),4);check('T06','same_frame',r['reason'],'ALREADY_APPLIED')
    check('T06','only_once',a.plant.events_applied,1)
    # T07: prefix survives a malformed suffix for both packet partitions.
    counts=[]
    for n,chunks in enumerate([[wire+struct.pack('!I',0)],[wire,struct.pack('!I',0)]]):
        a=fresh('T07_'+str(n));handles=[]
        for data in chunks:
            p,_=a.feed('link1',data,1);handles.extend(p)
        check('T07_'+str(n),'parser_poisoned',a.framer.failed,True)
        for p in handles:a.apply(p,2)
        counts.append([len(handles),a.plant.events_applied])
    check('T07','partition_independent_prefix',counts,[[1,1],[1,1]])
    # T08: same-identity snapshot conflict invalidates the selected base and its pending.
    a=fresh('T08');p,_=a.receive(command(),1)
    check('T08','snapshot_conflict',a.receive_snapshot(snapshot(phase=1),2)['reason'],'SNAPSHOT_CONFLICT_REQUIRES_NEW_BASE')
    check('T08','conflict_rejects_pending',a.apply(p,3)['reason'],'PENDING_NOT_CURRENT')
    check('T08','quarantine_cannot_be_overridden',a.receive_snapshot(snapshot(),3)['reason'],'SNAPSHOT_CONFLICT_REQUIRES_NEW_BASE')
    check('T08','new_id_after_conflict',a.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=4,acquired_hi_ns=4),4)['reason'],'SNAPSHOT_ACCEPTED_EXTERNAL_BASE')
    # T09: API context invalidation never revives an old base on return.
    a=fresh('T09');a.change_context(1,reference_epoch='r2');a.change_context(2,reference_epoch='r1')
    check('T09','context_return_still_requires_snapshot',a.grant_for_model(3)['reason'],'SNAPSHOT_REQUIRED')
    # T10: conservative interval, exact boundary, no boolean schema or time.
    a=SessionAdapter(deadline_ns=10);instances.append(('T10',a))
    check('T10','bool_phase_invalid',a.receive_snapshot(snapshot(phase=True),0)['reason'],'INVALID_SCHEMA')
    check('T10','unknown_clock',a.receive_snapshot(snapshot(acquired_lo_ns=None,acquired_hi_ns=None),0)['reason'],'SNAPSHOT_CLOCK_UNRESOLVED')
    check('T10','fresh_identity',a.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=1,acquired_hi_ns=2),2)['reason'],'SNAPSHOT_ACCEPTED_EXTERNAL_BASE')
    check('T10','inclusive_deadline',a.grant_for_model(11)['reason'],'EXPLICIT_MODEL_GRANT')
    check('T10','interval_crosses_deadline',a.grant_for_model(12)['reason'],'SNAPSHOT_DEADLINE_UNRESOLVED')
    check('T10','denied_grant_not_retained',a.logical_grant,False)
    check('T10','entire_interval_expired',a.grant_for_model(13)['reason'],'SNAPSHOT_EXPIRED')
    check('T10','bool_time_rejected',a.grant_for_model(True)['reason'],'NONMONOTONIC_OR_INVALID_TIME')
    # Preserve every receipt and every final state, including denied events.
    logs=[{'case':case,'ordinal':i,**r} for case,a in instances for i,r in enumerate(a.log)]
    (out/'events.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in logs))
    results={'kind':'finite_sequential_synthetic_session_recovery','physical_validation':False,
      'hardware_authority':False,'checks':checks,'checks_passed':sum(r['passed'] for r in checks),
      'instances':len(instances),'log_rows':len(logs),'final_states':[{'case':case,'session':a.session_epoch,
       'needs_snapshot':a.needs_snapshot,'grant':a.logical_grant,'last_seq':a.last_seq,
       'buffer_bytes':len(a.framer.buffer),'pending':len(a.pending),'model':a.plant.snapshot()} for case,a in instances],
      'limitations':['No sockets, authentication, physical observation, calibration, actuator or concurrency',
        'Used session labels persist only within this process instance','External snapshot may be false despite schema and temporal qualification',
        'Snapshot contract covers phase and command reference sequence, not full plant/rudder state',
        'Snapshots are explicit method calls; only commands have wire framing in this adapter']}
    (out/'RESULTS.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:results[k] for k in ['checks_passed','instances','log_rows']}))

if __name__=='__main__':run(Path(__file__).parent/'results')
