#!/usr/bin/env python3
"""Sequential synthetic session adapter. External snapshots are claims, not measurements."""
from dataclasses import dataclass, asdict
import hashlib, json
from vendor.event_control_r022 import ModelController, Command, Pending, Framer, FramingError
from vendor.message_age_r021 import Observation, EvidenceStore

@dataclass(frozen=True)
class Snapshot:
    origin: str
    source_epoch: str
    session_epoch: str
    config: str
    clock_epoch: str
    reference_epoch: str
    snapshot_seq: int
    last_command_seq: int
    phase: int
    acquired_lo_ns: int | None
    acquired_hi_ns: int | None

    def valid(self):
        return (all(type(v) is str and bool(v) for v in (self.origin,self.source_epoch,
            self.session_epoch,self.config,self.clock_epoch,self.reference_epoch))
            and type(self.snapshot_seq) is int and self.snapshot_seq>=0
            and type(self.last_command_seq) is int and self.last_command_seq>=-1
            and type(self.phase) is int and 0<=self.phase<4
            and all(v is None or type(v) is int for v in (self.acquired_lo_ns,self.acquired_hi_ns)))

    def digest(self):
        return hashlib.sha256(json.dumps(asdict(self),sort_keys=True,separators=(',',':')).encode()).hexdigest()

class SessionAdapter(ModelController):
    def __init__(self, *, started_ns=0, snapshot_origin='observer', **kwargs):
        if type(started_ns) is not int or type(snapshot_origin) is not str or not snapshot_origin:
            raise ValueError('Invalid startup contract')
        if 'grant' in kwargs:raise ValueError('Startup cannot carry a grant')
        super().__init__(grant=False,**kwargs)
        self.framer=Framer();self.buffer_session=self.session_epoch
        self.snapshot_origin=snapshot_origin;self.snapshot_store=EvidenceStore()
        self.base=None;self.base_observation=None;self.needs_snapshot=True
        self.recovery_after_ns=started_ns-1;self.latest_call_ns=started_ns
        self.last_snapshot_seq=-1;self.last_snapshot_hi=None

    def _receipt(self,stage,reason,now,command=None,**extras):
        state={'source_epoch':self.source_epoch,'config':self.config,'clock_epoch':self.clock_epoch,
               'last_command_seq':self.last_seq,'needs_snapshot':getattr(self,'needs_snapshot',True),
               'recovery_after_ns':getattr(self,'recovery_after_ns',None),
               'pending_count':len(self.pending),'buffer_session':getattr(self,'buffer_session',None),
               'buffered_bytes':len(self.framer.buffer) if hasattr(self,'framer') else 0,
               'parser_failed':self.framer.failed if hasattr(self,'framer') else False}
        state.update(extras)
        return super()._receipt(stage,reason,now,command,**state)

    def snapshot_expected(self):
        return (self.snapshot_origin,json.dumps([self.source_epoch,self.session_epoch],separators=(',',':')),
                self.config,self.clock_epoch)

    def _require_snapshot(self,now):
        discarded=len(self.pending);self.pending.clear();self.logical_grant=False
        self.needs_snapshot=True;self.base=None;self.base_observation=None
        self.recovery_after_ns=max(self.recovery_after_ns,now)
        return discarded

    def _snapshot_reason(self,now):
        if self.needs_snapshot or self.base is None:return 'SNAPSHOT_REQUIRED'
        if self.base.reference_epoch!=self.reference_epoch:return 'SNAPSHOT_REFERENCE_MISMATCH'
        g=self.snapshot_store.qualify_use(self.base_observation,now,self.deadline_ns,self.snapshot_expected())
        return 'WITHIN_BOUND' if g['reason']=='WITHIN_BOUND' else 'SNAPSHOT_'+g['reason']

    def _policy(self,c,o,now):
        reason=self._snapshot_reason(now)
        if reason!='WITHIN_BOUND':return reason
        return super()._policy(c,o,now)

    def receive(self,c,now):
        self._receipt('command_input','EXTERNAL_COMMAND',now,
                      input=asdict(c) if isinstance(c,Command) else repr(c))
        return super().receive(c,now)

    def receive_snapshot(self,s,now):
        if not self._advance_time(now):return self._receipt('snapshot','NONMONOTONIC_OR_INVALID_TIME',now)
        self._receipt('snapshot_input','EXTERNAL_OBSERVATION_NOT_PHYSICAL_PROOF',now,
                      input=asdict(s) if isinstance(s,Snapshot) else repr(s))
        if not isinstance(s,Snapshot) or not s.valid():return self._receipt('snapshot','INVALID_SCHEMA',now)
        identity=(s.origin,s.source_epoch,s.session_epoch,s.config,s.clock_epoch,s.reference_epoch)
        expected=(self.snapshot_origin,self.source_epoch,self.session_epoch,self.config,self.clock_epoch,self.reference_epoch)
        if identity!=expected:return self._receipt('snapshot','SNAPSHOT_IDENTITY_OR_EPOCH_MISMATCH',now)
        o=Observation(s.origin,self.snapshot_expected()[1],s.config,s.clock_epoch,s.snapshot_seq,
                      s.acquired_lo_ns,s.acquired_hi_ns,now,s.digest())
        status=self.snapshot_store.receive(o)
        self._receipt('snapshot_storage',status,now,snapshot_seq=s.snapshot_seq)
        if status in ('CONFLICT_QUARANTINED','QUARANTINED'):
            n=self._require_snapshot(now)
            return self._receipt('snapshot','SNAPSHOT_CONFLICT_REQUIRES_NEW_BASE',now,discarded_pending=n)
        if status=='DUPLICATE':return self._receipt('snapshot','SNAPSHOT_DUPLICATE_NO_RENEWAL',now)
        if status!='STORED':return self._receipt('snapshot',status,now)
        g=self.snapshot_store.qualify_use(o,now,self.deadline_ns,self.snapshot_expected())
        if g['reason']!='WITHIN_BOUND':return self._receipt('snapshot','SNAPSHOT_'+g['reason'],now,gate=g)
        if s.acquired_lo_ns<=self.recovery_after_ns:
            return self._receipt('snapshot','SNAPSHOT_NOT_AFTER_RECOVERY_BARRIER',now,gate=g)
        if s.snapshot_seq<=self.last_snapshot_seq:return self._receipt('snapshot','SNAPSHOT_ID_NOT_NEW',now)
        if self.last_snapshot_hi is not None and s.acquired_lo_ns<=self.last_snapshot_hi:
            return self._receipt('snapshot','SNAPSHOT_TEMPORAL_ORDER_UNRESOLVED',now)
        if s.last_command_seq<self.last_seq:return self._receipt('snapshot','SNAPSHOT_SEQUENCE_ROLLBACK',now)
        discarded=len(self.pending);self.pending.clear();self.logical_grant=False
        self.base=s;self.base_observation=o;self.needs_snapshot=False
        self.last_snapshot_seq=s.snapshot_seq;self.last_snapshot_hi=g['effective_acquisition_interval'][1]
        self.plant.phase=s.phase;self.last_seq=s.last_command_seq
        return self._receipt('snapshot','SNAPSHOT_ACCEPTED_EXTERNAL_BASE',now,gate=g,
                             discarded_pending=discarded,physical_state_verified=False)

    def grant_for_model(self,now):
        if not self._advance_time(now):return self._receipt('grant','NONMONOTONIC_OR_INVALID_TIME',now)
        if not self.link_up:
            self.logical_grant=False
            return self._receipt('grant','LINK_DOWN',now)
        reason=self._snapshot_reason(now)
        if reason!='WITHIN_BOUND':
            self.logical_grant=False
            return self._receipt('grant',reason,now)
        self.logical_grant=True
        return self._receipt('grant','EXPLICIT_MODEL_GRANT',now)

    def apply(self,p,now):
        if not self._advance_time(now):return self._receipt('apply','NONMONOTONIC_OR_INVALID_TIME',now)
        if isinstance(p,Pending):
            k=self.store.key(p.observation)
            if k not in self.applied and self.pending.get(k)==p:
                reason=self._policy(p.command,p.observation,now)
                if reason!='WITHIN_BOUND':return self._receipt('apply',reason,now,p.command)
                if p.command.seq!=self.last_seq+1:
                    n=self._require_snapshot(now)
                    return self._receipt('apply','SEQUENCE_GAP_LATCHED',now,p.command,discarded_pending=n)
        return super().apply(p,now)

    def feed(self,session,data,now):
        if not self._advance_time(now):return [],self._receipt('wire','NONMONOTONIC_OR_INVALID_TIME',now)
        self._receipt('wire_input','EXTERNAL_BYTES',now,input_session=session,
                      bytes_hex=data.hex() if type(data) is bytes else None)
        if session!=self.session_epoch or session!=self.buffer_session:
            return [],self._receipt('wire','BUFFER_SESSION_MISMATCH',now)
        if not self.link_up:return [],self._receipt('wire','LINK_DOWN',now)
        if type(data) is not bytes:return [],self._receipt('wire','INVALID_BYTES',now)
        fault=None
        try:frames=self.framer.feed(data)
        except FramingError as exc:frames=list(exc.completed_frames);fault=str(exc)
        except ValueError as exc:frames=[];fault=str(exc)
        pending=[]
        for c in frames:
            p,_=self.receive(c,now)
            if p is not None:pending.append(p)
        return pending,self._receipt('wire','FRAMING_FAULT_PREFIX_PRESERVED' if fault else 'FRAMES_PROCESSED',now,
            completed_frames=len(frames),admitted_handles=len(pending),buffered_bytes=len(self.framer.buffer),fault=fault)

    def disconnect(self,now):
        if not self._advance_time(now):return self._receipt('link','NONMONOTONIC_OR_INVALID_TIME',now)
        dropped=len(self.framer.buffer);self.framer.reset();n=self._require_snapshot(now)
        super().disconnect(now)
        return self._receipt('link','SESSION_DISCONNECTED_BUFFER_DISCARDED',now,
                             discarded_bytes=dropped,discarded_pending=n)

    def reconnect(self,new_session,now):
        if not self._advance_time(now):return self._receipt('link','NONMONOTONIC_OR_INVALID_TIME',now)
        if type(new_session) is not str or not new_session or new_session in self.used_sessions:
            return self._receipt('link','SESSION_REUSE_REJECTED',now,requested_session=new_session)
        dropped=len(self.framer.buffer);old=self.session_epoch;n=self._require_snapshot(now)
        super().reconnect(new_session,now);self.framer.reset();self.buffer_session=new_session
        self.last_snapshot_seq=-1;self.last_snapshot_hi=None
        return self._receipt('link','RECONNECTED_REQUIRES_SNAPSHOT',now,previous_session=old,
                             discarded_bytes=dropped,discarded_pending=n)

    def change_context(self,now,**changes):
        if not self._advance_time(now):return self._receipt('context','NONMONOTONIC_OR_INVALID_TIME',now)
        if not changes or not set(changes)<={'source_epoch','config','clock_epoch','reference_epoch'} or not all(type(v) is str and v for v in changes.values()):
            return self._receipt('context','INVALID_CONTEXT_CHANGE',now)
        for k,v in changes.items():setattr(self,k,v)
        n=self._require_snapshot(now)
        return self._receipt('context','CONTEXT_CHANGED_SNAPSHOT_REQUIRED',now,changes=changes,discarded_pending=n)

def snapshot(**changes):
    d=dict(origin='observer',source_epoch='s1',session_epoch='link1',config='c1',clock_epoch='clk1',
           reference_epoch='r1',snapshot_seq=0,last_command_seq=-1,phase=0,acquired_lo_ns=0,acquired_hi_ns=0)
    d.update(changes);return Snapshot(**d)
