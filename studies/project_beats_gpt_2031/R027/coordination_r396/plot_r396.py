#!/usr/bin/env python3
"""Plot only recorded data; exact fractions remain in the long CSVs."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
with (root/'results'/'plot_data.csv').open() as f:
    rows=list(csv.DictReader(f))
x=[float(r['t']) for r in rows]
fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained')
colors={'A':'#185c9c','majority':'#bf5b17','mixture':'#743c9a','oracle':'#535a61'}
names={'A':'Canal A','majority':'Maioria','mixture':'75% maioria + 25% A','oracle':'Bayes informado'}
for key in colors:
    axes[0].plot(x,[100*float(r[key+'_risk']) for r in rows],label=names[key],color=colors[key],linewidth=2,linestyle='--' if key=='oracle' else '-')
for key in ('A','majority','mixture'):
    axes[1].plot(x,[100*float(r[key+'_regret']) for r in rows],label=names[key],color=colors[key],linewidth=2)
for ax in axes:
    ax.axvline(.005,color='#999999',linestyle=':',linewidth=1)
    ax.set_xlabel('Dependência tripla t = P(E = 111)')
    ax.grid(alpha=.18)
    ax.set_xlim(0,.02)
axes[0].set_title('Erro absoluto')
axes[0].set_ylabel('Probabilidade de erro (%)')
axes[1].set_title('Excesso de erro sobre Bayes informado')
axes[1].set_ylabel('Arrependimento (pontos percentuais)')
axes[0].legend(fontsize=8,loc='lower left')
axes[1].legend(fontsize=8,loc='upper left')
fig.suptitle('Mesmo modelo, critérios de escolha diferentes — R396 / reprodução R027',fontsize=12)
fig.savefig(root/'R396_RISCO_E_ARREPENDIMENTO.png',dpi=180)
fig.savefig(root/'R396_RISCO_E_ARREPENDIMENTO.svg')
