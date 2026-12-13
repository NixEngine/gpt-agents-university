#!/usr/bin/env python3
"""Independent API probes. Imports SUT only; never imports producer tests."""
from pathlib import Path
import importlib.util,sys,json,hashlib,struct,math

HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE))
source=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else BASE/'context_recovery.py'
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else HERE/'final'
out.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('reviewed_context_adapter',source)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
from vendor.event_control_r022 import command,encode
ContextAdapter=mod.ContextAdapter;snapshot=mod.snapshot
checks=[];instances=[];limits=[]

def ck(case,name,actual,expected):
    checks.append(dict(case=case,name=name,actual=actual,expected=expected,passed=actual==expected))

def fresh(case):
    x=ContextAdapter();instances.append((case,x));x.receive_snapshot(snapshot(),0);x.grant_for_model(0);return x

def state(x):
    return [bytes(x.framer.buffer).hex(),x.framer.failed,x.context_generation,x.buffer_context,
            x.needs_snapshot,x.logical_grant,len(x.pending),x.plant.events_applied,x.latest_call_ns]

# Late data must preserve a partial frame belonging to the NEW generation.
x=fresh('late_fragment_amid_new_prefix');old=encode(command())
x.feed('link1',old[:19],1,context_generation=0);x.change_context(2,config='c1')
x.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=3,acquired_hi_ns=3),3);x.grant_for_model(3)
new=encode(command(acquired_lo_ns=3,acquired_hi_ns=3))
x.feed('link1',new[:23],4,context_generation=1)
p,r=x.feed('link1',old[19:],5,context_generation=0)
ck('late_fragment_amid_new_prefix','old_generation_rejected',[len(p),r['reason']],[0,'INGRESS_GENERATION_MISMATCH'])
ck('late_fragment_amid_new_prefix','new_prefix_preserved',[bytes(x.framer.buffer)==new[:23],x.framer.failed],[True,False])
p,r=x.feed('link1',new[23:],6,context_generation=1)
ck('late_fragment_amid_new_prefix','fresh_suffix_completes',len(p),1)
ck('late_fragment_amid_new_prefix','one_effect',x.apply(p[0],7)['reason'],'APPLIED_IN_MODEL')

# Invalid clock inputs must not move the accepted clock or alter control state.
for n,bad in enumerate([None,True,1.0,'3',-1,float('nan')]):
    case=f'invalid_time_{n}';x=fresh(case);x.feed('link1',old[:19],1,context_generation=0);before=state(x)
    p,r=x.feed('link1',old[19:],bad,context_generation=0)
    ck(case,'reject_time',[len(p),r['reason']],[0,'NONMONOTONIC_OR_INVALID_TIME'])
    ck(case,'state_unchanged',state(x),before)

for n,gen in enumerate([None,True,False,-1,0.0,'0',1]):
    case=f'invalid_generation_{n}';x=fresh(case);x.feed('link1',old[:19],1,context_generation=0)
    p,r=x.feed('link1',old[19:],2,context_generation=gen)
    ck(case,'reject_without_parser_mutation',[len(p),len(x.framer.buffer),x.framer.failed],[0,19,False])

# Session changes cannot regain an old label; current-generation bytes from an old session fail.
x=fresh('reconnect');x.feed('link1',old[:19],1,context_generation=0)
x.disconnect(2);r=x.reconnect('link2',3)
ck('reconnect','new_binding',[x.session_epoch,x.context_generation,len(x.framer.buffer),x.needs_snapshot,x.logical_grant],['link2',1,0,True,False])
x.receive_snapshot(snapshot(session_epoch='link2',acquired_lo_ns=4,acquired_hi_ns=4),4);x.grant_for_model(4)
p,r=x.feed('link1',old[19:],5,context_generation=1)
ck('reconnect','old_session_rejected',[len(p),r['reason'],len(x.framer.buffer),x.framer.failed],[0,'BUFFER_SESSION_MISMATCH',0,False])
ck('reconnect','reuse_rejected',x.reconnect('link1',6)['reason'],'SESSION_REUSE_REJECTED')
wire=encode(command(session_epoch='link2',acquired_lo_ns=4,acquired_hi_ns=4))
p,r=x.feed('link2',wire,7,context_generation=1)
ck('reconnect','new_session_applies',x.apply(p[0],8)['reason'],'APPLIED_IN_MODEL')

# Reaffirming the same value must create a barrier, not an alias for old bytes.
x=fresh('same_label');x.feed('link1',old[:19],1,context_generation=0);x.change_context(2,config='c1')
ck('same_label','same_value_new_generation',[x.context_generation,len(x.framer.buffer),x.needs_snapshot,x.logical_grant],[1,0,True,False])
p,r=x.feed('link1',old[19:],3,context_generation=0)
ck('same_label','old_suffix_no_poison',[len(p),len(x.framer.buffer),x.framer.failed],[0,0,False])

# Static-contract probe: an observed direct mutation must not silently heal on label return.
x=fresh('detected_direct_mutation_return');x.feed('link1',old[:19],1,context_generation=0)
x.config='c2';p,r=x.feed('link1',b'',2,context_generation=0)
ck('detected_direct_mutation_return','detection_reason',r['reason'],'BUFFER_CONTEXT_MISMATCH_LATCHED')
ck('detected_direct_mutation_return','observed_mismatch_invalidates_grant',x.logical_grant,False)
ck('detected_direct_mutation_return','observed_mismatch_requires_base',x.needs_snapshot,True)
ck('detected_direct_mutation_return','observed_mismatch_discards_prefix',len(x.framer.buffer),0)
x.config='c1';p,r=x.feed('link1',old[19:],3,context_generation=0)
rr=x.apply(p[0],4) if p else None
ck('detected_direct_mutation_return','no_effect_after_unregistered_return',x.plant.events_applied,0)
x.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=5,acquired_hi_ns=5),5)
ck('detected_direct_mutation_return','new_snapshot_alone_cannot_grant',x.grant_for_model(5)['reason'],'CONTEXT_FAULT_LATCHED')
x.change_context(6,config='c1')
ck('detected_direct_mutation_return','explicit_api_creates_new_generation',[x.context_generation,x.needs_snapshot,x.logical_grant],[1,True,False])
ck('detected_direct_mutation_return','explicit_api_still_requires_new_base',x.grant_for_model(6)['reason'],'SNAPSHOT_REQUIRED')
x.receive_snapshot(snapshot(snapshot_seq=2,acquired_lo_ns=7,acquired_hi_ns=7),7);x.grant_for_model(7)
p,r=x.feed('link1',encode(command(acquired_lo_ns=8,acquired_hi_ns=8)),8,context_generation=1)
ck('detected_direct_mutation_return','new_observation_and_grant_readmit',len(p),1)
ck('detected_direct_mutation_return','explicit_recovery_applies',x.apply(p[0],9)['reason'] if p else None,'APPLIED_IN_MODEL')

# No promise of detecting a state excursion that is completely hidden between calls.
x=fresh('unobserved_direct_mutation');x.feed('link1',old[:19],1,context_generation=0)
x.config='c2';x.config='c1'
p,r=x.feed('link1',old[19:],2,context_generation=0)
rr=x.apply(p[0],3) if p else None
ck('unobserved_direct_mutation','documented_between_calls_limit',x.plant.events_applied,1)
limits.append(dict(case='unobserved_direct_mutation',reason='Public fields can change and return between checks; no intervening API observation exists.',actual_effects=x.plant.events_applied))

# Declared external-label limitation: relabelling old complete bytes can still enter.
x=fresh('dishonest_generation');x.change_context(1,config='c2');x.change_context(2,config='c1')
x.receive_snapshot(snapshot(snapshot_seq=1,acquired_lo_ns=3,acquired_hi_ns=3),3);x.grant_for_model(3)
p,r=x.feed('link1',old,4,context_generation=2)
rr=x.apply(p[0],5) if p else None
ck('dishonest_generation','documented_non_authentication',[len(p),x.plant.events_applied],[1,1])
limits.append(dict(case='dishonest_generation',reason='Caller supplies generation; complete old frame truthfully fresh enough under age gate can be relabelled.',actual_effects=x.plant.events_applied))

# Direct receive bypasses byte-generation checks, as explicitly excluded by requirements.
x=fresh('direct_receive_outside_byte_binding');p,r=x.receive(command(),1)
ck('direct_receive_outside_byte_binding','documented_direct_path',x.apply(p,2)['reason'],'APPLIED_IN_MODEL')

# Malformed bytes fail parser; explicit context transition resets it and requires observation.
x=fresh('parser_fault');p,r=x.feed('link1',struct.pack('!I',0),1,context_generation=0)
ck('parser_fault','latched_before_barrier',x.framer.failed,True)
x.change_context(2,reference_epoch='r2')
ck('parser_fault','reset_only_with_recovery_needed',[x.framer.failed,x.needs_snapshot,x.logical_grant],[False,True,False])

events=[dict(case=case,ordinal=i,**r) for case,x in instances for i,r in enumerate(x.log)]
def portable(value):
    if isinstance(value,float) and not math.isfinite(value):return {'nonfinite_float':repr(value)}
    if isinstance(value,dict):return {k:portable(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [portable(v) for v in value]
    return value
(out/'events_all.jsonl').write_text(''.join(json.dumps(portable(x),ensure_ascii=False,allow_nan=False)+'\n' for x in events))
result=dict(kind='independent_context_recovery_api_review',source=str(source),
            source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            producer_tests_imported=False,checks=checks,checks_passed=sum(c['passed'] for c in checks),
            checks_total=len(checks),instances=len(instances),receipt_rows=len(events),declared_limits=limits)
(out/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=True)+'\n')
print(json.dumps({k:result[k] for k in ('checks_passed','checks_total','instances','receipt_rows','source_sha256')}))
print(json.dumps({'failed':[x['name'] for x in checks if not x['passed']]}))
