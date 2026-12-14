#!/usr/bin/env python3
"""Synthetic temporal-accounting contract witnesses; independent manual constants.
Author: GPT / independent_oracle for Junior, 2026-12-14. Version 1.0.0.
The source-authorized revision field is a fixture assumption, not an auth check.
"""
import datetime as dt
import hashlib
import json
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
checks, artifacts = [], {}


def check(name, observed, expected):
    checks.append({"name": name, "observed": observed, "expected": expected, "pass": observed == expected})


def write(name, value):
    path = OUT/name
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+"\n")
    artifacts[name] = {"bytes":path.stat().st_size,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}


# CASE 1. Cumulative observations within explicit counter epochs.
cumulative = [
    {"receipt":1,"epoch":"g1","sequence":1,"cumulative":40,"day":"D0"},
    {"receipt":2,"epoch":"g1","sequence":3,"cumulative":100,"day":"D1"},
    {"receipt":3,"epoch":"g1","sequence":3,"cumulative":100,"day":"D1"},
    {"receipt":4,"epoch":"g1","sequence":2,"cumulative":70,"day":"D0"},
    {"receipt":5,"epoch":"g2","sequence":1,"cumulative":50,"day":"D1"},
]
epochs, trace = {}, []
for receipt in cumulative:
    observations = epochs.setdefault(receipt["epoch"], {})
    old = observations.get(receipt["sequence"])
    status = "duplicate" if old is not None else "accepted"
    if old is not None:
        check("cumulative_replay_payload_identical", (old["cumulative"],old["day"]), (receipt["cumulative"],receipt["day"]))
    else:
        observations[receipt["sequence"]] = receipt
    deltas, gaps, by_day = [], {}, {"D0":0,"D1":0}
    for epoch, records in sorted(epochs.items()):
        previous = 0
        gaps[epoch] = [s for s in range(1, max(records)+1) if s not in records]
        for sequence, row in sorted(records.items()):
            delta = row["cumulative"]-previous
            if delta < 0:
                raise ValueError("Counter decreased within an epoch without an explicit correction contract")
            previous = row["cumulative"]
            by_day[row["day"]] += delta
            deltas.append({"epoch":epoch,"sequence":sequence,"delta":delta,"attribution_endpoint_day":row["day"],"physical_allocation_known":False})
    trace.append({"receipt":receipt["receipt"],"status":status,"provisional_endpoint_deltas":deltas,"missing_sequences":gaps,"provisional_by_day":by_day,"total":sum(by_day.values())})
check("cumulative_global_totals", [r["total"] for r in trace], [40,100,100,100,150])
check("cumulative_naive_receipt_sum", sum(r["cumulative"] for r in cumulative), 360)
check("gap_before_late_observation", trace[1]["missing_sequences"], {"g1":[2]})
check("gap_filled_after_late_observation", trace[3]["missing_sequences"], {"g1":[]})
check("provisional_allocation_before_gap_fill", trace[1]["provisional_by_day"], {"D0":40,"D1":60})
check("provisional_allocation_after_gap_fill", trace[3]["provisional_by_day"], {"D0":70,"D1":30})
shift = {day:trace[3]["provisional_by_day"][day]-trace[2]["provisional_by_day"][day] for day in ["D0","D1"]}
check("late_observation_reallocates_without_new_consumption", shift, {"D0":30,"D1":-30})
# Complete feasible integer allocations under the declared two-day/nonnegative model.
allocations = [{"D0":day0,"D1":100-day0,"total":100} for day0 in range(40,101)]
check("uncertain_day0_bounds", [min(a["D0"] for a in allocations),max(a["D0"] for a in allocations)], [40,100])
check("uncertain_day1_bounds", [min(a["D1"] for a in allocations),max(a["D1"] for a in allocations)], [0,60])
check("uncertain_joint_conservation", sorted({a["total"] for a in allocations}), [100])
write("01_cumulative_complete.json", {"inputs":cumulative,"trace":trace,"naive_receipt_sum":360,"gap_stage_feasible_allocations_complete":allocations,"bounds_are_joint_not_independent":True,"assumptions":["g1 starts at known zero before its first observation", "all g1 consumption occurs in D0 or D1", "within-epoch counter is cumulative and nondecreasing", "g2 is an explicit new epoch, not inferred from a lower value", "endpoint attribution is provisional and is not physical timing"]})

# CASE 2. Revisioned snapshots with an explicit, assumed source authority.
snapshots = [{"receipt":n+1,"identity":"usage_summary_g1","source_authorized_assumption":True,"revision":revision,"tokens":tokens,"final":final} for n,(revision,tokens,final) in enumerate([(1,100,False),(2,120,False),(1,100,False),(3,110,True),(2,120,False)])]
current, revision_trace = None, []
for row in snapshots:
    accepted = current is None or row["revision"] > current["revision"]
    if accepted:
        current = row
    revision_trace.append({"receipt":row["receipt"],"decision":"accepted_newer_revision" if accepted else "stale_revision","effective_revision":current["revision"],"effective_tokens":current["tokens"],"effective_final":current["final"]})
check("revision_effective_totals", [r["effective_tokens"] for r in revision_trace], [100,120,120,110,110])
check("final_revision_allows_downward_correction", current["tokens"], 110)
check("monotone_max_is_wrong_for_revisioned_snapshots", max(r["tokens"] for r in snapshots), 120)
check("receipt_sum_is_wrong_for_revisioned_snapshots", sum(r["tokens"] for r in snapshots), 550)
write("02_revisioned_snapshots_complete.json", {"inputs":snapshots,"trace":revision_trace,"effective_total":current["tokens"],"naive_max":120,"naive_sum":550,"auth_implementation_executed":False,"scope":"source revision and authority are fixture assumptions; this models snapshots, not immutable token deltas"})

# CASE 3. The same 100-token population under two different attribution bases.
population = [{"token_id":f"token_{n:03d}","tokens":1,"run_start_day":"D0","consumed_day":"D0" if n < 40 else "D1"} for n in range(100)]
bases = {basis:{day:sum(t["tokens"] for t in population if t[basis]==day) for day in ["D0","D1"]} for basis in ["run_start_day","consumed_day"]}
compositions = {"run_start_consistent":bases["run_start_day"]["D0"]+bases["run_start_day"]["D1"],"consumed_consistent":bases["consumed_day"]["D0"]+bases["consumed_day"]["D1"],"mixed_run_D0_consume_D1":bases["run_start_day"]["D0"]+bases["consumed_day"]["D1"],"mixed_consume_D0_run_D1":bases["consumed_day"]["D0"]+bases["run_start_day"]["D1"]}
check("same_population_different_bases", bases, {"run_start_day":{"D0":100,"D1":0},"consumed_day":{"D0":40,"D1":60}})
check("consistent_and_mixed_basis_totals", list(compositions.values()), [100,100,160,40])
write("03_mixed_basis_complete.json", {"inputs_all_tokens":population,"basis_buckets":bases,"compositions":compositions,"interpretation":"160 double-counts and 40 omits members when two individually conserving attribution bases are mixed"})

# CASE 4. A late observation revises an old civil day, but not an earlier snapshot.
arrivals = [{"arrival":1,"event_id":"e0","day":"D0","tokens":10},{"arrival":2,"event_id":"e1","day":"D1","tokens":20},{"arrival":3,"event_id":"late_e2","day":"D0","tokens":7}]
states = {label:{"watermark":watermark,"events":[r for r in arrivals if r["arrival"]<=watermark],"by_day":{day:sum(r["tokens"] for r in arrivals if r["arrival"]<=watermark and r["day"]==day) for day in ["D0","D1"]}} for label,watermark in [("S0",2),("S1",3)]}
mixed = states["S0"]["by_day"]["D0"]+states["S1"]["by_day"]["D1"]
check("snapshot_0", states["S0"]["by_day"], {"D0":10,"D1":20})
check("snapshot_1", states["S1"]["by_day"], {"D0":17,"D1":20})
check("mixed_snapshot_total", mixed, 30)
check("single_snapshot_1_total", sum(states["S1"]["by_day"].values()), 37)
check("apparent_missing_when_snapshot_mixed", sum(states["S1"]["by_day"].values())-mixed, 7)
write("04_mixed_snapshot_complete.json", {"inputs":arrivals,"snapshots":states,"mixed_S0_D0_plus_S1_D1":mixed,"single_snapshot_S1_union":37,"apparent_missing_vs_S1":7,"physical_loss_demonstrated":False})

write("assertions_complete.json", checks)
summary = {"schema":"GPT2031.deerflow9272.contract_witnesses.v1","authored_date":"2026-12-14","executed_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"cases":4,"checks":len(checks),"pass":sum(r["pass"] for r in checks),"fail":sum(not r["pass"] for r in checks),"runtime":sys.version,"platform":platform.platform(),"independent_manual_expected_constants":True,"synthetic_only":True,"files":artifacts}
(OUT/"summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False)+"\n")
print(json.dumps({k:summary[k] for k in ["cases","checks","pass","fail"]}))
raise SystemExit(0 if summary["fail"]==0 else 1)
