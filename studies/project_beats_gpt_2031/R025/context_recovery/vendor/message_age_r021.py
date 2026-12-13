#!/usr/bin/env python3
"""R021: abstract pauseable single-server model and local temporal evidence gate.
Integer nanoseconds only. No CAN protocol, device, actuator or physical validation.
"""
from dataclasses import dataclass, asdict, replace
from pathlib import Path
import csv, json, math, hashlib

@dataclass(frozen=True)
class Message:
    seq: int
    acquired_ns: int
    arrival_ns: int
    service_ns: int

def exact_int(x):
    return type(x) is int

def normalized_pauses(pauses):
    result=[]
    for a,b in sorted(pauses):
        if not exact_int(a) or not exact_int(b) or a>=b:
            raise ValueError("Pauses require ordered integer bounds")
        if result and a<result[-1][1]:
            raise ValueError("Overlapping pauses are not accepted")
        result.append((a,b))
    return result

def execute_service(ready, work, pauses):
    """Return actual service segments; work is conserved across pauses."""
    if not exact_int(ready) or not exact_int(work) or work<=0:
        raise ValueError("Integer time and positive work required")
    t=ready; left=work; segments=[]
    for a,b in pauses:
        if b<=t: continue
        if t<a:
            take=min(left,a-t)
            if take: segments.append((t,t+take));t+=take;left-=take
            if left==0:return segments
        if a<=t<b:t=b
    if left:segments.append((t,t+left))
    return segments

def simulate(messages, pauses, deadline_ns, use_delay_ns=0):
    pauses=normalized_pauses(pauses)
    if not exact_int(deadline_ns) or deadline_ns<0 or not exact_int(use_delay_ns) or use_delay_ns<0:
        raise ValueError("Invalid deadline or use delay")
    records=[]; segments=[]; free=None
    seen=set()
    for m in sorted(messages,key=lambda m:(m.arrival_ns,m.seq)):
        if not all(exact_int(v) for v in asdict(m).values()) or m.service_ns<=0 or m.acquired_ns>m.arrival_ns:
            raise ValueError("Invalid message")
        if m.seq in seen:raise ValueError("Duplicate sequence in transport model")
        seen.add(m.seq)
        ready=m.arrival_ns if free is None else max(free,m.arrival_ns)
        spans=execute_service(ready,m.service_ns,pauses)
        start=spans[0][0]; done=spans[-1][1]; used=done+use_delay_ns
        free=done
        rec={**asdict(m),"first_service_ns":start,"done_ns":done,"used_ns":used,
             "waiting_ns":start-m.arrival_ns,"active_service_ns":sum(b-a for a,b in spans),
             "interrupted_service_ns":done-start-m.service_ns,
             "delivery_latency_ns":done-m.arrival_ns,
             "age_delivery_ns":done-m.acquired_ns,"age_use_ns":used-m.acquired_ns,
             "deadline_ns":deadline_ns,"qualifies_at_delivery":done-m.acquired_ns<=deadline_ns,
             "qualifies_at_use":used-m.acquired_ns<=deadline_ns}
        assert rec["active_service_ns"]==m.service_ns
        for a,b in spans:
            assert all(b<=x or a>=y for x,y in pauses)
            segments.append({"seq":m.seq,"start_ns":a,"end_ns":b})
        records.append(rec)
    return records,segments

def timeline(records, segments, times):
    result=[]
    for t in sorted(set(times)):
        admitted=sum(r["service_ns"] for r in records if r["arrival_ns"]<=t)
        served=sum(max(0,min(t,s["end_ns"])-s["start_ns"]) for s in segments if s["start_ns"]<t)
        done=[r for r in records if r["done_ns"]<=t]
        latest_record=max(done,key=lambda r:(r["acquired_ns"],r["seq"]),default=None)
        latest=None if latest_record is None else latest_record["acquired_ns"]
        q=admitted-served
        assert q>=0
        result.append({"time_ns":t,"workload_ns_of_service":q,
                       "latest_delivered_seq":None if latest_record is None else latest_record["seq"],
                       "latest_delivered_acquisition_ns":latest,
                       "reception_information_age_ns":None if latest is None else t-latest})
    return result

@dataclass(frozen=True)
class Observation:
    origin: str
    epoch: str
    config: str
    clock_epoch: str
    seq: int
    acquired_lo_ns: int | None
    acquired_hi_ns: int | None
    received_ns: int
    payload_digest: str

def observation_schema_valid(o):
    if not isinstance(o,Observation):return False
    if not all(type(x) is str and bool(x) for x in (o.origin,o.epoch,o.config,o.clock_epoch,o.payload_digest)):return False
    if not exact_int(o.seq) or o.seq<0 or not exact_int(o.received_ns):return False
    return all(x is None or exact_int(x) for x in (o.acquired_lo_ns,o.acquired_hi_ns))

def temporal_gate(o, now_ns, deadline_ns, expected, causal_arrival=True):
    if not observation_schema_valid(o):
        return {"temporally_qualified":False,"actuator_authority":False,"reason":"INVALID_OBSERVATION_SCHEMA"}
    out={"temporally_qualified":False,"actuator_authority":False,
         "reason":None,"original_acquisition_interval":[o.acquired_lo_ns,o.acquired_hi_ns]}
    def deny(reason):out["reason"]=reason;return out
    if not exact_int(now_ns) or not exact_int(deadline_ns) or deadline_ns<0 or not exact_int(o.received_ns) or not exact_int(o.seq):
        return deny("INVALID_INTEGER_CONTRACT")
    if (o.origin,o.epoch,o.config,o.clock_epoch)!=expected:return deny("IDENTITY_OR_EPOCH_MISMATCH")
    if now_ns<o.received_ns:return deny("USE_BEFORE_ARRIVAL")
    lo,hi=o.acquired_lo_ns,o.acquired_hi_ns
    if lo is None or hi is None:return deny("CLOCK_UNRESOLVED")
    if not exact_int(lo) or not exact_int(hi) or lo>hi:return deny("INVALID_CLOCK_BOUNDS")
    if type(causal_arrival) is not bool:return deny("INVALID_CAUSALITY_FLAG")
    if not causal_arrival:return deny("CAUSALITY_UNRESOLVED")
    if lo>o.received_ns:return deny("INCONSISTENT_WITH_ARRIVAL")
    effective_hi=min(hi,o.received_ns)
    lower,upper=now_ns-effective_hi,now_ns-lo
    out.update({"effective_acquisition_interval":[lo,effective_hi],
                "causal_intersection_applied":effective_hi!=hi,
                "age_lower_ns":lower,"age_upper_ns":upper})
    if upper<=deadline_ns:
        out.update({"temporally_qualified":True,"reason":"WITHIN_BOUND"})
    elif lower>deadline_ns:out["reason"]="EXPIRED"
    else:out["reason"]="DEADLINE_UNRESOLVED"
    return out

class EvidenceStore:
    """First receipt immutable; duplicates and heartbeat do not renew acquisition."""
    def __init__(self):self.items={};self.quarantine=set();self.revision=0
    @staticmethod
    def key(o):return o.origin,o.epoch,o.seq
    @staticmethod
    def signature(o):
        return (o.origin,o.epoch,o.config,o.clock_epoch,o.seq,
                o.acquired_lo_ns,o.acquired_hi_ns,o.payload_digest)
    def receive(self,o):
        if not observation_schema_valid(o):return "INVALID_OBSERVATION_SCHEMA"
        k=self.key(o)
        if k in self.quarantine:return "QUARANTINED"
        if k not in self.items:self.items[k]=o;self.revision+=1;return "STORED"
        if self.signature(self.items[k])==self.signature(o):return "DUPLICATE"
        self.quarantine.add(k);self.revision+=1;return "CONFLICT_QUARANTINED"
    def heartbeat(self,received_ns):return "HEARTBEAT_NO_ACQUISITION"
    def qualify_use(self,selected,now_ns,deadline_ns,expected):
        """Sequential local check; not an atomic check-and-act hardware transaction."""
        base={"temporally_qualified":False,"actuator_authority":False,"store_revision":self.revision}
        if not observation_schema_valid(selected):return {**base,"reason":"INVALID_SELECTION"}
        k=self.key(selected)
        if k in self.quarantine:return {**base,"reason":"CONFLICT_AT_USE"}
        if self.items.get(k)!=selected:return {**base,"reason":"SELECTION_NOT_CURRENT"}
        return {**temporal_gate(selected,now_ns,deadline_ns,expected),"store_revision":self.revision}
    def select(self,now_ns,deadline_ns,expected):
        eligible=[]
        for k,o in self.items.items():
            if k in self.quarantine:continue
            g=temporal_gate(o,now_ns,deadline_ns,expected)
            if g["temporally_qualified"]:eligible.append((o,g))
        if not eligible:return None,"NO_ELIGIBLE_OBSERVATION"
        # Conservative temporal ordering: a unique interval strictly later than all others.
        winners=[(o,g) for o,g in eligible if all(o is p or g["effective_acquisition_interval"][0]>h["effective_acquisition_interval"][1] for p,h in eligible)]
        if len(winners)!=1:return None,"ORDER_UNRESOLVED"
        return winners[0][0],"SELECTED_REVALIDATE_AT_USE"

def write_csv(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run(output):
    output.mkdir(parents=True,exist_ok=True)
    deadline=1602000;period=100000;service=71170;pauses=[(5000000,7000000)]
    messages=[Message(i,i*period,i*period,service) for i in range(200)]
    rec,seg=simulate(messages,pauses,deadline)
    times=list(range(0,21000001,10000))+[r["arrival_ns"] for r in rec]+[r["done_ns"] for r in rec]+[r["done_ns"]-1 for r in rec]+[x for p in pauses for x in p]
    curve=timeline(rec,seg,times)
    write_csv(output/"messages_complete.csv",rec);write_csv(output/"service_segments_complete.csv",seg);write_csv(output/"timeline_complete.csv",curve)
    tests=[]
    def check(name,actual,expected):
        passed=actual==expected;tests.append({"name":name,"actual":actual,"expected":expected,"passed":passed})
        if not passed:raise AssertionError(name)
    normal,_=simulate(messages,[],deadline)
    check("nominal_all_age_equals_service",all(r["age_use_ns"]==service for r in normal),True)
    first=rec[50]
    check("outage_first_wait_ns",first["waiting_ns"],2000000)
    check("outage_first_done_ns",first["done_ns"],7071170)
    check("outage_first_age_ns",first["age_use_ns"],2071170)
    check("outage_exact_misses",sum(not r["qualifies_at_use"] for r in rec),17)
    check("discrete_workload_max_ns",max(r["workload_ns_of_service"] for r in curve),1494570)
    flight,_=simulate([Message(0,4950000,4950000,100000)],pauses,deadline)
    check("inflight_paused_completion",flight[0]["done_ns"],7050000)
    check("inflight_conserved_service",flight[0]["active_service_ns"],100000)
    boundary,_=simulate([Message(0,4900000,4900000,100000),Message(1,7000000,7000000,100000)],pauses,deadline)
    check("finish_at_pause_start",boundary[0]["done_ns"],5000000)
    check("arrival_at_pause_end",boundary[1]["first_service_ns"],7000000)
    expected=("sensor","epoch1","config1","clock1")
    o=Observation(*expected,1,0,0,1000000,"digest-a")
    check("valid_at_delivery",temporal_gate(o,1000000,deadline,expected)["reason"],"WITHIN_BOUND")
    check("expired_at_later_use",temporal_gate(o,2000000,deadline,expected)["reason"],"EXPIRED")
    check("inclusive_deadline",temporal_gate(o,deadline,deadline,expected)["reason"],"WITHIN_BOUND")
    check("one_ns_after_deadline",temporal_gate(o,deadline+1,deadline,expected)["reason"],"EXPIRED")
    cross=replace(o,acquired_lo_ns=100,acquired_hi_ns=300,received_ns=200)
    check("clock_crosses_arrival",temporal_gate(cross,1000,950,expected)["reason"],"WITHIN_BOUND")
    check("clock_crosses_preserves_upper_age",temporal_gate(cross,1000,950,expected)["age_upper_ns"],900)
    check("entirely_future_interval",temporal_gate(replace(cross,acquired_lo_ns=250),1000,950,expected)["reason"],"INCONSISTENT_WITH_ARRIVAL")
    check("causality_unknown",temporal_gate(cross,1000,950,expected,False)["reason"],"CAUSALITY_UNRESOLVED")
    check("causality_string_not_boolean",temporal_gate(cross,1000,950,expected,"false")["reason"],"INVALID_CAUSALITY_FLAG")
    check("clock_unknown",temporal_gate(replace(o,acquired_lo_ns=None,acquired_hi_ns=None),1000000,deadline,expected)["reason"],"CLOCK_UNRESOLVED")
    ambiguous=replace(o,acquired_lo_ns=0,acquired_hi_ns=200000,received_ns=300000)
    check("uncertainty_crosses_deadline",temporal_gate(ambiguous,1700000,deadline,expected)["reason"],"DEADLINE_UNRESOLVED")
    check("wrong_epoch",temporal_gate(replace(o,epoch="epoch2"),1000000,deadline,expected)["reason"],"IDENTITY_OR_EPOCH_MISMATCH")
    check("bool_is_not_time",temporal_gate(o,True,deadline,expected)["reason"],"INVALID_INTEGER_CONTRACT")
    check("use_before_receipt",temporal_gate(o,999999,deadline,expected)["reason"],"USE_BEFORE_ARRIVAL")
    negative=replace(o,acquired_lo_ns=-200,acquired_hi_ns=-100,received_ns=0)
    check("negative_relative_epoch_allowed",temporal_gate(negative,100,300,expected)["reason"],"WITHIN_BOUND")
    store=EvidenceStore();check("first_receipt",store.receive(o),"STORED")
    check("boolean_sequence_rejected",store.receive(replace(o,seq=True,payload_digest="invalid-bool")),"INVALID_OBSERVATION_SCHEMA")
    check("invalid_boolean_does_not_quarantine_valid",store.key(o) in store.quarantine,False)
    check("duplicate",store.receive(replace(o,received_ns=2000000)),"DUPLICATE")
    check("duplicate_does_not_refresh",store.items[store.key(o)].received_ns,1000000)
    store.heartbeat(2500000)
    check("heartbeat_does_not_refresh",temporal_gate(store.items[store.key(o)],2500000,deadline,expected)["reason"],"EXPIRED")
    newer=replace(o,seq=2,acquired_lo_ns=2000000,acquired_hi_ns=2000000,received_ns=2100000,payload_digest="digest-b")
    store.receive(newer);selected,status=store.select(2200000,deadline,expected)
    check("freshest_eligible_selected",None if selected is None else selected.seq,2)
    check("selected_still_expires",temporal_gate(selected,4000000,deadline,expected)["reason"],"EXPIRED")
    selection_receipts=[{"selected_id":{"origin":selected.origin,"epoch":selected.epoch,"seq":selected.seq},"selected_at_ns":2200000,"at_selection":temporal_gate(selected,2200000,deadline,expected),"used_at_ns":4000000,"at_use":store.qualify_use(selected,4000000,deadline,expected),"effect":"no actuation"}]
    (output/"selection_receipts.json").write_text(json.dumps(selection_receipts,indent=2)+"\n")
    check("same_identity_conflict",store.receive(replace(newer,payload_digest="other")),"CONFLICT_QUARANTINED")
    check("selected_then_conflicted_rejected_at_use",store.qualify_use(selected,2200000,deadline,expected)["reason"],"CONFLICT_AT_USE")
    check("conflict_removes_candidate",store.select(2200000,deadline,expected)[1],"NO_ELIGIBLE_OBSERVATION")
    overlap=EvidenceStore()
    overlap.receive(replace(o,acquired_lo_ns=100,acquired_hi_ns=300,received_ns=500))
    overlap.receive(replace(o,seq=2,acquired_lo_ns=200,acquired_hi_ns=400,received_ns=500,payload_digest="b"))
    check("ambiguous_temporal_order",overlap.select(1000,2000,expected)[1],"ORDER_UNRESOLVED")
    check("gate_has_no_actuator_authority",temporal_gate(newer,2200000,deadline,expected)["actuator_authority"],False)
    result={"kind":"abstract_deterministic_single_server_and_temporal_evidence_gate","physical_validation":False,
            "time_unit":"integer_nanoseconds","arrival_order_at_same_time":"arrivals included before dispatch",
            "information_age_semantics":"reception age, includes expired deliveries; not applied-state age",
            "timeline_sampling":"10us grid plus arrivals, completions, completion-minus-1ns, pause boundaries",
            "continuous_age_supremum_before_first_postpause_delivery_ns":2171170,
            "max_observed_reception_age_ns":max(r["reception_information_age_ns"] for r in curve if r["reception_information_age_ns"] is not None),
            "queue_discipline":"FCFS, pauseable server, no discard, service resumes after pause",
            "period_ns":period,"service_ns":service,"utilization_fraction":"7117/10000",
            "pause_ns":pauses,"deadline_ns":deadline,"message_count":len(rec),"timeline_rows":len(curve),
            "fluid_workload_at_pause_end_ns":"1423400","discrete_max_workload_ns":max(r["workload_ns_of_service"] for r in curve),
            "first_paused_message":first,"expired_at_use":sum(not r["qualifies_at_use"] for r in rec),
            "tests":tests,"checks_passed":sum(t["passed"] for t in tests),
            "limits":["No CAN arbitration, frames, bus-off rules, measured WCET, physical failure rate or real clock synchronization",
                      "Source time bounds and identity are inputs; validation is conditional on their truth",
                      "No early discard; changing scheduling or discard policy requires a separate experiment",
                      "Temporal qualification is not identity verification or actuator authorization",
                      "The store is sequential; no concurrent atomic check-and-act transaction is implemented",
                      "Clock-bound calibration, expiry and truth are external inputs; clock epoch is checked, metrology is not"]}
    (output/"RESULTS.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(2,1,figsize=(10,7),sharex=True,layout="constrained")
    x=[r["time_ns"]/1e6 for r in curve]
    ax[0].plot(x,[r["workload_ns_of_service"]/1e6 for r in curve],label="Trabalho pendente (ms de serviço)",color="#2870b5")
    ax[0].axhline(deadline/1e6,color="#bb3333",linestyle="--",label="Prazo de idade 1,602 ms (referência)")
    ax[0].set_ylabel("Trabalho / serviço (ms)");ax[0].legend(loc="upper right")
    ax[1].plot([r["done_ns"]/1e6 for r in rec],[r["age_delivery_ns"]/1e6 for r in rec],".-",label="Idade de cada mensagem na entrega",color="#a54388")
    ax[1].plot(x,[math.nan if r["reception_information_age_ns"] is None else r["reception_information_age_ns"]/1e6 for r in curve],label="Idade da informação recebida (inclui vencidas)",color="#168578",alpha=.8)
    ax[1].axhline(deadline/1e6,color="#bb3333",linestyle="--");ax[1].set_ylabel("Idade (ms)");ax[1].set_xlabel("Tempo local (ms)");ax[1].legend(loc="upper right")
    for a in ax:a.axvspan(5,7,color="#e8ad42",alpha=.18);a.grid(alpha=.2);a.set_xlim(4,13)
    fig.suptitle("Modelo sintético: fila pequena pode coexistir com informação vencida")
    fig.savefig(output/"idade_e_fila.svg");fig.savefig(output/"idade_e_fila.png",dpi=170);plt.close(fig)
    print(json.dumps({"checks_passed":result["checks_passed"],"messages":len(rec),"expired":result["expired_at_use"],"first_age_ns":first["age_use_ns"],"max_workload_ns":result["discrete_max_workload_ns"]}))
if __name__=="__main__":run(Path(__file__).parent/"results")

