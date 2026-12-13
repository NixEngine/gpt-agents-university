#!/usr/bin/env python3
"""R010: finite synthetic margin test, with equal mode-fixed dynamic budgets.

No model inference, hardware power measurements, network or subprocesses.
R009 inputs are copied read-only into entrada_r009; published R009 is untouched.
"""
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import time

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "entrada_r009"
POLICIES = ["SINGLE_FIFO", "SINGLE_EDF", "SPLIT_FIXED", "SPLIT_DYNAMIC", "SINGLE_EDF_DYNAMIC"]
LOADS = [1.0, 1.25, 1.5]
SOURCE = json.loads((INPUT / "configuracao_dual.json").read_text())
MODES = SOURCE["mode_assumptions"]
PHASES = SOURCE["phases"]
DT = SOURCE["dt_s"]
SECONDS = SOURCE["seconds"]
RATE = SOURCE["synthetic_work_units_per_s_per_assumed_w"]


def read_csv(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(name, rows):
    with (ROOT / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def dump(name, data):
    (ROOT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


reference_steps = read_csv(INPUT / "escalonamento_passos_completos.csv")
reference_jobs = read_csv(INPUT / "escalonamento_jobs_completos.csv")
reference_summary = read_csv(INPUT / "escalonamento_resumo.csv")
dynamic_trace = {int(row["tick"]): (float(row["brain_assumed_w"]), float(row["cerebellum_assumed_w"]))
                 for row in reference_steps if row["policy"] == "SPLIT_DYNAMIC"}


def run_scenario(policy, load):
    """A job receives the same work/deadline across policies at a given load."""
    jobs, steps = [], []
    next_release = {"brain": 0.0, "cerebellum": 0.0}
    last_mode, current, job_id = None, None, 0
    cpu_start, wall_start = time.process_time_ns(), time.perf_counter_ns()
    for tick in range(round(SECONDS / DT)):
        t = tick * DT
        mode = next(name for start, end, name in PHASES if start <= t < end)
        spec = MODES[mode]
        if mode != last_mode:
            for job in jobs:
                if job["status"] == "pending":
                    job.update(status="cancelled_mode_change", end_s=t)
            current = None
            next_release = {"brain": t, "cerebellum": t}
            last_mode = mode
        for role, suffix in [("brain", "b"), ("cerebellum", "c")]:
            if t + 1e-10 >= next_release[role]:
                job_id += 1
                period = spec["period_" + suffix]
                work = spec["work_" + suffix] * load
                jobs.append({"policy": policy, "load_multiplier": load, "id": job_id,
                             "mode": mode, "role": role, "release_s": t,
                             "deadline_s": t + period, "work_units": work,
                             "remaining": work, "status": "pending", "start_s": None,
                             "end_s": None, "late": False})
                next_release[role] += period
        pb, pc = dynamic_trace[tick]
        if policy == "SPLIT_FIXED":
            lanes = [("brain", 18.0), ("cerebellum", 7.0)]
        elif policy == "SPLIT_DYNAMIC":
            lanes = [("brain", pb), ("cerebellum", pc)]
        elif policy == "SINGLE_EDF_DYNAMIC":
            lanes = [(None, pb + pc)]
        else:
            lanes = [(None, 25.0)]
        available = sum(power * RATE * DT for _, power in lanes)
        supplied_total = 0.0
        for role, power in lanes:
            capacity, used = power * RATE * DT, 0.0
            while capacity > 1e-10:
                pending = [job for job in jobs if job["status"] == "pending"
                           and (role is None or job["role"] == role)]
                if policy == "SINGLE_FIFO":
                    if current is None or current["status"] != "pending":
                        current = min(pending, key=lambda job: job["id"], default=None)
                    job = current
                else:
                    job = min(pending, key=lambda job: (job["deadline_s"], job["id"]), default=None)
                if job is None:
                    break
                if job["start_s"] is None:
                    job["start_s"] = t + used / (power * RATE)
                supplied = min(job["remaining"], capacity)
                job["remaining"] -= supplied
                capacity -= supplied
                used += supplied
                supplied_total += supplied
                if job["remaining"] < 1e-9:
                    end = t + used / (power * RATE)
                    job.update(status="complete", end_s=end,
                               late=end > job["deadline_s"] + 1e-9)
        shared = policy.startswith("SINGLE")
        power_total = sum(power for _, power in lanes)
        steps.append({"policy": policy, "load_multiplier": load, "tick": tick,
                      "time_s": t, "mode": mode, "shared_pool_assumed_w": power_total if shared else None,
                      "brain_lane_assumed_w": None if shared else lanes[0][1],
                      "cerebellum_lane_assumed_w": None if shared else lanes[1][1],
                      "total_compute_assumed_w": power_total,
                      "compute_assumed_wh": power_total * DT / 3600,
                      "aux_assumed_w_unchanged": spec["aux"],
                      "sensor_radio_network_w_unchanged": spec["sensors_radio_network"],
                      "available_work_units": available, "supplied_work_units": supplied_total,
                      "unused_capacity_work_units": max(0.0, available - supplied_total),
                      "pending": sum(job["status"] == "pending" for job in jobs),
                      "exploration_enabled": mode == "explore",
                      "policy_promotion_enabled": mode == "explore"})
    for job in jobs:
        if job["status"] == "pending":
            job["status"] = "pending_end"
            job["late"] = SECONDS > job["deadline_s"] + 1e-9
        job["latency_s"] = None if job["end_s"] is None else job["end_s"] - job["release_s"]
        job["completed_work_units"] = job["work_units"] - job["remaining"]
        close_time = job["end_s"] if job["end_s"] is not None else SECONDS
        job["deadline_due_at_close"] = job["deadline_s"] <= close_time + 1e-9
        job["already_late_at_close"] = job["deadline_s"] < close_time - 1e-9
        # Include canceled/pending jobs; counting only late completions would hide overload.
        job["deadline_missed"] = not (job["status"] == "complete" and not job["late"])
    timing = {"policy": policy, "load_multiplier": load,
              "cpu_time_ns_measured": time.process_time_ns() - cpu_start,
              "wall_time_ns_measured": time.perf_counter_ns() - wall_start,
              "scope": "Python synthetic scheduler loop only; excludes CSV/figure writing; not device energy or inference latency"}
    return jobs, steps, timing


def summarize(jobs, steps, policy, load, mode=None, role=None):
    selected = [job for job in jobs if (mode is None or job["mode"] == mode)
                and (role is None or job["role"] == role)]
    selected_steps = [step for step in steps if mode is None or step["mode"] == mode]
    latencies = [job["latency_s"] for job in selected if job["status"] == "complete"]
    return {"policy": policy, "load_multiplier": load, "mode": mode or "ALL", "role": role or "ALL",
            "jobs_released": len(selected), "jobs_completed": sum(job["status"] == "complete" for job in selected),
            "on_time": sum(not job["deadline_missed"] for job in selected),
            "late_completed": sum(job["status"] == "complete" and job["late"] for job in selected),
            "cancelled": sum(job["status"] == "cancelled_mode_change" for job in selected),
            "pending_end": sum(job["status"] == "pending_end" for job in selected),
            "cancelled_deadline_due": sum(job["status"] == "cancelled_mode_change" and job["deadline_due_at_close"] for job in selected),
            "cancelled_already_late": sum(job["status"] == "cancelled_mode_change" and job["already_late_at_close"] for job in selected),
            "pending_deadline_due": sum(job["status"] == "pending_end" and job["deadline_due_at_close"] for job in selected),
            "pending_already_late": sum(job["status"] == "pending_end" and job["already_late_at_close"] for job in selected),
            "missed_deadlines_including_unfinished": sum(job["deadline_missed"] for job in selected),
            "missed_deadlines_percent": 100 * sum(job["deadline_missed"] for job in selected) / len(selected),
            "maximum_completed_latency_s": max(latencies) if latencies else None,
            "total_requested_work_units": sum(job["work_units"] for job in selected),
            "total_served_work_units": sum(job["completed_work_units"] for job in selected),
            "compute_assumed_wh": sum(step["compute_assumed_wh"] for step in selected_steps) if role is None else None,
            "power_role_note": "shared/pool energy not attributed to individual roles" if role else "full compute budget"}


def baseline_check(jobs, steps, mode_summaries):
    candidate = {(job["policy"], job["id"]): job for job in jobs
                 if job["load_multiplier"] == 1 and job["policy"] != "SINGLE_EDF_DYNAMIC"}
    errors = []
    for old in reference_jobs:
        new = candidate[old["policy"], int(old["id"])]
        for key in ["mode", "role", "status"]:
            if new[key] != old[key]:
                errors.append((old["policy"], old["id"], key))
        for key in ["release_s", "deadline_s", "work_units", "remaining", "start_s", "end_s", "latency_s"]:
            left, right = new[key], None if old[key] == "" else float(old[key])
            if (left is None) != (right is None) or (left is not None and abs(left - right) > 1e-9):
                errors.append((old["policy"], old["id"], key))
        if new["late"] != (old["late"] == "True"):
            errors.append((old["policy"], old["id"], "late"))
    for old in reference_summary:
        new = next(row for row in mode_summaries if row["policy"] == old["policy"]
                   and row["load_multiplier"] == 1 and row["mode"] == old["mode"])
        if abs(new["compute_assumed_wh"] - float(old["computation_assumed_wh"])) > 1e-12:
            errors.append((old["policy"], old["mode"], "energy"))
    return {"jobs_compared": len(reference_jobs), "mode_energy_rows_compared": len(reference_summary),
            "mismatch_count": len(errors), "mismatches": errors}


def main():
    jobs, steps, timings, total_rows, mode_rows, role_rows = [], [], [], [], [], []
    for load in LOADS:
        for policy in POLICIES:
            j, s, timing = run_scenario(policy, load)
            jobs.extend(j); steps.extend(s); timings.append(timing)
            total_rows.append(summarize(j, s, policy, load))
            for mode in MODES:
                mode_rows.append(summarize(j, s, policy, load, mode=mode))
                for role in ["brain", "cerebellum"]:
                    role_rows.append(summarize(j, s, policy, load, mode=mode, role=role))
    baseline = baseline_check(jobs, steps, mode_rows)
    budget_pairs = {}
    for row in steps:
        if row["policy"] in ("SPLIT_DYNAMIC", "SINGLE_EDF_DYNAMIC"):
            budget_pairs.setdefault((row["load_multiplier"], row["tick"]), []).append(row["total_compute_assumed_w"])
    source_integrity = []
    for item in json.loads((INPUT / "manifesto_origem.json").read_text()):
        copied_ok = hashlib.sha256((INPUT / item["name"]).read_bytes()).hexdigest() == item["sha256"]
        original = Path(item["source"])
        original_ok = hashlib.sha256(original.read_bytes()).hexdigest() == item["sha256"] if original.exists() else None
        source_integrity.append({"name": item["name"], "copy_hash_matches": copied_ok,
                                 "original_present_and_unchanged": original_ok})
    checks = {
        "four_R009_baselines_exact_at_1x": baseline["mismatch_count"] == 0,
        "equal_dynamic_total_budget_every_tick": all(len(v) == 2 and abs(v[0] - v[1]) < 1e-12 for v in budget_pairs.values()),
        "same_job_arrivals_work_deadlines_across_policies": all(len({tuple((j["id"], j["release_s"], j["deadline_s"], j["work_units"], j["role"])
                     for j in jobs if j["load_multiplier"] == load and j["policy"] == policy) for policy in POLICIES}) == 1 for load in LOADS),
        "capacity_not_exceeded": all(-1e-9 <= row["supplied_work_units"] <= row["available_work_units"] + 1e-9 for row in steps),
        "job_work_conserved": all(abs(row["work_units"] - row["completed_work_units"] - row["remaining"]) < 1e-9 for row in jobs),
        "energy_sum_consistent": all(abs(row["compute_assumed_wh"] - sum(s["total_compute_assumed_w"] * DT / 3600 for s in steps
                          if s["policy"] == row["policy"] and s["load_multiplier"] == row["load_multiplier"])) < 1e-12 for row in total_rows),
        "unfinished_jobs_count_as_deadline_misses": all(row["jobs_released"] == row["on_time"] + row["missed_deadlines_including_unfinished"] for row in total_rows),
        "emergency_exploration_and_promotion_off": all(not s["exploration_enabled"] and not s["policy_promotion_enabled"] for s in steps if s["mode"] == "emergency"),
        "reference_snapshot_matches_and_existing_originals_unchanged": all(x["copy_hash_matches"] and x["original_present_and_unchanged"] is not False for x in source_integrity),
    }
    assert all(checks.values()), checks
    write_csv("passos_completos.csv", steps)
    write_csv("tarefas_completas.csv", jobs)
    write_csv("resumo_cenarios.csv", total_rows)
    write_csv("resumo_modos.csv", mode_rows)
    write_csv("resumo_papeis.csv", role_rows)
    write_csv("tempos_executor.csv", timings)
    dump("configuracao.json", {"schema": "GPT2031.R010.dual.v1", "date": "2026-12-13",
        "dt_s": DT, "seconds_per_scenario": SECONDS, "policies": POLICIES, "loads": LOADS,
        "linear_synthetic_work_units_per_s_per_assumed_w": RATE, "modes": MODES, "phases": PHASES,
        "dynamic_budget_source": "R009 trace frozen by mode; no reaction to overloaded queues in R010",
        "dynamic_budget_mean_w": {m: statistics.mean(sum(dynamic_trace[int(r["tick"])]) for r in reference_steps if r["policy"] == "SPLIT_DYNAMIC" and r["mode"] == m) for m in MODES},
        "limits_w": {"fixed_shared_pool": 25, "fixed_brain_lane": 18, "fixed_cerebellum_lane": 7,
                     "dynamic_shared_pool_max_in_trace": max(sum(v) for v in dynamic_trace.values())},
        "deadline_definition": "Job must complete by its relative deadline. Canceled mode-change and pending-at-end jobs count as missed.",
        "control_semantics": "Shared EDF is preemptible at tick boundaries; split lanes have separate fixed-by-mode budgets, no work stealing.",
        "physical_claims": "All work/power curves hypothetical. No DVFS, inference, IPC, cache, real-time OS, hardware power or thermal measurement.",
        "scope": "Compute budget only; no new thermal/autonomy grid; no mass/locomotion model."})
    result = {"schema": "GPT2031.R010.dual.v1", "scenarios": len(total_rows), "virtual_seconds_each": SECONDS,
        "steps": len(steps), "jobs": len(jobs), "baseline": baseline, "checks": checks,
        "source_integrity": source_integrity, "scenario_summary": total_rows,
        "timing_scope": "Measured CPU/wall time of local Python loop, not physical energy or inference latency.",
        "cpu_loop_total_ns_measured": sum(t["cpu_time_ns_measured"] for t in timings),
        "real_hardware_power_measured": False, "LLM_executed": False}
    dump("resultado.json", result)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
    markers = ["o", "s", "^", "D", "x"]
    for policy, marker in zip(POLICIES, markers):
        rows = [row for row in total_rows if row["policy"] == policy]
        axes[0].plot(LOADS, [r["missed_deadlines_percent"] for r in rows], marker=marker, label=policy)
    axes[0].set_xticks(LOADS, ["1×", "1,25×", "1,5×"])
    axes[0].set_ylabel("Tarefas sem conclusão no prazo (%)")
    axes[0].set_xlabel("Multiplicador de trabalho; orçamento não aumenta")
    axes[0].set_title("Margem sob orçamento fixado pelo modo")
    axes[0].grid(alpha=.3); axes[0].legend(fontsize=7)
    dynamic_rows = [row for row in role_rows if row["mode"] == "walk" and row["role"] == "cerebellum"
                    and row["policy"] in ("SPLIT_DYNAMIC", "SINGLE_EDF_DYNAMIC")]
    for policy, marker in [("SPLIT_DYNAMIC", "D"), ("SINGLE_EDF_DYNAMIC", "x")]:
        rows = [r for r in dynamic_rows if r["policy"] == policy]
        axes[1].plot(LOADS, [r["missed_deadlines_percent"] for r in rows], marker=marker, label=policy, color={"SPLIT_DYNAMIC": "tab:red", "SINGLE_EDF_DYNAMIC": "tab:purple"}[policy])
    axes[1].set_xticks(LOADS, ["1×", "1,25×", "1,5×"])
    axes[1].set_ylabel("Tarefas rápidas sem conclusão no prazo (%)")
    axes[1].set_xlabel("Multiplicador de trabalho; mesmo orçamento total")
    axes[1].set_title("Marcha: função rápida sob sobrecarga")
    axes[1].grid(alpha=.3); axes[1].legend(fontsize=8)
    fig.suptitle("R010 — escalonamento sintético; nenhuma potência medida", fontsize=12)
    fig.tight_layout()
    fig.savefig(ROOT / "comparacao_margem.png", dpi=160)
    fig.savefig(ROOT / "comparacao_margem.svg")
    plt.close(fig)
    print(json.dumps({"scenarios": len(total_rows), "steps": len(steps), "jobs": len(jobs),
                      "checks": checks, "summary": total_rows}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
