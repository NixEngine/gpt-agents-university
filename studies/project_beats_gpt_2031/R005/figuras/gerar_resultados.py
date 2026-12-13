#!/usr/bin/env python3
"""Figuras de resultados próprios. Lê todos os dados do cálculo, sem reexecutá-lo."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'figuras'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.labelcolor':'#253b4b','text.color':'#253b4b',
                     'axes.titleweight':'bold','svg.fonttype':'none'})

def read(name):
    with (ROOT/'modelo'/name).open() as f:
        return list(csv.DictReader(f))

def curve(ax, case, variable, label, color, style='-'):
    r=read('W009_'+case+'_dt5s.csv')
    ax.plot([float(x['tempo_s'])/3600 for x in r],
            [float(x[variable]) for x in r],label=label,color=color,lw=2.4,ls=style)

def save(fig,name):
    fig.savefig(OUT/(name+'.png'),dpi=210,bbox_inches='tight',facecolor='white')
    fig.savefig(OUT/(name+'.svg'),bbox_inches='tight',facecolor='white')
    plt.close(fig)

fig,axs=plt.subplots(1,2,figsize=(13.8,5.5))
curve(axs[0],'S4_partida_fria','T_imersao_C','Banho - ramo inicial','#0b7e87','--')
curve(axs[0],'S4_partida_fria','T_bateria_C','Bateria - ramo inicial','#c66b29','--')
curve(axs[0],'S7_partida_ramo_ampliado','T_bateria_C','Bateria - ramo ampliado','#c66b29')
axs[0].axhline(10,color='#718495',lw=1,ls=':',label='Alvo ilustrativo: 10 °C')
axs[0].set(title='Partida de todo o conjunto a −40 °C',xlabel='Tempo (h)',ylabel='Temperatura do nó (°C)',xlim=(0,4),ylim=(-43,28))
axs[0].legend(loc='lower right',fontsize=9.5,frameon=False)
for case,label,color in [('S5_radiador_falha_sem_resposta','Sem redução de carga','#c55b42'),
                         ('S6_radiador_falha_limitador','Redução entre 55 e 65 °C','#b48827'),
                         ('S8_falha_limitador_antecipado','Redução entre 45 e 55 °C','#0b7e87')]:
    curve(axs[1],case,'T_imersao_C',label,color)
axs[1].axvline(1,color='#718495',ls=':',lw=1)
axs[1].axhline(60,color='#718495',ls='--',lw=1,label='Limiar ilustrativo: 60 °C')
axs[1].text(1.06,28,'Radiador bloqueado',fontsize=9)
axs[1].set(title='Banho após perda da rejeição principal',xlabel='Tempo (h)',ylabel='Temperatura do banho (°C)',xlim=(0,4),ylim=(20,112))
axs[1].legend(loc='upper left',fontsize=9.5,frameon=False)
for ax in axs: ax.grid(alpha=.2)
fig.suptitle('GPT.2031 / R005 - Simulação térmica W009',fontsize=17,weight='bold',y=1.01)
fig.text(.5,-.035,'Rede hipotética de quatro nós; RK4, passo de 5 s. Os alvos não são limites de hardware.\nAquecimento e redução de carga têm custos próprios; viscosidade e mudança de fase não integram esta rede.',ha='center',fontsize=10)
fig.tight_layout()
save(fig,'transientes_w009')

rows=read('W007_hidraulica_completa.csv')
sel={}
for r in rows:
    if float(r['diametro_mm'])==8 and float(r['T_propriedade_C']) in (-20,40):
        if r['fluido'] in ('SYLTHERM_XLT','DOWFROST_50pct_PG_volume'):
            sel[(r['fluido'],float(r['T_propriedade_C']))]=r
fig,axs=plt.subplots(1,2,figsize=(13.8,5.5))
x=np.arange(2); width=.34
for idx,(fluid,label,color) in enumerate([('DOWFROST_50pct_PG_volume','Água + PG 50% vol.','#0b7e87'),('SYLTHERM_XLT','Silicone XLT','#b57930')]):
    offset=(idx-.5)*width
    for ax,key,unit in [(axs[0],'vazao_L_min','L/min'),(axs[1],'potencia_eletrica_estimada_W','W')]:
        vals=[float(sel[(fluid,t)][key]) for t in (-20,40)]
        bars=ax.bar(x+offset,vals,width,label=label,color=color)
        for bar,v in zip(bars,vals):
            ax.text(bar.get_x()+bar.get_width()/2,v*1.045,f'{v:.3f}',ha='center',va='bottom',fontsize=10)
for ax in axs:
    ax.set_xticks(x,('−20 °C','40 °C'));ax.set_xlabel('Temperatura das propriedades tabuladas')
    ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.legend(frameon=False,loc='upper right',fontsize=10)
axs[0].set(title='Vazão para transportar 100 W com ΔT = 5 K',ylabel='Vazão volumétrica (L/min)',ylim=(0,1.1))
axs[1].set(title='Contribuição idealizada do tubo à bomba',ylabel='Potência elétrica estimada (W)',ylim=(0,.205))
fig.suptitle('GPT.2031 / R005 - Cálculos hidráulicos W007',fontsize=17,weight='bold',y=1.01)
fig.text(.5,-.035,'Tubo reto de 2 m, diâmetro interno 8 mm; eficiência de bomba assumida 30%. Regime laminar desenvolvido.\nExclui entrada, trocador, válvulas e consumo de repouso. Fonte das propriedades: fichas Dow; resultados calculados.',ha='center',fontsize=10)
fig.tight_layout()
save(fig,'hidraulica_w007')
print('Figuras PNG/SVG geradas a partir dos CSV completos.')
