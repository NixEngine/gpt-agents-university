#!/usr/bin/env python3
"""W010: expansão por conservação da massa usando pontos tabulados, sem interpolar.

Não dimensiona pressão, vaso, membrana nem volume final do acumulador.
Os volumes de enchimento são hipóteses; as densidades são propriedades típicas
da Tabela 5 (SI) da brochura Dow SYLTHERM XLT, página impressa 14.
"""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parent
SOURCE_URL = "https://cms.chempoint.com/getmedia/27813f61-a6d3-4fa3-89d5-0999af23ce4a/SylthermXLTBrochure.pdf.aspx"
RHO = {-60: 937.4, -40: 916.9, 20: 855.3, 40: 834.7, 60: 814.2}

def main():
    rows = []
    for liters in (1.0, 2.0):
        for t0, t1 in ((-60, 40), (-40, 40), (20, 40), (20, 60)):
            mass_kg = liters / 1000 * RHO[t0]
            final_liters = mass_kg / RHO[t1] * 1000
            rows.append({
                "initial_temperature_C": t0, "final_temperature_C": t1,
                "initial_volume_L_assumed": liters,
                "initial_density_kg_m3": RHO[t0], "final_density_kg_m3": RHO[t1],
                "mass_kg": mass_kg, "final_volume_L": final_liters,
                "volume_increase_mL": (final_liters - liters) * 1000,
                "volume_increase_pct": (final_liters / liters - 1) * 100,
                "mass_residual_kg": final_liters / 1000 * RHO[t1] - mass_kg,
                "scope": "expansao livre do fluido; nao dimensiona acumulador ou pressao"
            })
    with (ROOT / "resultados_completos_w010.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    config = {"source_url": SOURCE_URL, "source_table": "Tabela 5, SI, pagina impressa 14, indice PDF 12",
              "density_kg_m3": RHO, "initial_volumes_L_assumed": [1, 2],
              "calculation": "V_final = V_initial * rho_initial / rho_final; mass constant",
              "excluded": ["compressibilidade", "dilatacao do tanque", "pressao do gas", "vapor", "compatibilidade", "projeto mecanico do acumulador"],
              "case_count": len(rows), "max_mass_residual_kg": max(abs(x["mass_residual_kg"]) for x in rows)}
    (ROOT / "configuracao_e_resultado_w010.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"cases": len(rows), "one_liter_from_minus60_to40_mL": rows[0]["volume_increase_mL"], "max_mass_residual_kg": config["max_mass_residual_kg"]}))

if __name__ == "__main__":
    main()
