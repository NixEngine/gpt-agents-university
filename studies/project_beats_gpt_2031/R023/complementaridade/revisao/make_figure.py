#!/usr/bin/env python3
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'figures';OUT.mkdir(exist_ok=True)
r=json.loads((BASE/'results/RESULTS.json').read_text())
p={v['case']:v['information_bits'] for v in r['partitions']}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.titleweight':'bold','axes.labelcolor':'#253348','text.color':'#172338','xtick.color':'#36455a','ytick.color':'#36455a'})
fig,(ax,bx)=plt.subplots(1,2,figsize=(15.2,7),gridspec_kw={'width_ratios':[1,1.42]})
fig.patch.set_facecolor('#fbfcff')
for a in (ax,bx):
 a.set_facecolor('#fbfcff');a.grid(axis='y',color='#dfe6ee',linewidth=.8);a.set_axisbelow(True)
fig.suptitle('Complementaridade depende do canal e da regra de fusão',x=.06,y=.97,ha='left',fontsize=19,weight='bold')
fig.text(.06,.915,'Modelo finito: resultados exatos sob premissas declaradas; sem experimento físico.',fontsize=12,color='#516078')
ax.plot([1,2,3],[p['A'],p['A_B'],p['A_B_C']],'-o',lw=3,ms=8,color='#087e8b',label='Perspectivas: a → a,b → a,b,c')
ax.plot([1,2,3],[p['A'],p['A_clone'],p['A_clone']],'--s',lw=2.5,ms=7,color='#a35858',label='Repetir ou recodificar a')
ax.set(xlim=(.85,3.15),ylim=(0,4.2),xticks=[1,2,3],yticks=[0,1,2,3,4],xlabel='Canais acumulados',ylabel='Informação sobre o estado (bits)')
ax.set_title('A. Informação retida',loc='left',pad=18)
ax.axhline(4,color='#8c97a8',lw=1,ls=':')
ax.text(1.02,3.83,'4 bits no mundo; d fica invisível a A,B,C',fontsize=10,color='#626f80')
for x,y in [(1,1),(2,2),(3,3)]:ax.annotate(f'{y} bit'+('s' if y!=1 else ''),(x,y),xytext=(0,13),textcoords='offset points',ha='center',color='#056d78',weight='bold')
ax.legend(loc='lower left',bbox_to_anchor=(-.02,-.31),frameon=False,fontsize=10)
vals=[r['noise_models'][0]['majority_error_percent'],r['noise_models'][1]['majority_error_percent'],r['noise_models'][2]['majority_error_percent'],r['noise_models'][2]['optimal_error_percent']]
labels=['Independentes\n10 / 10 / 10%\nMaioria','Erro comum\n10 / 10 / 10%\nMaioria','Independentes\n10 / 40 / 40%\nMaioria','Independentes\n10 / 40 / 40%\nFusão calibrada']
bars=bx.bar(np.arange(4),vals,width=.65,color=['#087e8b','#8795a9','#b76250','#47679f'])
bx.set(ylim=(0,25),yticks=[0,5,10,15,20,25],xticks=np.arange(4),xticklabels=labels,ylabel='Probabilidade de erro (%)')
bx.set_title('B. Erro da decisão',loc='left',pad=18)
bx.tick_params(axis='x',length=0,labelsize=10)
bx.axhline(10,color='#5a6679',lw=1.2,ls='--')
bx.text(.02,.96,'Tracejado: 1º canal isolado (10%)',transform=bx.transAxes,ha='left',va='top',fontsize=10,color='#5a6679')
for bar,y in zip(bars,vals):bx.text(bar.get_x()+bar.get_width()/2,y+.65,f'{y:g}%'.replace('.',','),ha='center',fontsize=13,weight='bold')
fig.text(.06,.105,'A: X=(a,b,c,d) uniforme, 16 estados; canais determinísticos. Um sensor com configurações a,b,c equivale ao conjunto apenas se o mundo permanecer estacionário.',fontsize=10,color='#536176')
fig.text(.06,.068,'B: verdade binária uniforme; erros e taxas especificados. Fusão calibrada conhece a distribuição. 48 linhas ponderadas: 36 positivas e 12 de peso zero.',fontsize=10,color='#536176')
fig.text(.06,.031,'Fonte: R023 / RESULTS.json; auditoria independente em revisao/AUDIT.json. Estes números não são taxas empíricas.',fontsize=10,color='#536176')
fig.subplots_adjust(left=.065,right=.98,top=.82,bottom=.29,wspace=.31)
for ext in ('png','svg'):fig.savefig(OUT/f'complementaridade_r023.{ext}',dpi=180,facecolor=fig.get_facecolor())
plt.close(fig)
print(str(OUT/'complementaridade_r023.png'))
