from pathlib import Path
from fractions import Fraction
import csv, json, hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

P=Path(__file__).resolve().parent
data=[r for r in csv.DictReader((P/'fluid_trace_complete.csv').open()) if r['case']=='pause_2ms']
f=lambda key:np.array([float(Fraction(r[key])) for r in data])
t=f('time_ms');a=f('arrival_work_ms');d=f('departed_work_ms');q=f('backlog_work_ms');w=f('virtual_delay_ms')
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(3,1,figsize=(10.5,9.5),sharex=True,layout='constrained')
fig.suptitle('Fila, espera e esvaziamento são medidas diferentes',fontsize=17,fontweight='bold')
axs[0].plot(t,a,label='Trabalho recebido',color='#177E89',lw=2)
axs[0].plot(t,d,label='Trabalho entregue',color='#9A5BC1',lw=2)
axs[0].fill_between(t,a,d,color='#177E89',alpha=.12)
axs[0].set_ylabel('Trabalho acumulado\n(ms de serviço)');axs[0].legend(loc='upper left',frameon=False)
axs[1].plot(t,q,color='#177E89',lw=2)
axs[1].scatter([2],[1.4234],color='#177E89',zorder=3)
axs[1].annotate('Fila máxima: 1,4234 ms de serviço',xy=(2,1.4234),xytext=(2.6,1.35),arrowprops={'arrowstyle':'->','color':'#555'})
axs[1].set_ylabel('Trabalho pendente\n(ms de serviço)')
axs[2].plot(t[t>0],w[t>0],color='#D15D43',lw=2,label='Atraso virtual de uma chegada')
axs[2].scatter([0],[0],color='#D15D43',zorder=3,label='d(0)=0: entrada acumulada nula')
axs[2].scatter([0],[2],facecolors='white',edgecolors='#D15D43',s=65,zorder=4)
axs[2].axhline(1.602,color='#343A40',ls='--',label='Prazo inclusivo: 1,602 ms')
cutoff=3980/2883
axs[2].axvspan(0,cutoff,color='#D15D43',alpha=.12)
axs[2].annotate('Supremo: 2 ms\n(limite pela direita)',xy=(0,2),xytext=(1.8,1.95),arrowprops={'arrowstyle':'->','color':'#555'})
axs[2].set_ylabel('Duração da espera\n(ms)');axs[2].set_xlabel('Instante da chegada / leitura (ms)')
axs[2].legend(loc='upper right',bbox_to_anchor=(1,.75),frameon=False,fontsize=9)
for ax in axs:
 ax.axvline(2,color='#888',ls=':',lw=1);ax.axvline(20000/2883,color='#888',ls=':',lw=1);ax.grid(alpha=.16);ax.set_xlim(0,8)
axs[0].text(2.05,.3,'fim da pausa',rotation=90,color='#555',fontsize=9)
axs[0].text(20000/2883+.08,.3,'fila vazia',rotation=90,color='#555',fontsize=9)
fig.supxlabel('Modelo sintético FIFO fluido; U=0,7117; uma pausa de 2 ms. Não representa ensaio de hardware.',fontsize=10)
fig.savefig(P/'FILA_E_ATRASO_R027.png',dpi=170)
fig.savefig(P/'FILA_E_ATRASO_R027.svg')
(P/'PLOT_PROVENANCE.json').write_text(json.dumps({'source':'fluid_trace_complete.csv','source_sha256':hashlib.sha256((P/'fluid_trace_complete.csv').read_bytes()).hexdigest(),'case':'pause_2ms','points':len(data),'physical_measurement':False,'zero_origin_convention':'closed point d(0)=0, open point right limit=2'},indent=2)+'\n')
