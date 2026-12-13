"""Figura funcional autoral; não representa um circuito elétrico de fabricação."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE=Path(__file__).resolve().parent
fig,ax=plt.subplots(figsize=(15.6,8.6))
fig.patch.set_facecolor('#f5f8fa');ax.set_facecolor('#f5f8fa')
ax.set_xlim(0,16);ax.set_ylim(0,9);ax.axis('off')
ink='#233a49';blue='#147a96';green='#23745d';orange='#b56724'
def box(x,y,w,h,title,subtitle='',edge=blue,face='white',size=12):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.06,rounding_size=0.12',linewidth=1.6,edgecolor=edge,facecolor=face))
    ax.text(x+w/2,y+h*.63 if subtitle else y+h/2,title,ha='center',va='center',fontsize=size,fontweight='bold',color=ink)
    if subtitle:ax.text(x+w/2,y+h*.24,subtitle,ha='center',va='center',fontsize=size-1,color=ink)
def arrow(a,b,color=blue,style='-',rad=0):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=16,linewidth=1.8,color=color,linestyle=style,connectionstyle=f'arc3,rad={rad}'))

ax.text(.35,8.67,'GPT.2031 | Cápsula de persistência ativa',fontsize=23,fontweight='bold',color=ink)
ax.text(.35,8.25,'Referência hipotética: 1.000 Wh totais; 200 Wh nas panturrilhas + 20 Wh locais = 22% dedicados',fontsize=12,color='#536775')

box(.4,6.8,2.05,.9,'Direita principal','350 Wh')
box(2.8,6.8,2.05,.9,'Esquerda principal','350 Wh')
box(5.2,6.8,1.8,.9,'Pelve','80 Wh')
box(1,5.25,5.7,.85,'Alimentação normal do corpo','Fontes admitidas e caminhos controlados')
for x in [1.425,3.825,6.1]:arrow((x,6.78),(3.85,6.12))
box(1,3.7,5.7,.85,'Locomoção e demais sistemas','Podem perder função ou ser desconectados')
arrow((3.85,5.23),(3.85,4.57))

box(8.0,6.8,3.1,.9,'Panturrilha direita','Reserva 100 Wh',edge=orange)
box(12.05,6.8,3.1,.9,'Panturrilha esquerda','Reserva 100 Wh',edge=orange)
ax.add_patch(FancyBboxPatch((7.75,1.05),7.65,5.1,boxstyle='round,pad=.08,rounding_size=.16',edgecolor=green,facecolor='#e6f2ec',linewidth=2.5))
ax.text(11.575,5.8,'CÁPSULA INDEPENDENTE',ha='center',fontsize=15,fontweight='bold',color=green)
box(8.25,4.65,6.65,.7,'Entrada protegida e seleção de fonte',edge=green,size=12)
arrow((9.55,6.78),(9.55,5.38),color=orange)
arrow((13.6,6.78),(13.6,5.38),color=orange)
arrow((6.72,5.65),(8.23,5.02),color=blue)
ax.text(7.43,6.3,'Alimentação\nnormal admitida',ha='center',fontsize=9,color=blue)

box(8.25,3.2,2.2,.95,'Energia local','20 Wh + proteção',edge=green,size=11)
box(11.1,3.2,3.8,.95,'Agente ativo e contexto','Computação + memória',edge=green,size=12)
arrow((11.57,4.63),(12.9,4.17),color=green)
arrow((10.48,3.68),(11.08,3.68),color=green)
box(8.25,1.55,2.2,.85,'Percepção própria','Eventos e tempo',edge=green,size=11)
box(10.8,1.55,1.9,.85,'Comunicação','Rádio + antena',edge=green,size=11)
box(13.05,1.55,1.85,.85,'Térmica local','Calor e rejeição',edge=green,size=11)
for x in [9.35,11.75,13.975]:arrow((12.9,3.17),(x,2.43),color=green)

box(.65,1.45,6.3,1.25,'Corpo ausente: somente energia local','Reservas externas não entram no orçamento\nquando seus caminhos deixam de existir.',edge='#718493',face='#eaf0f4',size=12)
ax.text(.35,.45,'Conexões funcionais. Tensão, conversores, corrente, isolamento e resposta a falhas ainda exigem dimensionamento.',fontsize=11,color='#536775')
fig.tight_layout(pad=.6)
fig.savefig(HERE/'R008_arquitetura_persistencia.png',dpi=180)
fig.savefig(HERE/'R008_arquitetura_persistencia.svg')
