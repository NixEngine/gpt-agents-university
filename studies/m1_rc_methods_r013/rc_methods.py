#!/usr/bin/env python3
"""GAU M1 R013. Compare three methods on an ideal, synthetic RC model.

Only Python standard-library modules are required. Writes only the selected output
directory. No network, hardware, payment or X9 operations. All values use SI units.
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
PHASE_DURATION = 5 * TAU
METHODS = {"explicit_euler": 0.0, "implicit_euler": 1.0, "trapezoidal": 0.5}
STEPS_PER_PHASE = (25, 50, 100, 200, 2)


def exact_segment(v0: float, source: float, elapsed: float) -> dict:
    """Continuous solution and separately integrated powers for one segment."""
    decay = math.exp(-elapsed / TAU)
    v = source + (v0 - source) * decay
    return {
        "voltage_V": v, "current_A": (source - v) / R,
        "plate_charge_C": C * v, "capacitor_energy_J": C * v * v / 2,
        "source_work_J": C * source * (v - v0),
        "resistor_heat_J": C * (v0 - source) ** 2 * (-math.expm1(-2 * elapsed / TAU)) / 2,
    }


def advance(v: float, source: float, step: float, theta: float) -> float:
    """Solve the linear theta update; does not use the reference exponential."""
    a = step / TAU
    return ((1 - (1 - theta) * a) * v + a * source) / (1 + theta * a)


def simulate(method: str, theta: float, nsteps: int) -> tuple[dict, list[dict]]:
    h = PHASE_DURATION / nsteps
    a = h / TAU
    g = (1 - (1 - theta) * a) / (1 + theta * a)
    v = 0.0
    ws = heat = heat_endpoint = sum_dv2 = transferred = quad_difference = 0.0
    rows, phase_voltages, phase_energies = [], [], []
    exact_switch = exact_segment(0.0, VS, PHASE_DURATION)
    for phase, source in enumerate((VS, 0.0)):
        voltages, energies = [], []
        for n in range(nsteps + 1):
            current = (source - v) / R
            energy = C * v * v / 2
            ref0 = 0.0 if phase == 0 else exact_switch["voltage_V"]
            reference = exact_segment(ref0, source, n * h)
            ref_ws = reference["source_work_J"] + (exact_switch["source_work_J"] if phase else 0.0)
            ref_heat = reference["resistor_heat_J"] + (exact_switch["resistor_heat_J"] if phase else 0.0)
            rows.append({
                "method": method, "theta": theta, "steps_per_phase": nsteps,
                "step_s": h, "step_over_tau": a, "phase": phase,
                "phase_name": ("charge", "discharge")[phase], "step_index": n,
                "time_s": phase * PHASE_DURATION + n * h, "source_V": source,
                "capacitor_V": v, "node_current_A": current, "plate_charge_C": C * v,
                "capacitor_energy_J": energy, "source_work_collocated_J": ws,
                "resistor_heat_collocated_J": heat, "resistor_heat_weighted_endpoints_J": heat_endpoint,
                "transferred_charge_C": transferred,
                "energy_balance_collocated_J": ws - heat - energy,
                "predicted_balance_defect_J": (theta - 0.5) * C * sum_dv2,
                "reference_capacitor_V": reference["voltage_V"],
                "reference_energy_J": reference["capacitor_energy_J"],
                "reference_source_work_J": ref_ws, "reference_resistor_heat_J": ref_heat,
                "voltage_error_V": v - reference["voltage_V"],
            })
            voltages.append(v)
            energies.append(energy)
            if n == nsteps:
                break
            new_v = advance(v, source, h, theta)
            dv = new_v - v
            new_i = (source - new_v) / R
            stage_v = (1 - theta) * v + theta * new_v
            stage_i = (source - stage_v) / R
            ws += h * source * stage_i
            heat += h * R * stage_i * stage_i
            heat_endpoint += h * R * ((1 - theta) * current ** 2 + theta * new_i ** 2)
            transferred += h * stage_i
            sum_dv2 += dv * dv
            quad_difference += h * R * theta * (1 - theta) * (new_i - current) ** 2
            v = new_v
        phase_voltages.append(voltages)
        phase_energies.append(energies)
    residual = ws - heat - C * v * v / 2
    predicted = (theta - 0.5) * C * sum_dv2
    charge = phase_voltages[0]
    discharge = phase_voltages[1]
    bounds = all(-1e-12 <= r["capacitor_V"] <= VS + 1e-12 for r in rows)
    monotone = (all(y >= x - 1e-12 for x, y in zip(charge, charge[1:])) and
                all(y <= x + 1e-12 for x, y in zip(discharge, discharge[1:])) and bounds)
    discrete_energy_decay = all(y <= x + 1e-18 for x, y in zip(phase_energies[1], phase_energies[1][1:]))
    exact_final = exact_segment(exact_switch["voltage_V"], 0.0, PHASE_DURATION)
    reference_heat = exact_switch["resistor_heat_J"] + exact_final["resistor_heat_J"]
    summary = {
        "method": method, "theta": theta, "steps_per_phase": nsteps, "step_s": h,
        "step_over_tau": a, "equilibrium_error_factor": g,
        "linear_decay_amplitude_factor_below_one": abs(g) < 1,
        "linear_no_sign_flip_factor": 0 <= g < 1,
        "sample_count": len(rows), "switch_voltage_V": charge[-1], "final_voltage_V": v,
        "max_abs_voltage_error_V": max(abs(r["voltage_error_V"]) for r in rows),
        "source_work_collocated_J": ws, "resistor_heat_collocated_J": heat,
        "resistor_heat_weighted_endpoints_J": heat_endpoint,
        "final_capacitor_energy_J": C * v * v / 2,
        "collocated_energy_balance_residual_J": residual,
        "predicted_balance_defect_J": predicted,
        "discrete_energy_identity_error_J": residual - predicted,
        "heat_quadrature_difference_J": heat_endpoint - heat,
        "predicted_heat_quadrature_difference_J": quad_difference,
        "heat_quadrature_identity_error_J": heat_endpoint - heat - quad_difference,
        "charge_bookkeeping_error_C": transferred - C * v,
        "source_work_error_J": ws - exact_switch["source_work_J"],
        "collocated_heat_error_J": heat - reference_heat,
        "weighted_endpoint_heat_error_J": heat_endpoint - reference_heat,
        "final_energy_error_J": C * v * v / 2 - exact_final["capacitor_energy_J"],
        "physical_voltage_bounds_satisfied": bounds,
        "reference_monotonic_shape_preserved": monotone,
        "discharge_energy_nonincreasing": discrete_energy_decay,
        "control_node_sequence_V": ([charge[0], *charge[1:], *discharge[1:]] if nsteps == 2 else None),
    }
    return summary, rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "results")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    cases, observed_orders = [], {}
    for method, theta in METHODS.items():
        method_rows, method_cases = [], []
        for n in STEPS_PER_PHASE:
            case, rows = simulate(method, theta, n)
            case["csv"] = method + ".csv"
            cases.append(case)
            method_cases.append(case)
            method_rows.extend(rows)
        with (args.output / (method + ".csv")).open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(method_rows[0]))
            writer.writeheader()
            writer.writerows(method_rows)
        fine = method_cases[:4]
        observed_orders[method] = [math.log(x["max_abs_voltage_error_V"] / y["max_abs_voltage_error_V"], 2)
                                 for x, y in zip(fine, fine[1:])]
    grouped = {m: [x for x in cases if x["method"] == m] for m in METHODS}
    controls = {m: rows[-1] for m, rows in grouped.items()}
    checks = {
        "refinement_reduces_sampled_voltage_error_each_method": all(
            all(y["max_abs_voltage_error_V"] < x["max_abs_voltage_error_V"] for x, y in zip(rows[:3], rows[1:4])) for rows in grouped.values()),
        "all_fine_cases_preserve_reference_monotonic_shape": all(x["reference_monotonic_shape_preserved"] for x in cases if x["steps_per_phase"] != 2),
        "explicit_large_step_control_is_unstable_and_nonmonotone": not controls["explicit_euler"]["linear_decay_amplitude_factor_below_one"] and not controls["explicit_euler"]["reference_monotonic_shape_preserved"],
        "implicit_large_step_control_is_stable_and_monotone": controls["implicit_euler"]["linear_decay_amplitude_factor_below_one"] and controls["implicit_euler"]["reference_monotonic_shape_preserved"],
        "trapezoidal_large_step_stable_but_nonmonotone": controls["trapezoidal"]["linear_decay_amplitude_factor_below_one"] and not controls["trapezoidal"]["reference_monotonic_shape_preserved"],
        "trapezoidal_large_step_discharge_energy_decays": controls["trapezoidal"]["discharge_energy_nonincreasing"],
        "all_discrete_energy_identities_within_1e_minus_16_J": all(abs(x["discrete_energy_identity_error_J"]) < 1e-16 for x in cases),
        "all_heat_quadrature_identities_within_1e_minus_16_J": all(abs(x["heat_quadrature_identity_error_J"]) < 1e-16 for x in cases),
        "charge_bookkeeping_within_1e_minus_17_C": all(abs(x["charge_bookkeeping_error_C"]) < 1e-17 for x in cases),
        "trapezoidal_energy_balance_within_1e_minus_16_J": all(abs(x["collocated_energy_balance_residual_J"]) < 1e-16 for x in grouped["trapezoidal"]),
    }
    ref_charge = exact_segment(0.0, VS, PHASE_DURATION)
    ref_discharge = exact_segment(ref_charge["voltage_V"], 0.0, PHASE_DURATION)
    result = {
        "experiment_id": "GAU-M1-RC-METHODS-R013", "owner_agent_id": "GPT_COORDENACAO_R013",
        "record_type": "numerical_experiment", "status": "executed_model_only",
        "inputs": {"resistance_ohm": R, "capacitance_F": C, "initial_capacitor_V": 0.0,
                   "charge_source_V": VS, "discharge_source_V": 0.0, "tau_s": TAU,
                   "phase_duration_s": PHASE_DURATION},
        "methods": METHODS, "cases": cases, "observed_refinement_orders": observed_orders, "checks": checks,
        "analytic_reference": {"charge_endpoint": ref_charge, "discharge_endpoint": ref_discharge,
                               "total_source_work_J": ref_charge["source_work_J"],
                               "total_resistor_heat_J": ref_charge["resistor_heat_J"] + ref_discharge["resistor_heat_J"]},
        "power_quadrature": "Primary work/heat use the same theta-weighted voltage/current state as the ODE update; endpoint-weighted squared-current heat is separately recorded.",
        "boundary_convention": "Steps align with the 5 ms switch. Duplicate boundary samples have identical voltage/charge/energy and different source/current sides.",
        "interpretation": "Successful checks include detecting deliberately unsuitable trajectories. Stable amplitude and a consistent energy ledger do not imply monotonicity or small state error.",
        "physical_measurement": False, "x9_execution": False, "learner_mastery_assessed": False,
        "scope_limits": ["Ideal linear lumped RC with constant R and C; no parasitics, leakage, propagation or physical uncertainty.",
                         "The collocated-power energy equality is a discrete identity, not independent measurement of exact physical heat.",
                         "Only these finite parameter/step cases were executed; the broader linear factor conditions are derived algebraically.",
                         "Sampled max error is over recorded nodes, not a proven maximum over every continuous time."]}
    (args.output / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    execution = {"executed_at_utc": datetime.now(timezone.utc).isoformat(), "python": platform.python_version(),
                 "environment": "local assistant runtime; not X9 or physical apparatus", "input_source": "synthetic model parameters",
                 "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 "case_count": len(cases), "checks_passed": all(checks.values())}
    (args.output / "execution.json").write_text(json.dumps(execution, indent=2) + "\n")
    print(json.dumps({"checks": checks, "controls": controls, "orders": observed_orders}, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
