"""Figures from preserved real receipts and explicitly numerical replay."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from politica import NS, NAMES

HERE=Path(__file__).resolve().parent
OUT=HERE/"execucao_01"
def read(name):return [json.loads(line) for line in (OUT/name).read_text().splitlines()]
cfg=json.loads((OUT/"configuracao.json").read_text());epoch=cfg["epoch_ns"]
rx=[r for r in read("receiver.jsonl") if r["event"]=="received_and_evaluated"]
intervals=read("intervalos_controle.jsonl");plant=read("planta_replay_causal.jsonl")
summary=json.loads((OUT/"resumo_replay_causal.json").read_text())
labels={NAMES[0]:"Sequência apenas",NAMES[1]:"Legado R009 (replay)",NAMES[2]:"Contrato estrito no uso"}
colors={NAMES[0]:"#b84f3f",NAMES[1]:"#6476ad",NAMES[2]:"#007f78"}
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False})

def save(fig,name):
    for extension in ("png","svg"):
        path=HERE/(name+"."+extension)
        if path.exists():raise RuntimeError("Preserve existing figure: "+str(path))
        fig.savefig(path,dpi=155,bbox_inches="tight")
    plt.close(fig)


fig,axes=plt.subplots(3,1,figsize=(13.5,10.5),gridspec_kw={"height_ratios":[1.2,1,1]})
ax=axes[0]
ax.scatter([r["elapsed_ns"]/NS for r in rx],[r["observed_age_ns"]/1e6 for r in rx],s=10,color="#477c99",alpha=.65)
ax.axhline(100,ls="--",color="#b84f3f",label="TTL de 100 ms")
ax.set(xlim=(0,16),ylabel="Idade na recepção real (ms)",xlabel="Tempo no ensaio (s)")
ax.set_title("Transporte UDP real: atraso e demais falhas foram injetados",loc="left",fontweight="bold")
ax.grid(alpha=.2);ax.legend(loc="upper right")

def lane(ax,lo,hi):
    for i,n in enumerate(NAMES):
        for r in intervals:
            if r["policy"]!=n:continue
            a,b=(r["start_ns"]-epoch)/NS,(r["end_ns"]-epoch)/NS
            if b<=lo or a>=hi:continue
            color="#b84f3f" if r["active_contract_violations"] else ("#007f78" if r["remote_contract_active"] else "#d8dce1")
            ax.broken_barh([(max(a,lo),min(b,hi)-max(a,lo))],(i-.25,.5),facecolors=color,edgecolors="none")
    ax.set(yticks=range(3),yticklabels=[labels[n] for n in NAMES],ylim=(2.6,-.6),xlim=(lo,hi),xlabel="Tempo no modelo causal (s)")
    ax.grid(axis="x",alpha=.2)

expired=[r for r in intervals if r["policy"]==NAMES[1] and "expired" in r["active_contract_violations"]]
first_expiry=min(r["start_ns"] for r in expired)
first_recovery=min(r["start_ns"] for r in intervals if r["policy"]==NAMES[1] and r["start_ns"]>first_expiry and not r["remote_contract_active"])
lane(axes[1],1.97,2.17)
axes[1].axvline((first_expiry-epoch)/NS,color="black",ls="--",lw=1)
axes[1].axvline((first_recovery-epoch)/NS,color="#6476ad",ls=":",lw=1.3)
axes[1].set_title("Expiração do comando 99: legado conserva uso inválido por 50,232375 ms",loc="left",fontweight="bold")
axes[1].text((first_expiry-epoch)/NS+.001,-.40,"TTL expira",fontsize=9,va="bottom")
axes[1].text((first_recovery-epoch)/NS+.001,2.35,"Watchdog legado",fontsize=9,va="top")
lane(axes[2],6.995,7.03)
axes[2].axvline(7.007,color="black",ls="--",lw=1)
axes[2].set_title("Mudança de geração em 7,007 s: comando 350 ainda tinha 93,0711 ms de TTL",loc="left",fontweight="bold")
axes[2].legend(handles=[Patch(color="#007f78",label="Referência remota válida"),
                        Patch(color="#b84f3f",label="Referência remota inválida"),
                        Patch(color="#d8dce1",label="Fallback local / sem referência remota")],
               loc="upper center",bbox_to_anchor=(.5,-.28),ncol=3,fontsize=9)
fig.suptitle("R010 — admissão de comando e validade durante seu uso",fontsize=17,fontweight="bold")
fig.tight_layout(rect=(0,.055,1,.96),h_pad=2)
fig.text(.5,.01,"Faixas de uso pertencem ao replay numérico. Não medem latência física de interrupção na X9.",ha="center",fontsize=10)
save(fig,"R010_validade_durante_uso")

fig,axes=plt.subplots(2,1,figsize=(13.5,8),sharex=True)
for n in NAMES:
    rows=[r for r in plant if r["policy"]==n]
    axes[0].plot([r["t_s"] for r in rows],[r["q_rad"] for r in rows],color=colors[n],label=labels[n],lw=1.7)
    axes[1].plot([r["t_s"] for r in rows],[r["torque_Nm"] for r in rows],color=colors[n],label=labels[n],lw=1.3)
rows=[r for r in plant if r["policy"]==NAMES[0]]
axes[0].plot([r["t_s"] for r in rows],[r["desired_rad"] for r in rows],color="#222222",ls=":",label="Referência da tarefa",lw=1.5)
for ax in axes:
    ax.axvline(7.007,color="#555555",ls="--",lw=.9)
    ax.axvspan(8,9.5,color="#aab5c0",alpha=.16)
    ax.axvspan(9.5,11,color="#d47f70",alpha=.12)
    ax.axvspan(11,13,color="#7cbba5",alpha=.16)
    ax.grid(alpha=.2)
axes[0].set(ylabel="Ângulo simulado (rad)",xlim=(0,16));axes[0].legend(ncol=2,loc="lower left")
axes[1].set(ylabel="Torque simulado (N·m)",xlabel="Tempo no replay causal (s)")
fig.suptitle("R010 — mesma sequência real de recepções, três articulações numéricas",fontsize=16,fontweight="bold")
fig.tight_layout(rect=(0,.045,1,.96))
fig.text(.5,.01,"Nenhum movimento físico, inferência de IA ou consumo elétrico foi medido nesta planta.",ha="center",fontsize=10)
save(fig,"R010_resposta_articulacao")
print("Saved two original figures as PNG and SVG from preserved R010 records.")
