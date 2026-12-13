#!/usr/bin/env python3
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE=Path(__file__).resolve().parent
rows=[json.loads(s) for s in (HERE.parent/'results/all_impedance_cases.jsonl').read_text().splitlines()]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(1,2,figsize=(14.8,6.7),gridspec_kw={'width_ratios':[1.5,1]})
fig.subplots_adjust(top=.77,bottom=.25,left=.075,right=.97,wspace=.29)
fig.suptitle('Acrescentar um instrumento muda o sistema observado',x=.075,y=.97,ha='left',fontsize=21,weight='bold')
fig.text(.075,.895,'RLC paralelo ilustrativo · fonte ideal de corrente de 1 µA RMS · parâmetros sem ajuste histórico',fontsize=12,color='#4e5b70')
series=[('infinity','#087f8c','Sem condutância extra'),(1e6,'#c66835','Rp = 1 MΩ'),(1e5,'#555b9c','Rp = 100 kΩ')]
for rp,color,label in series:
    s=[r for r in rows if r['Rp_ohm']==rp]
    ax[0].plot(range(4),[1000*r['fixed_voltage_rms_v'] for r in s],color=color,marker='o',lw=2.2,label=label)
    ax[0].plot(range(4),[1000*r['retuned_voltage_rms_v'] for r in s],color=color,ls='--',lw=2,marker='s',ms=4)
ax[0].set_title('A. Tensão na frequência original e após ressintonia',loc='left',fontsize=13,pad=15)
ax[0].set_ylabel('Tensão RMS (mV)');ax[0].set_ylim(0,110)
fig.legend(handles=[Line2D([0],[0],color=color,marker='o',lw=2,label=label) for _,color,label in series],loc='lower left',bbox_to_anchor=(.075,.105),ncol=3,frameon=False,fontsize=10)
ax[0].text(2.99,103,'100 mV',color=series[0][1],ha='right',fontsize=11)
ax[0].text(2.99,94,'90,91 mV',color=series[1][1],ha='right',fontsize=11)
ax[0].text(2.99,53,'50 mV',color=series[2][1],ha='right',fontsize=11)
s=[r for r in rows if r['Rp_ohm']=='infinity']
fr=[r['retuned_frequency_hz']/1000 for r in s]
ax[1].plot(range(4),fr,color='#263d55',marker='o',lw=2.2)
ax[1].set_title('B. Frequência de susceptância nula',loc='left',fontsize=13,pad=15)
ax[1].set_ylabel('Frequência (kHz)');ax[1].set_ylim(32,54)
for x,y in enumerate(fr):ax[1].annotate(f'{y:.2f}'.replace('.',','),(x,y),xytext=(0,10),textcoords='offset points',ha='center',fontsize=11)
ax[1].text(.05,.07,'Mesma curva para os três valores de Rp\ncom G constante em frequência.',transform=ax[1].transAxes,fontsize=11,color='#4e5b70')
for a in ax:
    a.set_xticks(range(4),['0','10','100','1.000'])
    a.set_xlabel('Capacitância acrescentada Cp (pF; categorias)')
    a.grid(axis='y',color='#d9e1eb',alpha=.9)
fig.legend(handles=[Line2D([0],[0],color='#344255',lw=2,label='Frequência original fixa'),Line2D([0],[0],color='#344255',lw=2,ls='--',label='Ressintonia')],loc='lower right',bbox_to_anchor=(.97,.11),ncol=2,frameon=False,fontsize=10)
fig.text(.075,.055,'L = 10 mH; C0 = 1 nF; R0 = 100 kΩ. Ressintonia restaura 100 mV somente sem condutância adicional, sob esta fonte ideal.',fontsize=10,color='#4e5b70')
fig.text(.075,.025,'Fonte: R024, 12 casos completos; auditoria independente: 9/9 grupos. Energia fixa e carga fixa são condições separadas.',fontsize=10,color='#4e5b70')
fig.savefig(HERE/'carregamento_instrumento_r024.png',dpi=180)
fig.savefig(HERE/'carregamento_instrumento_r024.svg')
