#!/usr/bin/env python3
"""Optional visualization of executed CSV/JSON data. Requires Matplotlib only."""
from pathlib import Path
import csv
import json
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
summary = json.loads((ROOT / "results/summary.json").read_text())
labels = {"explicit_euler": "Euler explícito", "implicit_euler": "Euler implícito", "trapezoidal": "Trapezoidal"}
colors = {"explicit_euler": "#c64c45", "implicit_euler": "#2a7c89", "trapezoidal": "#7853a6"}
data = {}
for method in labels:
    with (ROOT / "results" / f"{method}.csv").open() as f:
        data[method] = list(csv.DictReader(f))
times = [10 * n / 1000 for n in range(1001)]
exact_v = [5 * (1 - math.exp(-t)) if t <= 5 else 5 * (1 - math.exp(-5)) * math.exp(-(t - 5)) for t in times]
plt.rcParams.update({"font.size": 10, "axes.titlesize": 12, "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
for ax, title in zip(axes[0], ["Passo grande: todas as trajetórias", "Passo grande: detalhe dos métodos implícitos"]):
    ax.plot(times, exact_v, color="#333333", linewidth=1.7, label="Referência analítica")
    ax.axvline(5, color="gray", linestyle=":", linewidth=1)
    ax.set(xlabel="Tempo (ms)", ylabel="Tensão do capacitor (V)", title=title)
    ax.grid(alpha=.15)
for method, rows in data.items():
    coarse = [r for r in rows if int(r["steps_per_phase"]) == 2]
    t = [1000 * float(r["time_s"]) for r in coarse]
    v = [float(r["capacitor_V"]) for r in coarse]
    axes[0, 0].plot(t, v, "o--", color=colors[method], label=labels[method], markersize=5)
    if method != "explicit_euler":
        axes[0, 1].plot(t, v, "o--", color=colors[method], label=labels[method], markersize=5)
        discharge = [r for r in coarse if int(r["phase"]) == 1]
        axes[1, 1].plot([1000 * float(r["time_s"]) for r in discharge], [1e6 * float(r["capacitor_energy_J"]) for r in discharge], "o--", color=colors[method], label=labels[method])
    cases = [x for x in summary["cases"] if x["method"] == method and x["steps_per_phase"] != 2]
    axes[1, 0].loglog([x["step_over_tau"] for x in cases], [x["max_abs_voltage_error_V"] for x in cases], "o-", color=colors[method], label=labels[method])
axes[0, 1].axhline(0, color="gray", linewidth=.8)
axes[0, 1].axhline(5, color="gray", linewidth=.8)
axes[0, 1].set_ylim(-.85, 6)
axes[1, 0].set(xlabel="Passo / constante de tempo (h/τ)", ylabel="Maior erro de tensão nas amostras (V)", title="Refinamento: erros observados")
axes[1, 0].grid(alpha=.2, which="both")
axes[1, 1].plot([t for t in times if t >= 5], [.5 * v * v for t, v in zip(times, exact_v) if t >= 5], color="#333333", label="Referência analítica")
axes[1, 1].set(xlabel="Tempo (ms)", ylabel="Energia do capacitor (µJ)", title="Descarga: energia decrescente\nmesmo com alternância de sinal da tensão")
axes[1, 1].grid(alpha=.15)
for ax in axes.ravel():
    ax.legend(fontsize=8, loc="best")
fig.suptitle("RC ideal · R=1 kΩ, C=1 µF · comparação R013\nControle h/τ=2,5: estabilidade, forma e balanço são verificações distintas", fontsize=14)
fig.savefig(ROOT / "rc_methods.svg")
fig.savefig(ROOT / "rc_methods.png", dpi=160)
print("Saved rc_methods.svg and rc_methods.png from recorded results")
