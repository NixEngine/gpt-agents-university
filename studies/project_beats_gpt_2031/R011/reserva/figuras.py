#!/usr/bin/env python3
"""Render final R011 figure from saved CSV; do not rerun the simulation."""
import csv
import hashlib
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
POLICIES = ["SINGLE_EDF", "SPLIT_FIXED", "SINGLE_RESERVED_BORROW"]
LOADS = [1.0, 1.25, 1.5, 2.0]

def plot_figure(roles):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2))
    colors = {"SINGLE_EDF": "tab:orange", "SPLIT_FIXED": "tab:green", "SINGLE_RESERVED_BORROW": "tab:blue"}
    markers = {"SINGLE_EDF": "o", "SPLIT_FIXED": "s", "SINGLE_RESERVED_BORROW": "^"}
    for policy in POLICIES:
        fast = [r for r in roles if r["policy"] == policy and r["mode"] == "explore" and r["role"] == "cerebellum"]
        brain = [r for r in roles if r["policy"] == policy and r["mode"] == "explore" and r["role"] == "brain"]
        axes[0].plot(LOADS, [float(r["on_time"]) for r in fast], marker=markers[policy], color=colors[policy], label=policy)
        axes[1].plot(LOADS, [100 * float(r["total_served_work_units"]) / float(r["total_requested_work_units"]) for r in brain], marker=markers[policy], color=colors[policy], label=policy)
    axes[0].set_title("Exploração: função rápida no prazo")
    axes[0].set_ylabel("Tarefas concluídas no prazo / 300")
    axes[0].set_ylim(-12, 324)
    axes[1].set_title("Exploração: trabalho de planejamento servido")
    axes[1].set_ylabel("Trabalho servido / solicitado (%)\ninclui trabalho parcial e atrasado")
    axes[1].set_ylim(0, 108)
    for axis in axes:
        axis.set_xticks(LOADS, ["1×", "1,25×", "1,5×", "2×"])
        axis.set_xlabel("Multiplicador de trabalho; 25 W assumidos em todos")
        axis.grid(alpha=.3); axis.legend(fontsize=7)
    fig.suptitle("R011 — reserva lógica serial; simulação sem potência medida")
    fig.tight_layout(); fig.savefig(ROOT / "comparacao_reserva.png", dpi=160)
    fig.savefig(ROOT / "comparacao_reserva.svg"); plt.close(fig)


if __name__ == "__main__":
    path = ROOT / "resumo_papeis.csv"
    with path.open(newline="") as handle:
        roles = list(csv.DictReader(handle))
    plot_figure(roles)
    origin = {"input": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "scope": "Figure only from saved data; no scenarios rerun. Right panel includes partial and late work."}
    (ROOT / "figura_origem.json").write_text(json.dumps(origin, ensure_ascii=False, indent=2) + "\n")
