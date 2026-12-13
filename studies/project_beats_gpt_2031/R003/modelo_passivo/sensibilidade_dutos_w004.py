#!/usr/bin/env python3
"""W004: comparação geométrica ideal; não calcula propriedades de um produto."""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parent
CONFIG = {
    "study": "W004",
    "nature": "Sensibilidade geométrica ideal de um ramo circular laminar; nenhum duto fabricado ou material selecionado",
    "alpha_linear_per_K_hypotheses": [20e-6, 200e-6],
    "material_temperature_change_K": [-40, -20, 0, 20, 40],
    "radius_change_fraction_hypotheses": [-0.20, -0.10, -0.05, 0, 0.05, 0.10, 0.20],
    "fixed": ["viscosidade", "diferença de pressão"],
    "assumed": ["fluido newtoniano incompressível", "laminar desenvolvido", "quase estacionário", "seção circular uniforme", "não deslizamento"],
    "not_solved": ["bomba e rede", "viscosidade variável com T", "atuação real", "tensão e Poisson", "retenção por abas", "turbulência", "tempo de resposta"]
}


def write(name, rows):
    with (ROOT/name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    expansion = []
    for alpha in CONFIG["alpha_linear_per_K_hypotheses"]:
        for dt in CONFIG["material_temperature_change_K"]:
            scale = 1 + alpha*dt
            expansion.append({"alpha_linear_per_K": alpha, "material_delta_T_K": dt,
                "linear_scale": scale, "diameter_change_pct": (scale-1)*100,
                "flow_ratio_free_isotropic": scale**3,
                "flow_change_pct_free_isotropic": (scale**3-1)*100,
                "flow_ratio_radius_only": scale**4,
                "flow_change_pct_radius_only": (scale**4-1)*100})
    actuation = []
    for dr in CONFIG["radius_change_fraction_hypotheses"]:
        ratio = (1+dr)**4
        actuation.append({"radius_change_pct": dr*100, "flow_ratio_constant_pressure": ratio,
            "flow_change_pct_constant_pressure": (ratio-1)*100,
            "pressure_ratio_constant_flow": 1/ratio})
    write("dilatacao_linear.csv", expansion)
    write("mudanca_de_raio.csv", actuation)
    (ROOT/"configuracao_w004.json").write_text(json.dumps(CONFIG,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"expansion_rows":len(expansion),"radius_rows":len(actuation),
        "conclusion":"O cálculo avalia sensibilidade ao raio; não demonstra uma deformação termomecânica alcançável."},ensure_ascii=False))


if __name__ == "__main__":
    main()
