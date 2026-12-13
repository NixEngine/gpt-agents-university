#!/usr/bin/env python3
"""Sequential model: bind acquired byte fragments to a declared local generation."""
from vendor.session_recovery_r023 import SessionAdapter, Snapshot, snapshot

class ContextAdapter(SessionAdapter):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.context_generation=0
        self.context_fault=False
        self.buffer_context=self.context_identity()

    def context_identity(self):
        return (self.session_epoch,self.source_epoch,self.config,self.clock_epoch,
                self.reference_epoch,self.context_generation)

    def _receipt(self,stage,reason,now,command=None,**extras):
        extras.setdefault('context_generation',getattr(self,'context_generation',None))
        extras.setdefault('buffer_context',getattr(self,'buffer_context',None))
        extras.setdefault('context_fault',getattr(self,'context_fault',False))
        return super()._receipt(stage,reason,now,command,**extras)

    def _snapshot_reason(self,now):
        if self.context_fault:return 'CONTEXT_FAULT_LATCHED'
        return super()._snapshot_reason(now)

    def feed(self,session,data,now,*,context_generation=None):
        if not self._advance_time(now):
            return [],self._receipt('wire_context','NONMONOTONIC_OR_INVALID_TIME',now)
        self._receipt('wire_context_input','DECLARED_INGRESS_GENERATION',now,
                      input_generation=context_generation,input_session=session,
                      bytes_hex=data.hex() if type(data) is bytes else None)
        if type(context_generation) is not int or context_generation<0:
            return [],self._receipt('wire_context','INVALID_CONTEXT_GENERATION',now)
        if self.context_fault:
            return [],self._receipt('wire_context','CONTEXT_FAULT_LATCHED',now)
        if context_generation!=self.context_generation:
            return [],self._receipt('wire_context','INGRESS_GENERATION_MISMATCH',now)
        if self.buffer_context!=self.context_identity():
            dropped=len(self.framer.buffer)
            discarded=self._require_snapshot(now)
            self.framer.reset();self.context_fault=True
            return [],self._receipt('wire_context','BUFFER_CONTEXT_MISMATCH_LATCHED',now,
                                   discarded_bytes=dropped,discarded_pending=discarded)
        return super().feed(session,data,now)

    def change_context(self,now,**changes):
        if not self._advance_time(now):
            return self._receipt('context','NONMONOTONIC_OR_INVALID_TIME',now)
        if (not changes or not set(changes)<={'source_epoch','config','clock_epoch','reference_epoch'}
            or not all(type(v) is str and v for v in changes.values())):
            return self._receipt('context','INVALID_CONTEXT_CHANGE',now)
        dropped=len(self.framer.buffer);previous=self.context_identity()
        for k,v in changes.items():setattr(self,k,v)
        discarded=self._require_snapshot(now)
        self.framer.reset();self.context_fault=False
        self.context_generation+=1
        self.buffer_context=self.context_identity()
        return self._receipt('context','CONTEXT_CHANGED_SNAPSHOT_REQUIRED',now,
            previous_context=previous,changes=changes,discarded_bytes=dropped,
            discarded_pending=discarded)

    def reconnect(self,new_session,now):
        if not self._advance_time(now):
            return self._receipt('link','NONMONOTONIC_OR_INVALID_TIME',now)
        if type(new_session) is not str or not new_session or new_session in self.used_sessions:
            return self._receipt('link','SESSION_REUSE_REJECTED',now,requested_session=new_session)
        dropped=len(self.framer.buffer);previous=self.context_identity()
        discarded=self._require_snapshot(now)
        self.used_sessions.add(new_session);self.session_epoch=new_session
        self.link_up=True;self.logical_grant=False;self.last_seq=-1
        self.framer.reset();self.buffer_session=new_session;self.context_fault=False
        self.context_generation+=1;self.buffer_context=self.context_identity()
        self.last_snapshot_seq=-1;self.last_snapshot_hi=None
        return self._receipt('link','RECONNECTED_REQUIRES_SNAPSHOT',now,
            previous_context=previous,discarded_bytes=dropped,discarded_pending=discarded)
