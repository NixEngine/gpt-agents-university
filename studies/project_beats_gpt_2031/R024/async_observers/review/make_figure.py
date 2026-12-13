from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

r=Path(__file__).resolve().parent
labels=['Tempos e dinâmica corretos','Tratar registros como simultâneos','Somente prazo zero: conservar C','Prazo 1: tratar B e C como atuais','Tempo de B incerto: {0,1}','Dinâmica a,b livre em cada passo']
counts=[2,2,8,4,4,8]; truth=[True,False,True,False,True,True]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12})
fig,ax=plt.subplots(figsize=(12,6.7),dpi=180)
fig.patch.set_facecolor('#fafbfd');ax.set_facecolor('#fafbfd')
y=list(range(6));colors=['#087e8b' if t else '#b65f4f' for t in truth]
ax.barh(y,counts,color=colors,height=.55)
ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlim(0,10.6)
ax.set_xticks([0,2,4,6,8]);ax.set_xlabel('Estados finais compatíveis por caso')
for i,(n,t) in enumerate(zip(counts,truth)):
 ax.text(n+.15,i,('Verdade: 16/16' if t else 'Verdade: 0/16'),va='center',fontsize=11,color=colors[i],fontweight='bold')
ax.grid(axis='x',alpha=.18);ax.set_axisbelow(True)
for s in ['top','right','left']:ax.spines[s].set_visible(False)
fig.suptitle('O instante faz parte da observação',x=.04,y=.97,ha='left',fontsize=21,fontweight='bold')
fig.text(.04,.895,'Mesmo tamanho de conjunto pode acompanhar preservação ou exclusão do estado verdadeiro.',fontsize=12)
fig.text(.04,.04,'Modelo finito R024: 16 estados iniciais por cenário; alvo t=2; a,b alternam; c,d permanecem fixos.\nContagens completas do modelo, sem probabilidades atribuídas ou experimento físico. Auditoria independente: 12 grupos.',fontsize=10,color='#475569')
fig.subplots_adjust(left=.36,right=.95,top=.82,bottom=.18)
fig.savefig(r/'observacoes_assincronas_r024.png',bbox_inches='tight')
fig.savefig(r/'observacoes_assincronas_r024.svg',bbox_inches='tight')
