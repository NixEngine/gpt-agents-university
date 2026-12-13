"""Renderiza os CSVs já calculados; não altera o modelo energético."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
MODEL = HERE.parent / "modelo"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 140})


def load(name):
    with (MODEL / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def equal(row, **criteria):
    return all(float(row[key]) == value for key, value in criteria.items())


def save(fig, name):
    fig.savefig(HERE / (name + ".png"), dpi=180, facecolor="white")
    fig.savefig(HERE / (name + ".svg"), facecolor="white")
    plt.close(fig)


def main():
    rows = load("W016_envelope_completo.csv")
    selected = [r for r in rows if equal(r, connected_reserve_modules=2, ambient_c=-40,
                zone_thermal_conductance_w_per_k=.3, conditional_available_capacity_fraction=.7)]
    selected.sort(key=lambda r: float(r["nonheating_bus_power_w"]))
    p = [float(r["nonheating_bus_power_w"]) for r in selected]
    heaters = [float(r["heater_bus_power_w"]) for r in selected]
    total = [float(r["total_bus_power_w"]) for r in selected]
    duration = [float(r["conditional_duration_h"]) for r in selected]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.4))
    x = list(range(len(p)))
    axes[0].bar(x, p, color="#166b8d", label="Cargas não térmicas")
    axes[0].bar(x, heaters, bottom=p, color="#db8b39", label="Aquecedor complementar")
    axes[0].set_xticks(x, [f"{v:g} W" for v in p])
    axes[0].set_xlabel("Cargas não térmicas no barramento")
    axes[0].set_ylabel("Potência total exigida (W)")
    axes[0].set_ylim(0, 20)
    for a, b in zip(x, total):
        axes[0].text(a, b+.35, f"{b:.1f} W".replace(".", ","), ha="center", weight="bold")
    axes[0].legend(loc="upper left", fontsize=8.5)
    axes[0].set_title("Menos eletrônica → maior déficit térmico", fontsize=11)
    axes[1].plot(p, duration, marker="o", color="#166b8d", lw=2)
    for a, b in zip(p, duration):
        axes[1].annotate(f"{b:.2f} h".replace(".", ","), (a, b), xytext=(0,8), textcoords="offset points", ha="center")
    axes[1].set_ylim(0, 6.4)
    axes[1].set_xticks(p)
    axes[1].set_xlabel("Cargas não térmicas no barramento (W)")
    axes[1].set_ylabel("Duração energética condicional (h)")
    axes[1].grid(axis="y", color="#dddddd", alpha=.7)
    axes[1].set_title("72,64 Wh após a transição", fontsize=11)
    fig.suptitle("W016 · Reserva das panturrilhas e custo térmico", fontsize=15, weight="bold", x=.04, ha="left")
    fig.text(.04,.05,"Hipóteses: 200 Wh nominais; SoH 0,8; janela útil 0,8; fT 0,7; conversão 0,9; transição 8 Wh.\nAmbiente −40 °C; zona +5 °C; UA 0,3 W/K; recuperação de 80% do calor das cargas. Sem medição de hardware.", fontsize=8.7, color="#505050")
    fig.subplots_adjust(left=.08, right=.97, top=.82, bottom=.25, wspace=.30)
    save(fig, "W016_reserva_e_calor")

    capsule = load("W016_capsula_ativa_completo.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.4))
    colors = ["#146b89", "#dd8734"]
    ax = axes[0]
    for power, color in zip([3, 8], colors):
        seq = [r for r in capsule if equal(r, source_pool_nominal_wh=20,
               transition_and_checkpoint_energy_at_bus_wh=1, conditional_available_capacity_fraction=.7,
               zone_thermal_conductance_w_per_k=.1, nonheating_bus_power_w=power)]
        seq.sort(key=lambda r: float(r["ambient_c"]))
        assert all(r["thermal_status"] == "stationary_temperature_bounds_satisfied" for r in seq)
        xx = [float(r["ambient_c"]) for r in seq]
        yy = [float(r["thermal_screened_duration_h"]) for r in seq]
        ax.plot(xx, yy, marker="o", lw=2, color=color, label=f"Carga ativa {power} W")
        for a, b in zip(xx, yy):
            offset = 9 if power == 3 else -17
            ax.annotate(f"{b:.2f} h".replace(".", ","), (a,b), xytext=(0,offset), textcoords="offset points", ha="center", fontsize=9)
    ax.set_ylim(0,3.0)
    ax.set_xticks([-60,-40,-20])
    ax.set_xlabel("Temperatura ambiente (°C)")
    ax.set_ylabel("Duração energética condicional (h)")
    ax.set_title("UA 0,10 W/K; equilíbrio entre +5 e +45 °C", fontsize=11)
    ax.grid(axis="y", color="#dddddd", alpha=.7)
    ax.legend(loc="upper left", fontsize=9)
    ax = axes[1]
    entries = []
    for ua, power in [(.03,3),(.03,8),(.1,3),(.1,8)]:
        r = next(r for r in capsule if equal(r, source_pool_nominal_wh=20,
                 transition_and_checkpoint_energy_at_bus_wh=1, conditional_available_capacity_fraction=.7,
                 zone_thermal_conductance_w_per_k=ua, nonheating_bus_power_w=power, ambient_c=-40))
        entries.append(r)
    extra = [float(r["unmodeled_additional_heat_rejection_w"]) for r in entries]
    ax.bar(range(4), extra, color=["#166b8d", "#bd4c3a", "#166b8d", "#166b8d"])
    ax.set_xticks(range(4), ["3 W\nUA 0,03", "8 W\nUA 0,03", "3 W\nUA 0,10", "8 W\nUA 0,10"])
    ax.set_xlabel("Carga e condutância térmica (W/K)")
    ax.set_ylabel("Rejeição adicional exigida a +45 °C (W)")
    ax.set_ylim(0,4.8)
    for x, value in enumerate(extra):
        ax.text(x,value+.10,f"{value:.2f} W".replace(".",","),ha="center",fontsize=10,weight="bold")
    ax.set_title("Ambiente −40 °C; isolamento também retém calor",fontsize=11)
    ax.grid(axis="y",color="#dddddd",alpha=.5)
    ax.set_axisbelow(True)
    fig.suptitle("W016 · Cápsula ativa com 20 Wh locais", fontsize=15, weight="bold", x=.04, ha="left")
    fig.text(.04,.05,"Hipóteses: 8,064 Wh úteis ao barramento; transição 1 Wh; saldo 7,064 Wh; zona +5 a +45 °C.\n3 W e 8 W são cenários elétricos. A rejeição extra do caso vermelho ainda precisa ser dimensionada; nenhum resfriador foi simulado.", fontsize=8.7, color="#505050")
    fig.subplots_adjust(left=.08, right=.97, top=.82, bottom=.25, wspace=.30)
    save(fig, "W016_capsula_ativa")
    print("W016_reserva_e_calor e W016_capsula_ativa: PNG e SVG gerados.")


if __name__ == "__main__":
    main()
