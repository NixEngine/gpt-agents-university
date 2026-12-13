#!/usr/bin/env python3
"""W001/R002: preliminary, hypothetical wind-harvesting model (standard library).

No CFD, measured power curve, antenna/body aerodynamic solution or polar rating.
Global yaw is simplified using the positive normal component of relative velocity.
All inlet discs are coplanar, aligned and nonoverlapping in the reference case.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
from pathlib import Path


def area(diameter_mm):
    return math.pi * (diameter_mm / 1000.0) ** 2 / 4.0


def validate_config(cfg):
    ref = cfg["reference"]
    ct = ref["rotor_thrust_coefficient_reference"]
    assert 0 < ct < 1
    cp_disk_envelope = ct * (1 + math.sqrt(1 - ct)) / 2
    for s in cfg["performance_scenarios"].values():
        assert 0 <= s["Cp"] <= min(16 / 27, cp_disk_envelope)
        assert 0 < s["electromechanical_efficiency"] <= 1
    for m in cfg["modules"].values():
        assert 0 < m["rotor_diameter_mm"] < m["outer_diameter_mm"]
        assert m["depth_mm"] > 0 and m["control_budget_W"] >= 0
    for counts in cfg["layouts"].values():
        assert counts and all(k in cfg["modules"] and isinstance(n, int) and n > 0 for k, n in counts.items())
    return cp_disk_envelope


def electrical_cap(module, cfg):
    ref = cfg["reference"]
    base = cfg["performance_scenarios"]["base"]
    vn = ref["electrical_cap_reference_incident_speed_m_s"] * ref["local_velocity_factor"]
    return (0.5 * ref["air_density_kg_m3"] * area(module["rotor_diameter_mm"])
            * vn ** 3 * base["Cp"] * base["electromechanical_efficiency"])


def layout_properties(counts, cfg):
    rotor_area = sum(n * area(cfg["modules"][k]["rotor_diameter_mm"]) for k, n in counts.items())
    external_area = sum(n * area(cfg["modules"][k]["outer_diameter_mm"]) for k, n in counts.items())
    aux = sum(n * cfg["modules"][k]["control_budget_W"] for k, n in counts.items())
    return {
        "counts": "+".join(f"{n}x{k}" for k, n in counts.items()),
        "module_count": sum(counts.values()),
        "rotor_area_m2": rotor_area,
        "sum_external_discs_m2": external_area,
        "sum_frontal_annuli_m2": external_area - rotor_area,
        "module_aux_budget_W": aux,
        "electrical_cap_W": sum(n * electrical_cap(cfg["modules"][k], cfg) for k, n in counts.items()),
    }


def calculate(layout_id, counts, cfg, wind_speed, wind_yaw, density, k_local, scenario,
              body_vx=0.0, body_vy=0.0):
    vals = (wind_speed, wind_yaw, density, k_local, body_vx, body_vy)
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("Nonfinite inputs")
    if wind_speed < 0 or density <= 0 or not 0 <= k_local <= 1:
        raise ValueError("Inputs outside this model's domain")
    ref = cfg["reference"]
    perf = cfg["performance_scenarios"][scenario]
    props = layout_properties(counts, cfg)
    theta = math.radians(wind_yaw)
    wind_x, wind_y = wind_speed * math.cos(theta), wind_speed * math.sin(theta)
    rel_x, rel_y = wind_x - body_vx, wind_y - body_vy
    rel_speed = math.hypot(rel_x, rel_y)
    normal_incident = max(0.0, rel_x)
    if normal_incident < 1e-10:
        normal_incident = 0.0
    vn = k_local * normal_incident
    cp, eta = perf["Cp"], perf["electromechanical_efficiency"]
    wind_flux = 0.5 * density * props["rotor_area_m2"] * vn ** 3
    mechanical_potential = wind_flux * cp
    electrical_potential = mechanical_potential * eta
    if rel_speed < ref["cut_in_relative_speed_m_s"]:
        status = "abaixo_entrada"
    elif rel_speed >= ref["cut_out_relative_speed_m_s"]:
        status = "corte_superior"
    elif vn == 0:
        status = "sem_fluxo_normal"
    else:
        status = "geracao_limitada" if electrical_potential > props["electrical_cap_W"] else "geracao"
    active = status in ("geracao", "geracao_limitada")
    gross = min(electrical_potential, props["electrical_cap_W"]) if active else 0.0
    actual_mechanical = gross / eta
    curtailed = mechanical_potential - actual_mechanical
    conversion_loss = actual_mechanical - gross
    not_extracted = wind_flux - actual_mechanical
    aux = props["module_aux_budget_W"] + ref["supervisor_budget_W"]
    net = gross - aux
    # Reference loads, not a regime-dependent aerodynamic force solution.
    q_local = 0.5 * density * vn ** 2
    rotor_force = q_local * ref["rotor_thrust_coefficient_reference"] * props["rotor_area_m2"]
    ring_force = q_local * ref["annulus_drag_coefficient_reference"] * props["sum_frontal_annuli_m2"]
    frontal_force = rotor_force + ring_force
    closed_face_reference = (0.5 * density * rel_speed ** 2
                             * ref["closed_face_drag_coefficient_reference"] * props["sum_external_discs_m2"])
    body_aero_work = frontal_force * body_vx
    opposing_mechanical_load = max(0.0, -body_aero_work)
    rpms, reynolds = [], []
    for name in counts:
        d = cfg["modules"][name]["rotor_diameter_mm"] / 1000
        rpms.append(60 * ref["tip_speed_ratio_reference"] * vn / (math.pi * d))
        reynolds.append(density * vn * d / ref["dynamic_viscosity_reference_Pa_s"])
    return {
        "layout": layout_id, **props,
        "performance_scenario": scenario, "Cp_assumed": cp, "efficiency_assumed": eta,
        "density_kg_m3": density, "wind_speed_m_s": wind_speed, "wind_yaw_deg": wind_yaw,
        "wind_vx_m_s": wind_x, "wind_vy_m_s": wind_y, "body_vx_m_s": body_vx, "body_vy_m_s": body_vy,
        "relative_vx_m_s": rel_x, "relative_vy_m_s": rel_y, "relative_speed_m_s": rel_speed,
        "k_local_velocity_assumed": k_local, "normal_incident_velocity_m_s": normal_incident,
        "local_normal_velocity_m_s": vn, "control_state": status,
        "wind_flux_normal_W": wind_flux,
        "mechanical_potential_W": mechanical_potential,
        "electrical_potential_W": electrical_potential,
        "mechanical_extracted_controlled_W": actual_mechanical,
        "mechanical_potential_not_extracted_W": curtailed,
        "conversion_losses_W": conversion_loss,
        "wind_flux_not_extracted_W": not_extracted,
        "electrical_gross_bus_W": gross, "supervisor_budget_W": ref["supervisor_budget_W"],
        "total_aux_budget_W": aux, "electrical_net_bus_W": net,
        "positive_available_bus_W": max(0.0, net), "aux_supply_deficit_W": max(0.0, -net),
        "rotor_normal_force_reference_N": rotor_force,
        "annulus_normal_force_reference_N": ring_force,
        "frontal_normal_force_reference_N": frontal_force,
        "closed_face_aligned_force_reference_N": closed_face_reference,
        "aero_work_on_body_reference_W": body_aero_work,
        "opposing_mechanical_load_reference_W": opposing_mechanical_load,
        "net_less_opposing_mechanical_work_reference_W": net - opposing_mechanical_load,
        "reference_kinematic_rpm_min": min(rpms), "reference_kinematic_rpm_max": max(rpms),
        "Re_D_reference_min": min(reynolds), "Re_D_reference_max": max(reynolds),
        "energy_balance_residual_W": wind_flux - not_extracted - conversion_loss - gross,
    }


def verify(cfg, rows):
    envelope = validate_config(cfg)
    max_residual = 0.0
    for r in rows:
        tol = 1e-10
        assert r["electrical_gross_bus_W"] >= -tol
        assert r["mechanical_extracted_controlled_W"] <= r["wind_flux_normal_W"] * r["Cp_assumed"] + tol
        assert r["electrical_gross_bus_W"] <= r["electrical_cap_W"] + tol
        assert r["conversion_losses_W"] >= -tol
        assert math.isclose(r["electrical_net_bus_W"], r["electrical_gross_bus_W"] - r["total_aux_budget_W"], abs_tol=tol)
        max_residual = max(max_residual, abs(r["energy_balance_residual_W"]))
        assert abs(r["energy_balance_residual_W"]) <= tol
        if r["control_state"] in ("abaixo_entrada", "corte_superior", "sem_fluxo_normal"):
            assert r["electrical_gross_bus_W"] == 0
    ref = cfg["reference"]
    baseargs = (cfg, 10, 0, 1.225, 0.85, "base")
    equal = [calculate(n, cfg["layouts"][n], *baseargs) for n in ("T1_240", "T4_120", "T9_80")]
    assert math.isclose(equal[0]["rotor_area_m2"], equal[1]["rotor_area_m2"], abs_tol=1e-14)
    assert math.isclose(equal[0]["rotor_area_m2"], equal[2]["rotor_area_m2"], abs_tol=1e-14)
    assert math.isclose(equal[0]["electrical_gross_bus_W"], equal[2]["electrical_gross_bus_W"], abs_tol=1e-12)
    no_wind = calculate("T1_240", cfg["layouts"]["T1_240"], cfg, 0, 0, 1.225, 0.85, "base")
    assert no_wind["electrical_gross_bus_W"] == 0 and no_wind["electrical_net_bus_W"] < 0
    moving = calculate("T1_240", cfg["layouts"]["T1_240"], cfg, 0, 0, 1.225, 0.85, "base", -5, 0)
    assert moving["relative_speed_m_s"] == 5
    assert moving["net_less_opposing_mechanical_work_reference_W"] < 0
    removed = calculate("T1_240", cfg["layouts"]["T1_240"], cfg, 30, 0, 1.225, 0.85, "base")
    assert removed["electrical_gross_bus_W"] == 0 and removed["closed_face_aligned_force_reference_N"] > 0
    # Hand-computable area/power dimensional case, independent constants.
    assert math.isclose(area(1000), math.pi / 4, abs_tol=1e-14)
    # Cubic and quadratic laws before saturation with equal parameters.
    lo = calculate("T1_240", cfg["layouts"]["T1_240"], cfg, 4, 0, 1.225, 0.85, "base")
    hi = calculate("T1_240", cfg["layouts"]["T1_240"], cfg, 8, 0, 1.225, 0.85, "base")
    assert math.isclose(hi["electrical_potential_W"] / lo["electrical_potential_W"], 8, abs_tol=1e-12)
    assert math.isclose(hi["frontal_normal_force_reference_N"] / lo["frontal_normal_force_reference_N"], 4, abs_tol=1e-12)
    return {
        "status": "passed", "rows_checked": len(rows), "absolute_tolerance_W": 1e-10,
        "max_energy_balance_residual_W": max_residual,
        "ideal_disk_Cp_envelope_at_reference_Ct": envelope,
        "checks": ["power and loss bounds", "energy bookkeeping", "signed net after auxiliary budget",
                   "equal rotor area for 1x240, 4x120, 9x80", "zero wind", "wind relative to body motion",
                   "motion through still air does not produce net work in reference case",
                   "cutout stops generation, not aerodynamic loading", "diameter units",
                   "cubic power and quadratic force scaling below saturation"],
        "meaning": "Numerical/internal consistency of stated hypothetical model, not hardware, CFD or physical validation"
    }


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=root / "configuracao.json")
    parser.add_argument("--out", type=Path, default=root)
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    validate_config(cfg)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    entities = {**cfg["layouts"], **{"unit_" + k: {k: 1} for k in cfg["modules"]}}
    g = cfg["grid"]
    rows = []
    for name, counts in entities.items():
        for v, rho, yaw, k, scenario in itertools.product(
                g["incident_speeds_m_s"], g["air_densities_kg_m3"], g["yaw_angles_deg"],
                g["local_velocity_factors"], g["performance_scenarios"]):
            rows.append(calculate(name, counts, cfg, v, yaw, rho, k, scenario))
    checks = verify(cfg, rows)
    write_csv(out / "varredura_completa.csv", rows)
    summary = [r for r in rows if r["layout"] in cfg["layouts"] and r["wind_speed_m_s"] in (6, 10, 15)
               and r["density_kg_m3"] == 1.225 and r["wind_yaw_deg"] == 0
               and r["k_local_velocity_assumed"] == 0.85 and r["performance_scenario"] == "base"]
    write_csv(out / "resumo_referencia.csv", summary)
    write_json(out / "resumo_referencia.json", summary)
    write_json(out / "verificacoes.json", checks)
    motion = [calculate(name, counts, cfg, v, 0, 1.225, 0.85, "base", body_vx=u)
              for name, counts in cfg["layouts"].items()
              for v, u in itertools.product(cfg["motion_appendix"]["external_wind_x_m_s"],
                                             cfg["motion_appendix"]["body_velocity_x_m_s"])]
    write_csv(out / "movimento_relativo.csv", motion)
    cards = []
    for name, m in cfg["modules"].items():
        r = calculate(name, {name: 1}, cfg, 10, 0, 1.225, 0.85, "base")
        cards.append({"module": name, **m, "rotor_area_m2": area(m["rotor_diameter_mm"]),
                      "outer_disc_area_m2": area(m["outer_diameter_mm"]),
                      "electrical_cap_assumed_W": electrical_cap(m, cfg),
                      "rpm_lambda3_at_incident10_local8p5_m_s": r["reference_kinematic_rpm_min"],
                      "Re_D_at_incident10_local8p5_m_s": r["Re_D_reference_min"],
                      "mass_kg": None})
    write_csv(out / "modulos_dimensionais.csv", cards)
    write_json(out / "modulos_dimensionais.json", cards)
    loads = []
    for name, counts in cfg["layouts"].items():
        r = calculate(name, counts, cfg, 30, 0, 1.225, 0.85, "base")
        loads.append({"layout": name, "counts": r["counts"], "incident_speed_m_s": 30,
                      "density_kg_m3": 1.225, "closed_face_Cd_assumed": 1.2,
                      "sum_external_discs_m2": r["sum_external_discs_m2"],
                      "closed_face_aligned_force_reference_N": r["closed_face_aligned_force_reference_N"],
                      "lever_arm_example_m": 1.0,
                      "moment_at_1m_example_Nm": r["closed_face_aligned_force_reference_N"],
                      "note": "Reference aligned closed-disc load; excludes body and side surfaces, not certified limit"})
    write_csv(out / "cargas_referencia_30m_s.csv", loads)
    md = ["# W001 — Resumo de referência", "", "Cenário hipotético: rho=1,225 kg/m³, Cp=0,20, eficiência=0,70, k_local=0,85, alinhamento frontal, corpo parado. Potência líquida no barramento após os orçamentos auxiliares declarados.", "", "| Arranjo | Módulos | Área de rotor (m²) | P líquida 6 m/s (W) | 10 m/s (W) | 15 m/s (W) | Força frontal de referência a 15 m/s (N) |", "|---|---|---:|---:|---:|---:|---:|"]
    for name in cfg["layouts"]:
        vals = {r["wind_speed_m_s"]: r for r in summary if r["layout"] == name}
        r = vals[15]
        md.append(f"| {name} | {r['counts']} | {r['rotor_area_m2']:.5f} | {vals[6]['electrical_net_bus_W']:.3f} | {vals[10]['electrical_net_bus_W']:.3f} | {r['electrical_net_bus_W']:.3f} | {r['frontal_normal_force_reference_N']:.3f} |")
    md += ["", "As cargas usam Ct=0,70 e Cd anular=1,0 hipotéticos. As saídas numéricas não são especificações de um produto. A área externa e a massa instalada precisam de avaliação própria; massa não foi estimada. O teto elétrico é uma hipótese de controle fixada pelo ponto base de 15 m/s. Não se estimam autonomia ou geração anual.", ""]
    (out / "RESUMO.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"grid_rows": len(rows), "reference_rows": len(summary), "motion_rows": len(motion),
                      "status": checks["status"], "max_balance_residual_W": checks["max_energy_balance_residual_W"]}))


if __name__ == "__main__":
    main()
