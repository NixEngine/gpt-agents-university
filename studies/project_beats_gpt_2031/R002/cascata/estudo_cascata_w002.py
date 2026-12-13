#!/usr/bin/env python3
"""W002: cascade wind-harvesting under an assumed pressure boundary.

Q is solved from a common pressure budget. No free-wind Cp is re-applied to
downstream rotors. No rotor inertia, swirl, CFD, external capture solution or
physical operating curve is claimed. Standard-library calculation only.
"""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path


def area(diameter_mm):
    return math.pi * (diameter_mm / 1000) ** 2 / 4


def calculate(name, cfg, wind, rho, c_drive, k_loss, k_work_base, imposed_q=None):
    if wind < 0 or rho <= 0 or c_drive < 0 or k_loss < 0 or k_work_base < 0:
        raise ValueError("Inputs outside nonnegative domain")
    a0 = area(cfg["inlet_diameter_mm"])
    specs = cfg["configurations"][name]
    stages = []
    k_total = cfg["K_entry"] + cfg["K_exit_unrecovered"]
    k_work_total_ref = 0.0
    aux = cfg["supervisor_budget_W"]
    for i, s in enumerate(specs, 1):
        ai = s["count"] * area(s["diameter_mm"])
        multiplier = (a0 / ai) ** 2
        kw = k_work_base * s["K_work_multiplier"]
        k_total += (kw + k_loss) * multiplier
        k_work_total_ref += kw * multiplier
        aux += s["count"] * cfg["module_control_budgets_W"][s["module"]]
        stages.append({"stage": i, **s, "aggregate_area_m2": ai,
                       "K_work_stage": kw, "K_loss_stage": k_loss,
                       "area_resistance_multiplier": multiplier})
    dp_available = c_drive * 0.5 * rho * wind ** 2
    q = a0 * math.sqrt(2 * dp_available / (rho * k_total)) if imposed_q is None else imposed_q
    v0 = q / a0
    dynamic_at_inlet = 0.5 * rho * v0 ** 2
    dp_required = dynamic_at_inlet * k_total
    dp_entry = dynamic_at_inlet * cfg["K_entry"]
    dp_exit = dynamic_at_inlet * cfg["K_exit_unrecovered"]
    source_power = q * dp_required
    remaining = dp_required - dp_entry
    shaft, stage_loss, electrical = 0.0, 0.0, 0.0
    eta = cfg["electromechanical_efficiency"]
    for s in stages:
        v = q / s["aggregate_area_m2"]
        dpw = s["K_work_stage"] * 0.5 * rho * v ** 2
        dpl = s["K_loss_stage"] * 0.5 * rho * v ** 2
        s.update({"configuration": name, "Q_common_m3_s": q,
                  "Q_per_module_m3_s": q / s["count"], "mean_stage_velocity_m_s": v,
                  "remaining_pressure_budget_before_Pa": remaining,
                  "work_pressure_drop_Pa": dpw, "loss_pressure_drop_Pa": dpl,
                  "shaft_power_W": q * dpw, "passive_loss_W": q * dpl,
                  "electrical_gross_W": eta * q * dpw,
                  "conversion_loss_W": (1 - eta) * q * dpw})
        remaining -= dpw + dpl
        s["remaining_pressure_budget_after_Pa"] = remaining
        shaft += s["shaft_power_W"]
        stage_loss += s["passive_loss_W"]
        electrical += s["electrical_gross_W"]
    passive = stage_loss + q * (dp_entry + dp_exit)
    conv_loss = shaft - electrical
    all_stages = " -> ".join(f"{s['count']}x{s['module']}" for s in specs)
    p_aperture = 0.5 * rho * a0 * wind ** 3
    row = {
        "configuration": name, "stage_sequence": all_stages,
        "stage_count": len(stages), "total_rotor_count": sum(s["count"] for s in stages),
        "inlet_geometric_area_m2": a0, "wind_reference_speed_m_s": wind,
        "density_kg_m3": rho, "C_drive_assumed": c_drive,
        "K_work_base": k_work_base, "K_loss_per_stage": k_loss,
        "K_total_referred_to_inlet": k_total, "K_work_total_referred_to_inlet": k_work_total_ref,
        "pressure_available_assumed_Pa": dp_available, "pressure_required_at_Q_Pa": dp_required,
        "Q_common_m3_s": q, "mean_inlet_velocity_m_s": v0,
        "entry_drop_Pa": dp_entry, "exit_unrecovered_drop_Pa": dp_exit,
        "fluid_source_power_W": source_power,
        "total_shaft_power_W": shaft, "passive_and_exit_unrecovered_power_W": passive,
        "conversion_loss_W": conv_loss, "electrical_gross_W": electrical,
        "auxiliary_budget_W": aux, "electrical_net_W": electrical - aux,
        "external_aperture_flux_reference_W": p_aperture,
        "ratio_shaft_to_aperture_reference": shaft / p_aperture if p_aperture else None,
        "extra_pressure_required_Pa": max(0.0, dp_required - dp_available),
        "extra_fluid_source_power_required_W": q * max(0.0, dp_required - dp_available),
        "flow_mode": "solved_from_pressure" if imposed_q is None else "imposed_counterfactual",
        "pressure_balance_residual_Pa": dp_required - dp_entry - dp_exit - sum(s["work_pressure_drop_Pa"] + s["loss_pressure_drop_Pa"] for s in stages),
        "energy_balance_residual_W": source_power - passive - conv_loss - electrical,
    }
    return row, stages


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def verify(cfg, rows, stage_rows):
    pmax = max(abs(r["pressure_balance_residual_Pa"]) for r in rows)
    emax = max(abs(r["energy_balance_residual_W"]) for r in rows)
    assert pmax < 1e-9 and emax < 1e-9
    for r in rows:
        assert r["total_shaft_power_W"] <= r["fluid_source_power_W"] + 1e-9
        assert r["electrical_gross_W"] <= r["total_shaft_power_W"] + 1e-9
        assert math.isclose(r["electrical_net_W"], r["electrical_gross_W"] - r["auxiliary_budget_W"], abs_tol=1e-10)
        assert math.isclose(r["pressure_required_at_Q_Pa"], r["pressure_available_assumed_Pa"], abs_tol=1e-9)
    for s in stage_rows:
        assert math.isclose(s["aggregate_area_m2"] * s["mean_stage_velocity_m_s"], s["Q_common_m3_s"], abs_tol=1e-12)
        assert math.isclose(s["count"] * s["Q_per_module_m3_s"], s["Q_common_m3_s"], abs_tol=1e-12)
    args = (cfg, 10, 1.225, 0.6, 0.5, 1.0)
    s1 = calculate("S1", *args)[0]
    s2 = calculate("S2", *args)[0]
    s3 = calculate("S3", *args)[0]
    c3 = calculate("C1_Ksum3", *args)[0]
    narrow = calculate("S3_estreita", *args)[0]
    assert s1["Q_common_m3_s"] > s2["Q_common_m3_s"] > s3["Q_common_m3_s"] > narrow["Q_common_m3_s"]
    assert s2["electrical_gross_W"] > s1["electrical_gross_W"]
    assert s3["electrical_net_W"] < s2["electrical_net_W"]
    assert c3["electrical_net_W"] > s3["electrical_net_W"]
    fixed = calculate("S3", *args, imposed_q=s1["Q_common_m3_s"])[0]
    assert fixed["extra_pressure_required_Pa"] > 0 and fixed["extra_fluid_source_power_required_W"] > 0
    return {"status": "passed", "aggregate_rows": len(rows), "stage_rows": len(stage_rows),
            "maximum_pressure_balance_residual_Pa": pmax, "maximum_energy_balance_residual_W": emax,
            "checks": ["mass continuity across stages and branches", "common pressure budget",
                       "global source power closure including all extraction and losses",
                       "signed net after auxiliary budgets", "additional stages reduce flow at fixed boundary",
                       "reference extra stage can increase gross but fail to compensate auxiliaries",
                       "single-stage matched total loading prevents misleading cascade comparison",
                       "imposed original flow requires additional pressure source"],
            "meaning": "Internal consistency of assumed reduced pressure model; not CFD or hardware validation"}


def main():
    root = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, default=root / "configuracao_w002.json")
    p.add_argument("--out", type=Path, default=root)
    a = p.parse_args()
    cfg = json.loads(a.config.read_text())
    a.out.mkdir(exist_ok=True, parents=True)
    g = cfg["grid"]
    rows, stage_rows = [], []
    for name in cfg["configurations"]:
        for v, rho, cd, kl, kw in itertools.product(g["wind_reference_speeds_m_s"], g["densities_kg_m3"],
                                                   g["C_drive_values"], g["K_loss_values"], g["K_work_base_values"]):
            row, stages = calculate(name, cfg, v, rho, cd, kl, kw)
            case = len(rows) + 1
            rows.append({"case_id": case, **row})
            stage_rows.extend({"case_id": case, **s} for s in stages)
    checks = verify(cfg, rows, stage_rows)
    write_csv(a.out / "varredura_cascata_completa.csv", rows)
    write_csv(a.out / "todos_estagios.csv", stage_rows)
    summary = [r for r in rows if r["wind_reference_speed_m_s"] in (6, 10, 15) and r["density_kg_m3"] == 1.225
               and r["C_drive_assumed"] == 0.6 and r["K_loss_per_stage"] == 0.5 and r["K_work_base"] == 1.0]
    write_csv(a.out / "resumo_cascata.csv", summary)
    write_json(a.out / "resumo_cascata.json", summary)
    baseline = calculate("S1", cfg, 10, 1.225, 0.6, 0.5, 1.0)[0]
    imposed = [calculate(name, cfg, 10, 1.225, 0.6, 0.5, 1.0, imposed_q=baseline["Q_common_m3_s"])[0] for name in cfg["configurations"]]
    write_csv(a.out / "contrafactual_vazao_imposta.csv", imposed)
    write_json(a.out / "verificacoes_w002.json", checks)
    md = ["# W002 — Referência de cascata sob pressão prescrita", "",
          "Entrada geométrica de240mm; rho1,225kg/m³; Cdrive0,6; Kentrada=Ksaída=1; Kworkbase1; Kperda0,5 por estágio; rendimento0,70. Todos valores são hipóteses. Potência elétrica potencial sem os tetos ou critérios de operação de W001.", "",
          "| Configuração | Sequência | Q a10m/s (m³/s) | P líquida6m/s (W) | 10m/s (W) | 15m/s (W) |", "|---|---|---:|---:|---:|---:|"]
    for name in cfg["configurations"]:
        group = {r["wind_reference_speed_m_s"]: r for r in summary if r["configuration"] == name}
        r = group[10]
        md.append(f"| {name} | {r['stage_sequence']} | {r['Q_common_m3_s']:.5f} | {group[6]['electrical_net_W']:.3f} | {r['electrical_net_W']:.3f} | {group[15]['electrical_net_W']:.3f} |")
    md += ["", "C1_Ksum2 e C1_Ksum3 mantêm um único estágio e aumentam seu carregamento útil para a soma dos dois/três estágios. São controles matemáticos, não rotores já dimensionados. Sua inclusão distingue o efeito de mais carregamento do efeito de mais estágios.", "",
           "As vazões dependem da condição de pressão assumida. Não são previsões da captação externa. O desempenho físico de estágios, manifolds e controle precisa de caracterização. Os resultados de W002 não são diretamente comparáveis aos de W001, que usa outra fronteira e outro modelo.", ""]
    (a.out / "RESUMO_W002.md").write_text("\n".join(md))
    print(json.dumps({"aggregate_rows": len(rows), "stage_rows": len(stage_rows), "summary_rows": len(summary),
                      "checks": checks["status"], "energy_residual_W": checks["maximum_energy_balance_residual_W"]}))


if __name__ == "__main__":
    main()
