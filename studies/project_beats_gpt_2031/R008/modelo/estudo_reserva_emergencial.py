"""W016: pure standard-library energy/thermal envelopes, all rows preserved.

Run from any directory: python estudo_reserva_emergencial.py
The companion plotting script uses matplotlib but does not change calculations.
"""
from __future__ import annotations
from collections import Counter
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "configuracao_w016.json"


def validate(p):
    for k in ("total_nominal_energy_wh", "transition_and_checkpoint_energy_at_bus_wh",
              "zone_thermal_conductance_w_per_k", "nonheating_bus_power_w"):
        if not math.isfinite(p[k]) or p[k] < 0:
            raise ValueError(f"{k} must be finite and nonnegative")
    for k in ("emergency_fraction_of_total", "state_of_health_fraction", "usable_soc_window_fraction",
              "conditional_available_capacity_fraction", "recovered_fraction_of_nonheating_power"):
        if not math.isfinite(p[k]) or not 0 <= p[k] <= 1:
            raise ValueError(f"{k} must be in [0, 1]")
    for k in ("bus_conversion_efficiency", "heater_to_zone_efficiency"):
        if not math.isfinite(p[k]) or not 0 < p[k] <= 1:
            raise ValueError(f"{k} must be in (0, 1]")
    n, connected = p["installed_reserve_modules"], p["connected_reserve_modules"]
    if not isinstance(n, int) or n <= 0 or not isinstance(connected, int) or not 0 <= connected <= n:
        raise ValueError("Connected modules must be an integer between zero and installed modules")
    for k in ("ambient_c", "protected_zone_minimum_c", "protected_zone_maximum_c"):
        if not math.isfinite(p[k]):
            raise ValueError(f"{k} must be finite")
    if p["ambient_c"] > p["protected_zone_minimum_c"]:
        raise ValueError("Warm-ambient cooling is outside this heating-only envelope")
    if p["protected_zone_maximum_c"] <= p["protected_zone_minimum_c"]:
        raise ValueError("Maximum protected-zone temperature must exceed its minimum")


def solve(p, case_id):
    validate(p)
    reserve_wh = p["total_nominal_energy_wh"] * p["emergency_fraction_of_total"]
    connected_wh = reserve_wh * p["connected_reserve_modules"] / p["installed_reserve_modules"]
    bus_wh = connected_wh * p["state_of_health_fraction"] * p["usable_soc_window_fraction"]
    bus_wh *= p["conditional_available_capacity_fraction"] * p["bus_conversion_efficiency"]
    transition_wh = p["transition_and_checkpoint_energy_at_bus_wh"]
    net_wh = max(0.0, bus_wh - transition_wh)
    heat_loss_w = p["zone_thermal_conductance_w_per_k"] * (p["protected_zone_minimum_c"] - p["ambient_c"])
    recoverable_w = p["recovered_fraction_of_nonheating_power"] * p["nonheating_bus_power_w"]
    heat_used_w = min(heat_loss_w, recoverable_w)
    heater_w = max(0.0, heat_loss_w - recoverable_w) / p["heater_to_zone_efficiency"]
    total_w = p["nonheating_bus_power_w"] + heater_w
    heat_input_w = recoverable_w + heater_w * p["heater_to_zone_efficiency"]
    ua = p["zone_thermal_conductance_w_per_k"]
    equilibrium_c = p["ambient_c"] + heat_input_w / ua if ua > 0.0 else None
    rejection_at_max_w = ua * (p["protected_zone_maximum_c"] - p["ambient_c"])
    additional_rejection_w = max(0.0, heat_input_w - rejection_at_max_w)
    required_ua = heat_input_w / (p["protected_zone_maximum_c"] - p["ambient_c"])
    additional_ua = max(0.0, required_ua - ua)
    if additional_rejection_w > 1e-12:
        thermal_status = "additional_heat_rejection_required"
    elif ua == 0.0:
        thermal_status = "zero_conductance_equilibrium_unspecified"
    else:
        thermal_status = "stationary_temperature_bounds_satisfied"
    if p["connected_reserve_modules"] == 0:
        status, runtime_h = "no_connected_reserve", 0.0
    elif bus_wh < transition_wh:
        status, runtime_h = "transition_energy_insufficient", 0.0
    elif net_wh == 0.0:
        status, runtime_h = "no_energy_after_transition", 0.0
    elif total_w == 0.0:
        status, runtime_h = "zero_load_model_incomplete", None
    else:
        status, runtime_h = "conditional_energy_duration", net_wh / total_w
    return {
        "case_id": case_id, **p,
        "installed_emergency_nominal_wh": reserve_wh,
        "connected_emergency_nominal_wh": connected_wh,
        "usable_energy_at_bus_wh": bus_wh,
        "transition_energy_deficit_wh": max(0.0, transition_wh - bus_wh),
        "energy_after_transition_wh": net_wh,
        "zone_heat_loss_w": heat_loss_w,
        "recoverable_load_heat_w": recoverable_w,
        "load_heat_used_w": heat_used_w,
        "load_heat_above_minimum_requirement_w": max(0.0, recoverable_w - heat_loss_w),
        "heater_bus_power_w": heater_w,
        "total_bus_power_w": total_w,
        "heat_input_to_zone_w": heat_input_w,
        "stationary_equilibrium_c": equilibrium_c,
        "heat_rejection_at_maximum_w": rejection_at_max_w,
        "unmodeled_additional_heat_rejection_w": additional_rejection_w,
        "required_total_conductance_at_maximum_w_per_k": required_ua,
        "required_additional_conductance_at_maximum_w_per_k": additional_ua,
        "thermal_status": thermal_status,
        "thermal_screened_duration_h": runtime_h if status == "conditional_energy_duration" and thermal_status == "stationary_temperature_bounds_satisfied" else None,
        "minimum_heat_requirement_residual_w": heat_used_w + heater_w * p["heater_to_zone_efficiency"] - heat_loss_w,
        "conditional_duration_h": runtime_h,
        "status": status,
        "energy_balance_residual_wh": None if runtime_h is None or status != "conditional_energy_duration" else net_wh - total_w * runtime_h,
    }


def grid(reference, axes, prefix):
    keys = list(axes)
    rows = []
    for i, values in enumerate(itertools.product(*(axes[k] for k in keys)), 1):
        rows.append(solve({**reference, **dict(zip(keys, values))}, f"{prefix}{i:04d}"))
    return rows


def write_csv(name, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def compact(row):
    keys = ("case_id", "connected_reserve_modules", "ambient_c", "zone_thermal_conductance_w_per_k",
            "nonheating_bus_power_w", "usable_energy_at_bus_wh", "energy_after_transition_wh",
            "heater_bus_power_w", "total_bus_power_w", "conditional_duration_h", "status")
    keys += ("stationary_equilibrium_c", "unmodeled_additional_heat_rejection_w", "thermal_status", "thermal_screened_duration_h")
    return {k: row[k] for k in keys}


def main():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    reference = cfg["reference"]
    main_rows = grid(reference, cfg["main_grid"], "W016M")
    aging_rows = grid(reference, cfg["aging_grid"], "W016A")
    assert math.isclose(sum(cfg["capsule_allocation_nominal_wh"].values()), reference["total_nominal_energy_wh"], abs_tol=1e-12)
    capsule_axes = cfg["capsule_grid"]
    capsule_rows = []
    pool_labels = {20.0: "local_active_capsule_only", 100.0: "one_calf_only_comparator",
                   200.0: "two_calves_only_comparator", 220.0: "two_calves_plus_active_capsule"}
    for i, values in enumerate(itertools.product(*(capsule_axes[k] for k in capsule_axes)), 1):
        p = {**reference, **dict(zip(capsule_axes, values))}
        p["emergency_fraction_of_total"] = p["source_pool_nominal_wh"] / p["total_nominal_energy_wh"]
        p["installed_reserve_modules"], p["connected_reserve_modules"] = 1, 1
        p["pool_name"] = pool_labels[p["source_pool_nominal_wh"]]
        p["module_count_interpretation"] = "one_aggregate_available_energy_pool_not_physical_module_count"
        capsule_rows.append(solve(p, f"W016C{i:04d}"))
    baseline = {**reference, "connected_reserve_modules": 2, "ambient_c": -40.0,
                "zone_thermal_conductance_w_per_k": 0.3, "nonheating_bus_power_w": 3.0}
    edge_definitions = [
        ("W016E01", {"connected_reserve_modules": 0}),
        ("W016E02", {"state_of_health_fraction": 0.0}),
        ("W016E03", {"nonheating_bus_power_w": 0.0, "zone_thermal_conductance_w_per_k": 0.0}),
        ("W016E04", {"nonheating_bus_power_w": 0.0}),
        ("W016E05", {"zone_thermal_conductance_w_per_k": 0.0}),
        ("W016E06", {"transition_and_checkpoint_energy_at_bus_wh": solve(baseline, "probe")["usable_energy_at_bus_wh"]}),
        ("W016E07", {"connected_reserve_modules": 1, "state_of_health_fraction": 0.6,
                       "usable_soc_window_fraction": 0.5, "conditional_available_capacity_fraction": 0.5,
                       "transition_and_checkpoint_energy_at_bus_wh": 20.0}),
    ]
    edge_rows = [solve({**baseline, **overrides}, tag) for tag, overrides in edge_definitions]
    outputs = {"W016_envelope_completo.csv": main_rows,
               "W016_saude_janela_completo.csv": aging_rows,
               "W016_casos_limite.csv": edge_rows,
               "W016_capsula_ativa_completo.csv": capsule_rows}
    for filename, rows in outputs.items():
        write_csv(filename, rows)
    reference_rows = [r for r in main_rows if r["conditional_available_capacity_fraction"] == 0.7
                      and r["ambient_c"] == -40.0 and r["zone_thermal_conductance_w_per_k"] == 0.3
                      and r["connected_reserve_modules"] > 0]
    no_thermal = [solve({**baseline, "zone_thermal_conductance_w_per_k": 0.0,
                        "nonheating_bus_power_w": p}, f"W016N{i}") for i, p in enumerate([1.0, 3.0, 8.0, 15.0], 1)]
    summary = {
        "schema": "GPT2031.W016.summary.v1",
        "config_sha256": hashlib.sha256(CONFIG.read_bytes()).hexdigest(),
        "row_counts": {name: len(rows) for name, rows in outputs.items()},
        "total_rows": sum(map(len, outputs.values())),
        "status_counts": {name: dict(Counter(r["status"] for r in rows)) for name, rows in outputs.items()},
        "thermal_status_counts": {name: dict(Counter(r["thermal_status"] for r in rows)) for name, rows in outputs.items()},
        "reference_scenarios": [compact(r) for r in reference_rows],
        "comparison_with_zero_thermal_conductance": [compact(r) for r in no_thermal],
        "edge_scenarios": [compact(r) for r in edge_rows],
        "capsule_allocation_nominal_wh": cfg["capsule_allocation_nominal_wh"],
        "capsule_reference_scenarios": [
            {"source_pool_nominal_wh": r["source_pool_nominal_wh"], "pool_name": r["pool_name"],
             "transition_and_checkpoint_energy_at_bus_wh": r["transition_and_checkpoint_energy_at_bus_wh"],
             **compact(r)}
            for r in capsule_rows if r["conditional_available_capacity_fraction"] == 0.7
            and r["transition_and_checkpoint_energy_at_bus_wh"] == 1.0
            and r["ambient_c"] == -40.0 and r["zone_thermal_conductance_w_per_k"] in (0.03, 0.1)
        ],
        "max_abs_energy_balance_residual_wh": max(abs(r["energy_balance_residual_wh"] or 0) for rows in outputs.values() for r in rows),
        "max_abs_minimum_heat_requirement_residual_w": max(abs(r["minimum_heat_requirement_residual_w"]) for rows in outputs.values() for r in rows),
        "interpretation": "Energy-only durations are conditional quotients, not demonstrated autonomy or LLM capabilities. The separate thermal-screened duration is null where additional heat rejection is required or equilibrium undefined. No connected source gives zero energy duration; zero modeled load with retained energy gives null, never infinite autonomy.",
    }
    (HERE / "W016_resumo.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"rows": summary["row_counts"], "total": summary["total_rows"],
                      "reference": summary["reference_scenarios"],
                      "max_energy_residual_wh": summary["max_abs_energy_balance_residual_wh"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
