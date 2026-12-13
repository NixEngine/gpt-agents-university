#!/usr/bin/env python3
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none'})
rows=list(csv.DictReader((ROOT/'mudanca_de_raio.csv').open()))
x=[float(r['radius_change_pct']) for r in rows]
y=[float(r['flow_change_pct_constant_pressure']) for r in rows]
fig,ax=plt.subplots(figsize=(10,6))
fig.patch.set_facecolor('#f7fafb');ax.set_facecolor('#f7fafb')
ax.plot(x,y,'o-',color='#167d8d',lw=2.5,markersize=7)
ax.axhline(0,color='#8da1b1',lw=.8);ax.axvline(0,color='#8da1b1',lw=.8)
ax.set_xlabel('Mudança imposta do raio (%)');ax.set_ylabel('Mudança da vazão ideal (%)')
ax.grid(alpha=.22);ax.spines[['top','right']].set_visible(False)
for a,b in zip(x,y):
 if a in [-20,-10,10,20]:ax.annotate(f'{b:+.2f}%'.replace('.',','),(a,b),xytext=(5,8),textcoords='offset points',fontsize=10)
ax.set_xlim(-24,25);ax.set_ylim(-75,130)
fig.suptitle('W004 · Como a geometria pode regular o fluxo',x=.07,y=.98,ha='left',fontweight='bold',fontsize=18,color='#233a49')
ax.set_title('Comparação geométrica: Q′/Q = (r′/r)⁴',loc='left',fontsize=12,pad=14)
fig.text(.07,.015,'Pressão, viscosidade e comprimento constantes; tubo circular, laminar e desenvolvido.\nAs deformações são hipóteses: o gráfico não demonstra um material ou atuador termorresponsivo.',fontsize=10,color='#536775')
fig.tight_layout(rect=[0,.09,1,.93])
fig.savefig(ROOT/'sensibilidade_raio.png',dpi=180,facecolor=fig.get_facecolor())
fig.savefig(ROOT/'sensibilidade_raio.svg',facecolor=fig.get_facecolor())
