#!/usr/bin/env python3
"""Causal numerical replay. The UDP execution supplies receipts, never a plant."""
import argparse
import collections
import csv
import json
import math
from pathlib import Path
import statistics
from politica import CFG, NS, NAMES, Policy, context_at, desired, local_boundaries, phase

HERE=Path(__file__).resolve().parent


def read(path): return [json.loads(line) for line in path.read_text().splitlines()]


def joint_step(state,target,dt,elapsed_ns,mode):
    c=CFG["plant"]
    limit=c["emergency_torque_limit_Nm"] if mode=="emergency_fallback" else c["torque_limit_Nm"]
    torque=0.0 if mode=="authority_passive" else max(-limit,min(limit,c["kp_Nm_rad"]*(target-state[0])-c["kd_Nm_s_rad"]*state[1]))
    gust=.35 if 8_400_000_000 <= elapsed_ns < 9_200_000_000 else 0.0
    def derivative(x):
        return [x[1],(torque+gust-c["viscous_Nm_s_rad"]*x[1]-c["spring_Nm_rad"]*x[0])/c["inertia_kg_m2"]]
    a=derivative(state)
    b=derivative([state[i]+dt*a[i]/2 for i in range(2)])
    cc=derivative([state[i]+dt*b[i]/2 for i in range(2)])
    d=derivative([state[i]+dt*cc[i] for i in range(2)])
    new=[state[i]+dt*(a[i]+2*b[i]+2*cc[i]+d[i])/6 for i in range(2)]
    return new,torque,torque*(new[0]-state[0]),gust


def run(output):
    cfg=json.loads((output/"configuracao.json").read_text())
    if cfg["experiment"] != CFG: raise RuntimeError("Recorded configuration differs from executable policy source")
    epoch,session=cfg["epoch_ns"],cfg["session"]
    received=[r for r in read(output/"receiver.jsonl") if r["event"]=="received_and_evaluated"]
    received.sort(key=lambda r:(r["mono_ns"],r["record"]))
    end=epoch+CFG["duration_s"]*NS
    policies={n:Policy(n,session,epoch) for n in NAMES}
    states={n:[0.0,0.0] for n in NAMES}
    stats={n:{"mode_ns":collections.Counter(),"invalid_reason_ns":collections.Counter(),
              "active_ns":0,"invalid_active_ns":0,"positive_work_J":0.0,"negative_work_J":0.0} for n in NAMES}
    interval_acc={n:{"positive":0.0,"negative":0.0} for n in NAMES}
    samples,admissions,last_use=[],[],{}
    counts={"intervals":0,"admissions_replayed":0,"admission_equivalence_failures":0}
    points=sorted(set([epoch+round(x*NS) for a,b,_ in CFG["phases"] for x in (a,b)]
                      +local_boundaries(epoch)+[epoch+8_400_000_000,epoch+9_200_000_000]))
    schedule=[{"mono_ns":b,"elapsed_ns":b-epoch,"source":"predeclared_local_test_fixture",
               "context_at_boundary":context_at(b,epoch),"physical_reaction_latency_measured":False} for b in points]
    (output/"eventos_locais_planejados.json").write_text(json.dumps(schedule,indent=2)+"\n")
    generation_intervals={}
    def admission(r,handle):
        for n,p in policies.items():
            actual=p.admit(r["message"],r["mono_ns"])
            original=r["decisions"][n]
            agrees=all(actual[k]==original[k] for k in ("accepted","reasons")) and all(
                actual["cache"][k]==original["cache"][k] for k in ("cached_contract","accepted_arrival_ns","last_accepted_sequence"))
            record={"event":"admission_replayed","receipt_record":r["record"],"mono_ns":r["mono_ns"],
                    "policy":n,"message":r["message"],"decision":actual,"transport_admission_equivalent":agrees,
                    "retirement_is_a_use_state_only_in_replay":True,
                    "outside_plant_horizon":r["mono_ns"]>=end}
            handle.write(json.dumps(record,separators=(",",":"))+"\n")
            admissions.append(record)
            counts["admissions_replayed"]+=1
            counts["admission_equivalence_failures"]+=not agrees
    t,ei,next_sample=epoch,0,epoch+CFG["plant_step_ns"]
    with (output/"intervalos_controle.jsonl").open("x") as intervals, (output/"admissoes_replay.jsonl").open("x") as admission_log:
        while t<end:
            while ei<len(received) and received[ei]["mono_ns"]<=t:
                admission(received[ei],admission_log);ei+=1
            candidates=[next_sample,end]
            if ei<len(received): candidates.append(received[ei]["mono_ns"])
            candidates.extend(b for b in points if t<b<=next_sample)
            for p in policies.values(): candidates.extend(p.boundaries(t,next_sample))
            te=min(b for b in candidates if b>t)
            dt=(te-t)/NS
            for n,p in policies.items():
                plans=p.plan_interval(t,te)
                if len(plans)!=1: raise RuntimeError("Global splitter missed a policy boundary")
                use=plans[0]
                before=list(states[n])
                states[n],torque,work,gust=joint_step(before,use["target_rad"],dt,t-epoch,use["mode"])
                record={"policy":n,**use,"elapsed_start_ns":t-epoch,"elapsed_end_ns":te-epoch,
                        "duration_ns":te-t,"phase":phase(t-epoch),
                        "q_before_rad":before[0],"qd_before_rad_s":before[1],
                        "q_after_rad":states[n][0],"qd_after_rad_s":states[n][1],
                        "torque_Nm":torque,"work_J":work,"external_torque_Nm":gust,
                        "plant_is_simulated":True,"physical_confirmation":False,
                        "known_schedule_reaction_is_ideal_in_model":True}
                intervals.write(json.dumps(record,separators=(",",":"),allow_nan=False)+"\n")
                counts["intervals"]+=1
                st=stats[n];st["mode_ns"][use["mode"]]+=te-t
                if use["remote_contract_active"]:
                    st["active_ns"]+=te-t
                    if use["active_contract_violations"]:st["invalid_active_ns"]+=te-t
                    for reason in use["active_contract_violations"]:st["invalid_reason_ns"][reason]+=te-t
                st["positive_work_J"]+=max(0,work);st["negative_work_J"]+=min(0,work)
                interval_acc[n]["positive"]+=max(0,work);interval_acc[n]["negative"]+=min(0,work)
                last_use[n]=use|{"torque_Nm":torque}
                if t==epoch+CFG["generation_change_ns"]:generation_intervals[n]=record
            t=te
            if t==next_sample:
                for n in NAMES:
                    u=last_use[n]
                    samples.append({"policy":n,"sample_mono_ns":t,"t_s":(t-epoch)/NS,
                       "sample_semantics":"state at end; mode describes final subinterval ending here",
                       "q_rad":states[n][0],"qd_rad_s":states[n][1],"mode":u["mode"],
                       "target_rad":u["target_rad"],"desired_rad":desired(t-epoch-1),
                       "torque_Nm":u["torque_Nm"],"positive_work_J":interval_acc[n]["positive"],
                       "negative_work_J":interval_acc[n]["negative"],"phase":phase(t-epoch-1),
                       "plant_is_simulated":True,"physical_confirmation":False})
                    interval_acc[n]={"positive":0.0,"negative":0.0}
                next_sample+=CFG["plant_step_ns"]
        while ei<len(received):
            admission(received[ei],admission_log);ei+=1
    with (output/"planta_replay_causal.jsonl").open("x") as f:
        for row in samples:f.write(json.dumps(row,separators=(",",":"))+"\n")
    transport=json.loads((output/"resumo_transporte.json").read_text())
    summary={"status":"authoritative_causal_numerical_replay_of_one_real_UDP_run",
             "time_convention":"integer monotonic ns, half-open [start,end)",
             "network_run_repeated":False,"online_plant_was_executed":False,
             "physical_termination_latency_measured":False,"counts":counts,"policies":{}}
    for n in NAMES:
        ss=[r for r in samples if r["policy"]==n];st=stats[n]
        summary["policies"][n]={"admission":transport["policies"][n],
            "usage":{"remote_active_s":st["active_ns"]/NS,"invalid_remote_active_ns":st["invalid_active_ns"],
                     "invalid_remote_active_s":st["invalid_active_ns"]/NS,
                     "invalid_active_ns_by_reason":dict(st["invalid_reason_ns"]),
                     "mode_duration_s":{mode:duration/NS for mode,duration in st["mode_ns"].items()}},
            "numerical_plant":{"tracking_rmse_rad":math.sqrt(statistics.mean((r["q_rad"]-r["desired_rad"])**2 for r in ss)),
                 "positive_mechanical_work_J":st["positive_work_J"],"negative_mechanical_work_J":st["negative_work_J"],
                 "maximum_abs_angle_rad":max(abs(r["q_rad"]) for r in ss)}}
    boundary=epoch+CFG["generation_change_ns"]
    before=[r for r in received if r["mono_ns"]<boundary and r["decisions"][NAMES[2]]["accepted"]]
    witness=before[-1] if before else None
    covered=bool(witness and witness["message"]["expires_mono_ns"]>boundary and boundary-witness["mono_ns"]<=50_000_000)
    summary["fresh_command_before_generation_change"]={"covered_by_actual_receipt":covered,
        "boundary_ns":boundary,"receipt_record":witness["record"] if witness else None,
        "sequence":witness["message"]["sequence"] if witness else None,
        "receipt_before_boundary_ns":boundary-witness["mono_ns"] if witness else None,
        "ttl_remaining_at_boundary_ns":witness["message"]["expires_mono_ns"]-boundary if witness else None,
        "post_boundary_intervals":generation_intervals,
        "coverage_rule":"last strict-admitted receipt within 50 ms before boundary; original TTL still future",
        "replay_boundary_is_ideal_local_event_not_measured_hardware_reaction":True}
    summary["integrity"]={"all_replayed_admissions_match_transport":counts["admission_equivalence_failures"]==0,
        "three_complete_16s_timelines":all(sum(s["mode_ns"].values())==CFG["duration_s"]*NS for s in stats.values()),
        "strict_has_no_invalid_active_interval":stats[NAMES[2]]["invalid_active_ns"]==0,
        "same_actual_receipts_for_all_policies":counts["admissions_replayed"]==len(received)*len(NAMES),
        "receiver_has_no_online_plant":True}
    summary["limitations"]=["Ideal event-driven local invalidation in the numerical model, not measured OS/actuator stop latency.",
       "Shared host monotonic clock; cross-machine synchronization and authentication not exercised.",
       "Own schema-valid messages; malformed-packet security parsing outside this harness.",
       "Mechanical work is not electrical energy, battery autonomy or model inference energy.",
       "The local test schedule is not the deployed Zero_Core.",
       "A body can retain numerical velocity after a command is invalidated; this is distinct from active use of that command."]
    (output/"resumo_replay_causal.json").write_text(json.dumps(summary,indent=2)+"\n")
    with (output/"comparacao_por_fase.csv").open("x",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=["phase","policy","tracking_rmse_rad","positive_mechanical_work_J","negative_mechanical_work_J"])
        writer.writeheader()
        for _,_,ph in CFG["phases"]:
            for n in NAMES:
                ss=[r for r in samples if r["policy"]==n and r["phase"]==ph]
                writer.writerow({"phase":ph,"policy":n,"tracking_rmse_rad":math.sqrt(statistics.mean((r["q_rad"]-r["desired_rad"])**2 for r in ss)),
                    "positive_mechanical_work_J":sum(r["positive_work_J"] for r in ss),"negative_mechanical_work_J":sum(r["negative_work_J"] for r in ss)})
    if not all(summary["integrity"].values()):raise RuntimeError(summary["integrity"])
    print(json.dumps({"integrity":summary["integrity"],"policies":summary["policies"],
                      "generation_case_exercised":covered},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path,default=HERE/"execucao_01")
    run(parser.parse_args().output.resolve())
