#!/usr/bin/env python3
"""W002 figures from recorded reference cases; requires matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
with (root / "resumo_cascata.csv").open() as f:
    rows = list(csv.DictReader(f))
names = ["S1", "S2", "S3", "S3_estreita", "C1_Ksum2", "C1_Ksum3"]
labels = ["S1", "S2", "S3", "S3\nestreita", "1 estágio\ncarga 2", "1 estágio\ncarga 3"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "svg.fonttype": "none", "figure.facecolor": "#f5f7fb"})
fig, axes = plt.subplots(1, 2, figsize=(14.2, 7.4))
chosen = {r["configuration"]: r for r in rows if float(r["wind_reference_speed_m_s"]) == 10}
qs = [float(chosen[n]["Q_common_m3_s"]) for n in names]
bars = axes[0].bar(range(len(names)), qs, color=["#288c9b"]*4+["#8a9bb1"]*2)
axes[0].bar_label(bars, fmt="%.3f", fontsize=10, padding=3)
axes[0].set_ylim(0, 0.225)
axes[0].set_ylabel("Vazão comum (m³/s)")
axes[0].set_title("Mesma pressão disponível: 36,75 Pa\nReferência de vento: 10 m/s")
colors = {6:"#8a9bb1", 10:"#238b9c", 15:"#de823c"}
for j, speed in enumerate((6, 10, 15)):
    vals = [float(next(r for r in rows if r["configuration"] == n and float(r["wind_reference_speed_m_s"]) == speed)["electrical_net_W"]) for n in names]
    bs = axes[1].bar([i+(j-1)*0.25 for i in range(len(names))], vals, 0.24, color=colors[speed], label=f"{speed} m/s")
    if speed == 15:
        axes[1].bar_label(bs, fmt="%.2f", fontsize=9, padding=3)
axes[1].set_ylim(-0.7, 8.2)
axes[1].set_ylabel("Potência elétrica líquida potencial (W)")
axes[1].set_title("Orçamentos auxiliares já subtraídos\nPressão depende da velocidade de referência")
axes[1].legend(frameon=False, ncol=3)
for ax in axes:
    ax.set_xticks(range(len(names)), labels, fontsize=10)
    ax.axhline(0, color="#384152", lw=.8)
    ax.grid(axis="y", color="#d9e0e9")
    ax.set_axisbelow(True)
fig.suptitle("GPT.2031 · W002 | Cascata e controles de carga equivalente", fontsize=18, weight="bold", y=0.98)
fig.text(0.5, 0.08, "Modelo condicionado: Cdrive=0,6; Kentrada+Ksaída=2; Kperda=0,5 por estágio; η=0,70.\nS1/S2/S3: carga útil 1 por estágio. Controles: carga total 2 ou 3 em um estágio.\nSem CFD, curva real, partida ou tetos de operação de W001.", ha="center", fontsize=11, color="#435166")
fig.subplots_adjust(top=0.80, bottom=0.27, left=0.065, right=0.98, wspace=.23)
for ext in ("png", "svg"):
    fig.savefig(root / f"cascata_balancos.{ext}", dpi=180)
plt.close(fig)
print("W002 figures written")
