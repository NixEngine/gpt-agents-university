"""Figura funcional autoral R006: três baterias completas e troca de membro.

Gera PNG e SVG na pasta deste arquivo. Não seleciona hardware, dimensões,
topologia de conversor ou parâmetros de proteção. 48 V é uma hipótese.
Dependência: matplotlib. Formato A3 paisagem.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch


OUT = Path(__file__).resolve().parent
STEM = "R006_arquitetura_tres_baterias"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "svg.fonttype": "none",
    "savefig.facecolor": "white",
})

W, H = 16.54, 11.69
fig = plt.figure(figsize=(W, H), facecolor="white")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

INK = "#17324D"
MUTED = "#536576"
LINE = "#CAD5DF"
TEAL = "#077E77"
BLUE = "#2563A3"
GRAY = "#78838C"
PANEL = "#F7FAFC"


def label(x, y, text, size=11, color=INK, weight="normal", ha="left", va="center", **kwargs):
    return ax.text(x, y, text, fontsize=size, color=color, fontweight=weight,
                   ha=ha, va=va, linespacing=1.3, **kwargs)


def box(x, y, width, height, face="white", edge=LINE, lw=1.2, radius=0.10):
    patch = FancyBboxPatch(
        (x, y), width, height,
        boxstyle=f"round,pad=0.012,rounding_size={radius}",
        facecolor=face, edgecolor=edge, linewidth=lw,
    )
    ax.add_patch(patch)
    return patch


def arrow(x1, y1, x2, y2, color=INK, lw=1.6, active=True):
    if active:
        ax.add_patch(FancyArrowPatch(
            (x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11,
            linewidth=lw, color=color, shrinkA=1, shrinkB=1,
        ))
    else:
        ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw,
                solid_capstyle="round")


label(0.60, 11.18, "Pelve fixa + membros com baterias completas", 22, weight="bold")
label(0.61, 10.76,
      "PROJECT BEATS GPT 2031  ·  R006  |  Situação ilustrativa: retirada do MID, com ramos pélvico e esquerdo disponíveis.",
      10.8, MUTED)

# Painel A: representação funcional de potência; o sentido das setas é descarga.
box(0.45, 4.02, 15.64, 6.33, face=PANEL, edge=LINE, radius=0.14)
label(0.72, 10.00, "A  Alimentação distribuída", 16, weight="bold")
label(10.53, 9.83, "Barramento CC\n48 V (hipótese)", 11.4, weight="bold", ha="center")

BUS_X = 10.53
ax.plot([BUS_X, BUS_X], [5.12, 9.20], color=INK, lw=4.2,
        solid_capstyle="round", zorder=2)


def battery_branch(y, title, status, color, face, active=True):
    # O contorno agrega as funções do módulo; não representa um invólucro CAD.
    box(0.72, y - 0.65, 8.90, 1.32, face=face, edge=color, lw=1.0, radius=0.10)
    label(0.91, y + 0.47, title, 11.8, color, weight="bold")
    label(5.54, y + 0.47, status, 9.7, color)

    box(0.92, y - 0.43, 2.52, 0.76, edge=color)
    label(2.18, y - 0.05, "Bateria completa\nterminais (+) e (−)", 11.4,
          color, ha="center")
    box(3.77, y - 0.43, 1.43, 0.76, edge=color)
    label(4.485, y - 0.05, "BMS +\nproteção", 11.3, color, ha="center")
    box(5.54, y - 0.43, 3.88, 0.76, edge=color)
    label(7.48, y - 0.05,
          "Conversão CC/CC + limitação\nBloqueio de retorno + desconexão",
          10.9, color, ha="center")
    arrow(3.44, y - 0.05, 3.77, y - 0.05, color, active=active)
    arrow(5.20, y - 0.05, 5.54, y - 0.05, color, active=active)
    if active:
        arrow(9.42, y - 0.05, BUS_X, y - 0.05, color, lw=2)
        ax.add_patch(Circle((BUS_X, y - 0.05), 0.052, color=color, zorder=4))
    else:
        # Símbolo funcional de ramo aberto: não implica isolamento galvânico.
        cy = y - 0.05
        ax.plot([9.42, 9.72], [cy, cy], color=color, lw=1.5)
        ax.plot([10.12, BUS_X], [cy, cy], color=color, lw=1.5)
        ax.plot([9.72, 10.10], [cy, cy + 0.25], color=color, lw=1.6)
        for x in (9.72, 10.12):
            ax.add_patch(Circle((x, cy), 0.038, facecolor="white", edgecolor=color,
                                linewidth=1.2, zorder=5))
        label(10.01, cy - 0.33, "RAMO\nABERTO", 8.0, color, weight="bold", ha="center")


battery_branch(8.68, "Pelve · bateria fixa", "Pronta antes da troca", TEAL, "#EDF8F4")
battery_branch(7.10, "MID · módulo removível", "Corrente reduzida; ramo desconectado", GRAY, "#F0F2F4", active=False)
battery_branch(5.52, "MIE · módulo removível", "Pode continuar contribuindo", BLUE, "#EFF5FC")

# Derivações distintas após o barramento; não cruzam os três ramos de entrada.
box(11.55, 7.91, 3.92, 1.00, face="white", edge=INK, lw=1.2)
label(13.51, 8.60, "Cargas essenciais", 13.0, weight="bold", ha="center")
label(13.51, 8.24, "Computação, controle e sensores", 10.8, MUTED, ha="center")
arrow(BUS_X, 8.41, 11.55, 8.41, INK, lw=2)
ax.add_patch(Circle((BUS_X, 8.41), 0.052, color=INK, zorder=4))

box(11.55, 6.15, 3.92, 1.00, face="white", edge=INK, lw=1.2)
label(13.51, 6.84, "Atuadores e auxiliares", 13.0, weight="bold", ha="center")
label(13.51, 6.48, "Demanda autorizada durante a troca", 10.7, MUTED, ha="center")
arrow(BUS_X, 6.65, 11.55, 6.65, INK, lw=2)
ax.add_patch(Circle((BUS_X, 6.65), 0.052, color=INK, zorder=4))

label(11.58, 5.35, "Continuidade é requisito de projeto:\ndepende de reserva, potência e testes.",
      10.4, MUTED, va="center")

label(0.78, 4.55,
      "Cada ramo tem interface própria de potência; as baterias não são conectadas diretamente em paralelo.",
      10.6, MUTED)
label(0.78, 4.25,
      "Setas: descarga. A recarga utiliza caminho controlado separado, não detalhado nesta figura.",
      10.6, MUTED)

# Painel B: sequência de estados da troca; não especifica um procedimento montado.
box(0.45, 0.78, 15.64, 3.00, face=PANEL, edge=LINE, radius=0.14)
label(0.72, 3.43, "B  Sequência funcional de troca do MID", 16, weight="bold")

steps = [
    ("1  Apoiar e confirmar", "Estabilidade mecânica\nReserva pélvica disponível"),
    ("2  Reduzir e isolar", "Reduzir corrente do MID\nDesconectar seu ramo"),
    ("3  Trocar o membro", "Retirar o MID isolado\nInstalar o sobressalente"),
    ("4  Identificar e verificar", "Compatibilidade e BMS\nTemperatura e estado"),
    ("5  Pré-carregar e acoplar", "Limitar o transitório\nHabilitar contribuição"),
]
xs = [0.75, 3.85, 6.95, 10.05, 13.15]
for i, ((title, body), x) in enumerate(zip(steps, xs)):
    box(x, 1.90, 2.70, 1.10, face="white", edge=LINE, lw=1.25)
    label(x + 1.35, 2.74, title, 10.8, weight="bold", ha="center")
    label(x + 1.35, 2.27, body, 10.8, MUTED, ha="center")
    if i < len(steps) - 1:
        arrow(x + 2.70, 2.45, xs[i + 1], 2.45, MUTED, lw=1.5)

label(0.78, 1.46,
      "A liberação de cada etapa depende das verificações anteriores. Troca sem desligamento permanece um requisito a validar.",
      10.7, MUTED)
label(0.78, 1.10,
      "Representação unifilar: cada ligação de potência inclui condutores de ida e retorno.",
      10.5, MUTED)

label(0.61, 0.34,
      "DESENHO FUNCIONAL AUTORAL  ·  48 V é hipótese  ·  Ambos os terminais em cada bateria  ·  Dimensões e hardware não selecionados",
      9.5, MUTED)

fig.savefig(OUT / f"{STEM}.png", dpi=180)
fig.savefig(OUT / f"{STEM}.svg")
plt.close(fig)
print(OUT / f"{STEM}.png")
print(OUT / f"{STEM}.svg")
