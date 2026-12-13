#!/usr/bin/env python3
"""W005 steady insulation budget. Standard library; no transients, CFD or products."""
import csv
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def write_csv(name, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)


def calculate(cfg, thickness_mm, conductivity, ambient_C, bridges, generated):
    if thickness_mm < 0 or conductivity <= 0 or bridges < 0 or generated < 0:
        raise ValueError("Invalid thermal parameter")
    r_internal = cfg["internal_area_resistance_m2_K_W"]
    r_layer = thickness_mm / 1000 / conductivity
    r_external = 1 / cfg["external_h_W_m2_K"]
    r_area = r_internal + r_layer + r_external
    g_wall = cfg["area_m2"] / r_area
    g_total = g_wall + bridges
    delta_t = cfg["core_temperature_C"] - ambient_C
    if delta_t < 0:
        raise ValueError("This finite comparison assumes core warmer than ambient")
    wall_loss = g_wall * delta_t
    bridge_loss = bridges * delta_t
    envelope_loss = wall_loss + bridge_loss
    signed_residual = generated - envelope_loss
    core_deficit = max(0.0, -signed_residual)
    residual = max(0.0, signed_residual)
    demand = cfg["subsystems_thermal_demand_W"]
    eta = cfg["useful_transfer_efficiency_scenario"]
    if not 0 < eta <= 1:
        raise ValueError("Transfer efficiency must be in (0,1]")
    upper_delivered = min(demand, residual)
    useful_capacity = eta * residual
    delivered = min(demand, useful_capacity)
    # Dispatch only the heat needed/available for the requested service.
    # Undispatched heat still needs a rejection path to hold the core at 20 C.
    dispatched = delivered / eta
    transport_loss = dispatched - delivered
    rejection_required = max(0.0, residual - dispatched)
    balance = generated + core_deficit - envelope_loss - delivered - transport_loss - rejection_required
    upper_balance = generated + core_deficit - envelope_loss - upper_delivered - max(0.0, residual - demand)
    return {
        "thickness_mm": thickness_mm, "conductivity_assumed_W_m_K": conductivity,
        "core_temperature_C": cfg["core_temperature_C"], "ambient_C": ambient_C,
        "delta_temperature_K": delta_t, "area_m2": cfg["area_m2"],
        "R_internal_area_m2_K_W": r_internal, "R_layer_area_m2_K_W": r_layer,
        "R_external_area_m2_K_W": r_external, "R_total_area_m2_K_W": r_area,
        "wall_conductance_W_K": g_wall, "bridge_conductance_W_K": bridges,
        "total_conductance_W_K": g_total, "wall_loss_W": wall_loss,
        "bridge_loss_W": bridge_loss, "total_envelope_loss_W": envelope_loss,
        "generated_heat_assumed_in_core_W": generated,
        "signed_heat_after_envelope_W": signed_residual,
        "core_holding_heat_deficit_W": core_deficit,
        "residual_heat_upper_bound_W": residual,
        "subsystems_thermal_demand_W": demand,
        "upper_bound_delivered_to_subsystems_W": upper_delivered,
        "upper_bound_subsystem_deficit_W": demand - upper_delivered,
        "upper_bound_rejection_after_subsystems_W": max(0.0, residual - demand),
        "useful_transfer_efficiency_assumed": eta,
        "useful_capacity_after_transfer_W": useful_capacity,
        "delivered_to_subsystems_W": delivered,
        "subsystems_heat_deficit_W": max(0.0, demand - delivered),
        "dispatched_heat_from_core_W": dispatched,
        "transport_loss_on_dispatched_heat_W": transport_loss,
        "additional_heat_rejection_required_W": rejection_required,
        "core_and_subsystem_budgets_satisfied": core_deficit < 1e-9 and demand - delivered < 1e-9,
        "energy_balance_residual_W": balance, "upper_energy_balance_residual_W": upper_balance,
    }


def verify(cfg, rows):
    for r in rows:
        assert abs(r["energy_balance_residual_W"]) < 1e-10
        assert abs(r["upper_energy_balance_residual_W"]) < 1e-10
        assert r["delivered_to_subsystems_W"] <= r["residual_heat_upper_bound_W"] + 1e-10
        assert r["dispatched_heat_from_core_W"] <= r["residual_heat_upper_bound_W"] + 1e-10
        if r["core_holding_heat_deficit_W"] > 0:
            assert r["delivered_to_subsystems_W"] == r["additional_heat_rejection_required_W"] == 0
    comparisons = 0
    for conductivity, ambient, bridges, generated in itertools.product(
        cfg["conductivities_assumed_W_m_K"], cfg["ambient_temperatures_C"],
        cfg["thermal_bridge_conductances_W_K"], cfg["generated_heat_scenarios_W"]):
        selected = sorted((r for r in rows if r["conductivity_assumed_W_m_K"] == conductivity
                           and r["ambient_C"] == ambient and r["bridge_conductance_W_K"] == bridges
                           and r["generated_heat_assumed_in_core_W"] == generated), key=lambda r:r["thickness_mm"])
        assert all(a["total_envelope_loss_W"] > b["total_envelope_loss_W"] for a,b in zip(selected,selected[1:]))
        comparisons += 1
    # With zero thickness, conductivity cannot change the reference result.
    zero = [r for r in rows if r["thickness_mm"] == 0 and r["ambient_C"] == -40
            and r["bridge_conductance_W_K"] == 0.1 and r["generated_heat_assumed_in_core_W"] == 105]
    assert len({r["total_envelope_loss_W"] for r in zero}) == 1
    return {"scenarios": len(rows), "monotonic_thickness_groups_checked": comparisons,
            "zero_thickness_independent_of_conductivity": True,
            "maximum_absolute_energy_residual_W": max(abs(r["energy_balance_residual_W"]) for r in rows),
            "maximum_absolute_upper_energy_residual_W": max(abs(r["upper_energy_balance_residual_W"]) for r in rows),
            "all_checks_passed": True}


def main():
    cfg = json.loads((HERE / "configuracao_w005.json").read_text(encoding="utf-8"))
    rows = []
    for values in itertools.product(cfg["thicknesses_mm"], cfg["conductivities_assumed_W_m_K"],
                                    cfg["ambient_temperatures_C"], cfg["thermal_bridge_conductances_W_K"],
                                    cfg["generated_heat_scenarios_W"]):
        rows.append({"case_id": len(rows)+1, **calculate(cfg, *values)})
    checks = verify(cfg, rows)
    selected = [r for r in rows if r["conductivity_assumed_W_m_K"] == 0.03 and r["ambient_C"] == -40
                and r["bridge_conductance_W_K"] == 0.1]
    write_csv("cenarios_isolamento_w005.csv", rows)
    write_csv("resumo_isolamento_w005.csv", selected)
    (HERE / "verificacoes_w005.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps(checks, indent=2))
    print(json.dumps([{k:r[k] for k in ("thickness_mm", "generated_heat_assumed_in_core_W", "total_envelope_loss_W", "core_holding_heat_deficit_W", "useful_capacity_after_transfer_W", "delivered_to_subsystems_W", "additional_heat_rejection_required_W")} for r in selected], indent=2))


if __name__ == "__main__":
    main()
