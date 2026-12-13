#!/usr/bin/env python3
"""Finite R011 serial logical-reservation experiment; all power is assumed.

Pure numerical scheduling; no inference, networking, subprocesses or hardware.
Each reserved/borrowed service interval is emitted for independent auditing.
"""
import csv
import hashlib
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "entrada_r010"
SOURCE = json.loads((INPUT / "configuracao.json").read_text())
DT = SOURCE["dt_s"]
SECONDS = SOURCE["seconds_per_scenario"]
MODES = SOURCE["modes"]
PHASES = SOURCE["phases"]
POLICIES = ["SINGLE_EDF", "SPLIT_FIXED", "SINGLE_RESERVED_BORROW"]
LOADS = [1.0, 1.25, 1.5, 2.0]
RATE = 500.0
QUOTA = {"brain": 1.8, "cerebellum": 0.7}
EPS = 1e-9


def dump(name, value):
    (ROOT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def read_csv(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(name, rows):
    with (ROOT / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run_scenario(policy, load):
    jobs, steps, segments = [], [], []
    next_release = {"brain": 0.0, "cerebellum": 0.0}
    last_mode, job_id = None, 0
    cpu_start, wall_start = time.process_time_ns(), time.perf_counter_ns()

    def pending_units(role):
        return sum(j["remaining"] for j in jobs if j["status"] == "pending" and j["role"] == role)

    def serve(role, capacity, rate, start, resource, service_class, tick, mode, donor=None):
        """Consume actual service only. Sequential callers share one time cursor."""
        used = 0.0
        while capacity - used > 1e-10:
            pending = [j for j in jobs if j["status"] == "pending" and (role is None or j["role"] == role)]
            job = min(pending, key=lambda j: (j["deadline_s"], j["id"]), default=None)
            if job is None:
                break
            amount = min(job["remaining"], capacity - used)
            start_s = start + used / rate
            used += amount
            end_s = start + used / rate
            if job["start_s"] is None:
                job["start_s"] = start_s
            job["remaining"] -= amount
            segments.append({"policy": policy, "load_multiplier": load, "tick_id": tick,
                             "mode": mode, "resource_id": resource, "service_class": service_class,
                             "role": job["role"], "job_id": job["id"],
                             "start_s": start_s, "end_s": end_s, "service_units": amount,
                             "capacity_rate_units_s": rate, "quota_donor_role": donor})
            if job["remaining"] < 1e-9:
                job.update(status="complete", end_s=end_s, late=end_s > job["deadline_s"] + EPS)
        return used, start + used / rate

    for tick in range(round(SECONDS / DT)):
        t = tick * DT
        mode = next(m for a, b, m in PHASES if a <= t < b)
        spec = MODES[mode]
        if mode != last_mode:
            for job in jobs:
                if job["status"] == "pending":
                    job.update(status="cancelled_mode_change", end_s=t, cancel_s=t,
                               cancel_reason=f"mode_change:{last_mode}->{mode}")
            next_release = {"brain": t, "cerebellum": t}
            last_mode = mode
        for role, suffix in [("brain", "b"), ("cerebellum", "c")]:
            if t + 1e-10 >= next_release[role]:
                job_id += 1
                period, work = spec["period_" + suffix], spec["work_" + suffix] * load
                jobs.append({"policy": policy, "load_multiplier": load, "id": job_id,
                             "mode": mode, "role": role, "release_s": t, "deadline_s": t + period,
                             "work_units": work, "remaining": work, "status": "pending",
                             "start_s": None, "end_s": None, "late": False,
                             "cancel_s": None, "cancel_reason": None})
                next_release[role] += period
        before_b, before_c = pending_units("brain"), pending_units("cerebellum")
        start_index = len(segments)
        reserved_b = reserved_c = unused_b = unused_c = None
        before_borrow_b = before_borrow_c = borrowed_b = borrowed_c = None
        borrow_start = serial_end = None
        if policy == "SINGLE_EDF":
            _, serial_end = serve(None, RATE * DT, RATE, t, "single", "shared_edf", tick, mode)
        elif policy == "SPLIT_FIXED":
            serve("brain", 360.0 * DT, 360.0, t, "brain_lane", "split_lane", tick, mode)
            serve("cerebellum", 140.0 * DT, 140.0, t, "cerebellum_lane", "split_lane", tick, mode)
        else:
            # One processor, one cursor. Quotas are work allowances, not parallel processors.
            reserved_c, cursor = serve("cerebellum", QUOTA["cerebellum"], RATE, t,
                                        "single", "reserved_fast", tick, mode)
            reserved_b, cursor = serve("brain", QUOTA["brain"], RATE, cursor,
                                        "single", "reserved_brain", tick, mode)
            unused_b, unused_c = QUOTA["brain"] - reserved_b, QUOTA["cerebellum"] - reserved_c
            before_borrow_b, before_borrow_c = pending_units("brain"), pending_units("cerebellum")
            borrowed_b = borrowed_c = 0.0
            borrow_start = cursor
            if before_borrow_b > EPS and before_borrow_c <= EPS and unused_c > EPS:
                borrowed_b, cursor = serve("brain", unused_c, RATE, cursor, "single",
                                            "borrow_idle", tick, mode, donor="cerebellum")
            elif before_borrow_c > EPS and before_borrow_b <= EPS and unused_b > EPS:
                borrowed_c, cursor = serve("cerebellum", unused_b, RATE, cursor, "single",
                                            "borrow_idle", tick, mode, donor="brain")
            serial_end = cursor
        tick_segments = segments[start_index:]
        served = sum(s["service_units"] for s in tick_segments)
        steps.append({"policy": policy, "load_multiplier": load, "tick_id": tick,
                      "time_s": t, "tick_end_s": t + DT, "mode": mode,
                      "resource_count": 2 if policy == "SPLIT_FIXED" else 1,
                      "available_work_units": RATE * DT, "supplied_work_units": served,
                      "unused_capacity_work_units": max(0.0, RATE * DT - served),
                      "total_compute_assumed_w": 25.0, "compute_assumed_wh": 25.0 * DT / 3600,
                      "brain_pending_before_units": before_b, "fast_pending_before_units": before_c,
                      "brain_quota_units": QUOTA["brain"] if policy == "SINGLE_RESERVED_BORROW" else None,
                      "fast_quota_units": QUOTA["cerebellum"] if policy == "SINGLE_RESERVED_BORROW" else None,
                      "brain_reserved_served_units": reserved_b, "fast_reserved_served_units": reserved_c,
                      "brain_quota_unused_units": unused_b, "fast_quota_unused_units": unused_c,
                      "brain_pending_before_borrow_units": before_borrow_b,
                      "fast_pending_before_borrow_units": before_borrow_c,
                      "brain_borrowed_from_fast_units": borrowed_b,
                      "fast_borrowed_from_brain_units": borrowed_c,
                      "borrow_stage_start_s": borrow_start, "serial_busy_end_s": serial_end,
                      "credit_carried_to_next_tick": 0.0,
                      "brain_pending_end_units": pending_units("brain"),
                      "fast_pending_end_units": pending_units("cerebellum"),
                      "pending": sum(j["status"] == "pending" for j in jobs),
                      "exploration_enabled": mode == "explore", "policy_promotion_enabled": mode == "explore"})
    for job in jobs:
        if job["status"] == "pending":
            job["status"] = "pending_end"
            job["late"] = SECONDS > job["deadline_s"] + EPS
        job["latency_s"] = None if job["end_s"] is None else job["end_s"] - job["release_s"]
        job["completed_work_units"] = job["work_units"] - job["remaining"]
        close = job["end_s"] if job["end_s"] is not None else SECONDS
        job["deadline_due_at_close"] = job["deadline_s"] <= close + EPS
        job["already_late_at_close"] = job["deadline_s"] < close - EPS
        job["deadline_missed"] = not (job["status"] == "complete" and not job["late"])
    timing = {"policy": policy, "load_multiplier": load,
              "cpu_time_ns_measured": time.process_time_ns() - cpu_start,
              "wall_time_ns_measured": time.perf_counter_ns() - wall_start,
              "scope": "Python scheduling and segment logging loop; not inference latency or energy measurement"}
    return jobs, steps, segments, timing


def summarize(jobs, steps, policy, load, mode=None, role=None):
    js = [j for j in jobs if (mode is None or j["mode"] == mode) and (role is None or j["role"] == role)]
    ss = [s for s in steps if mode is None or s["mode"] == mode]
    return {"policy": policy, "load_multiplier": load, "mode": mode or "ALL", "role": role or "ALL",
            "jobs_released": len(js), "jobs_completed": sum(j["status"] == "complete" for j in js),
            "on_time": sum(not j["deadline_missed"] for j in js),
            "late_completed": sum(j["status"] == "complete" and j["late"] for j in js),
            "cancelled": sum(j["status"] == "cancelled_mode_change" for j in js),
            "pending_end": sum(j["status"] == "pending_end" for j in js),
            "cancelled_deadline_due": sum(j["status"] == "cancelled_mode_change" and j["deadline_due_at_close"] for j in js),
            "cancelled_already_late": sum(j["status"] == "cancelled_mode_change" and j["already_late_at_close"] for j in js),
            "pending_deadline_due": sum(j["status"] == "pending_end" and j["deadline_due_at_close"] for j in js),
            "pending_already_late": sum(j["status"] == "pending_end" and j["already_late_at_close"] for j in js),
            "missed_deadlines_including_unfinished": sum(j["deadline_missed"] for j in js),
            "total_requested_work_units": sum(j["work_units"] for j in js),
            "total_served_work_units": sum(j["completed_work_units"] for j in js),
            "compute_assumed_wh": sum(s["compute_assumed_wh"] for s in ss) if role is None else None,
            "energy_role_note": "role attribution not inferred for shared processor" if role else "full assumed compute budget"}


def verify_baselines(jobs, steps):
    old_jobs = [j for j in read_csv(INPUT / "tarefas_completas.csv") if j["policy"] in ("SINGLE_EDF", "SPLIT_FIXED")]
    new_jobs = {(j["policy"], j["load_multiplier"], j["id"]): j for j in jobs}
    mismatches = []
    for old in old_jobs:
        key = old["policy"], float(old["load_multiplier"]), int(old["id"])
        new = new_jobs[key]
        for field in ["mode", "role", "status"]:
            if new[field] != old[field]:
                mismatches.append([*key, field])
        for field in ["release_s", "deadline_s", "work_units", "remaining", "start_s", "end_s", "latency_s", "completed_work_units"]:
            a, b = new[field], None if old[field] == "" else float(old[field])
            if (a is None) != (b is None) or (a is not None and abs(a - b) > EPS):
                mismatches.append([*key, field])
        for field in ["late", "deadline_missed", "deadline_due_at_close", "already_late_at_close"]:
            if new[field] != (old[field] == "True"):
                mismatches.append([*key, field])
    old_steps = [s for s in read_csv(INPUT / "passos_completos.csv") if s["policy"] in ("SINGLE_EDF", "SPLIT_FIXED")]
    new_steps = {(s["policy"], s["load_multiplier"], s["tick_id"]): s for s in steps}
    for old in old_steps:
        key = old["policy"], float(old["load_multiplier"]), int(old["tick"])
        new = new_steps[key]
        for field in ["total_compute_assumed_w", "compute_assumed_wh", "available_work_units", "supplied_work_units", "unused_capacity_work_units", "pending"]:
            if abs(new[field] - float(old[field])) > EPS:
                mismatches.append([*key, field])
    return {"job_rows_compared": len(old_jobs), "step_rows_compared": len(old_steps),
            "mismatch_count": len(mismatches), "mismatches": mismatches}


def main():
    jobs, steps, segments, timings = [], [], [], []
    scenarios, modes, roles = [], [], []
    for load in LOADS:
        for policy in POLICIES:
            js, ss, gs, timing = run_scenario(policy, load)
            jobs.extend(js); steps.extend(ss); segments.extend(gs); timings.append(timing)
            scenarios.append(summarize(js, ss, policy, load))
            for mode in MODES:
                modes.append(summarize(js, ss, policy, load, mode))
                for role in ["brain", "cerebellum"]:
                    roles.append(summarize(js, ss, policy, load, mode, role))
    baseline = verify_baselines(jobs, steps)
    manifest = json.loads((INPUT / "manifesto_origem.json").read_text())
    integrity = []
    for record in manifest["files"]:
        original = Path(record["source"])
        integrity.append({"name": record["name"],
                          "snapshot_hash_ok": hashlib.sha256((INPUT / record["name"]).read_bytes()).hexdigest() == record["sha256"],
                          "original_hash_ok": hashlib.sha256(original.read_bytes()).hexdigest() == record["sha256"] if original.exists() else None})
    job_lookup = {(j["policy"], j["load_multiplier"], j["id"]): j for j in jobs}
    segment_sums, tracks = {}, {}
    for s in segments:
        key = s["policy"], s["load_multiplier"], s["job_id"]
        segment_sums[key] = segment_sums.get(key, 0.0) + s["service_units"]
        tracks.setdefault((s["policy"], s["load_multiplier"], s["resource_id"]), []).append(s)
    no_overlap = True
    for track in tracks.values():
        ordered = sorted(track, key=lambda s: (s["start_s"], s["end_s"]))
        no_overlap &= all(a["end_s"] <= b["start_s"] + EPS for a, b in zip(ordered, ordered[1:]))
    reserved = [s for s in steps if s["policy"] == "SINGLE_RESERVED_BORROW"]
    checks = {
        "R010_baseline_rows_match": baseline["mismatch_count"] == 0,
        "R010_source_and_snapshot_unchanged": all(x["snapshot_hash_ok"] and x["original_hash_ok"] is not False for x in integrity),
        "no_segment_overlap_within_resource": no_overlap,
        "segment_time_matches_service_rate": all(abs((s["end_s"] - s["start_s"]) * s["capacity_rate_units_s"] - s["service_units"]) < 1e-8 for s in segments),
        "segments_within_tick_and_after_arrival": all(s["tick_id"] * DT - EPS <= s["start_s"] <= s["end_s"] <= (s["tick_id"] + 1) * DT + EPS and s["start_s"] >= job_lookup[s["policy"], s["load_multiplier"], s["job_id"]]["release_s"] - EPS for s in segments),
        "segment_and_job_work_conserved": all(abs(segment_sums.get((j["policy"], j["load_multiplier"], j["id"]), 0.0) + j["remaining"] - j["work_units"]) < 1e-8 for j in jobs),
        "per_tick_total_capacity_not_exceeded": all(0 <= s["supplied_work_units"] <= 2.5 + EPS for s in steps),
        "reserved_quotas_not_exceeded": all(s["brain_reserved_served_units"] <= 1.8 + EPS and s["fast_reserved_served_units"] <= .7 + EPS for s in reserved),
        "borrow_only_from_idle_owner": all((s["brain_borrowed_from_fast_units"] <= EPS or s["fast_pending_before_borrow_units"] <= EPS) and (s["fast_borrowed_from_brain_units"] <= EPS or s["brain_pending_before_borrow_units"] <= EPS) for s in reserved),
        "borrow_not_more_than_unused_quota": all(s["brain_borrowed_from_fast_units"] <= s["fast_quota_unused_units"] + EPS and s["fast_borrowed_from_brain_units"] <= s["brain_quota_unused_units"] + EPS for s in reserved),
        "reserved_single_resource_rate_500": all(s["resource_id"] == "single" and s["capacity_rate_units_s"] == 500 for s in segments if s["policy"] == "SINGLE_RESERVED_BORROW"),
        "no_credit_carried": all(s["credit_carried_to_next_tick"] == 0 for s in steps),
        "cancelled_and_pending_counted_as_misses": all(s["jobs_released"] == s["on_time"] + s["late_completed"] + s["cancelled"] + s["pending_end"] for s in scenarios),
        "emergency_exploration_and_promotion_off": all(not s["exploration_enabled"] and not s["policy_promotion_enabled"] for s in steps if s["mode"] == "emergency"),
        "same_assumed_energy_all_cases": all(abs(s["compute_assumed_wh"] - 25 * SECONDS / 3600) < 1e-10 for s in scenarios),
    }
    assert all(checks.values()), checks
    write_csv("tarefas_completas.csv", jobs); write_csv("passos_completos.csv", steps)
    write_csv("segmentos_completos.csv", segments); write_csv("tempos_executor.csv", timings)
    write_csv("resumo_cenarios.csv", scenarios); write_csv("resumo_modos.csv", modes); write_csv("resumo_papeis.csv", roles)
    dump("configuracao.json", {"schema": "GPT2031.R011.reserva.v1", "source_release_commit": manifest["release_commit"],
         "policies": POLICIES, "loads": LOADS, "seconds_per_scenario": SECONDS, "dt_s": DT,
         "modes": MODES, "phases": PHASES, "total_assumed_power_w": 25,
         "single_capacity_units_s": RATE, "quota_per_tick_units": QUOTA,
         "allocation": "serial fast quota then brain quota then eligible idle-quota borrowing; no intertick credit",
         "deadline_policy": "EDF within queues; retain overdue tasks; cancel unfinished tasks only on mode transition; no admission control",
         "physical_limits": "No real-time guarantee, CBS/SCHED_DEADLINE claim, measured energy, hardware isolation, inference or network experiment.",
         "sources": "Frozen R010 code, note, configuration and full raw/summary CSV in entrada_r010."})
    dump("resultado.json", {"schema": "GPT2031.R011.reserva.v1", "scenarios": len(scenarios),
         "steps": len(steps), "jobs": len(jobs), "segments": len(segments),
         "checks": checks, "baseline_comparison": baseline, "source_integrity": integrity,
         "scenario_summary": scenarios, "cpu_loop_total_ns_measured": sum(t["cpu_time_ns_measured"] for t in timings),
         "cpu_timing_is_device_energy": False, "real_inference_executed": False})
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2))
    colors = {"SINGLE_EDF": "tab:orange", "SPLIT_FIXED": "tab:green", "SINGLE_RESERVED_BORROW": "tab:blue"}
    markers = {"SINGLE_EDF": "o", "SPLIT_FIXED": "s", "SINGLE_RESERVED_BORROW": "^"}
    for axis, role, total, title in [(axes[0], "cerebellum", 300, "Exploração: função rápida"),
                                      (axes[1], "brain", 30, "Exploração: planejamento")]:
        for policy in POLICIES:
            rows = [r for r in roles if r["policy"] == policy and r["mode"] == "explore" and r["role"] == role]
            axis.plot(LOADS, [r["on_time"] for r in rows], marker=markers[policy], color=colors[policy], label=policy)
        axis.set_xticks(LOADS, ["1×", "1,25×", "1,5×", "2×"])
        axis.set_ylim(-total * .04, total * 1.08)
        axis.set_xlabel("Multiplicador de trabalho; 25 W assumidos em todos")
        axis.set_ylabel(f"Tarefas concluídas no prazo / {total}")
        axis.set_title(title); axis.grid(alpha=.3); axis.legend(fontsize=7)
    fig.suptitle("R011 — reserva lógica serial; simulação sem potência medida")
    fig.tight_layout(); fig.savefig(ROOT / "comparacao_reserva.png", dpi=160)
    fig.savefig(ROOT / "comparacao_reserva.svg"); plt.close(fig)
    print(json.dumps({"scenarios": len(scenarios), "jobs": len(jobs), "segments": len(segments),
                      "checks": checks, "summary": scenarios}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
