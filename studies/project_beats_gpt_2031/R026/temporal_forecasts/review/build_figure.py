from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

p=Path(__file__).resolve().parent
data=json.loads((p/'INDEPENDENT_RESULTS.json').read_text())
rows=[json.loads(x) for x in (p/'reconstructed_forecasts_all.jsonl').read_text().splitlines()]
fig,axs=plt.subplots(1,2,figsize=(11.5,4.6),sharex=True)
colors={'precursors_only':'#355f90','innovation_sensor':'#d67c18'}
labels={'precursors_only':'Sem sensor de E','innovation_sensor':'Com sensor de E'}
for protocol in colors:
    individual=sorted([r for r in rows if r['world_id_join_only']==15 and r['mode']=='probabilistic' and r['protocol']==protocol],key=lambda r:r['issued_epoch'])
    group=sorted([r for r in data['recomputed_aggregates'] if r['protocol']==protocol],key=lambda r:r['issued_epoch'])
    for ax,values in [(axs[0],[r['entropy_bits'] for r in individual]),(axs[1],[r['expected_entropy_bits'] for r in group])]:
        ax.plot(range(4),values,marker='o',linewidth=2.2,color=colors[protocol],label=labels[protocol],linestyle='-' if protocol=='precursors_only' else '--')
        ax.set_xticks(range(4),['0\nNenhum registro','1\nR disponível','2\nA disponível','3\nE no protocolo'])
        ax.set_ylim(-0.04,1.08)
        ax.grid(axis='y',alpha=.25)
        ax.spines[['top','right']].set_visible(False)
        ax.set_ylabel('Entropia do desfecho (bits)')
axs[0].set_title('Uma trajetória: R=P=Q=E=1',fontsize=13,pad=13)
axs[1].set_title('Média uniforme sobre 16 mundos',fontsize=13,pad=13)
axs[1].legend(loc='upper right',frameon=False)
fig.suptitle('Uma notícia pode aumentar a incerteza individual',fontsize=16,fontweight='bold',y=.99)
fig.text(.5,.015,'Mesmo alvo: Y na época 4. Modelo sintético R026; recálculo independente.\nAs linhas usam a distribuição uniforme declarada, não frequências de uma população real.',ha='center',fontsize=10,color='#454545')
fig.tight_layout(w_pad=3,rect=(0,.11,1,.96))
fig.savefig(p/'entropy_individual_and_mean.png',dpi=180,bbox_inches='tight')
fig.savefig(p/'entropy_individual_and_mean.svg',bbox_inches='tight')
