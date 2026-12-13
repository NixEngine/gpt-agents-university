#!/usr/bin/env python3
"""Render the W005 comparison already stored in CSV; no model rerun."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
with (HERE / "resumo_isolamento_w005.csv").open() as f:
    rows = list(csv.DictReader(f))
low = [r for r in rows if float(r["generated_heat_assumed_in_core_W"]) == 42]
high = [r for r in rows if float(r["generated_heat_assumed_in_core_W"]) == 105]
x = list(range(len(high)))
labels = [f"{float(r['thickness_mm']):g}" for r in high]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, axes = plt.subplots(1, 2, figsize=(12, 5.8))
loss = [float(r["total_envelope_loss_W"]) for r in high]
bars = axes[0].bar(x, loss, color="#407bb1", width=.65)
axes[0].axhline(105, color="#15867d", ls="--", label="Fonte térmica 105 W")
axes[0].axhline(42, color="#ad6c25", ls="--", label="Fonte térmica 42 W")
for b, v in zip(bars, loss):
    axes[0].annotate(f"{v:.1f}".replace(".", ","), (b.get_x()+b.get_width()/2, v),
                     xytext=(0,4), textcoords="offset points", ha="center", fontsize=9)
axes[0].set_title("Fuga térmica pela envoltória")
axes[0].set_ylabel("W para manter núcleo a 20 °C")
axes[0].legend(frameon=False, fontsize=9)
axes[1].bar([v-.18 for v in x], [float(r["useful_capacity_after_transfer_W"]) for r in low],
            width=.34, color="#ad6c25", label="Fonte 42 W")
axes[1].bar([v+.18 for v in x], [float(r["useful_capacity_after_transfer_W"]) for r in high],
            width=.34, color="#15867d", label="Fonte 105 W")
axes[1].axhline(20, color="#38434e", ls="--", label="Demanda de subsistemas 20 W")
axes[1].set_title("Capacidade útil após transferência de 60%")
axes[1].set_ylabel("W disponíveis após a envoltória")
axes[1].legend(frameon=False, fontsize=9)
for ax in axes:
    ax.set_xticks(x, labels); ax.set_xlabel("Espessura da camada (mm)")
    ax.grid(axis="y", alpha=.18); ax.set_axisbelow(True); ax.margins(y=.15)
fig.suptitle("W005 · Isolamento conserva calor e muda o orçamento de distribuição", fontsize=14, weight="bold", y=.98)
fig.text(.055, .04, "Hipóteses: A = 0,5 m²; k = 0,03 W/(m·K); ambiente −40 °C; pontes 0,1 W/K.\n"
         "Núcleo isotérmico estacionário. Calor gerado assumido dentro/entregue ao núcleo; temperaturas e rotas não resolvidas.\n"
         "Capacidade útil não é consumo já realizado: a entrega é limitada à demanda; excesso requer outro destino ou rejeição.", fontsize=9, color="#37465a")
fig.subplots_adjust(top=.86, bottom=.25, left=.07, right=.98, wspace=.26)
fig.savefig(HERE / "sensibilidade_isolamento.svg", facecolor="white")
fig.savefig(HERE / "sensibilidade_isolamento.png", dpi=170, facecolor="white")
