"""Plot frozen R027 exports only. Does not execute the clock model."""
from pathlib import Path
from fractions import Fraction
import csv
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'clock_contract'
result_path=SOURCE/'STUDY_RESULTS.json'
receipt_path=SOURCE/'RECEIPTS.jsonl'
results={r['case']:r for r in json.loads(result_path.read_text())}
receipts={r['receipt']['receipt_id']:r for r in
          (json.loads(line) for line in receipt_path.read_text().splitlines())}

def number(s):return float(Fraction(s))
def span(d):return number(d['low']),number(d['high'])
def label(v):return f'{v:g}'.replace('.',',')
def ilabel(low,high):return f'[{label(low)}; {label(high)}] ms'

shared=span(results['shared_mapping_duration']['interval'])
separate=span(results['independent_endpoint_bounds']['interval'])
event=span(receipts['r30']['receipt']['reference_interval'])
phase0=receipts['phase_cycle_0']['receipt']
phase1=receipts['phase_cycle_1']['receipt']
phase_value=json.loads(phase0['raw_observation'])['record']['event_time']['tick']
counter=json.loads(phase0['calibration_snapshot'])['modulus']
time0=span(phase0['reference_interval'])[0]
time1=span(phase1['reference_interval'])[0]
duration=span(results['periodic_return_duration']['interval'])[0]
deadlines=sorted((r for k,r in results.items() if k.startswith('deadline_')),
                 key=lambda r:number(r['deadline']['tick']))
plot_data={
 'shared_mapping_duration':results['shared_mapping_duration'],
 'independent_endpoint_bounds':results['independent_endpoint_bounds'],
 'event_interval':receipts['r30']['receipt']['reference_interval'],
 'deadlines':deadlines,
 'return':{'phase':phase_value,'modulus':counter,
           'first_cycle':phase0['source_context']['cycles'],
           'second_cycle':phase1['source_context']['cycles'],
           'first_time':phase0['reference_interval'],'second_time':phase1['reference_interval'],
           'duration':results['periodic_return_duration']['interval'],
           'without_cycles_status':receipts['phase_without_cycles']['receipt']['status']}}
(HERE/'CLOCK_FIGURE_DATA.json').write_text(json.dumps(plot_data,ensure_ascii=False,indent=2)+'\n')
rows=[]
for name,interval in [('duration_shared',shared),('duration_endpoint_bounds',separate),('event',event)]:
 rows.append({'case':name,'low_ms':interval[0],'high_ms':interval[1],'deadline_ms':'','status':''})
for r in deadlines:
 rows.append({'case':r['case'],'low_ms':event[0],'high_ms':event[1],
              'deadline_ms':number(r['deadline']['tick']),'status':r['status']})
for name,t in [('cycle_0',time0),('cycle_1',time1)]:
 rows.append({'case':name,'low_ms':t,'high_ms':t,'deadline_ms':'','status':'translated'})
with (HERE/'CLOCK_FIGURE_DATA.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.titlesize':13,
 'axes.labelsize':11,'axes.edgecolor':'#B7C3CF','axes.spines.top':False,'axes.spines.right':False,
 'axes.spines.left':False,'axes.grid':False,'svg.fonttype':'none'})
fig=plt.figure(figsize=(11,10.5),facecolor='#FAFCFE')
gs=fig.add_gridspec(3,1,left=.255,right=.95,top=.855,bottom=.09,hspace=.68,
                   height_ratios=[1.02,1.35,1.0])
axes=[fig.add_subplot(gs[i]) for i in range(3)]
navy='#173E66';teal='#157C72';gold='#B78424';gray='#75889D'
for ax in axes:
 ax.set_facecolor('#FAFCFE');ax.tick_params(axis='y',length=0,pad=12)
 ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:label(x)))
 ax.grid(axis='x',color='#DDE5EC',linewidth=.7,zorder=0)
 ax.set_axisbelow(True)
fig.text(.04,.955,'Relógios: o que os rastros permitem concluir',fontsize=20,
         weight='bold',color=navy,va='top')
fig.text(.04,.916,'Modelo afim sintético • Intervalos admissíveis, sem probabilidade atribuída',
         fontsize=11.5,color='#445A70',va='top')

ax=axes[0]
for y,values,color in [(1,shared,teal),(0,separate,gold)]:
 low,high=values;center=(low+high)/2
 ax.plot([low,high],[y,y],color=color,lw=5,solid_capstyle='round',zorder=3)
 ax.scatter([low,high],[y,y],color=color,s=48,marker='|',zorder=4)
 ax.text(center,y+.18,ilabel(low,high),ha='center',va='bottom',color=color,weight='bold')
ax.axvline(0,color='#9AA9B8',lw=1)
ax.set_xlim(-2,22);ax.set_ylim(-.42,1.52)
ax.set_yticks([1,0],['Mesma calibração\nOffset compartilhado',
                     'Calibrações diferentes\nEnvelope dos extremos'])
ax.set_xlabel('Diferença temporal na referência (ms)')
ax.set_title('1. Preservar a dependência estreita o intervalo da duração',loc='left',pad=21,color=navy)

ax=axes[1]
status={'late':('Tardio','#B24C37'),'indeterminate':('Indeterminado','#A57313'),
        'within_deadline':('Dentro do prazo',teal)}
for y,r in zip([2,1,0],deadlines):
 d=number(r['deadline']['tick']);word,color=status[r['status']]
 ax.plot(event,[y,y],color='#B7C8D8',lw=13,solid_capstyle='butt',zorder=2)
 ax.plot([d,d],[y-.23,y+.23],color=color,lw=2.5,zorder=4)
 ax.scatter([d],[y],color=color,marker='D',s=38,zorder=5)
 ax.text(38.0,y,word,color=color,va='center',fontsize=11,weight='bold')
ax.set_yticks([2,1,0],[f'Prazo de {label(number(r["deadline"]["tick"]))} ms' for r in deadlines])
ax.set_xlim(21,43);ax.set_ylim(-.5,2.6);ax.set_xticks([24,30,36])
ax.set_xlabel('Data do evento na referência (ms)')
ax.set_title('2. O mesmo evento pode ficar indeterminado perante um prazo',loc='left',pad=24,color=navy)
ax.text(.0,1.02,'Faixa azul: evento em '+ilabel(*event)+'  •  Losango: prazo',
        transform=ax.transAxes,color='#526C83',fontsize=10.5,va='bottom')

ax=axes[2]
ax.plot([time0,time1],[.35,.35],color='#CAD6E0',lw=2,zorder=1)
ax.scatter([time0,time1],[.35,.35],s=85,color=[navy,teal],zorder=3)
for t,cycle,color in [(time0,phase0['source_context']['cycles'],navy),
                      (time1,phase1['source_context']['cycles'],teal)]:
 ax.text(t,.52,f'Fase {phase_value} · ciclo {cycle}\n{label(t)} ms',ha='center',va='bottom',
         color=color,fontsize=11,weight='bold')
ax.annotate('',xy=(time1,.05),xytext=(time0,.05),arrowprops={'arrowstyle':'<->','color':teal,'lw':1.6})
ax.text((time0+time1)/2,-.02,f'Duração preservada: {label(duration)} ms',ha='center',va='top',color=teal)
ax.text(.0,1.03,'Sem contagem de ciclos: data indeterminada.',transform=ax.transAxes,
        color='#526C83',fontsize=10.5,va='bottom')
ax.set_xlim(0,44);ax.set_ylim(-.22,.97);ax.set_yticks([])
ax.set_xticks([0,time0,20,time1,44]);ax.set_xlabel('Data na referência (ms)')
ax.set_title(f'3. A fase se repete; o rastro distingue os acontecimentos (módulo {counter})',
             loc='left',pad=34,color=navy)
fig.text(.04,.025,'GPT.2031 • R027 | Figura derivada dos registros preservados. Nenhuma medição física ou atuação de hardware.',
         fontsize=9.5,color='#586F84')
for ext in ('png','svg'):
 fig.savefig(HERE/f'CLOCK_RASTROS_R027.{ext}',dpi=180,facecolor=fig.get_facecolor())
plt.close(fig)
prov={'kind':'derived_visualization_no_model_execution','sources':[],
      'artifacts':[],'matplotlib_version':matplotlib.__version__,
      'transformations':'Read exact rational strings; float conversion for drawing coordinates only. Labels and classes are read from frozen exports.'}
for f in (result_path,receipt_path):
 prov['sources'].append({'path':str(f.relative_to(HERE.parent)),
   'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size})
for f in sorted(HERE.iterdir()):
 if f.is_file() and f.name!='CLOCK_FIGURE_PROVENANCE.json':
  prov['artifacts'].append({'path':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size})
(HERE/'CLOCK_FIGURE_PROVENANCE.json').write_text(json.dumps(prov,ensure_ascii=False,indent=2)+'\n')
print('Created CLOCK_RASTROS_R027.png and .svg; source data exported without executing model.')
