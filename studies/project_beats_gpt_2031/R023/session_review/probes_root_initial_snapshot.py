#!/usr/bin/env python3
"""Independent root probes on the frozen R023 adapter. No physical effects."""
from pathlib import Path
import sys,json,hashlib,struct
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'session_recovery'
sys.path.insert(0,str(SOURCE))
from session_recovery import SessionAdapter,snapshot
from vendor.event_control_r022 import command,encode

EXPECTED='e16c9b00ce5683ef060c07f0865d34139a811566149aef51ed50b8963e68b1c8'
assert hashlib.sha256((SOURCE/'session_recovery.py').read_bytes()).hexdigest()==EXPECTED
checks=[];instances=[]
def check(name,actual,expected):
 checks.append(dict(name=name,actual=actual,expected=expected,passed=actual==expected))
def base(name,deadline=10,lo=0,hi=0):
 a=SessionAdapter(deadline_ns=deadline);instances.append((name,a))
 a.receive_snapshot(snapshot(acquired_lo_ns=lo,acquired_hi_ns=hi),hi)
 a.grant_for_model(hi)
 return a

a=base('inclusive');p,_=a.receive(command(acquired_lo_ns=8,acquired_hi_ns=8),8)
check('exact_snapshot_deadline_accepted',a.apply(p,10)['reason'],'APPLIED_IN_MODEL')
check('replay_after_deadline_does_not_repeat_effect',a.apply(p,11)['reason'],'DUPLICATE_ALREADY_APPLIED')
check('inclusive_one_effect',a.plant.events_applied,1)
a=base('uncertain_interval',10,1,2);p,_=a.receive(command(acquired_lo_ns=8,acquired_hi_ns=8),8)
check('straddling_snapshot_age_is_unresolved',a.apply(p,12)['reason'],'SNAPSHOT_DEADLINE_UNRESOLVED')
check('unresolved_has_no_effect',a.plant.events_applied,0)
a=base('duplicate_does_not_rejuvenate');a.receive_snapshot(snapshot(),9)
p,_=a.receive(command(acquired_lo_ns=9,acquired_hi_ns=9),9)
check('duplicate_snapshot_keeps_acquisition',a.apply(p,11)['reason'],'SNAPSHOT_EXPIRED')
a=base('snapshot_conflict');p,_=a.receive(command(),1)
r=a.receive_snapshot(snapshot(phase=1),2)
check('conflict_requires_new_base',r['reason'],'SNAPSHOT_CONFLICT_REQUIRES_NEW_BASE')
check('conflict_revokes_grant',a.logical_grant,False)
check('conflict_removes_pending',len(a.pending),0)
check('new_observation_after_conflict',a.receive_snapshot(snapshot(snapshot_seq=1,phase=1,acquired_lo_ns=3,acquired_hi_ns=3),3)['reason'],'SNAPSHOT_ACCEPTED_EXTERNAL_BASE')
check('new_observation_does_not_grant',a.logical_grant,False)
a=base('gap_recovery',100);gap=command(seq=2);p,_=a.receive(gap,1)
check('gap_latches',a.apply(p,2)['reason'],'SEQUENCE_GAP_LATCHED')
check('old_acquisition_cannot_recover_gap',a.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=1,acquired_hi_ns=1,last_command_seq=1),3)['reason'],'SNAPSHOT_NOT_AFTER_RECOVERY_BARRIER')
check('same_time_as_barrier_does_not_prove_after',a.receive_snapshot(snapshot(snapshot_seq=2,acquired_lo_ns=2,acquired_hi_ns=2,last_command_seq=1),3)['reason'],'SNAPSHOT_NOT_AFTER_RECOVERY_BARRIER')
check('new_base_explicitly_recovers_gap',a.receive_snapshot(snapshot(snapshot_seq=3,acquired_lo_ns=4,acquired_hi_ns=4,last_command_seq=1),4)['reason'],'SNAPSHOT_ACCEPTED_EXTERNAL_BASE')
check('recovery_still_needs_separate_grant',a.logical_grant,False)
a.grant_for_model(5);p,_=a.receive(gap,5)
check('same_command_retains_age_and_can_follow_declared_base',a.apply(p,6)['reason'],'APPLIED_IN_MODEL')
check('gap_recovery_one_effect',a.plant.events_applied,1)
a=base('reference_change',100);p,_=a.receive(command(),1)
a.reference_epoch='r2';a._receipt('test_input','DIRECT_REFERENCE_MUTATION',2,reference_epoch='r2')
check('reference_is_rechecked_at_use',a.apply(p,2)['reason'],'SNAPSHOT_REFERENCE_MISMATCH')
check('reference_change_no_effect',a.plant.events_applied,0)
wire=encode(command())
for cut in [0,1,4,19,len(wire)-1,len(wire)]:
 a=base('session_cut_'+str(cut),100);a.feed('link1',wire[:cut],1)
 a.reconnect('link2',2);a.receive_snapshot(snapshot(session_epoch='link2',acquired_lo_ns=3,acquired_hi_ns=3),3);a.grant_for_model(3)
 handles,_=a.feed('link2',wire[cut:],4)
 for p in handles:a.apply(p,4)
 check('old_suffix_no_effect_cut_'+str(cut),a.plant.events_applied,0)
 check('old_session_not_reusable_cut_'+str(cut),a.reconnect('link1',5)['reason'],'SESSION_REUSE_REJECTED')
a=base('valid_prefix_before_bad_frame',100)
handles,r=a.feed('link1',encode(command())+struct.pack('!I',0),1)
check('valid_prefix_observable',len(handles),1)
check('parser_stays_failed',a.framer.failed,True)
check('prefix_is_not_auto_applied',a.plant.events_applied,0)
a.apply(handles[0],2);check('explicit_prefix_application_once',a.plant.events_applied,1)

result=dict(review='root independent fixed-contract probes',source_sha256=EXPECTED,
 checks_total=len(checks),checks_passed=sum(x['passed'] for x in checks),checks=checks,
 physical_execution=False,instance_count=len(instances))
HERE.mkdir(exist_ok=True)
(HERE/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
records=[]
for name,a in instances:
 for e in a.events:records.append(dict(instance=name,record=e))
(HERE/'events.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in records))
print(json.dumps({'checks_passed':result['checks_passed'],'checks_total':len(checks),'instances':len(instances),'receipts':len(records),'failed':[x for x in checks if not x['passed']]}))
assert all(x['passed'] for x in checks)
