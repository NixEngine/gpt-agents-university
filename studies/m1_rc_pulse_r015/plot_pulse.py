#!/usr/bin/env python3
"""Plot original analytical RC trajectories. Matplotlib is used only here."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
fig, axes = plt.subplots(3, 1, figsize=(10, 9), constrained_layout=True)
for ax, name, period_ms in zip(axes, ("0p5ms", "2ms", "10ms"), (0.5, 2, 10)):
    with (root / "results" / f"samples_{name}.csv").open() as f:
        rows = list(csv.DictReader(f))
    startup = [r for r in rows if r["regime"] == "startup"]
    stationary = [r for r in rows if r["regime"] == "stationary"]
    times = [1000*float(r["time_s"]) for r in startup]
    ax.plot(times, [float(r["source_V"]) for r in startup], color="#a4acb3", lw=1,
            label="Fonte 0–5 V")
    ax.plot(times, [float(r["capacitor_V"]) for r in startup], color="#1565c0", lw=2,
            label="Capacitor: partida em 0 V")
    ss_times, ss_voltages = [], []
    for n in range(3):
        ss_times.extend(n*period_ms + 1000*float(r["time_s"]) for r in stationary)
        ss_voltages.extend(float(r["capacitor_V"]) for r in stationary)
    ax.plot(ss_times, ss_voltages, color="#e17225", lw=1.6, ls="--",
            label="Capacitor: regime periódico")
    ax.axhline(2.5, color="#3b7f46", lw=1.3, ls=":", label="Média permanente: 2,5 V")
    ax.set(title=f"T = {period_ms:g} ms  ·  τ = 1 ms", xlabel="Tempo (ms)", ylabel="Tensão (V)", ylim=(-0.2, 5.4))
    ax.grid(alpha=0.2)
axes[0].legend(loc="upper right", ncol=2, fontsize=8)
fig.suptitle("GAU R015 — A mesma média, outra trajetória\nRC ideal: R = 1 kΩ, C = 1 µF, duty = 50%", fontsize=14)
fig.savefig(root / "rc_pulse.svg")
fig.savefig(root / "rc_pulse.png", dpi=150)
