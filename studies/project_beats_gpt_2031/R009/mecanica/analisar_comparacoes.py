#!/usr/bin/env python3
"""Matched comparisons and module-position schematic. Run after modelo_mecanico.py."""
from pathlib import Path
import csv
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
KEYS = ['posture', 'mass_split', 'pack_Wh_kg', 'compute_mass_scale',
        'calf_r_m', 'biceps_r_m', 'cadence_steps_min']
METRICS = ['total_mass_kg', 'static_com_z_m', 'quasistatic_ay_bound_m_s2',
           'work_positive_J_cycle', 'shaft_bus_mean_regen40_W', 'peak_shoulder_torque_Nm']

def main():
    with (ROOT / 'varredura_completa.csv').open() as f:
        rows = list(csv.DictReader(f))
    baseline = {tuple(r[k] for k in KEYS): r for r in rows if r['variant'] == 'BASE_CALVES'}
    matched = []
    for r in rows:
        if r['variant'] == 'BASE_CALVES':
            continue
        b = baseline[tuple(r[k] for k in KEYS)]
        out = {k: r[k] for k in ['variant'] + KEYS}
        for m in METRICS:
            value, ref = float(r[m]), float(b[m])
            out[m + '_baseline'] = ref
            out[m + '_variant'] = value
            out[m + '_delta'] = value - ref
            out[m + '_change_pct'] = 100 * (value / ref - 1) if ref else ''
        matched.append(out)
    with (ROOT / 'comparacoes_pareadas.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(matched[0]))
        writer.writeheader()
        writer.writerows(matched)
    summary = {}
    for variant in ['BICEPS_REPLACE', 'BICEPS_ADD']:
        vals = [r['shaft_bus_mean_regen40_W_change_pct'] for r in matched if r['variant'] == variant]
        summary[variant] = {
            'matched_cases': len(vals),
            'mechanical_component_change_pct_min': min(vals),
            'mechanical_component_change_pct_max': max(vals),
            'cases_component_lower_than_reference': sum(v < 0 for v in vals),
            'cases_component_higher_than_reference': sum(v > 0 for v in vals),
            'caution': 'Grid case counts are not probabilities or frequency estimates of real operation.'
        }
    (ROOT / 'comparacoes_resumo.json').write_text(json.dumps(summary, indent=2) + '\n')

    # Frontal position schematic; labels are hypotheses, not CAD packaging.
    fig, axes = plt.subplots(1, 3, figsize=(13, 7), sharey=True)
    variants = ['BASE_CALVES', 'BICEPS_REPLACE', 'BICEPS_ADD']
    titles = ['Referência: 1.000 Wh / 46,8 kg', 'Substituição: 1.000 Wh / 46,8 kg', 'Adição: 1.200 Wh / 47,8 kg']
    for ax, variant, title in zip(axes, variants, titles):
        ax.plot([0, 0], [.90, 1.42], color='#888888', lw=9, zorder=1)
        ax.scatter([0], [1.59], s=1000, facecolors='none', edgecolors='#888888', lw=2)
        for sign in [-1, 1]:
            ax.plot([0, sign * .25, sign * .25], [1.42, 1.42, 1.12], color='#888888', lw=7, zorder=1)
            ax.plot([0, sign * .10, sign * .10, sign * .10], [.90, .90, .48, .06], color='#888888', lw=7, zorder=1)
            ax.scatter([sign * .10], [.69], s=230, marker='s', color='#426b91', zorder=2)
            if variant != 'BICEPS_REPLACE':
                ax.scatter([sign * .10], [.26], s=200, marker='s', color='#c67738', zorder=3)
            if variant != 'BASE_CALVES':
                ax.scatter([sign * .25], [1.27], s=260, marker='s', color='#c67738', zorder=3)
                ax.scatter([sign * .25], [1.32], s=90 if sign == -1 else 50, color='#479a86', zorder=4)
        ax.scatter([0], [.90], s=120, marker='s', color='#426b91', zorder=3)
        ax.scatter([0], [1.30], s=50, marker='s', color='#426b91', zorder=3)
        if variant == 'BASE_CALVES':
            ax.scatter([.035], [1.30], s=150, color='#479a86', zorder=4)
        ax.annotate('2 × 350 Wh', xy=(.10, .69), xytext=(.29, .73), fontsize=10, arrowprops={'arrowstyle': '-', 'color': '#555555'})
        ax.annotate('Pelve 80 Wh', xy=(0, .90), xytext=(-.53, .99), fontsize=9, arrowprops={'arrowstyle': '-', 'color': '#555555'})
        if variant != 'BICEPS_REPLACE':
            ax.annotate('2 × 100 Wh', xy=(.10, .26), xytext=(.23, .31), fontsize=10, arrowprops={'arrowstyle': '-', 'color': '#555555'})
        if variant != 'BASE_CALVES':
            ax.annotate('100 Wh + IA\nem cada braço', xy=(.25, 1.27), xytext=(.29, 1.46), fontsize=9, arrowprops={'arrowstyle': '-', 'color': '#555555'})
        else:
            ax.annotate('IA central\n1,8 kg total', xy=(.035, 1.30), xytext=(.28, 1.37), fontsize=10, arrowprops={'arrowstyle': '-', 'color': '#555555'})
        ax.set(xlim=(-.58, .67), ylim=(0, 1.78), xlabel='Posição lateral esquemática (m)', title=title)
        ax.grid(axis='y', alpha=.20)
        ax.set_xticks([-.25, 0, .25])
    axes[0].set_ylabel('Altura (m)')
    fig.suptitle('R009 — Distribuição hipotética dos módulos\nAzul: energia comum | Laranja: reservas | Verde: computação', fontsize=15)
    fig.text(.5, .012, '200 Wh/kg por pack; corpo vazio 40 kg; IA 1,2 + 0,6 kg. Cápsula 20 Wh central presente nas três variantes.\nA estrutura das panturrilhas permanece em todas as variantes; desenho não representa CAD nem volume disponível.', ha='center', fontsize=10)
    fig.tight_layout(rect=[0, .075, 1, .92])
    fig.savefig(ROOT / 'posicoes_modulos.png', dpi=180)
    fig.savefig(ROOT / 'posicoes_modulos.svg')
    plt.close(fig)
    print(json.dumps({'matched_comparisons': len(matched), 'summary': summary}, indent=2))

if __name__ == '__main__':
    main()
