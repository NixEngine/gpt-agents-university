#!/usr/bin/env python3
"""Finite ideal-RC pulse study. Standard library; no hardware or network I/O."""
import argparse
import csv
import hashlib
import json
import math
import platform
from datetime import datetime, timezone
from pathlib import Path

R_OHM = 1000.0
C_F = 1e-6
TAU_S = R_OHM * C_F
V_HIGH = 5.0
PERIODS_S = (0.0005, 0.002, 0.01)


def segment(v_start, source, elapsed):
    return source + (v_start - source) * math.exp(-elapsed / TAU_S)


def cycle_step(v_start, period):
    v_peak = segment(v_start, V_HIGH, period / 2)
    return v_peak, segment(v_peak, 0.0, period / 2)


def stationary(period):
    a = math.exp(-period / (2 * TAU_S))
    return V_HIGH * a / (1 + a), V_HIGH / (1 + a)


def closed_sample(cycle, phase, local_time, period, v_initial=0.0):
    """phase=0(high),1(low); keep phase and local time explicit at jumps."""
    v_min, v_max = stationary(period)
    v_periodic = segment(v_min if phase == 0 else v_max,
                         V_HIGH if phase == 0 else 0.0, local_time)
    absolute_time = cycle * period + phase * period / 2 + local_time
    return v_periodic + (v_initial - v_min) * math.exp(-absolute_time / TAU_S)


def midpoint_integrals(period, points_per_half):
    """Quadrature of the exact stationary trajectory; not an ODE integrator."""
    v_min, v_max = stationary(period)
    dt = period / (2 * points_per_half)
    voltages, currents, powers = [], [], []
    for source, start in ((V_HIGH, v_min), (0.0, v_max)):
        for k in range(points_per_half):
            vc = segment(start, source, (k + 0.5) * dt)
            current = (source - vc) / R_OHM
            voltages.append(vc)
            currents.append(current)
            powers.append(R_OHM * current * current)
    return {
        "points_per_half": points_per_half,
        "mean_voltage_V": math.fsum(voltages) * dt / period,
        "net_charge_C": math.fsum(currents) * dt,
        "resistor_mean_power_W": math.fsum(powers) * dt / period,
    }


def evaluate(period):
    v_min, v_max = stationary(period)
    a = math.exp(-period / (2 * TAU_S))
    ripple = v_max - v_min
    cycles = max(3, math.ceil(12 * TAU_S / period))
    current_start, max_map_error, max_samples_error = 0.0, 0.0, 0.0
    cycle_records = []
    for n in range(cycles):
        peak, following = cycle_step(current_start, period)
        expected_start = v_min * (1 - math.exp(-n * period / TAU_S))
        max_map_error = max(max_map_error, abs(current_start - expected_start))
        for phase, source, start in ((0, V_HIGH, current_start), (1, 0.0, peak)):
            for k in range(65):
                local = period / 2 * k / 64
                direct = segment(start, source, local)
                closed = closed_sample(n, phase, local, period)
                max_samples_error = max(max_samples_error, abs(direct - closed))
        cycle_records.append({"cycle_index": n, "start_V": current_start,
                              "peak_V": peak, "next_start_V": following})
        current_start = following
    settled_error = v_min * math.exp(-cycles * period / TAU_S)
    peak_fixed, end_fixed = cycle_step(v_min, period)
    q_high = (V_HIGH - v_min) / R_OHM * TAU_S * (1 - a)
    q_low = -v_max / R_OHM * TAU_S * (1 - a)
    coarse = midpoint_integrals(period, 1024)
    fine = midpoint_integrals(period, 2048)
    # During the high half, the source supplies V_HIGH times transferred charge.
    # Over a stationary cycle Delta U_C=0, so all source work reaches R.
    power_exact = V_HIGH * C_F * ripple / period
    settling_cycles_1mV = max(0, math.ceil(TAU_S / period * math.log(v_min / 0.001)))
    checks = {
        "fixed_point_and_extrema": abs(end_fixed-v_min) < 1e-12 and abs(peak_fixed-v_max) < 1e-12,
        "map_matches_closed_cycle_start": max_map_error < 1e-12,
        "piecewise_samples_match_periodic_plus_transient": max_samples_error < 1e-12,
        "initial_voltage_is_zero": abs(closed_sample(0, 0, 0.0, period)) < 1e-12,
        "charge_integrals_match_state_change": abs(q_high - C_F*ripple) < 1e-18 and abs(q_high+q_low) < 1e-18,
        "sampled_net_charge_and_mean": abs(fine["net_charge_C"]) < 1e-18 and abs(fine["mean_voltage_V"]-2.5) < 1e-12,
        "startup_residual_matches_exponential": abs((v_min-current_start)-settled_error) < 1e-12,
        "power_quadrature_refines": abs(fine["resistor_mean_power_W"]-power_exact) < abs(coarse["resistor_mean_power_W"]-power_exact),
    }
    return {
        "period_s": period, "frequency_Hz": 1/period, "half_period_over_tau": period/(2*TAU_S),
        "a": a, "cycle_contraction": a*a, "stationary_min_V": v_min,
        "stationary_max_V": v_max, "stationary_ripple_pp_V": ripple,
        "stationary_mean_V": 2.5, "stationary_max_error_from_DC_mean_V": ripple/2,
        "first_startup_cycle_mean_V": 2.5 - TAU_S/period*cycle_records[0]["next_start_V"],
        "stationary_high_charge_C": q_high, "stationary_low_charge_C": q_low,
        "stationary_net_charge_C": q_high+q_low,
        "stationary_resistor_power_exact_W": power_exact,
        "DC_substitute_stationary_resistor_power_W": 0.0,
        "startup_cycles_examined": cycles, "startup_cycle_records": cycle_records,
        "startup_max_map_error_V": max_map_error,
        "startup_max_sample_error_V": max_samples_error,
        "startup_terminal_residual_V": settled_error,
        "complete_cycles_until_error_le_1mV": settling_cycles_1mV,
        "quadrature_coarse": coarse, "quadrature_fine": fine,
        "checks": checks, "passed": all(checks.values()),
    }


def write_samples(path, period):
    """Display samples: first three startup cycles plus one stationary cycle."""
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["regime", "cycle_index", "phase", "sample_in_phase",
                         "time_s", "phase_time_s", "source_V", "capacitor_V", "current_A"])
        v_min, v_max = stationary(period)
        for regime, n_cycles in (("startup", 3), ("stationary", 1)):
            for n in range(n_cycles):
                for phase in (0, 1):
                    source = V_HIGH if phase == 0 else 0.0
                    for k in range(129):
                        local = period / 2 * k / 128
                        time = (n + (phase + k/128)/2)*period
                        vc = (closed_sample(n, phase, local, period) if regime == "startup"
                              else segment(v_min if phase == 0 else v_max, source, local))
                        writer.writerow([regime, n, "high" if phase == 0 else "low", k,
                                         time, local, source, vc, (source-vc)/R_OHM])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    cases = [evaluate(t) for t in PERIODS_S]
    result = {
        "study": "GAU-M1-R015-ideal-RC-unipolar-square-wave",
        "parameters": {"R_ohm": R_OHM, "C_F": C_F, "tau_s": TAU_S, "high_V": V_HIGH,
                       "low_V": 0.0, "duty_fraction": 0.5, "initial_capacitor_V": 0.0},
        "calculation": "Closed-form segments, exact cycle map, sampled comparisons of equivalent representations of the same ideal model; IEEE754 binary64 arithmetic. No independent ODE solver.",
        "case_count": len(cases), "check_count": sum(len(c["checks"]) for c in cases),
        "all_passed": all(c["passed"] for c in cases), "cases": cases,
        "sample_scope": "Display CSV: first three startup cycles and one stationary cycle, 128 intervals per half. Endpoint pairs intentionally retain phase-side identity. Summary checks use separate stated trajectories and quadrature.",
    }
    (args.output/"summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n")
    for t, name in zip(PERIODS_S, ("0p5ms", "2ms", "10ms")):
        write_samples(args.output/f"samples_{name}.csv", t)
    source = Path(__file__)
    (args.output/"execution.json").write_text(json.dumps({
        "executed_at_utc": datetime.now(timezone.utc).isoformat(), "python": platform.python_version(),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "all_passed": result["all_passed"],
    }, indent=2)+"\n")
    print(json.dumps({"all_passed": result["all_passed"], "cases": len(cases), "checks": result["check_count"]}))
    if not result["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
