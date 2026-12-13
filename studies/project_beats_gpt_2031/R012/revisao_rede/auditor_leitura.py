"""Read-only independent review of peer records. Never imports received scripts.

Reconstructs contract intervals, not physical dynamics. No socket or subprocess.
"""
from bisect import bisect_right
from collections import Counter
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SOURCE=ROOT/"recebido/extraido/GPT2031-X9-R009-20261213"
NS=1_000_000_000


def read(path):return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]
def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def context(t):return {"body":int(t>=8*NS),"auth":int(t>=11*NS),
                       "allowed":not 9_500_000_000<=t<11*NS,"emergency":11*NS<=t<13*NS}


def reasons(m,t,epoch,session):
    c=context(t-epoch);r=[]
    if m["session"]!=session or m["clock_domain"]!=session:r.append("clock_or_session_mismatch")
    if t<m["issued_mono_ns"]:r.append("not_yet_issued")
    if t>=m["expires_mono_ns"]:r.append("expired_ttl")
    if m["body_generation"]!=c["body"]:r.append("body_generation_mismatch")
    if not c["allowed"] or m["authority_generation"]!=c["auth"]:r.append("authority_invalid")
    if c["emergency"] and m["kind"]=="exploration":r.append("exploration_in_emergency")
    return r


def inspect_case(folder,invalid_handle,online_handle):
    path=SOURCE/folder;cfg=json.loads((path/"configuracao.json").read_text())
    epoch,session=cfg["start_mono_ns"],cfg["session"]
    duration=round(cfg["experiment"]["duration_s"]*NS)
    step=round(cfg["experiment"]["plant_step_s"]*NS)
    watchdog=round(cfg["experiment"]["fallback_after_ms"]*1e6)
    receiver=read(path/"receiver.jsonl")
    rx=[r for r in receiver if r["event"]=="received_and_evaluated"]
    online=read(path/"plant_simulated.jsonl");replay=read(path/"plant_causal_replay.jsonl")
    emitter=read(path/"emitter.jsonl");proxy=read(path/"proxy.jsonl")
    sent=[r for r in emitter if r["event"]=="sent"]
    acks=[r for r in emitter if r["event"]=="ack_received"]
    forwarded=[r for r in proxy if r["event"]=="forwarded"]
    result={"source_directory":str(path.relative_to(ROOT)),"sent":len(sent),"received":len(rx),
            "drops":sum(r["event"]=="drop_injected" for r in proxy),
            "duplicate_forwards":sum(r["duplicate"] for r in forwarded),
            "forwarded_receipts_reconcile":Counter(r["sequence"] for r in forwarded)==Counter(r["message"]["sequence"] for r in rx),
            "receipts_acks_reconcile":Counter((r["mono_ns"],r["message"]["sequence"]) for r in rx)==Counter((r["ack"]["received_mono_ns"],r["ack"]["sequence"]) for r in acks),
            "received_messages_equal_sent":all(r["message"]==next(s["message"] for s in sent if s["message"]["sequence"]==r["message"]["sequence"]) for r in rx),
            "receipt_at_exact_expiry_count":sum(r["mono_ns"]==r["message"]["expires_mono_ns"] for r in rx),
            "policies":{}}
    original=folder.startswith("02_")
    for policy in rx[0]["decisions"]:
        accepted=[r for r in rx if r["decisions"][policy]["accepted"]]
        accepted.sort(key=lambda r:r["mono_ns"])
        times=[r["mono_ns"]-epoch for r in accepted]
        by_seq={r["message"]["sequence"]:r for r in accepted}
        invalid_admissions=[{"receipt_record":r["record"],"sequence":r["message"]["sequence"],"reasons":reasons(r["message"],r["mono_ns"],epoch,session)} for r in accepted if reasons(r["message"],r["mono_ns"],epoch,session)]
        decision_mismatches=[];last=-1
        for r in rx:
            bad=[] if policy=="sequence_only_hold" else reasons(r["message"],r["mono_ns"],epoch,session)
            expected=not bad and r["message"]["sequence"]>last
            if expected!=r["decisions"][policy]["accepted"]:decision_mismatches.append(r["record"])
            if expected:last=r["message"]["sequence"]

        def state(t):
            i=bisect_right(times,t)-1;p=accepted[i] if i>=0 else None;c=context(t)
            mode="remote_reference_hold"
            if policy!="sequence_only_hold":
                if not c["allowed"]:mode="authority_passive"
                elif c["emergency"]:mode="emergency_fallback"
                elif p is None or t-(p["mono_ns"]-epoch)>=watchdog:mode="local_fallback"
                elif (original or policy=="strict_valid_on_use") and p["message"]["body_generation"]!=c["body"]:mode="local_fallback"
                elif policy=="strict_valid_on_use" and reasons(p["message"],epoch+t,epoch,session):mode="local_fallback"
            return p,mode

        cuts={0,duration,8*NS,9_500_000_000,11*NS,13*NS}
        for a,b,_ in cfg["experiment"]["phases"]:cuts.update((round(a*NS),round(b*NS)))
        for r in accepted:
            cuts.update((r["mono_ns"]-epoch,r["message"]["expires_mono_ns"]-epoch,r["mono_ns"]-epoch+watchdog))
        cuts=sorted(t for t in cuts if 0<=t<=duration)
        duration_by_reason=Counter();union=0;overlap=0;intervals=0
        for a,b in zip(cuts,cuts[1:]):
            packet,mode=state(a)
            if packet is None or mode!="remote_reference_hold":continue
            bad=reasons(packet["message"],epoch+a,epoch,session)
            if not bad:continue
            union+=b-a;intervals+=1
            if "expired_ttl" in bad and "body_generation_mismatch" in bad:overlap+=b-a
            for reason in bad:duration_by_reason[reason]+=b-a
            invalid_handle.write(json.dumps({"case":folder,"policy":policy,"start_ns":epoch+a,"end_ns":epoch+b,
                "elapsed_start_ns":a,"elapsed_end_ns":b,"sequence":packet["message"]["sequence"],"reasons":bad})+"\n")
        ahead=[];pre_issue=0;online_expired=0;online_generation=0;unsupported=0
        for row in online:
            if row["policy"]!=policy or row["mode"]!="remote_reference_hold" or row["applied_sequence"] is None:continue
            packet=by_seq.get(row["applied_sequence"])
            if packet is None:unsupported+=1;continue
            tick=epoch+round(row["t_s"]*NS);m=packet["message"]
            if tick+step>m["expires_mono_ns"]:online_expired+=1
            if m["body_generation"]!=context(tick-epoch)["body"]:online_generation+=1
            if tick<m["issued_mono_ns"]:pre_issue+=1
            if tick<packet["mono_ns"]:
                detail={"case":folder,"policy":policy,"tick":row["tick"],"tick_ns":tick,
                    "elapsed_tick_s":row["t_s"],"sequence":m["sequence"],"issued_ns":m["issued_mono_ns"],
                    "receipt_ns":packet["mono_ns"],"before_receipt_ns":packet["mono_ns"]-tick,
                    "before_issued_ns":max(0,m["issued_mono_ns"]-tick)}
                ahead.append(detail);online_handle.write(json.dumps(detail)+"\n")
        trace_mismatches=[];causal_future_remote=[];trace_count=0
        for row in replay:
            if row["policy"]!=policy:continue
            trace_count+=1;t=round(row["t_s"]*NS)-1
            packet,mode=state(t);seq=packet["message"]["sequence"] if packet else -1
            if mode!=row["mode"] or seq!=row["latest_applied_seq"]:trace_mismatches.append({"t_s":row["t_s"],"expected_mode":mode,"recorded_mode":row["mode"],"expected_seq":seq,"recorded_seq":row["latest_applied_seq"]})
            if row["mode"]=="remote_reference_hold" and row["latest_applied_seq"]>=0:
                packet_by_seq=by_seq[row["latest_applied_seq"]]
                if packet_by_seq["mono_ns"]>epoch+t:causal_future_remote.append(row["t_s"])
        result["policies"][policy]={"accepted":len(accepted),"invalid_admissions":len(invalid_admissions),
            "admission_decision_mismatches":decision_mismatches,"continuous_invalid_ms_by_reason":{k:v/1e6 for k,v in duration_by_reason.items()},
            "continuous_invalid_union_ms":union/1e6,"ttl_generation_overlap_ms":overlap/1e6,
            "reconstructed_invalid_interval_count":intervals,"online_remote_before_receipt_ticks":len(ahead),
            "online_remote_before_emission_ticks":pre_issue,"max_online_receipt_anticipation_ms":max((r["before_receipt_ns"]/1e6 for r in ahead),default=0),
            "online_remote_expired_full_tick_count":online_expired,"online_wrong_generation_ticks":online_generation,
            "online_unknown_sequence_count":unsupported,"online_causality_examples":sorted(ahead,key=lambda r:r["before_receipt_ns"],reverse=True)[:3],
            "replay_samples_checked":trace_count,"replay_mode_sequence_mismatches":trace_mismatches,
            "replay_future_active_reference_samples":causal_future_remote}
    if not original:
        fresh=[r for r in rx if 7_850_000_000<=r["mono_ns"]-epoch<8*NS and r["decisions"]["strict_valid_on_use"]["accepted"]]
        last=fresh[-1]
        result["fresh_before_generation"]={"count":len(fresh),"last_receipt_record":last["record"],
            "sequence":last["message"]["sequence"],"arrival_s":(last["mono_ns"]-epoch)/NS,
            "issued_s":(last["message"]["issued_mono_ns"]-epoch)/NS,
            "expiry_s":(last["message"]["expires_mono_ns"]-epoch)/NS,
            "TTL_remaining_at_8s_ms":(last["message"]["expires_mono_ns"]-epoch-8*NS)/1e6}
        accepted_by_seq={r["message"]["sequence"]:r for r in rx if r["decisions"]["strict_valid_on_use"]["accepted"]}
        withdrawals=[]
        for event in receiver:
            if event["event"]=="strict_reference_withdrawn":
                r=accepted_by_seq.get(event["withdrawn_seq"])
                withdrawals.append({**event,"relative_expiry_s":(r["message"]["expires_mono_ns"]-epoch)/NS if r else None,
                    "early_TTL_withdrawal_ms":(r["message"]["expires_mono_ns"]-epoch-round(event["t_s"]*NS))/1e6 if r and event["reason"]=="expired_ttl_anticipated" else None})
        result["recorded_online_withdrawals"]=withdrawals
        result["v2_limits"]=["Online receiver drains arrivals then catches up past ticks; it does not check arrival/issued time against each simulated tick.",
            "Online TTL withdrawal uses a 5 ms lookahead; continuous replay uses exact expiry. They are distinct numerical controllers.",
            "Generation boundary 8.0 s coincides with tick grid; generalized mid-tick generation handling not exercised.",
            "Contract cache omits issued_mono_ns/schema/endpoints; those values remain in packet logs. Full-contract wording exceeds checks present.",
            "Published active-interval audit does not count before-receipt/before-issue use in online trajectory."]
    return result


def main():
    inputs=[p for folder in ("02_udp_x9_original","03_validade_ativa_corrigida") for p in (SOURCE/folder).iterdir() if p.is_file()]
    inputs += [SOURCE/"scripts/ensaio_validade_ativa_v2.py",SOURCE/"scripts/replay_and_audit_dir.py",SOURCE/"README_OPERADOR_X9_GEMINI_R009.md"]
    before={str(p.relative_to(ROOT)):sha(p) for p in inputs}
    with (HERE/"intervalos_invalidos_reconstruidos.jsonl").open("w") as invalid, (HERE/"ticks_online_antes_recepcao.jsonl").open("w") as online:
        cases={folder:inspect_case(folder,invalid,online) for folder in ("02_udp_x9_original","03_validade_ativa_corrigida")}
    unchanged=all(sha(ROOT/path)==value for path,value in before.items())
    report={"scope":"Independent read-only audit; no received script import/execution, no network/hardware, no new plant integration",
        "input_sha256":before,"inputs_unchanged":unchanged,"cases":cases,
        "comparison_R010":{"source":"GPT2031_R010/rede/nota_R010.md","R010_generation_switch_s":7.007,
            "peer_generation_switch_s":8.0,"R010_legacy_revalidates_generation":True,
            "peer_v2_legacy_replays_original_online_policy_without_generation_guard":True,
            "R010_has_no_online_plant":True,"not_identical_scenarios_or_comparators":True}}
    (HERE/"conclusoes_rede.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"inputs_unchanged":unchanged,"cases":{case:{"received":r["received"],"policies":{p:{k:v for k,v in d.items() if k in ['accepted','invalid_admissions','continuous_invalid_ms_by_reason','continuous_invalid_union_ms','ttl_generation_overlap_ms','online_remote_before_receipt_ticks','max_online_receipt_anticipation_ms','replay_samples_checked','replay_mode_sequence_mismatches']} for p,d in r['policies'].items()}} for case,r in cases.items()}},indent=2))


if __name__=="__main__":main()
