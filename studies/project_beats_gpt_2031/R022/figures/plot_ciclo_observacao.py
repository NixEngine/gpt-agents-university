#!/usr/bin/env python3
"""Render existing A04 observations; no model execution or new experiment."""
from pathlib import Path
import csv, hashlib, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'event_control' / 'results'
result_path = DATA / 'RESULTS.json'
trace_path = DATA / 'selector_all_traces.csv'
case = json.loads(result_path.read_text())['cases']['A04']
with trace_path.open() as stream:
    # Same four delivered event/tick operations as A04; use the already saved trace.
    rows = [r for r in csv.DictReader(stream)
            if int(r['mask']) == 255 and 1 <= int(r['tick']) <= 4]
rows.sort(key=lambda r:int(r['tick']))
t = [0] + [int(r['tick']) for r in rows]
phase = [case['initial']['phase_name']] + [r['phase_name'] for r in rows]
rudder = [case['initial']['rudder_step']] + [int(r['rudder_step']) for r in rows]
exposure = [case['initial']['steering_exposure']] + [int(r['steering_exposure']) for r in rows]
assert (t, phase, rudder, exposure) == (
    [0,1,2,3,4], ['N0','P','N1','S','N0'], [0,-1,-1,0,0], [0,-1,-2,-2,-2])
assert rudder[-1] == case['after_four']['rudder_step']
assert exposure[-1] == case['after_four']['steering_exposure']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none'})
fig, axes = plt.subplots(2,1,figsize=(9.2,6.4),sharex=True)
fig.subplots_adjust(left=.12,right=.96,bottom=.19,top=.81,hspace=.36)
colors = ['#24618d','#a24912']
series = [rudder, exposure]
titles = ['a  Posição do leme: retorno a 0', 'b  Exposição acumulada: permanece em −2']
for ax, values, color, title in zip(axes,series,colors,titles):
    ax.step(t,values,where='post',color=color,linewidth=2)
    ax.scatter(t,values,color=color,s=48,zorder=4)
    ax.scatter([0,4],[values[0],values[-1]],s=120,facecolors='white',edgecolors=color,linewidths=1.6,zorder=3)
    for x,y in zip(t,values):
        ax.annotate(str(y).replace('-','−'),(x,y),xytext=(0,10),
                    textcoords='offset points',ha='center',color=color,fontsize=10)
    ax.set_title(title,loc='left',fontsize=12,pad=12)
    ax.axhline(0,color='#777777',linewidth=.8,linestyle=':',zorder=0)
    ax.grid(axis='y',color='#dddddd',linewidth=.7)
    ax.set_xlim(-.16,4.16)
    ax.spines[['top','right']].set_visible(False)
axes[0].set_ylabel('Leme\n(unidade sintética)')
axes[0].set_ylim(-1.45,.55);axes[0].set_yticks([-1,0])
axes[1].set_ylabel('Exposição\n(unidades sintéticas)')
axes[1].set_ylim(-2.55,.55);axes[1].set_yticks([-2,-1,0])
axes[1].set_xticks(t,[f't{i}\n{p}' for i,p in zip(t,phase)])
axes[1].set_xlabel('Passo discreto e fase do seletor',labelpad=9)
fig.suptitle('Fase e leme retornam; o acumulador conserva a história',fontsize=15,y=.96)
fig.text(.12,.89,'Nos extremos: fase N0 e leme 0. Exposição: 0 → −2.',fontsize=11,color='#444444')
fig.text(.12,.065,'Modelo discreto; exposição em unidades sintéticas, sem trajetória física',fontsize=10,color='#444444')
fig.text(.12,.034,'Fonte: dados já executados da R022 / A04; nenhum novo ensaio.',fontsize=9,color='#666666')
for suffix in ['png','svg']:
    fig.savefig(HERE/f'ciclo_observacao.{suffix}',dpi=190,facecolor='white')
plt.close(fig)
provenance = {'purpose':'render_existing_results_only','new_model_execution':False,
              'source_results_sha256':hashlib.sha256(result_path.read_bytes()).hexdigest(),
              'source_trace_sha256':hashlib.sha256(trace_path.read_bytes()).hexdigest(),
              'trace_selection':'mask=255, ticks 1..4; same event/tick sequence as A04',
              't':t,'phase':phase,'rudder':rudder,'exposure':exposure,
              'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(HERE/'ciclo_observacao_proveniencia.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'rendered':['ciclo_observacao.png','ciclo_observacao.svg'],'new_model_execution':False}))
