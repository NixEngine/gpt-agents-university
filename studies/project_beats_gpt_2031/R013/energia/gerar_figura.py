#!/usr/bin/env python3
"""Plot saved hypothetical energy rows; does not execute the model."""
from pathlib import Path
import csv
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

R = Path(__file__).resolve().parent
rows = list(csv.DictReader((R/'todos_casos.csv').open(newline='')))
order = [(p,s) for p in ('ECO','BALANCED','FAST') for s in ('awake','sleep')]
fig, axes = plt.subplots(1,2,figsize=(13,6.4),sharey=True)
fig.patch.set_facecolor('#f5f8fc')
selected=[]
for ax,amb in zip(axes,[20,-20]):
    rr=[]
    for p,s in order:
        matches=[r for r in rows if float(r['period_s'])==.1 and float(r['deadline_s'])==.025
                 and float(r['ambient_C'])==amb and float(r['UA_W_per_K'])==.2
                 and float(r['recovery_fraction'])==.7 and r['profile']==p and r['policy']==s]
        assert len(matches)==1
        rr.append(matches[0])
    selected.extend(rr)
    comp=[float(r['compute_average_W']) for r in rr]
    heater=[float(r['heater_W']) for r in rr]
    ax.bar(range(6),comp,color='#2166ac',label='Processamento')
    ax.bar(range(6),[1.5]*6,bottom=comp,color='#7a8797',label='Serviço essencial')
    ax.bar(range(6),heater,bottom=[c+1.5 for c in comp],color='#e68a29',label='Aquecedor')
    for i,r in enumerate(rr):
        total=float(r['total_average_W'])
        label=f'{total:.2f}'.replace('.',',')
        if r['service_feasible']=='False':
            ax.bar(i,total,color='none',edgecolor='#ad2534',hatch='///',linewidth=1.8)
            label+='*'
        ax.text(i,total+.12,label,ha='center',fontsize=10)
    ax.set_title(f'Ar externo: {amb} °C',fontsize=14,pad=12)
    ax.set_xticks(range(6),[f'{p}\n'+('Acordado' if s=='awake' else 'Repouso') for p,s in order],fontsize=9)
    ax.set_ylim(0,9.1)
    ax.grid(axis='y',alpha=.18)
    ax.set_axisbelow(True)
    ax.spines[['top','right']].set_visible(False)
axes[0].set_ylabel('Potência elétrica média do conjunto (W)',fontsize=11)
fig.suptitle('Poupar processamento muda também a demanda de aquecimento',fontsize=16,fontweight='bold',y=.98)
fig.text(.5,.914,'Mesma tarefa hipotética a 10 Hz • Prazo de 25 ms • Recuperação de calor: 70% • UA = 0,2 W/K',ha='center',fontsize=10)
handles,labels=axes[0].get_legend_handles_labels()
handles.append(Patch(facecolor='none',edgecolor='#ad2534',hatch='///'))
labels.append('Prazo excedido')
fig.legend(handles,labels,loc='lower center',bbox_to_anchor=(.5,.075),ncol=4,frameon=False,fontsize=10)
fig.text(.5,.045,'* ECO em repouso: 27 ms > 25 ms. O consumo menor não atende ao mesmo serviço.',ha='center',fontsize=10,color='#ad2534')
fig.text(.5,.014,'R013 • Perfis e potências hipotéticos; não são medições X9 nem comprovação de viabilidade térmica.',ha='center',fontsize=9,color='#4d5661')
fig.subplots_adjust(left=.07,right=.985,top=.84,bottom=.24,wspace=.16)
fig.savefig(R/'energia_servico.png',dpi=180,facecolor=fig.get_facecolor())
fig.savefig(R/'energia_servico.svg',facecolor=fig.get_facecolor())
(R/'linhas_da_figura.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'selected_rows':len(selected),'figures':['energia_servico.png','energia_servico.svg']}))
