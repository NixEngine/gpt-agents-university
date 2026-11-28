#!/usr/bin/env python3
"""GAU M1 R012: ideal RC charge/discharge, explicit Euler and analytic reference.

Standard-library simulation. No network, files outside --output, or hardware access.
All inputs are synthetic model parameters in SI units, not measurements.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
from datetime import datetime, timezone
from pathlib import Path

R = 1000.0
C = 1e-6
VS = 5.0
TAU = R * C
DURATION = 5.0 * TAU
V_INITIAL = 0.0


def exact_segment(v0: float, source: float, elapsed: float) -> dict:
    """Closed-form reference for a constant-source segment, evaluated separately."""
    a = v0 - source
    decay = math.exp(-elapsed / TAU)
    v = source + a * decay
    dq = C * (v - v0)
    ws = source * dq
    wr = 0.5 * C * a * a * (-math.expm1(-2.0 * elapsed / TAU))
    return {"voltage_V": v, "current_A": (source - v) / R,
            "plate_charge_C": C * v, "capacitor_energy_J": 0.5 * C * v * v,
            "source_work_J": ws, "resistor_heat_J": wr}


def simulate(steps_per_phase: int, output: Path) -> dict:
    """Euler updates contain no reference exponential; comparison is performed later."""
    h = DURATION / steps_per_phase
    v = V_INITIAL
    ws = wr = sum_dv2 = transferred = 0.0
    records = []
    segment_endpoints = []
    for phase, source in enumerate((VS, 0.0)):
        for n in range(steps_per_phase + 1):
            i = (source - v) / R
            records.append({"phase": phase, "phase_name": ("charge", "discharge")[phase],
                "time_s": phase * DURATION + n * h, "phase_time_s": n * h,
                "source_V": source, "capacitor_V": v, "current_A": i,
                "plate_charge_C": C * v, "total_capacitor_charge_C": 0.0,
                "capacitor_energy_J": 0.5 * C * v * v,
                "source_work_left_sum_J": ws, "resistor_heat_left_sum_J": wr,
                "transferred_charge_left_sum_C": transferred})
            if n == steps_per_phase:
                break
            dv = h * i / C
            ws += source * i * h
            wr += R * i * i * h
            transferred += i * h
            sum_dv2 += dv * dv
            v += dv
        segment_endpoints.append(v)

    # The reference uses the original initial condition, not Euler's switch value.
    switch_reference = exact_segment(V_INITIAL, VS, DURATION)
    final_reference = exact_segment(switch_reference["voltage_V"], 0.0, DURATION)
    max_error = 0.0
    for row in records:
        ref_v0 = V_INITIAL if row["phase"] == 0 else switch_reference["voltage_V"]
        ref = exact_segment(ref_v0, row["source_V"], row["phase_time_s"])
        row["reference_capacitor_V"] = ref["voltage_V"]
        row["voltage_error_V"] = row["capacitor_V"] - ref["voltage_V"]
        max_error = max(max_error, abs(row["voltage_error_V"]))
    name = f"euler_{steps_per_phase:04d}_steps_per_phase.csv"
    with (output / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
    energy_residual = ws - wr - 0.5 * C * (v*v - V_INITIAL*V_INITIAL)
    predicted_residual = -0.5 * C * sum_dv2
    identity_error = energy_residual - predicted_residual
    charge_error = transferred - C * (v - V_INITIAL)
    return {"steps_per_phase": steps_per_phase, "step_s": h, "step_over_tau": h / TAU,
            "sample_count": len(records), "csv": name,
            "switch_voltage_V": segment_endpoints[0], "final_voltage_V": v,
            "max_abs_voltage_error_V": max_error,
            "source_work_left_sum_J": ws, "resistor_heat_left_sum_J": wr,
            "final_capacitor_energy_J": 0.5 * C * v * v,
            "energy_balance_residual_J": energy_residual,
            "predicted_euler_residual_J": predicted_residual,
            "discrete_energy_identity_error_J": identity_error,
            "charge_bookkeeping_error_C": charge_error,
            "physical_voltage_bounds_satisfied": all(-1e-12 <= x["capacitor_V"] <= VS + 1e-12 for x in records),
            "reference_switch_voltage_V": switch_reference["voltage_V"],
            "reference_final_voltage_V": final_reference["voltage_V"]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path(__file__).parent / "results")
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    cases = [simulate(n, args.output) for n in (25, 50, 100, 200, 2)]
    charge = exact_segment(V_INITIAL, VS, DURATION)
    discharge = exact_segment(charge["voltage_V"], 0.0, DURATION)
    ref_ws = charge["source_work_J"] + discharge["source_work_J"]
    ref_wr = charge["resistor_heat_J"] + discharge["resistor_heat_J"]
    ref_residual = ref_ws - ref_wr - discharge["capacitor_energy_J"]
    converging = all(b["max_abs_voltage_error_V"] < a["max_abs_voltage_error_V"] for a,b in zip(cases[:3],cases[1:4]))
    checks = {
        "refinement_decreases_observed_max_voltage_error": converging,
        "fine_cases_respect_physical_voltage_bounds": all(x["physical_voltage_bounds_satisfied"] for x in cases[:4]),
        "large_step_control_violates_physical_voltage_bounds": not cases[-1]["physical_voltage_bounds_satisfied"],
        "analytic_energy_balance_within_1e_minus_18_J": abs(ref_residual) < 1e-18,
        "euler_discrete_identity_within_1e_minus_17_J": all(abs(x["discrete_energy_identity_error_J"]) < 1e-17 for x in cases),
        "charge_bookkeeping_within_1e_minus_18_C": all(abs(x["charge_bookkeeping_error_C"]) < 1e-18 for x in cases),
    }
    result = {"experiment_id":"GAU-M1-RC-TRANSIENT-R012", "owner_agent_id":"GPT",
        "record_type":"numerical_experiment", "status":"executed_model_only",
        "inputs":{"resistance_ohm":R,"capacitance_F":C,"charge_source_V":VS,
            "discharge_source_V":0.0,"initial_capacitor_V":V_INITIAL,
            "tau_s":TAU,"phase_duration_s":DURATION},
        "method":"Explicit Euler with left endpoint power sums; reference computed after numerical runs",
        "units":"SI throughout CSV and JSON", "boundary_convention":"Two rows at the switch: same V and Q, left/right source and current",
        "analytic_reference":{"charge_endpoint":charge,"discharge_endpoint":discharge,
            "total_source_work_J":ref_ws,"total_resistor_heat_J":ref_wr,
            "energy_balance_residual_J":ref_residual}, "cases":cases,"checks":checks,
        "interpretation":"Successful software checks include detection of an intentionally invalid large-step result; they do not mean all simulated trajectories are physical.",
        "physical_measurement":False,"x9_execution":False,"learner_mastery_assessed":False,
        "scope_limits":["Ideal lumped linear R and C; no parasitic inductance, leakage, ESR, dielectric absorption, propagation or temperature dependence", "A voltage step is an idealization; capacitor voltage remains continuous because R is finite", "The source is clamped to zero for discharge, equivalent in this model to connecting the resistor across the capacitor", "The zero net charge of the two-plate capacitor is a model assumption, not the charge of one plate", "Floating-point error and discretization error are distinct from uncertainty in physical parameters"]}
    (args.output / "summary.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    receipt={"executed_at_utc":datetime.now(timezone.utc).isoformat(),"python":platform.python_version(),
        "environment":"local assistant execution environment, not X9", "code_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "checks_passed":all(checks.values()),"input_source":"synthetic model parameters"}
    (args.output / "execution.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({"checks":checks,"max_voltage_errors_V":[x["max_abs_voltage_error_V"] for x in cases],"analytic":result["analytic_reference"]},indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
