#!/usr/bin/env python3
"""Prancha funcional original: envoltória isolante e caminhos térmicos selados."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch, Circle

DEST = Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','font.size':10})
INK='#243344'; HOT='#ba5319'; COLD='#216c9a'; SEAL='#704297'; INS='#f2dfb9'; GRAY='#727e89'; AIR='#3b8265'
fig=plt.figure(figsize=(16,10),facecolor='white')
fig.text(.035,.955,'PROJECT BEATS GPT 2031  |  R003',fontsize=19,color=COLD,weight='bold')
fig.text(.035,.918,'Envoltória isolante e reaproveitamento interno do calor',fontsize=17,color=INK)
fig.text(.035,.888,'Isolante sintético com função análoga à gordura • desenho de funções e interfaces, sem escala ou espessuras de fabricação',fontsize=10,color=GRAY)
ax=fig.add_axes([.035,.13,.93,.72]);ax.set_xlim(0,100);ax.set_ylim(0,65);ax.axis('off')

def box(x,y,w,h,fc='white',ec=INK,lw=1.6):
    p=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.12,rounding_size=0.6',facecolor=fc,edgecolor=ec,lw=lw)
    ax.add_patch(p);return p
def text(x,y,s,fs=10,color=INK,ha='center',va='center',**kw):
    return ax.text(x,y,s,fontsize=fs,color=color,ha=ha,va=va,**kw)
def arrow(p,q,color=HOT,lw=2,style='-|>',ms=12):
    ax.add_patch(FancyArrowPatch(p,q,arrowstyle=style,color=color,lw=lw,mutation_scale=ms))
def path(points,color=HOT,lw=2):
    ax.plot(*zip(*points),color=color,lw=lw,solid_joinstyle='round',solid_capstyle='round')
def port(x,y):
    ax.add_patch(Rectangle((x-2.8,y-.65),5.6,1.3,facecolor='white',edgecolor=SEAL,lw=1.4,zorder=5))
    ax.plot([x-3,x+3],[y,y],color=HOT if y>30 else COLD,lw=1.7,zorder=6)

# Each nested band denotes a function, not a material thickness.
box(5,13,60,46,fc='#e8edf1',ec=GRAY,lw=2)
box(7,15,56,41,fc='#f3edf8',ec=SEAL,lw=2)
box(9,17,52,36,fc=INS,ec='#bca16e',lw=1.3)
box(12,20,46,29,fc='#fffdf8',ec='#cfbb92',lw=1)
text(35,57.5,'PROTEÇÃO EXTERNA',11,color=GRAY,weight='bold')
text(35,54.5,'BARREIRA ESTANQUE • VOLUME SECO',10.5,color=SEAL,weight='bold')
text(35,51.5,'CAMADA ISOLANTE • reduzir perdas não desejadas',10.5,color='#795d26')
text(35,47,'Caminhos internos de calor permanecem disponíveis',10,color=GRAY)

# Core and distributed thermal bus.
box(16,35.5,18,8.5,fc='#e5eef6',ec=COLD)
text(25,40.8,'Eletrônicos +\npowertrain',11,weight='bold')
text(25,37,'calor efetivamente dissipado',8.5,color=GRAY)
box(43,33,12,11,fc='#fdf0e7',ec=HOT)
text(49,39.2,'Rede térmica\ninterna',11,color=HOT,weight='bold')
text(49,35.2,'distribuição\ne retorno',8.5,color=GRAY)
arrow((34.5,41),(42.5,41),HOT)
arrow((42.5,36.8),(34.5,36.8),COLD)
text(38.5,44,'contato / trocador',8.5,color=GRAY)

box(17,23,16,7.5,fc='#e7f0e9',ec='#3f7554')
text(25,27.9,'Bateria',11,color='#3f7554',weight='bold')
text(25,24.9,'faixa térmica própria',8.5,color=GRAY)
path([(43,35),(38,35),(38,28),(33.5,28)],HOT)
arrow((38,30.5),(38,28),HOT)
arrow((37,28),(33.5,28),HOT)
path([(33.5,25),(40.5,25),(40.5,33),(43,33)],COLD)
arrow((35,25),(39.5,25),COLD)
text(47.5,26,'circulação interna\nnão bloqueada pelo isolante',9.5,color=INK)

# Structural supports penetrate insulation and remain explicit thermal bridges.
for x in [17,35,55]:
    ax.add_patch(Rectangle((x-1,13),2,7,facecolor='#a8b1b9',edgecolor=GRAY,lw=1.1))
text(35,10,'Pontes estruturais e interfaces',10,color=GRAY,weight='bold')
text(35,7.6,'condução parasita + vedação a caracterizar',9.5,color=GRAY)

# Exposed fixed surfaces can receive dedicated heat through sealed interfaces.
box(75,47,22,10,fc='#fff1e7',ec=HOT)
text(86,53.6,'Degelo por zonas',11,color=HOT,weight='bold')
text(86,49.7,'lábio • colmeia • drenos',10,color=INK)
path([(55,43),(69,43),(69,52),(74.5,52)],HOT)
arrow((70.5,52),(74.5,52),HOT)
port(62,43)
text(71.5,45.1,'ramo dedicado*',8.5,color=HOT)

# The controlled rejection branch is distinct from the internal recovery paths.
path([(55,37),(77,37)],HOT)
arrow((68,37),(74,37),HOT)
port(62,37)
ax.add_patch(Circle((80,37),3,facecolor='#fff1e7',edgecolor=HOT,lw=1.8))
text(80,37,'T',13,color=HOT,weight='bold')
text(84,43.6,'Passagem térmica regulável',10,color=HOT,weight='bold')
text(84,41.4,'elemento local passivo proposto',9,color=GRAY)

# Radiator branch plus bypass around it, both returning to the same thermal bus.
path([(80,34),(80,24)],HOT)
arrow((80,31.5),(80,25),HOT)
box(73,12,20,12,fc='#e3f0f5',ec=COLD,lw=2)
# Functional section: vertical open air channels; liquid stays in a sealed perimeter.
for x in range(75,93,2):
    ax.plot([x,x],[13.3,22.7],color=COLD,lw=1)
path([(80,24),(80,22.8),(74.2,22.8),(74.2,13.2)],HOT,lw=2.3)
path([(74.2,13.2),(90,13.2),(90,12)],COLD,lw=2.3)
for x in [76,84,88]:
    arrow((x,10.5),(x,13.8),color=AIR,lw=1.4,ms=9)
    arrow((x,14.8),(x,21.6),color=AIR,lw=1.5,ms=10)
    arrow((x,22.5),(x,24.8),color=AIR,lw=1.4,ms=9)
text(88,31,'Colmeia / radiador',10.5,color=COLD,weight='bold')
path([(90,12),(90,9),(70,9),(70,28),(55,28),(55,32.5)],COLD)
arrow((84,9),(77,9),COLD)
arrow((65,28),(56,28),COLD)
port(62,28)
path([(83,37),(96,37),(96,28),(70,28)],COLD)
arrow((96,34.5),(96,29.5),COLD)
arrow((89,28),(82,28),COLD)
ax.add_patch(Circle((80,28),.8,facecolor='white',edgecolor='none',zorder=8))
ax.plot([80,80],[26.9,29.1],color=HOT,lw=2,zorder=9)
ax.add_patch(Circle((70,28),.32,facecolor=COLD,edgecolor='none',zorder=8))
text(96.8,33,'desvio',9,color=COLD,ha='left',rotation=90)
text(84,61,'PERIFERIA EXTERIOR',11,color=GRAY,weight='bold')
text(83,6.9,'módulo estrutural • costas / flancos',9.5,color=COLD)
text(83,4.7,'Canais verticais: convecção natural a dimensionar',9,color=AIR)
text(83,2.4,'ar frio entra abaixo → aquece nas paredes → sobe',9,color=AIR)

# Callout concerns sealed thermal penetrations, not ambient air through a duct.
text(63.5,23.3,'travessias\nseladas',9,color=SEAL)
text(7,3.7,'Barreira estanque: separa o ambiente externo; a manutenção de volume seco exige projeto e verificação.',9.5,color=SEAL,ha='left')

fig.text(.035,.10,'* Traçado funcional: ramos de troca em circuito fechado. O retorno do ramo de degelo foi omitido para legibilidade; não há admissão de ar pela barreira.',fontsize=9.5,color=GRAY)
fig.text(.035,.077,'Colmeia: líquido em circuito fechado no contorno; ar nos vãos. Direcionamento do ar + troca térmica; geometrias a comparar, sem ganho quantificado.',fontsize=9.5,color=INK)
fig.text(.035,.052,'Referência: módulo estrutural separado das turbinas, com caminho próprio de ar. Integração no mesmo canal é variante a comparar.',fontsize=10,color=INK)
fig.text(.035,.028,'Regulação e desvio passivos preservados. Desenho funcional sem espessuras de fabricação, tubo flexível validado ou hermeticidade/desempenho polar comprovados.',fontsize=9.5,color=GRAY)
for ext in ['svg','png']:
    fig.savefig(DEST/f'envoltoria_isolante_r003.{ext}',dpi=180,facecolor='white')
plt.close(fig)
print('Prancha SVG/PNG gerada.')
