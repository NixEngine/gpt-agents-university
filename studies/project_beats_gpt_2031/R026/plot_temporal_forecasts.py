from pathlib import Path
import csv,json,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

B=Path(__file__).resolve().parent
source=B/'temporal_forecasts/results/forecasts_all.csv'
rows=list(csv.DictReader(source.open()))
protocols={'precursors_only':('Sem sensor de E','#bb5d3f'),'innovation_sensor':('Com sensor de E','#136b87')}
out=[]
fig,axs=plt.subplots(1,2,figsize=(12,5),sharex=True)
for protocol,(label,color) in protocols.items():
    mean=[];branch=[]
    for t in range(4):
        selected=[r for r in rows if r['protocol']==protocol and r['mode']=='probabilistic' and int(r['issued_epoch'])==t]
        h=sum(float(r['entropy_bits']) for r in selected)/len(selected)
        b=next(float(r['entropy_bits']) for r in selected if int(r['world_id_join_only'])==15)
        mean.append(h);branch.append(b)
        out.append({'protocol':protocol,'issued_epoch':t,'target_epoch':4,'mean_entropy_bits_uniform_16_worlds':h,'world15_entropy_bits':b})
    style='-' if protocol=='innovation_sensor' else '--'
    axs[0].plot(range(4),mean,style,color=color,marker='o',label=label,lw=2.4)
    axs[1].plot(range(4),branch,style,color=color,marker='o',label=label,lw=2.4)
axs[0].set_title('Média sobre os 16 mundos',fontsize=13)
axs[1].set_title('Uma trajetória: R=1, A=1, E=1',fontsize=13)
for ax in axs:
    ax.set_xlabel('Momento da emissão (alvo fixo em 4)',fontsize=11)
    ax.set_ylabel('Incerteza sobre o desfecho — entropia (bit)',fontsize=10)
    ax.set_xticks(range(4));ax.set_ylim(-.04,1.07)
    ax.grid(alpha=.2);ax.spines[['right','top']].set_visible(False)
axs[0].legend(frameon=False,loc='upper right',fontsize=10)
axs[1].annotate('A notícia torna este ramo\nmais ambíguo antes de E',xy=(2,1),xytext=(.2,.79),fontsize=10,arrowprops={'arrowstyle':'->','color':'#555555'})
fig.suptitle('Informação nova: melhora média e dúvida local podem coexistir',fontsize=16,y=.98)
fig.text(.5,.025,'Modelo sintético R026 · Y=R ∧ A ∧ E · priori uniforme declarada · sem medição de custo físico',ha='center',fontsize=10,color='#444444')
fig.tight_layout(rect=(0,.07,1,.92))
fig.savefig(B/'PREVISOES_E_EPOCAS_R026.png',dpi=180)
fig.savefig(B/'PREVISOES_E_EPOCAS_R026.svg')
with (B/'PLOT_DATA_R026.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
(B/'PLOT_PROVENANCE.json').write_text(json.dumps({'source':str(source.relative_to(B)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'points':len(out),'selection':'all probabilistic records for mean; world15 named before visualization','simulation':True},indent=2)+'\n')
print(json.dumps(out,indent=2))
