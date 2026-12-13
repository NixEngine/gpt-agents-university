#!/usr/bin/env python3
"""Render W003 already-computed data. Matplotlib is only a visualization dependency."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
with (HERE / "cenarios_w003.csv").open() as f:
    rows = list(csv.DictReader(f))

def get(schedule, power):
    return next(r for r in rows if r["thermal_case"] == "T2_base" and r["schedule"] == schedule and r["power_case"] == power)

cases = [get(s, p) for p in ("P2_H6_V10", "P4_compute_recuperado") for s in ("sequencial_1", "simultaneo_6")]
labels = ["Uma zona\ncomputação desligada", "Seis zonas\ncomputação desligada", "Uma zona\n10 W + calor recuperado", "Seis zonas\n10 W + calor recuperado"]
colors = ["#14877f", "#407bb1", "#14877f", "#407bb1"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, axes = plt.subplots(1, 3, figsize=(15, 6.3))
fields = ["heater_electrical_required_W", "heater_electrical_cycle_Wh", "signed_average_wind_minus_load_W"]
titles = ["Potência solicitada ao aquecedor", "Eletricidade para um ciclo", "Saldo médio eólico − cargas"]
units = ["W durante o pulso", "Wh por ciclo de seis zonas", "W em um ciclo por hora"]
for ax, field, title, unit in zip(axes, fields, titles, units):
    values = [float(r[field]) for r in cases]
    bars = ax.bar(range(4), values, color=colors)
    ax.axhline(0, color="#293548", lw=.8)
    ax.set_xticks(range(4), labels, rotation=25, ha="right", fontsize=8)
    ax.set_title(title, fontsize=11, weight="bold", pad=13)
    ax.set_ylabel(unit)
    ax.grid(axis="y", alpha=.18)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, values):
        offset = 3 if value >= 0 else -4
        ax.annotate(f"{value:.2f}".replace(".", ","), (bar.get_x()+bar.get_width()/2, value),
                    xytext=(0, offset), textcoords="offset points", ha="center",
                    va="bottom" if value >= 0 else "top", fontsize=9)
    ax.margins(y=.20)
fig.suptitle("W003 · Zonas reduzem o pico; a energia e os déficits continuam no balanço", fontsize=15, weight="bold", y=.98)
fig.text(.02, .035, "Hipóteses: 6 × 0,01 m²; gelo 0,5 mm a −10 °C; h = 30 W/(m²·K); pulso 180 s; entrega térmica 90%.\n"
         "H6/W001 a 10 m/s; 75% da geração bruta durante restrição; calor recuperado máximo 3 W quando computação ligada.\n"
         "Potências são demandas calculadas; alguns casos excedem o aquecedor/bateria. Sem medição, dinâmica térmica ou ganho de colmeia.", fontsize=9, color="#37465a")
fig.subplots_adjust(top=.84, bottom=.30, left=.06, right=.98, wspace=.34)
fig.savefig(HERE / "orcamento_degelo.png", dpi=180, facecolor="white")
fig.savefig(HERE / "orcamento_degelo.svg", facecolor="white")
