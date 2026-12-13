#!/usr/bin/env python3
"""Reconstruct saved rows using Decimal; do not import or execute the study.

This is an audit of the saved finite calculation, not a new hardware,
thermal, model-quality, or battery experiment.
"""
from pathlib import Path
from decimal import Decimal, getcontext
from itertools import product
from collections import Counter, defaultdict
import ast
import csv
import hashlib
import json

getcontext().prec = 50
ROOT = Path(__file__).resolve().parent
INPUT_NAMES = ["estudo_energia.py", "configuracao.json", "todos_casos.csv",
               "melhores_por_servico.csv", "limiares_repouso.csv", "resultado.json"]
D = Decimal
ZERO = D(0)
ABS_TOL = D("1e-11")
REL_TOL = D("1e-12")
errors = []
checks = Counter()
largest = defaultdict(lambda: ZERO)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(condition, kind, context):
    checks[kind] += 1
    if not condition:
        errors.append({"kind": kind, "context": context})


def number(raw, expected, label, context):
    if expected is None:
        check(raw == "", "blank_" + label, context)
        return ZERO
    if raw == "":
        check(False, "numeric_" + label, context + ": missing value")
        return ZERO
    actual = D(raw)
    if not actual.is_finite():
        check(False, "numeric_" + label, context + ": nonfinite value")
        return ZERO
    difference = abs(actual - expected)
    largest[label] = max(largest[label], difference)
    tolerance = ABS_TOL + REL_TOL * abs(expected)
    check(difference <= tolerance, "numeric_" + label,
          context + ": actual=" + raw + ", expected=" + str(expected))
    return difference


def rows(name):
    with (ROOT / name).open(newline="") as handle:
        return list(csv.DictReader(handle))


def key(row):
    return tuple(D(row[k]) for k in ["period_s", "deadline_fraction", "ambient_C",
                                    "UA_W_per_K", "recovery_fraction"])


before = {n: sha(ROOT / n) for n in INPUT_NAMES}
config = json.loads((ROOT / "configuracao.json").read_text(), parse_float=D, parse_int=D)

# Read literals with Python's AST, without compiling, importing or executing it.
tree = ast.parse((ROOT / "estudo_energia.py").read_text())
assignments = {n.targets[0].id: n.value for n in tree.body
               if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
source_profiles = ast.literal_eval(assignments["PROFILES"])
source_config = {}
for k, value in zip(assignments["CONFIG"].keys, assignments["CONFIG"].values):
    field = ast.literal_eval(k)
    source_config[field] = source_profiles if isinstance(value, ast.Name) and value.id == "PROFILES" else ast.literal_eval(value)
source_decimal = json.loads(json.dumps(source_config), parse_float=D, parse_int=D)
check(source_decimal == config, "source_literals_match_saved_config", "AST literal comparison; no model execution")

profiles = {p["id"]: p for p in config["profiles"]}
actual_rows = rows("todos_casos.csv")
axis_names = ["period_s", "deadline_fraction", "ambient_C", "UA_W_per_K", "heat_recovery_fraction"]
expected_keys = {(*values, profile, policy)
                 for values in product(*(config[n] for n in axis_names))
                 for profile in profiles for policy in ["awake", "sleep"]}
observed_keys = [(*key(r), r["profile"], r["policy"]) for r in actual_rows]
check(len(actual_rows) == 1296, "row_count", str(len(actual_rows)))
check(set(observed_keys) == expected_keys, "cartesian_coverage", "all input combinations")
check(len(set(observed_keys)) == len(observed_keys), "no_duplicate_cases", "unique complete parameter tuple")
check([int(r["case"]) for r in actual_rows] == list(range(len(actual_rows))), "case_ids", "sequential unique IDs")

for p in profiles.values():
    check(ZERO <= p["wake_s"] <= p["transition_s"], "transition_contains_wake", p["id"])
    check(p["idle_W"] > p["sleep_W"] >= ZERO, "break_even_denominator", p["id"])
check(config["heater_efficiency"] > ZERO, "heater_efficiency_positive", "configuration")

reconstructed = []
groups = defaultdict(list)
for row in actual_rows:
    prior_errors = len(errors)
    case = row["case"]
    p = profiles[row["profile"]]
    period, fraction, ambient, ua, recovery = key(row)
    asleep = row["policy"] == "sleep"
    task = p["task_s"]
    transition = p["transition_s"] if asleep else ZERO
    wake = p["wake_s"] if asleep else ZERO
    transition_energy = p["transition_J"] if asleep else ZERO
    idle_gap = period - task
    plateau = idle_gap - transition
    deadline = period * fraction
    response = task + wake
    cycle_ok, deadline_ok = plateau >= ZERO, response <= deadline
    feasible = cycle_ok and deadline_ok
    demand = ua * max(config["target_C"] - ambient, ZERO)
    expected = {"deadline_s": deadline, "active_W": p["active_W"], "task_s": task,
                "transition_s": transition, "transition_J": transition_energy,
                "wake_s": wake, "response_s": response,
                "idle_or_sleep_s": plateau, "heating_demand_W": demand}
    for label, truth in [("cycle_fits", cycle_ok), ("deadline_met", deadline_ok),
                         ("service_feasible", feasible)]:
        check(row[label] == str(truth), "boolean_" + label, case)
    energy = compute = reused = heater = total = service_j = service_h = None
    if cycle_ok:
        # Partition the period explicitly. Transition energy already includes
        # entry and exit, so its duration receives no plateau-power charge.
        mode_power = p["sleep_W"] if asleep else p["idle_W"]
        active_energy = task * p["active_W"]
        resting_energy = plateau * mode_power
        energy = sum([active_energy, transition_energy, resting_energy], ZERO)
        check(task + transition + plateau == period, "time_partition", case)
        compute = energy / period
        reused = min(demand, recovery * compute)
        unmet_heat = demand - reused
        heater = unmet_heat / config["heater_efficiency"]
        total = sum([config["essential_continuous_W"], compute, heater], ZERO)
        check(reused + heater * config["heater_efficiency"] == demand,
              "heat_balance_decimal", case)
        check(ZERO <= reused <= demand and reused <= recovery * compute,
              "recovery_limits_decimal", case)
        if feasible:
            service_j = total * period
            service_h = config["usable_reserve_Wh"] / total
    expected.update({"compute_J_per_cycle": energy, "compute_average_W": compute,
                     "heat_reused_W": reused, "heater_W": heater, "total_average_W": total,
                     "J_per_completed_on_time_service": service_j,
                     "conditional_service_h": service_h})
    for label, value in expected.items():
        number(row[label], value, label, "case=" + case)
    if not feasible:
        check(row["J_per_completed_on_time_service"] == "" and row["conditional_service_h"] == "",
              "no_credit_to_infeasible_service", case)
    item = {"case": case, "profile": row["profile"], "policy": row["policy"],
            "cycle_fits": cycle_ok, "deadline_met": deadline_ok, "service_feasible": feasible,
            "expected_compute_J": energy, "expected_total_W": total,
            "expected_service_J": service_j, "expected_service_h": service_h,
            "audit_pass": len(errors) == prior_errors}
    reconstructed.append(item)
    groups[key(row)].append(item)

winner_rows = rows("melhores_por_servico.csv")
check(len(winner_rows) == len(groups) == 216, "winner_group_count", str(len(groups)))
check({key(r) for r in winner_rows} == set(groups), "winner_group_coverage", "same scenario keys")
tie_groups = 0
for row in winner_rows:
    context = str(key(row))
    good = [r for r in groups[key(row)] if r["service_feasible"]]
    check(int(row["feasible_candidates"]) == len(good), "winner_feasible_count", context)
    if not good:
        check(all(row[k] == "" for k in ["selected_profile", "selected_policy",
                                           "selected_total_W", "selected_response_s"]),
              "no_winner_when_infeasible", context)
        continue
    minimum = min(r["expected_total_W"] for r in good)
    winners = [r for r in good if r["expected_total_W"] == minimum]
    tie_groups += len(winners) > 1
    check(any(r["profile"] == row["selected_profile"] and r["policy"] == row["selected_policy"]
              for r in winners), "winner_is_exact_decimal_minimum", context)
    number(row["selected_total_W"], minimum, "selected_total_W", context)
    selected_p = profiles[row["selected_profile"]]
    selected_response = selected_p["task_s"] + (selected_p["wake_s"] if row["selected_policy"] == "sleep" else ZERO)
    number(row["selected_response_s"], selected_response, "selected_response_s", context)

threshold_rows = rows("limiares_repouso.csv")
check(len(threshold_rows) == len(profiles) == 3, "threshold_count", str(len(threshold_rows)))
check({r["profile"] for r in threshold_rows} == set(profiles), "threshold_coverage", "three profiles")
thresholds = []
for row in threshold_rows:
    p = profiles[row["profile"]]
    # E_sleep - E_awake = E_transition - P_sleep*t_transition
    #                       - (P_idle-P_sleep)*(period-task).
    gap = (p["transition_J"] - p["sleep_W"] * p["transition_s"]) / (p["idle_W"] - p["sleep_W"])
    expected = {"minimum_idle_gap_for_energy_tie_s": gap,
                "minimum_period_for_energy_tie_s": p["task_s"] + gap,
                "minimum_period_for_cycle_s": p["task_s"] + p["transition_s"],
                "minimum_response_deadline_sleep_s": p["task_s"] + p["wake_s"]}
    for label, value in expected.items():
        number(row[label], value, label, row["profile"])
    thresholds.append({"profile": row["profile"], **expected})

counts = {"cases": len(actual_rows), "scenario_groups": len(groups),
          "feasible_candidates": sum(r["service_feasible"] for r in reconstructed),
          "infeasible_candidates": sum(not r["service_feasible"] for r in reconstructed),
          "groups_without_feasible_candidate": sum(not any(r["service_feasible"] for r in g) for g in groups.values())}
summary = json.loads((ROOT / "resultado.json").read_text())
for name, value in counts.items():
    check(summary[name] == value, "saved_summary_" + name, str(value))
check(summary["all_rows_preserved"] is True, "saved_all_rows_preserved", "summary")

after = {n: sha(ROOT / n) for n in INPUT_NAMES}
check(before == after, "input_files_unchanged", "SHA-256 before/after")
report = {
    "scope": "viabilidade temporal",
    "method": "Read-only independent Decimal reconstruction from saved configuration and CSV. Model source read and AST literals compared; model never imported or executed.",
    "arithmetic_precision_decimal_digits": getcontext().prec,
    "numeric_comparison": {"absolute_tolerance": str(ABS_TOL), "relative_tolerance": str(REL_TOL),
                           "note": "Tolerance applies only to serialized float outputs. Boolean feasibility reconstructed from exact decimal comparisons, without tolerance."},
    "all_checks_passed": not errors, "failed_checks": errors,
    "check_counts": dict(checks), "counts": counts,
    "categories": dict(Counter(("cycle_fits" if r["cycle_fits"] else "cycle_overflow") + "/" + ("deadline_met" if r["deadline_met"] else "deadline_miss") for r in reconstructed)),
    "groups_with_exact_energy_ties": tie_groups,
    "largest_absolute_float_serialization_error_by_column": dict(largest),
    "thresholds_decimal": thresholds,
    "input_sha256_before": before, "input_sha256_after": after,
    "audit_script_sha256": sha(Path(__file__)),
    "limitations": ["No refrigeration feasibility, thermal transient, cold start, battery curve, actuator, sensor, workload-output-quality or X9 validation.",
                    "Hours are conditional energy-accounting quotients, not validated autonomy.",
                    "Heat recovery is stationary and hypothetical; useful heat cannot exceed demand or available recovered power.",
                    "Compute-energy break-even is not necessarily a strict reduction of whole-system electrical energy when extra heater power replaces lost compute heat.",
                    "No execution-authority transition is tested or granted."]}
(ROOT / "revisao_independente.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str) + "\n")
with (ROOT / "revisao_casos_decimal.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(reconstructed[0]))
    writer.writeheader()
    writer.writerows(reconstructed)
print(json.dumps({"all_checks_passed": report["all_checks_passed"], "failures": errors,
                  "counts": counts, "checks_evaluated": sum(checks.values()),
                  "categories": report["categories"], "groups_with_exact_energy_ties": tie_groups}, indent=2))
