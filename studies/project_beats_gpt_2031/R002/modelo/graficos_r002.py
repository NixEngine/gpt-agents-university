#!/usr/bin/env python3
"""Figures from full W001 results. Requires matplotlib; computation does not."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
cfg = json.loads((ROOT / "configuracao.json").read_text())
with (ROOT / "resumo_referencia.csv").open() as f:
    summary = list(csv.DictReader(f))
with (ROOT / "varredura_completa.csv").open() as f:
    rows = list(csv.DictReader(f))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "svg.fonttype": "none", "figure.facecolor": "#f5f7fb"})

names = list(cfg["layouts"])
colors = {6: "#8a9bb1", 10: "#238b9c", 15: "#de823c"}
fig, ax = plt.subplots(figsize=(13.4, 7.0))
for j, speed in enumerate((6, 10, 15)):
    vals = [float(next(r for r in summary if r["layout"] == n and float(r["wind_speed_m_s"]) == speed)["electrical_net_bus_W"]) for n in names]
    bars = ax.bar([i + (j - 1) * 0.25 for i in range(len(names))], vals, 0.24, color=colors[speed], label=f"{speed} m/s incidentes")
    if speed == 15:
        ax.bar_label(bars, fmt="%.1f", fontsize=10, padding=4)
ax.set_xticks(range(len(names)), names)
ax.set_ylabel("Potência líquida no barramento (W)")
ax.set_ylim(-0.8, 29)
ax.axhline(0, color="#384152", lw=0.7)
ax.grid(axis="y", color="#d9e0e9", zorder=0)
ax.set_axisbelow(True)
ax.legend(loc="upper left", frameon=False)
fig.suptitle("GPT.2031 · W001 | Comparação de arranjos — cenário hipotético", fontsize=18, weight="bold", y=0.98)
ax.set_title("Corpo parado · captações frontais alinhadas · áreas sem sobreposição", fontsize=12, pad=14)
fig.text(0.5, 0.085, "ρ=1,225 kg/m³ · Cp=0,20 · η=0,70 · velocidade local=0,85×incidente\nAuxiliares individuais + supervisão de 0,20 W já subtraídos. Desempenho físico não medido.", ha="center", fontsize=11, color="#435166")
fig.subplots_adjust(bottom=0.22, top=0.83, left=0.085, right=0.98)
for ext in ("png", "svg"):
    fig.savefig(ROOT / f"comparacao_arranjos.{ext}", dpi=180)
plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(13.4, 6.5))
for scenario, color in (("baixo", "#8a9bb1"), ("base", "#238b9c"), ("alto", "#de823c")):
    chosen = [r for r in rows if r["layout"] == "H6" and r["performance_scenario"] == scenario
              and float(r["density_kg_m3"]) == 1.225 and float(r["wind_yaw_deg"]) == 0
              and float(r["k_local_velocity_assumed"]) == 0.85]
    chosen.sort(key=lambda r: float(r["wind_speed_m_s"]))
    pre = [r for r in chosen if float(r["wind_speed_m_s"]) < 25]
    post = [r for r in chosen if float(r["wind_speed_m_s"]) >= 25]
    axes[0].plot([float(r["wind_speed_m_s"]) for r in pre], [float(r["electrical_net_bus_W"]) for r in pre], "o-", color=color, label=scenario)
    axes[0].plot([float(r["wind_speed_m_s"]) for r in post], [float(r["electrical_net_bus_W"]) for r in post], "o-", color=color)
axes[0].set_xlabel("Velocidade incidente (m/s)")
axes[0].set_ylabel("Potência líquida H6 (W)")
axes[0].set_title("Desempenho e controle assumidos")
axes[0].axvline(25, color="#87676b", linestyle="--", lw=1)
axes[0].text(24.5, 2, "corte\nassumido", rotation=90, va="bottom", ha="right", color="#775457")
axes[0].legend(title="Cenário", frameon=False)
for k, color in ((0.65, "#8a9bb1"), (0.85, "#238b9c"), (1.0, "#de823c")):
    chosen = [r for r in rows if r["layout"] == "H6" and r["performance_scenario"] == "base"
              and float(r["density_kg_m3"]) == 1.225 and float(r["wind_speed_m_s"]) == 10
              and float(r["k_local_velocity_assumed"]) == k and float(r["wind_yaw_deg"]) <= 90]
    chosen.sort(key=lambda r: float(r["wind_yaw_deg"]))
    axes[1].plot([float(r["wind_yaw_deg"]) for r in chosen], [float(r["electrical_net_bus_W"]) for r in chosen], "o-", color=color, label=f"k={k:.2f}")
axes[1].set_xlabel("Desalinhamento da entrada (graus)")
axes[1].set_ylabel("Potência líquida H6 a 10 m/s (W)")
axes[1].set_title("Exposição e projeção normal simplificadas")
axes[1].set_xticks([0, 30, 60, 90])
axes[1].legend(title="Fator de velocidade local", frameon=False)
for ax in axes:
    ax.grid(color="#d9e0e9")
    ax.axhline(0, color="#384152", lw=0.7)
fig.suptitle("GPT.2031 · W001 | Sensibilidades de H6", fontsize=18, weight="bold", y=0.99)
fig.text(0.5, 0.05, "H6=2×M180+4×M80. Os cenários são hipóteses, sem probabilidades.\nO teto pressupõe redução de captação; o corte de geração não elimina a carga aerodinâmica.", ha="center", fontsize=11, color="#435166")
fig.subplots_adjust(bottom=0.23, top=0.84, left=0.075, right=0.98, wspace=0.25)
for ext in ("png", "svg"):
    fig.savefig(ROOT / f"sensibilidades_h6.{ext}", dpi=180)
plt.close(fig)
print("W001 figures written: PNG and SVG")
