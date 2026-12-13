#!/usr/bin/env python3
"""Prancha W015 derivada do CSV do modelo; sem repetir seus números de entrada."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle


ROOT = Path(__file__).resolve().parent
CSV = ROOT.parent / "modelo" / "W015_reserva_pelve_completa.csv"


def number(value, decimals=0):
    return f"{value:.{decimals}f}".replace(".", ",")


def main():
    with CSV.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))

    powers = sorted({float(row["swap_power_W_assumed"]) for row in rows})
    minutes = sorted({float(row["swap_duration_min_assumed"]) for row in rows})
    lookup = {
        (float(row["swap_power_W_assumed"]), float(row["swap_duration_min_assumed"])): row
        for row in rows
    }
    reference = float(rows[0]["pelvic_reference_nominal_Wh"])
    available = float(rows[0]["reference_bus_energy_available_Wh"])
    efficiency = float(rows[0]["dc_efficiency_assumed"])
    usable = float(rows[0]["usable_nominal_energy_fraction_assumed"])
    sufficient = sum(row["reference_energy_sufficient"] == "True" for row in rows)
    durations = [
        float(lookup[(power, minutes[0])]["reference_energy_limited_duration_min"])
        for power in powers
    ]

    ink = "#19303c"
    muted = "#4c6470"
    green_fill, green_ink = "#e3f0e9", "#245a45"
    red_fill, red_ink = "#f9e2dd", "#9c3325"
    blue = "#376d8b"
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 12,
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": muted,
        "ytick.color": ink,
        "svg.fonttype": "none",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    fig = plt.figure(figsize=(13.2, 7.3), facecolor="white")
    grid = fig.add_gridspec(1, 2, left=0.075, right=0.955, bottom=0.36,
                           top=0.75, wspace=0.27, width_ratios=[1, 1.1])
    matrix = fig.add_subplot(grid[0, 0])
    bars = fig.add_subplot(grid[0, 1])

    fig.text(0.055, 0.935, "Reserva pélvica durante a troca de membros",
             fontsize=21, weight="bold", va="top")
    fig.text(0.055, 0.883,
             f"Exemplo hipotético · referência de {number(reference)} Wh nominais na pelve",
             fontsize=13, color=muted, va="top")
    matrix.set_title("A   Energia nominal mínima [Wh]", loc="left",
                     fontsize=14, weight="bold", pad=30)
    bars.set_title("B   Duração pela energia disponível", loc="left",
                   fontsize=14, weight="bold", pad=30)

    for row_index, power in enumerate(powers):
        for column_index, duration in enumerate(minutes):
            row = lookup[(power, duration)]
            required = float(row["minimum_pelvic_nominal_energy_Wh"])
            fits = row["reference_energy_sufficient"] == "True"
            matrix.add_patch(Rectangle(
                (column_index - 0.48, row_index - 0.46), 0.96, 0.92,
                facecolor=green_fill if fits else red_fill,
                edgecolor="white" if fits else red_ink,
                linewidth=1.7 if not fits else 1.0,
            ))
            matrix.text(column_index, row_index - (0.09 if not fits else 0),
                        number(required, 2), ha="center", va="center",
                        fontsize=19, weight="bold",
                        color=green_ink if fits else red_ink)
            if not fits:
                matrix.text(column_index, row_index + 0.25,
                            f"acima de {number(reference)} Wh",
                            ha="center", va="center", fontsize=9.5,
                            color=red_ink)
    matrix.set_xlim(-0.5, len(minutes) - 0.5)
    matrix.set_ylim(len(powers) - 0.5, -0.5)
    matrix.set_xticks(range(len(minutes)), [f"{number(t)} min" for t in minutes])
    matrix.set_yticks(range(len(powers)), [f"{number(p)} W" for p in powers])
    matrix.set_xlabel("Duração da troca", labelpad=14)
    matrix.tick_params(length=0, pad=9)
    for spine in matrix.spines.values():
        spine.set_visible(False)

    ypos = list(range(len(powers)))
    bars.barh(ypos, durations, height=0.55, color=blue, zorder=3)
    bars.set_yticks(ypos, [f"{number(p)} W" for p in powers])
    bars.set_ylim(len(powers) - 0.5, -0.5)
    bars.set_xlim(0, max(durations) * 1.18)
    bars.set_xlabel("Duração limitada pela energia [min]", labelpad=14)
    bars.tick_params(axis="y", length=0, pad=7)
    bars.grid(axis="x", color="#dce3e7", linewidth=0.7, zorder=0)
    bars.spines["left"].set_visible(False)
    bars.spines["bottom"].set_color("#b9c5cc")
    for y, duration in zip(ypos, durations):
        bars.text(duration + max(durations) * 0.022, y,
                  f"{number(duration, 1)} min", fontsize=13,
                  weight="bold", va="center", ha="left",
                  bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2})
    bars.axvline(max(minutes), color="#8c9aa2", linestyle=(0, (3, 3)),
                 linewidth=1, zorder=2)
    bars.text(max(minutes) + 0.9, -0.39, f"{number(max(minutes))} min",
              fontsize=10, color=muted, va="center")

    fig.legend(
        handles=[
            Patch(facecolor=green_fill, edgecolor=green_ink,
                  label=f"Cabe em {number(reference)} Wh"),
            Patch(facecolor=red_fill, edgecolor=red_ink,
                  label=f"Excede {number(reference)} Wh"),
        ],
        loc="lower left", bbox_to_anchor=(0.075, 0.19), ncol=2,
        frameon=False, fontsize=11.5, handlelength=1.2, columnspacing=1.3,
        borderaxespad=0,
    )
    fig.text(0.555, 0.204,
             f"{number(reference)} Wh nominais → {number(available)} Wh no barramento",
             fontsize=11.5, color=muted)
    fig.text(0.055, 0.147,
             f"{sufficient} de {len(rows)} cenários cabem no balanço de energia.  "
             f"η DC = {number(efficiency, 2)} · fração utilizável = {number(usable, 2)}.",
             fontsize=12.5, weight="bold")
    fig.text(0.055, 0.098,
             "Valores de estudo. Potência admissível, desempenho no frio e transferência entre fontes não foram validados.",
             fontsize=11.5, color=muted)
    fig.text(0.055, 0.052,
             "Project Beats GPT 2031 · R006 / W015 · Dados: W015_reserva_pelve_completa.csv",
             fontsize=10, color=muted)

    for extension in ("png", "svg"):
        destination = ROOT / f"reserva_pelve.{extension}"
        fig.savefig(destination, dpi=200, facecolor="white")
        print(destination)
    plt.close(fig)


if __name__ == "__main__":
    main()
