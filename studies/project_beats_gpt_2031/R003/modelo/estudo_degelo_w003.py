#!/usr/bin/env python3
"""W003: finite conditional deicing budget. Standard library; no CFD or hardware control."""
import copy
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_HASH = "1a249d8c4d96718729d73e54dacbd4b800cc26ab1edcb0bf23360eba0178ee9c"


def write_csv(name, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def calculate(cfg, thermal, schedule, power, wind, control=None):
    ice = cfg["ice_reference"]
    design = cfg["thermal_design_assumptions"]
    ctl = {**cfg["control_design_assumptions"], **(control or {})}
    area = design["area_per_zone_m2"]
    zones = design["total_zones"]
    simultaneous = schedule["simultaneous_zones"]
    if zones % simultaneous:
        raise ValueError("This comparison requires whole equal batches")
    batches = zones // simultaneous
    pulse = thermal["pulse_s"]
    delta_t = ice["melting_temperature_C"] - thermal["ambient_C"]
    if delta_t < 0:
        raise ValueError("Reference is ice initially at or below its melting point")
    mass = ice["density_kg_m3"] * area * thermal["ice_thickness_mm"] / 1000
    sensible = mass * ice["specific_heat_J_kg_K"] * delta_t
    latent = mass * ice["latent_heat_J_kg"]
    convective = thermal["h_assumed_W_m2_K"] * area * delta_t
    thermal_zone_J = sensible + latent + convective * pulse
    batch_heat_W = simultaneous * thermal_zone_J / pulse
    recoverable = (power["compute_W"] * design["waste_heat_fraction_of_compute_power"]
                   * design["waste_heat_recovery_fraction"]
                   if power["warm_path_confirmed"] else 0.0)
    recovered_W = min(recoverable, batch_heat_W)
    eta = design["heater_delivery_efficiency"]
    heater_required = max(0.0, batch_heat_W - recovered_W) / eta
    heater_limit = design["heater_limit_per_zone_W"] * simultaneous
    heater_shortfall = max(0.0, heater_required - heater_limit)
    events = ctl["actuation_events_per_cycle"]
    act_seconds = events * ctl["actuation_duration_per_event_s"]
    act_energy = events * ctl["actuation_energy_per_event_J"]
    act_power = act_energy / act_seconds
    heated_seconds = batches * pulse
    drain_seconds = batches * design["drain_verification_per_batch_s"]
    cycle_seconds = act_seconds + heated_seconds + drain_seconds
    period = design["repeat_period_s"]
    idle_seconds = max(0.0, period - cycle_seconds)
    full_gross = float(wind["electrical_gross_bus_W"])
    wind_aux = float(wind["total_aux_budget_W"])
    fraction = power["remaining_gross_fraction_during_cycle"]
    base_load = wind_aux + ctl["additional_icing_supervisor_W"] + power["compute_W"]
    phases = []
    for phase, duration, added, gross in (
        ("actuation_total", act_seconds, act_power, full_gross * fraction),
        ("heated_batches_total", heated_seconds, heater_required, full_gross * fraction),
        ("drain_verify_total", drain_seconds, 0.0, full_gross * fraction),
        ("idle_until_repeat", idle_seconds, 0.0, full_gross),
    ):
        load = base_load + added
        deficit = load - gross
        phases.append({"phase": phase, "duration_s": duration,
                       "wind_gross_W": gross, "load_requested_W": load,
                       "signed_load_minus_wind_W": deficit,
                       "battery_discharge_required_W": max(0.0, deficit),
                       "battery_power_shortfall_W": max(0.0, deficit - power["battery_bus_power_limit_W"]),
                       "battery_discharge_Wh_no_recharge": max(0.0, deficit) * duration / 3600,
                       "surplus_possible_Wh": max(0.0, -deficit) * duration / 3600})
    load_Wh = sum(p["load_requested_W"] * p["duration_s"] / 3600 for p in phases)
    wind_Wh = sum(p["wind_gross_W"] * p["duration_s"] / 3600 for p in phases)
    draw_Wh = sum(p["battery_discharge_Wh_no_recharge"] for p in phases)
    surplus_Wh = sum(p["surplus_possible_Wh"] for p in phases)
    power_shortfall = max(p["battery_power_shortfall_W"] for p in phases)
    energy_shortfall = max(0.0, draw_Wh - power["battery_available_at_bus_Wh"])
    heater_Wh = heater_required * heated_seconds / 3600
    lost_wind_Wh = full_gross * (1 - fraction) * cycle_seconds / 3600
    incremental_cycle_Wh = heater_Wh + act_energy / 3600 + lost_wind_Wh
    above_base_W = full_gross - base_load
    max_cycles_energy = max(0.0, above_base_W / incremental_cycle_Wh) if incremental_cycle_Wh else None
    row = {
        "thermal_case": thermal["id"], "schedule": schedule["id"], "power_case": power["id"],
        "control_case": ctl.get("id", "C_base"), "layout_W001": power["layout"], "wind_m_s": power["wind_m_s"],
        "area_per_zone_m2": area, "total_zones": zones, "simultaneous_zones": simultaneous,
        "ice_thickness_mm": thermal["ice_thickness_mm"], "ambient_C": thermal["ambient_C"],
        "h_assumed_W_m2_K": thermal["h_assumed_W_m2_K"], "pulse_per_batch_s": pulse,
        "ice_mass_per_zone_kg": mass, "sensible_per_zone_J": sensible,
        "fusion_per_zone_J": latent, "convective_per_zone_W": convective,
        "full_melt_reference_per_zone_Wh": (sensible + latent) / 3600,
        "thermal_with_convection_per_zone_Wh": thermal_zone_J / 3600,
        "thermal_cycle_Wh": zones * thermal_zone_J / 3600,
        "compute_load_W": power["compute_W"], "warm_path_confirmed": power["warm_path_confirmed"],
        "recoverable_waste_heat_W": recoverable, "used_waste_heat_during_pulse_W": recovered_W,
        "used_waste_heat_cycle_Wh": recovered_W * heated_seconds / 3600,
        "heater_electrical_required_W": heater_required, "heater_limit_W": heater_limit,
        "heater_limit_shortfall_W": heater_shortfall,
        "thermal_shortfall_at_heater_limit_cycle_Wh": heater_shortfall * eta * heated_seconds / 3600,
        "heater_electrical_cycle_Wh": heater_Wh, "actuation_cycle_Wh": act_energy / 3600,
        "additional_icing_supervisor_W": ctl["additional_icing_supervisor_W"],
        "wind_aux_already_in_W001_W": wind_aux, "wind_full_gross_W": full_gross,
        "wind_full_net_W001_W": float(wind["electrical_net_bus_W"]),
        "wind_gross_fraction_during_cycle": fraction,
        "cycle_s": cycle_seconds, "heated_total_s": heated_seconds,
        "repeat_period_s": period, "heater_active_duty": heated_seconds / period,
        "module_restricted_duty": cycle_seconds / period,
        "heater_average_over_period_W": heater_Wh * 3600 / period,
        "total_requested_average_W": load_Wh * 3600 / period,
        "wind_average_over_period_W": wind_Wh * 3600 / period,
        "signed_average_wind_minus_load_W": (wind_Wh - load_Wh) * 3600 / period,
        "battery_peak_required_W": max(p["battery_discharge_required_W"] for p in phases),
        "battery_peak_limit_W": power["battery_bus_power_limit_W"],
        "battery_power_shortfall_W": power_shortfall,
        "battery_discharge_Wh_no_recharge": draw_Wh,
        "battery_available_at_bus_Wh": power["battery_available_at_bus_Wh"],
        "battery_energy_shortfall_Wh": energy_shortfall,
        "signed_net_energy_draw_Wh": load_Wh - wind_Wh,
        "surplus_potential_Wh_no_charge_model": surplus_Wh,
        "max_cycles_per_hour_energy_bound": max_cycles_energy,
        "max_cycles_per_hour_schedule_bound": 3600 / cycle_seconds,
        "budget_feasible_under_assumptions": (heater_shortfall < 1e-9 and power_shortfall < 1e-9
            and energy_shortfall < 1e-9 and cycle_seconds <= period),
        "thermal_balance_residual_Wh": zones * thermal_zone_J / 3600 - eta * heater_Wh - recovered_W * heated_seconds / 3600,
        "electrical_balance_residual_Wh": wind_Wh + draw_Wh - load_Wh - surplus_Wh,
    }
    return row, phases


def verify(cfg, rows):
    for r in rows:
        assert abs(r["thermal_balance_residual_Wh"]) < 1e-10
        assert abs(r["electrical_balance_residual_Wh"]) < 1e-10
        assert 0 <= r["used_waste_heat_during_pulse_W"] <= r["compute_load_W"]
        if not r["warm_path_confirmed"] or r["compute_load_W"] == 0:
            assert r["used_waste_heat_during_pulse_W"] == 0
        assert r["heater_electrical_required_W"] >= 0
        if r["budget_feasible_under_assumptions"]:
            assert r["heater_limit_shortfall_W"] == r["battery_power_shortfall_W"] == r["battery_energy_shortfall_Wh"] == 0
    return {"thermal_max_abs_residual_Wh": max(abs(r["thermal_balance_residual_Wh"]) for r in rows),
            "electrical_max_abs_residual_Wh": max(abs(r["electrical_balance_residual_Wh"]) for r in rows),
            "rows_checked": len(rows), "no_heat_when_compute_off_or_path_missing": True}


def main():
    cfg = json.loads((HERE / "configuracao_w003.json").read_text())
    source = HERE / "fonte_W001_resumo_referencia.csv"
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_HASH:
        raise ValueError("W001 input snapshot differs from documented source")
    with source.open() as f:
        winds = {(r["layout"], float(r["wind_speed_m_s"])): r for r in csv.DictReader(f)}
    rows, all_phases = [], []
    for thermal, schedule, power in itertools.product(cfg["thermal_cases"], cfg["schedules"], cfg["power_cases"]):
        row, phases = calculate(cfg, thermal, schedule, power, winds[(power["layout"], power["wind_m_s"])])
        case = len(rows) + 1
        rows.append({"case_id": case, **row})
        all_phases.extend({"case_id": case, **p} for p in phases)
    sensitivity = []
    for ctl in cfg["control_sensitivity"]:
        row, _ = calculate(cfg, cfg["thermal_cases"][1], cfg["schedules"][0], cfg["power_cases"][1], winds[("H6", 10)], ctl)
        sensitivity.append(row)
    checks = verify(cfg, rows + sensitivity)
    checks["source_W001_sha256"] = SOURCE_HASH
    checks["main_rows"] = len(rows)
    checks["phase_rows"] = len(all_phases)
    write_csv("cenarios_w003.csv", rows)
    write_csv("fases_orcamento_w003.csv", all_phases)
    write_csv("sensibilidade_controle.csv", sensitivity)
    selected = [r for r in rows if r["thermal_case"] == "T2_base" and r["power_case"] in ("P2_H6_V10", "P4_compute_recuperado", "P5_compute_sem_caminho", "P6_compute_desligado")]
    write_csv("resumo_w003.csv", selected)
    (HERE / "resumo_w003.json").write_text(json.dumps(selected, ensure_ascii=False, indent=2) + "\n")
    (HERE / "verificacoes_w003.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(checks, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
