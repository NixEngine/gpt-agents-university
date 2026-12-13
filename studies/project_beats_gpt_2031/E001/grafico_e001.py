#!/usr/bin/env python3
"""Grafico opcional do CSV E001; requer matplotlib. Nao altera os calculos."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    pasta = Path(__file__).resolve().parent
    with (pasta / "varredura.csv").open(encoding="utf-8", newline="") as arquivo:
        linhas = [{k: float(v) if v else None for k, v in r.items()} for r in csv.DictReader(arquivo)]
    base = [r for r in linhas if r["T_alvo_C"] == 20 and r["UA_W_por_K"] == 2 and r["P_eletronica_W"] == 200]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 13,
                         "axes.labelsize": 11, "axes.spines.top": False, "axes.spines.right": False})
    fig, eixos = plt.subplots(1, 2, figsize=(13.5, 6.0))
    fig.patch.set_facecolor("#F7F9FB")
    fig.suptitle("GPT.2031 · E001 | Orçamento térmico estacionário hipotético", fontsize=17, fontweight="bold", y=0.97)
    fig.text(0.5, 0.895, "Alvo = 20 °C · UA = 2 W/K · eletrônica = 200 W   |   Casos selecionados da varredura", ha="center", color="#384250")

    temperaturas = sorted({r["T_amb_C"] for r in base})
    posicoes = list(range(len(temperaturas)))
    sem = [next(r["Q_aquec_com_recuperacao_W"] for r in base if r["T_amb_C"] == t and r["f_recuperavel"] == 0) for t in temperaturas]
    com = [next(r["Q_aquec_com_recuperacao_W"] for r in base if r["T_amb_C"] == t and r["f_recuperavel"] == 0.5) for t in temperaturas]
    ax = eixos[0]
    ax.bar([x - 0.19 for x in posicoes], sem, width=0.38, color="#69788C", label="Sem recuperação")
    ax.bar([x + 0.19 for x in posicoes], com, width=0.38, color="#D97231", label="Recuperação f = 0,50")
    ax.set_xticks(posicoes, [f"{t:g}" for t in temperaturas])
    ax.set_title("Aquecimento adicional da bateria", pad=13)
    ax.set_xlabel("Temperatura ambiente (°C)")
    ax.set_ylabel("Potência térmica (W)")
    ax.set_ylim(0, 180)
    ax.legend(frameon=False, fontsize=10, loc="upper right")
    ax.text(1, 145, "A −40 °C:\n120 W → 20 W", ha="center", va="center", fontsize=12,
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "white", "edgecolor": "#C6CED8"})

    ax = eixos[1]
    casos = sorted([r for r in base if r["T_amb_C"] == -40], key=lambda r: r["f_recuperavel"])
    posicoes = list(range(len(casos)))
    rec = [r["Q_recuperado_bateria_W"] for r in casos]
    aquec = [r["Q_aquec_com_recuperacao_W"] for r in casos]
    ax.bar(posicoes, rec, width=0.62, color="#168B86", label="Calor recuperado entregue à bateria")
    ax.bar(posicoes, aquec, width=0.62, bottom=rec, color="#D97231", label="Aquecimento adicional")
    ax.axhline(120, color="#56616E", linestyle="--", linewidth=1)
    ax.text(4.45, 123, "Perda: 120 W", ha="right", fontsize=10, color="#384250")
    for x, q_rec, q_aquec in zip(posicoes, rec, aquec):
        if q_rec:
            ax.text(x, q_rec / 2, f"{q_rec:g}", ha="center", va="center", color="white", fontweight="bold")
        if q_aquec:
            ax.text(x, q_rec + q_aquec / 2, f"{q_aquec:g}", ha="center", va="center", color="white", fontweight="bold")
    ax.set_xticks(posicoes, [f"{r['f_recuperavel']:.2f}".replace(".", ",") for r in casos])
    ax.set_title("Reposição da perda térmica a −40 °C", pad=13)
    ax.set_xlabel("Fração recuperável da potência da eletrônica (f)")
    ax.set_ylabel("Potência térmica (W)")
    ax.set_ylim(0, 165)
    ax.legend(frameon=False, fontsize=9, loc="upper center")
    for ax in eixos:
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#DEE4EC", linewidth=0.8)
    fig.text(0.5, 0.045, "Recuperação limitada à demanda da bateria. Potência térmica evitada não é geração elétrica.\nModelo sem partida, transientes, calor próprio da bateria ou consumo do circuito térmico.", ha="center", fontsize=10, color="#384250")
    fig.subplots_adjust(left=0.07, right=0.97, bottom=0.20, top=0.79, wspace=0.25)
    fig.savefig(pasta / "orcamento_termico.png", dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("orcamento_termico.png gerado a partir de varredura.csv")


if __name__ == "__main__":
    main()
