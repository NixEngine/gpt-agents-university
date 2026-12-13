#!/usr/bin/env python3
from pathlib import Path
import csv,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;P=R/'execucao_01'
read=lambda f:[json.loads(x) for x in (P/f).read_text().splitlines()]
packets=[r for r in read('receiver.jsonl') if r['event']=='received_and_evaluated']
plant=read('plant_causal_replay.jsonl');summary=json.loads((P/'resumo_replay_causal.json').read_text())
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(3,1,figsize=(12,9),sharex=True,constrained_layout=True)
fig.suptitle('R009 — UDP real em loopback e resposta de articulação simulada',fontsize=15,fontweight='bold')
ax[0].scatter([r['t_s'] for r in packets],[r['observed_age_ms'] for r in packets],s=10,color='#38739b',alpha=.7,label='Idade medida na chegada, incluindo atraso injetado')
ax[0].axhline(100,color='#a64b3d',linestyle='--',label='Prazo de aplicação hipotético: 100 ms')
ax[0].set(ylabel='Idade do comando (ms)',ylim=(-8,215));ax[0].legend(loc='upper right',fontsize=8)
styles={'sequence_only_hold':('#a64b3d','Sequência apenas / mantém referência'), 'gated_local_fallback':('#147c74','Validação e controle local')}
for name,(color,label) in styles.items():
    rows=[r for r in plant if r['policy']==name]
    ax[1].plot([r['t_s'] for r in rows],[r['q_rad'] for r in rows],color=color,label=label,lw=1.5)
    ax[2].plot([r['t_s'] for r in rows],[r['torque_Nm'] for r in rows],color=color,label=label,lw=1.2)
rows=[r for r in plant if r['policy']=='gated_local_fallback']
ax[1].plot([r['t_s'] for r in rows],[r['desired_rad'] for r in rows],color='#4b4b4b',linestyle=':',label='Referência do cenário')
ax[1].set(ylabel='Ângulo simulado (rad)');ax[1].legend(loc='lower left',fontsize=8)
ax[2].set(ylabel='Torque simulado (N·m)',xlabel='Tempo no ensaio (s)',xlim=(0,16))
for a in ax:
    a.axvspan(6,8,color='#d7dce1',alpha=.45)
    a.axvspan(9.5,11,color='#efc2b9',alpha=.3)
    a.axvspan(11,13,color='#c5e0d3',alpha=.35)
    a.grid(alpha=.2)
ax[0].text(6.05,204,'Ausência',fontsize=8);ax[0].text(9.53,204,'Revogação',fontsize=8);ax[0].text(11.05,204,'Emergência',fontsize=8)
fig.supxlabel('Planta numérica causal; nenhum atuador, sensor físico ou modelo de IA foi executado.',fontsize=9)
fig.savefig(R/'R009_rede_e_planta.png',dpi=160);fig.savefig(R/'R009_rede_e_planta.svg');plt.close(fig)
with (P/'comparacao_por_fase.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['phase','policy','tracking_rmse_rad','positive_mechanical_work_J','max_abs_angle_rad']);w.writeheader()
    for phase,policies in summary['by_phase'].items():
        for policy,v in policies.items():w.writerow({'phase':phase,'policy':policy,'tracking_rmse_rad':v['tracking_rmse_rad'],'positive_mechanical_work_J':v['positive_mechanical_work_J'],'max_abs_angle_rad':v['max_abs_angle_rad']})
print('Figures and full phase comparison CSV written.')
