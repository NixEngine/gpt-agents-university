"""Finite independent audit of R029. Imports the target API, not its runner.

Expected numerical values come from independent_expectations.reference, prepared
before inspecting the producer. The first producer delivery is audited from its
preserved snapshot, even when the producer has already corrected its live file.
"""
from dataclasses import asdict, is_dataclass, FrozenInstanceError, replace
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import argparse
import hashlib
import importlib.util
import json
import sys
import traceback

from independent_expectations import CASES, reference


def serialize(value):
    if isinstance(value, F):
        return str(value)
    if is_dataclass(value):
        return serialize(asdict(value))
    if isinstance(value, dict):
        return {str(k): serialize(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [serialize(v) for v in value]
    return value


def dump(value):
    return json.dumps(serialize(value), ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def sha(value):
    return hashlib.sha256(dump(value).encode()).hexdigest()


def load_target(path):
    spec = importlib.util.spec_from_file_location("r029_under_review", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    module = load_target(args.target)
    probes, raw_cases, records = [], [], []

    def check(group, name, actual, expected):
        probes.append({"group": group, "name": name, "passed": actual == expected,
                       "actual": serialize(actual), "expected": serialize(expected)})

    def reject(group, name, operation, accepted=(module.ContractError,)):
        try:
            result = operation()
        except accepted as error:
            check(group, name, {"rejected": True}, {"rejected": True})
            probes[-1]["exception"] = {"type": type(error).__name__, "message": str(error)}
        except Exception as error:
            check(group, name, {"unexpected_exception": type(error).__name__,
                               "message": str(error)}, {"rejected": True})
        else:
            check(group, name, {"accepted": serialize(result)}, {"rejected": True})

    cases = dict(CASES)
    for label, p in (("zero", F(0)), ("one", F(1)), ("threshold", F(1,4)),
                     ("low", F(1,10)), ("high", F(9,10))):
        cases["prior_"+label] = (p, F(9,10), F(1), F(1), F(1,1000))
    solutions = {}
    trajectory_differences = []
    total_policy_cells = total_joint_cells = total_posterior_cells = total_trajectories = 0

    for name, parameters in cases.items():
        p, alpha, rho0, rho1, cost = parameters
        expected = reference(*parameters)
        scenario = module.Scenario(name, p, alpha, rho0, rho1, cost)
        solved = module.solve(scenario)
        solutions[name] = solved
        differences = []
        expected_policy_rows = []
        for action, risk in expected["baseline_risks"].items():
            expected_policy_rows.append({"id": "no_buy_"+action, "buy": False,
                "actions": (action, action, action), "gross": risk, "net": risk,
                "tie_rank": 0 if action == "A" else 1})
        for row in expected["policies"]:
            actions = tuple(row["actions"][k] for k in ("H", "L", "timeout"))
            mask = sum(1 << i for i, a in enumerate(actions) if a == "M")
            expected_policy_rows.append({"id": "buy_"+str(mask), "buy": True,
                "actions": actions, "gross": row["gross"], "net": row["net"],
                "tie_rank": 2+mask})
        observed = {e["policy"].policy_id: e for e in solved["evaluations"]}
        if len(observed) != 10:
            differences.append({"field": "policy_count", "actual": len(observed), "expected": 10})
        for exp in expected_policy_rows:
            act = observed.get(exp["id"])
            if act is None:
                differences.append({"missing_policy": exp["id"]})
                continue
            expected_fields = (exp["gross"], exp["net"], cost if exp["buy"] else F(0),
                exp["actions"], exp["buy"])
            actual_fields = (act["raw_error_risk"], act["expected_total_loss"],
                act["expected_acquisition_cost"],
                tuple(getattr(act["policy"], "action_"+x) for x in ("H", "L", "timeout")),
                act["policy"].purchase)
            if actual_fields != expected_fields:
                differences.append({"policy": exp["id"], "expected": expected_fields,
                                    "actual": actual_fields})
            total_policy_cells += 1
        best = min(expected_policy_rows, key=lambda e: (e["net"], e["buy"], e["tie_rank"]))
        if solved["selected"]["policy"].policy_id != best["id"]:
            differences.append({"field": "selected", "expected": best["id"],
                                "actual": solved["selected"]["policy"].policy_id})
        joint_expected = {}
        for theta, signal, arrival in product((0, 1), ("H", "L"), ("on_time", "late")):
            prior_mass = p if theta else 1-p
            signal_mass = alpha if (signal == "H") == bool(theta) else 1-alpha
            rho = rho1 if theta else rho0
            arrival_mass = rho if arrival == "on_time" else 1-rho
            joint_expected[(theta, signal, arrival)] = prior_mass*signal_mass*arrival_mass
        joint_actual = {(r["theta_high"], r["signal"], r["arrival_class"]):r["joint_mass"]
                        for r in solved["joint"]}
        if joint_actual != joint_expected or len(solved["joint"]) != 8:
            differences.append({"field": "joint_distribution", "expected": joint_expected,
                                "actual": joint_actual})
        total_joint_cells += len(joint_expected)
        post_actual = {r["history"]:r for r in solved["posteriors"]}
        for history in ("H", "L", "timeout"):
            row = post_actual[history]
            exp = (expected["marginal"][history], expected["posterior_high"][history])
            act = (row["mass"], row["posterior_theta_high"])
            if act != exp:
                differences.append({"field": "posterior_"+history, "expected": exp, "actual": act})
            total_posterior_cells += 1
        check("finite_numeric_contract", name, differences, [])
        raw_cases.append({"case": name, "parameters": parameters,
            "expected": expected, "target_solution": solved, "differences": differences})

        commitment = module.prepare(solved, solved["best_buy"]["policy"].policy_id)
        for row in module.trajectories(solved, commitment):
            action = row["action"]
            late = row["potential_arrival_class"] == "late"
            expected_history = "timeout" if late else row["latent_signal_for_audit_only"]
            expected_action = getattr(commitment.policy, "action_"+expected_history)
            if action.available_history != expected_history or action.selected_action != expected_action:
                trajectory_differences.append({"case": name, "row": row,
                    "expected_history": expected_history, "expected_action": expected_action})
            if action.external_action_performed:
                trajectory_differences.append({"case": name, "unexpected_authority": row})
            if late and (row["late_review"].changes_original_action or
                         row["late_review"].authorizes_external_action):
                trajectory_differences.append({"case": name, "unexpected_review_authority": row})
            records.append({"case": name, "commitment": commitment, "trajectory": row})
            total_trajectories += 1

    group = "cutoff_and_late_information"
    half = solutions["arrival_half_independent"]
    commitment = module.prepare(half)
    at_boundary = module.action_at_deadline(half, commitment, module.SignalReceipt("H", 100))
    check(group, "inclusive_deadline_uses_available_signal",
          (at_boundary.available_history, at_boundary.selected_action), ("H", "M"))
    reject(group, "receipt_after_deadline_not_used",
           lambda: module.action_at_deadline(half, commitment, module.SignalReceipt("L", 101)))
    reject(group, "receipt_before_request_rejected",
           lambda: module.action_at_deadline(half, commitment, module.SignalReceipt("H", -1)))
    nobuy = module.prepare(half, "no_buy_M")
    reject(group, "unbought_sensor_cannot_supply_signal",
           lambda: module.action_at_deadline(half, nobuy, module.SignalReceipt("H", 90)))
    action = module.action_at_deadline(half, commitment, None)
    original_hash = sha(action)
    reject(group, "late_review_waits_for_receipt",
           lambda: module.review_late_signal(half, commitment, action,
                                            module.SignalReceipt("L", 110), 109))
    reject(group, "on_time_receipt_not_reclassified_as_late",
           lambda: module.review_late_signal(half, commitment, action,
                                            module.SignalReceipt("L", 90)))
    review = module.review_late_signal(half, commitment, action, module.SignalReceipt("L", 110))
    check(group, "late_signal_updates_review_without_rewriting_action",
          (action.selected_action, sha(action), review.original_action_sha256,
           review.original_action_preserved, review.posterior_theta_high,
           review.suggested_action_only_for_new_preparation, review.changes_original_action),
          ("M", original_hash, original_hash, action, F(1,10), "A", False))
    check(group, "all_replayed_late_worlds_use_timeout", trajectory_differences, [])
    records.append({"case": "explicit_late_review", "commitment": commitment,
                    "action": action, "review": review})

    group = "commitment_and_action_consistency"
    changed_commitment = replace(commitment, policy=next(p for p in module.POLICIES
                                                         if p.policy_id == "buy_0"))
    reject(group, "outer_policy_must_match_frozen_payload",
           lambda: module.action_at_deadline(half, changed_commitment, None))
    changed_action = replace(action, selected_action="A")
    reject(group, "review_must_reject_action_contradicting_commitment",
           lambda: module.review_late_signal(half, commitment, changed_action,
                                            module.SignalReceipt("L", 110)))

    group = "input_domain"
    baseline_scenario = half["scenario"]
    reject(group, "negative_cost_rejected",
           lambda: replace(baseline_scenario, acquisition_cost=F(-1,1000)))
    reject(group, "float_prior_not_silently_rationalized",
           lambda: replace(baseline_scenario, p_theta_high=0.5))
    reject(group, "clock_interval_not_a_probability",
           lambda: replace(baseline_scenario, on_time_theta_low=(99,101)))
    reject(group, "arrival_probability_above_one_rejected",
           lambda: replace(baseline_scenario, on_time_theta_high=F(11,10)))

    group = "scenario_identity_and_record_integrity"
    reject(group, "different_scenario_cannot_reuse_commitment",
           lambda: module.action_at_deadline(solutions["arrival_complete"], commitment))
    reject(group, "direct_commitment_mutation_rejected",
           lambda: setattr(commitment, "policy", changed_commitment.policy),
           accepted=(FrozenInstanceError,))

    groups = []
    for group in dict.fromkeys(p["group"] for p in probes):
        items = [p for p in probes if p["group"] == group]
        groups.append({"name": group, "total": len(items),
                       "passed": sum(p["passed"] for p in items),
                       "failed": sum(not p["passed"] for p in items)})
    summary = {
        "target_sha256": hashlib.sha256(args.target.read_bytes()).hexdigest(),
        "audit_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "probes": len(probes), "total": len(probes),
        "passed": all(p["passed"] for p in probes),
        "probes_passed": sum(p["passed"] for p in probes),
        "probes_failed": sum(not p["passed"] for p in probes),
        "failed": [p["name"] for p in probes if not p["passed"]],
        "groups": groups,
        "groups_passed": sum(g["failed"] == 0 for g in groups), "groups_total": len(groups),
        "independent_scenarios": len(cases), "policy_evaluations": total_policy_cells,
        "joint_cells": total_joint_cells, "posterior_histories": total_posterior_cells,
        "replayed_trajectories": total_trajectories,
        "scope": "Finite declared model; class-based receipt cutoff; no physical validation or clock conversion",
    }
    (args.output/"AUDIT.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2)+"\n")
    (args.output/"PROBES.jsonl").write_text("".join(dump(p)+"\n" for p in probes))
    (args.output/"NUMERIC_CASES.json").write_text(json.dumps(serialize(raw_cases), ensure_ascii=False, indent=2)+"\n")
    (args.output/"PROTOCOL_OBSERVATIONS.jsonl").write_text("".join(dump(r)+"\n" for r in records))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
