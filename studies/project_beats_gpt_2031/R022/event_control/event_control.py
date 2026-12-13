#!/usr/bin/env python3
"""R022: finite synthetic selector and declared command protocol.
No device I/O, no hydrodynamics, no implementation of the historical detector.
The grant below is a logical model input; every receipt denies hardware authority.
"""
from dataclasses import dataclass, asdict, replace
from pathlib import Path
import csv, hashlib, json, struct
from vendor.message_age_r021 import Observation, EvidenceStore

PHASES = ('N0','P','N1','S')
MOTION = (0,-1,0,1)

@dataclass
class Selector:
    phase: int = 0
    rudder_step: int = 0
    steering_exposure: int = 0
    events_applied: int = 0

    def __post_init__(self):
        if (not all(type(x) is int for x in asdict(self).values()) or not 0<=self.phase<4
                or not -4<=self.rudder_step<=4 or self.events_applied<0):
            raise ValueError('Invalid synthetic selector state')

    def event(self):
        self.phase = (self.phase + 1) % 4
        self.events_applied += 1

    def tick(self):
        self.rudder_step = max(-4,min(4,self.rudder_step+MOTION[self.phase]))
        self.steering_exposure += self.rudder_step

    def snapshot(self):
        return {**asdict(self),'phase_name':PHASES[self.phase]}

@dataclass(frozen=True)
class Command:
    origin: str
    source_epoch: str
    session_epoch: str
    config: str
    clock_epoch: str
    reference_epoch: str
    seq: int
    acquired_lo_ns: int | None
    acquired_hi_ns: int | None
    expected_phase: int
    action: str = 'advance'

    def valid(self):
        return (all(type(x) is str and bool(x) for x in (
            self.origin,self.source_epoch,self.session_epoch,self.config,
            self.clock_epoch,self.reference_epoch)) and type(self.seq) is int and self.seq>=0
            and type(self.expected_phase) is int and 0<=self.expected_phase<4
            and all(x is None or type(x) is int for x in (self.acquired_lo_ns,self.acquired_hi_ns))
            and self.action=='advance')

    def ledger_epoch(self):
        # Injective namespace encoding, not equality of the two epoch meanings.
        return json.dumps([self.source_epoch,self.session_epoch],separators=(',',':'))

    def digest(self):
        return hashlib.sha256(json.dumps(asdict(self),sort_keys=True,separators=(',',':')).encode()).hexdigest()

@dataclass(frozen=True)
class Pending:
    command: Command
    observation: Observation
    admitted_at_ns: int

class ModelController:
    def __init__(self, *, deadline_ns=100, source_epoch='s1', session_epoch='link1',
                 config='c1',clock_epoch='clk1',reference_epoch='r1', grant=True):
        if type(deadline_ns) is not int or deadline_ns<0 or type(grant) is not bool:
            raise ValueError('Invalid local contract')
        self.deadline_ns=deadline_ns
        self.origin='operator';self.source_epoch=source_epoch;self.session_epoch=session_epoch
        self.config=config;self.clock_epoch=clock_epoch;self.reference_epoch=reference_epoch
        self.logical_grant=grant;self.link_up=True;self.last_seq=-1
        self.store=EvidenceStore();self.pending={};self.applied=set();self.plant=Selector();self.log=[]
        self.latest_call_ns=None;self.used_sessions={session_epoch}

    def _advance_time(self,now):
        if type(now) is not int:return False
        if self.latest_call_ns is not None and now<self.latest_call_ns:return False
        self.latest_call_ns=now;return True

    def _receipt(self,stage,reason,now,command=None,**extras):
        r={'stage':stage,'reason':reason,'time_ns':now,
           'seq':None if command is None else command.seq,
           'session_epoch':self.session_epoch,'reference_epoch':self.reference_epoch,
           'logical_grant':self.logical_grant,'hardware_authority':False,
           'model_state':self.plant.snapshot(),**extras}
        self.log.append(r);return r

    def expected(self):
        return self.origin,json.dumps([self.source_epoch,self.session_epoch],separators=(',',':')),self.config,self.clock_epoch

    def _policy(self,c,o,now):
        if type(now) is not int:return 'INVALID_TIME'
        if not self.link_up:return 'LINK_DOWN'
        if c.session_epoch!=self.session_epoch:return 'SESSION_MISMATCH'
        if c.reference_epoch!=self.reference_epoch:return 'REFERENCE_MISMATCH'
        if not self.logical_grant:return 'LOGICAL_GRANT_UNAVAILABLE'
        return self.store.qualify_use(o,now,self.deadline_ns,self.expected())['reason']

    def receive(self,c,now):
        if not self._advance_time(now):return None,self._receipt('receive','NONMONOTONIC_OR_INVALID_TIME',now)
        if not isinstance(c,Command) or not c.valid() or type(now) is not int:
            return None,self._receipt('receive','INVALID_SCHEMA',now)
        o=Observation(c.origin,c.ledger_epoch(),c.config,c.clock_epoch,c.seq,
                      c.acquired_lo_ns,c.acquired_hi_ns,now,c.digest())
        status=self.store.receive(o);self._receipt('receive',status,now,c)
        if status not in ('STORED','DUPLICATE'):
            return None,self._receipt('admission',status,now,c)
        k=self.store.key(o);o=self.store.items[k] # preserves first receipt on retry
        if k in self.applied:return None,self._receipt('admission','ALREADY_APPLIED',now,c)
        reason=self._policy(c,o,now)
        if reason!='WITHIN_BOUND':return None,self._receipt('admission',reason,now,c)
        if k in self.pending:return self.pending[k],self._receipt('admission','ALREADY_PENDING',now,c)
        p=Pending(c,o,now);self.pending[k]=p
        return p,self._receipt('admission','ADMITTED',now,c)

    def apply(self,p,now):
        if not self._advance_time(now):return self._receipt('apply','NONMONOTONIC_OR_INVALID_TIME',now)
        if not isinstance(p,Pending):return self._receipt('apply','NO_PENDING',now)
        c=p.command;k=self.store.key(p.observation)
        if k in self.applied:return self._receipt('apply','ALREADY_APPLIED',now,c)
        if self.pending.get(k)!=p:return self._receipt('apply','PENDING_NOT_CURRENT',now,c)
        reason=self._policy(c,p.observation,now)
        if reason!='WITHIN_BOUND':return self._receipt('apply',reason,now,c)
        if now<p.admitted_at_ns:return self._receipt('apply','USE_BEFORE_ADMISSION',now,c)
        if c.seq!=self.last_seq+1:return self._receipt('apply','SEQUENCE_GAP_OR_OLD',now,c)
        if c.expected_phase!=self.plant.phase:return self._receipt('apply','PHASE_PRECONDITION_FAILED',now,c)
        self.plant.event();self.last_seq=c.seq;self.applied.add(k);del self.pending[k]
        return self._receipt('apply','APPLIED_IN_MODEL',now,c,physical_effect_confirmed=False)

    def disconnect(self,now):
        if not self._advance_time(now):return self._receipt('link','NONMONOTONIC_OR_INVALID_TIME',now)
        self.link_up=False;self.logical_grant=False
        return self._receipt('link','DISCONNECTED_GRANT_REVOKED',now)

    def reconnect(self,new_session,now):
        if not self._advance_time(now):return self._receipt('link','NONMONOTONIC_OR_INVALID_TIME',now)
        if type(new_session) is not str or not new_session or new_session in self.used_sessions:
            raise ValueError('Recovery requires a never-used declared session')
        self.used_sessions.add(new_session)
        self.session_epoch=new_session;self.link_up=True;self.logical_grant=False;self.last_seq=-1
        return self._receipt('link','RECONNECTED_WITHOUT_GRANT',now)

    def grant_for_model(self,now):
        if not self._advance_time(now):return self._receipt('grant','NONMONOTONIC_OR_INVALID_TIME',now)
        if not self.link_up:raise ValueError('Link unavailable')
        self.logical_grant=True
        return self._receipt('grant','EXPLICIT_MODEL_GRANT',now)

def unique_object(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('Duplicate JSON field')
        d[k]=v
    return d

class FramingError(ValueError):
    """Prefix frames remain visible even when a later frame fails in the same read."""
    def __init__(self,message,completed_frames):
        super().__init__(message);self.completed_frames=tuple(completed_frames)

class Framer:
    """Four-byte unsigned length + UTF-8 JSON. Explicit synthetic wire protocol.
    Framing fault poisons this parser until explicit reset; no silent resynchronization.
    """
    MAX=2048
    def __init__(self):self.buffer=bytearray();self.failed=False
    def reset(self):self.buffer.clear();self.failed=False
    def feed(self,data):
        if type(data) is not bytes:raise TypeError('bytes required')
        if self.failed:raise ValueError('Parser requires explicit reset')
        self.buffer.extend(data);result=[]
        try:
            while len(self.buffer)>=4:
                n=struct.unpack('!I',self.buffer[:4])[0]
                if not 0<n<=self.MAX:raise ValueError('Invalid frame length')
                if len(self.buffer)<n+4:break
                body=bytes(self.buffer[4:4+n]);del self.buffer[:4+n]
                obj=json.loads(body.decode('utf-8'),object_pairs_hook=unique_object,
                               parse_constant=lambda x:(_ for _ in ()).throw(ValueError('Nonfinite JSON')))
                if type(obj) is not dict or set(obj)!={f for f in Command.__dataclass_fields__}:
                    raise ValueError('Unexpected command fields')
                c=Command(**obj)
                if not c.valid():raise ValueError('Invalid command values')
                result.append(c)
        except (ValueError,TypeError,UnicodeError) as exc:
            self.failed=True;self.buffer.clear()
            raise FramingError(str(exc),result) from exc
        return result

def encode(c):
    if not c.valid():raise ValueError('Invalid command')
    b=json.dumps(asdict(c),sort_keys=True,separators=(',',':')).encode()
    if len(b)>Framer.MAX:raise ValueError('Frame too large')
    return struct.pack('!I',len(b))+b

def command(**changes):
    d=dict(origin='operator',source_epoch='s1',session_epoch='link1',config='c1',
           clock_epoch='clk1',reference_epoch='r1',seq=0,acquired_lo_ns=0,
           acquired_hi_ns=0,expected_phase=0,action='advance');d.update(changes);return Command(**d)

def fallback_decision(state,reference,now,deadline,expected,store):
    """Only qualifies model inputs. Does not implement a stabilizing controller."""
    for label,o in [('state',state),('reference',reference)]:
        if o is None:return {'status':'NO_LOCAL_DECISION','reason':label+'_missing','hardware_authority':False}
        g=store.qualify_use(o,now,deadline,expected[label])
        if not g['temporally_qualified']:
            return {'status':'NO_LOCAL_DECISION','reason':label+'_'+g['reason'],'hardware_authority':False}
    return {'status':'INPUTS_QUALIFIED_ONLY','reason':'controller_not_implemented','hardware_authority':False}

def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run(out):
    out.mkdir(parents=True,exist_ok=True);checks=[];cases={};logs=[]
    def check(case,name,actual,expected):
        r={'case':case,'name':name,'actual':actual,'expected':expected,'passed':actual==expected}
        checks.append(r)
        if not r['passed']:raise AssertionError(r)
    # A01/A04: exhaustive delivered/dropped masks for eight intended events.
    traces=[];summaries=[]
    nominal=Selector()
    for _ in range(8):nominal.event();nominal.tick()
    for mask in range(256):
        s=Selector();op=0
        for tick in range(8):
            op=(op+1)%4;delivered=bool(mask&(1<<tick))
            if delivered:s.event()
            s.tick();traces.append({'mask':mask,'tick':tick+1,'operator_phase':op,
                                   'delivered':delivered,**s.snapshot()})
        summaries.append({'mask':mask,**s.snapshot(),'phase_equal_nominal':s.phase==nominal.phase,
                          'rudder_equal_nominal':s.rudder_step==nominal.rudder_step,
                          'exposure_equal_nominal':s.steering_exposure==nominal.steering_exposure})
    check('A01','phase_aligned_masks',sum(x['phase_equal_nominal'] for x in summaries),72)
    single=next(x for x in summaries if x['mask']==254)
    check('A01','one_loss_phase',single['phase'],3)
    cases['A01']={'nominal':nominal.snapshot(),'one_loss':single,'exhaustive_masks':256}
    n0=Selector(phase=0);n1=Selector(phase=2)
    check('A04','neutral_outputs_equal',MOTION[n0.phase],MOTION[n1.phase])
    n0.event();n1.event()
    check('A04','next_directions', [MOTION[n0.phase],MOTION[n1.phase]],[-1,1])
    s=Selector();initial=s.snapshot()
    for _ in range(4):s.event();s.tick()
    check('A04','cycle_returns_phase',s.phase,0)
    check('A04','cycle_returns_rudder',s.rudder_step,0)
    check('A04','exposure_not_restored',s.steering_exposure,-2)
    cases['A04']={'initial':initial,'after_four':s.snapshot(),'exposure_units':'synthetic sum of rudder_step per tick; not physical trajectory'}
    # A02: framing independent from event admission; duplicate never reapplied.
    c0=command();c1=command(seq=1,expected_phase=1);wire=encode(c0)+encode(c1)
    split_results=[]
    for i in range(len(wire)+1):
        f=Framer();got=f.feed(wire[:i])+f.feed(wire[i:]);split_results.append({'split':i,'count':len(got),'same_commands':got==[c0,c1]})
    check('A02','all_split_positions',all(x['same_commands'] for x in split_results),True)
    f=Framer();c=ModelController();admitted=[]
    for pkt in f.feed(encode(c0)+encode(c0)):
        pending,r=c.receive(pkt,1)
        if pending:admitted.append(pending)
    for pending in admitted:c.apply(pending,2)
    check('A02','duplicate_applied_once',c.plant.events_applied,1)
    p,r=c.receive(c1,3);c.apply(p,4)
    check('A02','next_distinct_applied',c.plant.events_applied,2)
    conflict=replace(c1,acquired_hi_ns=1);c.receive(conflict,5)
    check('A02','conflict_quarantined',len(c.store.quarantine),1)
    bad=Framer()
    try:bad.feed(struct.pack('!I',0))
    except ValueError:pass
    check('A02','invalid_frame_poisoned',bad.failed,True)
    bad.reset();check('A02','explicit_parser_reset',bad.feed(encode(c0)),[c0])
    # Keep JSON-serializable checks, without losing command contents.
    checks[-1]['actual']=[asdict(x) for x in checks[-1]['actual']]
    checks[-1]['expected']=[asdict(x) for x in checks[-1]['expected']]
    prefix_counts=[]
    for chunks in [[encode(c0)+struct.pack('!I',0)],[encode(c0),struct.pack('!I',0)]]:
        parser=Framer();completed=[]
        for chunk in chunks:
            try:completed.extend(parser.feed(chunk))
            except FramingError as exc:completed.extend(exc.completed_frames);break
        prefix_counts.append(len(completed))
    check('A02','valid_prefix_survives_later_framing_error',prefix_counts,[1,1])
    logs += [{'case':'A02',**x} for x in c.log]
    cases['A02']={'split_positions':len(split_results),'final_state':c.plant.snapshot()}
    # A03: clock age and reference epoch qualify independently of monotone seq.
    c=ModelController(reference_epoch='r2');_,r=c.receive(command(reference_epoch='r1',seq=9),1)
    check('A03','new_sequence_old_reference',r['reason'],'REFERENCE_MISMATCH')
    d=ModelController();_,r=d.receive(command(seq=9),101)
    check('A03','new_sequence_old_acquisition',r['reason'],'EXPIRED')
    e=ModelController();p,_=e.receive(command(),1);r=e.apply(p,101)
    check('A03','expired_after_admission',r['reason'],'EXPIRED')
    g=ModelController();p,_=g.receive(command(seq=2),1);r=g.apply(p,2)
    check('A03','relative_event_gap_stops',r['reason'],'SEQUENCE_GAP_OR_OLD')
    logs += [{'case':'A03',**x} for ctl in [c,d,e,g] for x in ctl.log]
    cases['A03']={'physical_actuation':False,'sequence_gap_requires_explicit_recovery_not_implemented':True}
    h=ModelController();p,_=h.receive(command(),10);r=h.apply(p,9)
    check('A03','time_cannot_move_backwards',r['reason'],'NONMONOTONIC_OR_INVALID_TIME')
    logs += [{'case':'A03',**x} for x in h.log]
    # A05: reconnect changes session, never grants; pending old records cannot apply.
    c=ModelController();p,_=c.receive(command(),1);c.disconnect(2);c.reconnect('link2',3)
    r=c.apply(p,4);check('A05','old_pending_session',r['reason'],'SESSION_MISMATCH')
    fresh=command(session_epoch='link2',acquired_lo_ns=3,acquired_hi_ns=3)
    _,r=c.receive(fresh,4);check('A05','reconnect_no_grant',r['reason'],'LOGICAL_GRANT_UNAVAILABLE')
    c.grant_for_model(5);p,r=c.receive(fresh,6);check('A05','retry_keeps_first_receipt',p.observation.received_ns,4)
    r=c.apply(p,7);check('A05','explicit_grant_allows_model',r['reason'],'APPLIED_IN_MODEL')
    p,_=c.receive(command(session_epoch='link2',seq=1,expected_phase=1,acquired_lo_ns=7,acquired_hi_ns=7),8)
    c.reference_epoch='r2';r=c.apply(p,9);check('A05','reference_changed_after_admission',r['reason'],'REFERENCE_MISMATCH')
    logs += [{'case':'A05',**x} for x in c.log]
    cases['A05']={'last_state':c.plant.snapshot(),'hardware_authority':False}
    d=ModelController();old,_=d.receive(command(),1);d.disconnect(2);d.reconnect('link2',3);d.disconnect(4)
    reuse_rejected=False
    try:d.reconnect('link1',5)
    except ValueError:reuse_rejected=True
    check('A05','session_label_cannot_return',reuse_rejected,True)
    check('A05','rejected_reuse_preserves_current_session',d.session_epoch,'link2')
    logs += [{'case':'A05',**x} for x in d.log]
    # A06: deterministic dependency graph, not real failure probabilities.
    dependencies={'A':{'power_shared','clock_shared','path_a'},'B':{'power_shared','clock_shared','path_b'}}
    faultsets=[set(),{'path_a'},{'path_b'},{'path_a','path_b'},{'power_shared'},{'clock_shared'}]
    faults=[{'failed':','.join(sorted(f)),**{k:not bool(v&f) for k,v in dependencies.items()}} for f in faultsets]
    check('A06','one_path_survives', [faults[1]['A'],faults[1]['B']],[False,True])
    check('A06','shared_power_stops_both',[faults[4]['A'],faults[4]['B']],[False,False])
    cases['A06']={'dependencies':{k:sorted(v) for k,v in dependencies.items()},'rows':faults,'probability_estimated':False}
    # A07: qualifying inputs neither creates a control law nor establishes stability.
    store=EvidenceStore();state=Observation('state','s1','c1','clk1',0,0,0,1,'state0')
    ref=Observation('reference','r1','c1','clk1',0,0,0,1,'ref0')
    for o in [state,ref]:store.receive(o)
    expected={'state':('state','s1','c1','clk1'),'reference':('reference','r1','c1','clk1')}
    fallback=[fallback_decision(None,ref,2,100,expected,store),fallback_decision(state,None,2,100,expected,store),
              fallback_decision(state,ref,101,100,expected,store),fallback_decision(state,ref,2,100,expected,store)]
    check('A07','missing_state',fallback[0]['reason'],'state_missing')
    check('A07','missing_reference',fallback[1]['reason'],'reference_missing')
    check('A07','expired_state',fallback[2]['reason'],'state_EXPIRED')
    check('A07','fresh_inputs_not_controller',fallback[3]['status'],'INPUTS_QUALIFIED_ONLY')
    cases['A07']={'decisions':fallback,'controller_implemented':False}
    write_csv(out/'selector_all_traces.csv',traces);write_csv(out/'selector_mask_summary.csv',summaries)
    write_csv(out/'framing_all_splits.csv',split_results);write_csv(out/'dependencies_all_cases.csv',faults)
    (out/'command_events.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in logs))
    result={'kind':'finite_synthetic_event_and_command_model','physical_validation':False,
            'historical_device_reproduction':False,'cases':cases,'checks':checks,
            'checks_passed':sum(x['passed'] for x in checks),'trace_rows':len(traces),'mask_rows':len(summaries),
            'event_log_rows':len(logs),'framing_rows':len(split_results),
            'limitations':['No network sockets or physical clock synchronization','No patent detector dynamics, hydrodynamics or actual rudder geometry',
                'Logical grant is supplied, not authenticated','No atomic hardware check-and-act','Fallback control law and physical stability not implemented',
                'Dependencies are declared assumptions, not measured independence','Sequence-gap recovery protocol remains open']}
    (out/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['checks_passed','trace_rows','mask_rows','event_log_rows','framing_rows']}))

if __name__=='__main__':run(Path(__file__).parent/'results')
