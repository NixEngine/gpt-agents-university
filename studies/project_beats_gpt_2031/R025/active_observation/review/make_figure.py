from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

r=Path(__file__).resolve().parent
g=[json.loads(x) for x in (r.parent/'results/information_gains_all.jsonl').read_text().splitlines()]
counter=json.loads((r/'COUNTEREXAMPLES.json').read_text())['nonuniform_prior']
names=['no_observation','repeat_a','observe_b','observe_c','observe_d','observe_bc','late_b','perturb_b']
labels=['Não observar','Repetir a','Observar b','Observar c','Observar d','Observar b,c','b após espera','Inverter b e observar']
matrix=np.array([[next(x['expected_gain_bits'] for x in g if x['action']==n and x['target']==t and x['prior_a']==0) for t in ['state','b','d']] for n in names])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig,(ax,bx)=plt.subplots(1,2,figsize=(14.5,7.2),dpi=180,gridspec_kw={'width_ratios':[1,1.25]})
fig.patch.set_facecolor('#fafbfd')
im=ax.imshow(matrix,vmin=0,vmax=2,cmap='YlGnBu',aspect='auto')
ax.set_yticks(range(8),labels);ax.set_xticks(range(3),['X anterior','b anterior','d anterior']);ax.xaxis.tick_top()
for i in range(8):
 for j in range(3):ax.text(j,i,f'{matrix[i,j]:g}',ha='center',va='center',fontsize=14,color='white' if matrix[i,j]>1 else '#172238')
ax.set_title('A. Ganho sob prior uniforme (bits)',pad=30,loc='left',fontsize=13,fontweight='bold')
x=np.arange(3);w=.33
bx.set_facecolor('#fafbfd');bx.bar(x-w/2,[1,1,1],w,label='Prior uniforme',color='#7190ad')
v=[counter['gains_bits'][n] for n in ['observe_b','observe_c','observe_d']]
bx.bar(x+w/2,v,w,label='b,c enviesados; d uniforme',color='#087e8b')
for xx,n in zip(x+w/2,v):bx.text(xx,n+.035,f'{n:.3f}',ha='center',fontsize=11)
bx.set_xticks(x,['Observar b','Observar c','Observar d']);bx.set_ylim(0,1.28)
bx.set_ylabel('Ganho sobre o estado anterior (bits)');bx.grid(axis='y',alpha=.18);bx.set_axisbelow(True)
bx.spines[['top','right']].set_visible(False);bx.legend(loc='upper center',bbox_to_anchor=(.5,-.09),fontsize=10)
bx.set_title('B. Mesmo suporte, outra distribuição',loc='left',fontsize=13,fontweight='bold',pad=30)
fig.suptitle('A escolha depende do alvo e da distribuição',x=.04,y=.98,ha='left',fontsize=23,fontweight='bold')
fig.text(.04,.91,'Modelo finito de observação ativa R025 e contraexemplo da revisão independente.',fontsize=13)
fig.text(.04,.06,'A: a já conhecido; oito estados equiprováveis; transformações de b conhecidas e reversíveis.\nB: a=0; b,c independentes com P(1)=0,99; d uniforme. No orçamento 2 sem intervenção, a escolha passa de b para d.\nCustos e políticas são declarados no modelo; não há medição de sensores reais.',fontsize=10,color='#475569')
fig.subplots_adjust(left=.16,right=.97,bottom=.23,top=.78,wspace=.45)
fig.savefig(r/'observacao_ativa_r025.png',bbox_inches='tight');fig.savefig(r/'observacao_ativa_r025.svg',bbox_inches='tight')
