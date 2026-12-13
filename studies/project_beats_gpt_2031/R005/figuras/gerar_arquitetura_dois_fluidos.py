#!/usr/bin/env python3
"""Prancha original R005. Topologia conceitual, não desenho de fabricação."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

OUT=Path(__file__).resolve().parent
A='#246ca8'; B='#16806e'; HEAT='#dc6b2d'; INK='#203044'; MUTED='#516579'; BG='#f5f8fb'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none'})
fig=plt.figure(figsize=(16.54,11.69),facecolor='white')
ax=fig.add_axes([0.02,0.02,0.96,0.96]);ax.set_xlim(0,100);ax.set_ylim(0,100);ax.axis('off')

def txt(x,y,s,size=13,c=INK,ha='center',weight='normal',**kwargs):
    return ax.text(x,y,s,fontsize=size,color=c,ha=ha,va='center',fontweight=weight,linespacing=1.35,**kwargs)
def box(x,y,w,h,label=None,color=INK,fill='white',size=13,lw=1.5):
    p=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.25,rounding_size=0.8',linewidth=lw,edgecolor=color,facecolor=fill,zorder=3)
    ax.add_patch(p)
    if label:txt(x+w/2,y+h/2,label,size,color,zorder=4)
    return p

def line(points,color,lw=2.1,style='-',z=2):
    ax.plot([v[0] for v in points],[v[1] for v in points],color=color,lw=lw,linestyle=style,zorder=z)
def arrow(start,end,color,lw=2.1,style='-',z=5):
    ax.annotate('',xy=end,xytext=start,arrowprops={'arrowstyle':'-|>','color':color,'lw':lw,'linestyle':style,'mutation_scale':14,'shrinkA':0,'shrinkB':0},zorder=z)
def valve(x,y,label):
    # Losango identifica passagem regulada, sem prescrever atuador eletrônico.
    ax.add_patch(Polygon([(x-1.4,y),(x,y+1.3),(x+1.4,y),(x,y-1.3)],closed=True,edgecolor=B,facecolor='white',lw=1.5,zorder=5))
    txt(x+3.0,y,label,10,B,ha='left',zorder=6)

# Título
txt(3,97,'PROJECT BEATS GPT 2031  /  R005',21,ha='left',weight='bold')
txt(3,92.7,'Dois fluidos especializados, circulação independente e troca de calor sem mistura',15,ha='left',c=MUTED)
txt(3,88,'1  •  Circuitos A e B: fronteira física e compensação de volume',14,ha='left',weight='bold')
box(3,49,94,36.5,fill=BG,color='#cad6df',lw=1).set_zorder(0)
# Banho e circuito A
box(6,72,24,10,'Cassete eletrônico\nBanho dielétrico A',A,'#eaf3fb',14)
box(25,61,10,8,'Bomba A',A,'#eaf3fb',12)
box(6,51,16,7,'Compensador A\nvolume / pressão',A,'#eaf3fb',11)
line([(30,77),(46,77)],A);arrow((33,77),(40,77),A)
line([(46,77),(46,65),(35,65)],A);arrow((46,71),(46,66.2),A)
line([(25,65),(18,65),(18,72)],A);arrow((18,66.5),(18,71.5),A)
line([(18,65),(14,65),(14,58)],A,lw=1.6)
ax.plot(18,65,'o',color=A,ms=4,zorder=5)
txt(34,80.7,'A aquecido',11,A)
txt(10.8,68.2,'retorno A',10,A)
# Trocador. Duas passagens independentes; nenhuma linha de líquido cruza a parede.
box(42,60,16,23,None,'#8996a3','white',lw=1.4)
line([(46,77),(46,65)],A,lw=3,z=4)
line([(54,65),(54,77)],B,lw=3,z=4)
line([(50,62),(50,80)],'#b6c2cc',lw=2,z=4)
txt(50,81.7,'Trocador A/B',12,weight='bold',zorder=5)
txt(44.7,63,'A',10,A,weight='bold',zorder=5)
txt(55.3,63,'B',10,B,weight='bold',zorder=5)
for y in [68,71,74]:arrow((47.4,y),(52.6,y),HEAT,lw=1.7,style='--',z=6)
arrow((54,68),(54,75.5),B,lw=2.5,z=6)
txt(50,56.5,'Calor A → B se T_A > T_B\nParede estanque entre os fluidos',11,HEAT)
# Circuito B com distribuição detalhada abaixo
box(78,72,17,10,'Distribuição B\nver painel 2',B,'#e6f4f0',13)
box(65,61,10,8,'Bomba B',B,'#e6f4f0',12)
box(79,51,16,7,'Compensador B\nvolume / pressão',B,'#e6f4f0',11)
line([(54,77),(78,77)],B);arrow((62,77),(72,77),B)
line([(86.5,72),(86.5,65),(75,65)],B);arrow((84,65),(77,65),B)
line([(65,65),(54,65)],B);arrow((63,65),(56,65),B)
line([(86.5,65),(87,65),(87,58)],B,lw=1.6)
ax.plot(86.5,65,'o',color=B,ms=4,zorder=5)
txt(67,80.7,'B aquecido',11,B)
txt(83,68.3,'retorno B',10,B)
# Passagens nas bordas do HX repintadas para tocar canais sem quebra visual
line([(40,77),(46,77)],A,z=4)
line([(35,65),(46,65)],A,z=4)
line([(54,77),(61,77)],B,z=4)
line([(54,65),(63,65)],B,z=4)

# Painel da distribuição em ramais
txt(3,45.7,'2  •  Circuito B: ramais paralelos com autorização térmica local',14,ha='left',weight='bold')
box(3,10,94,33.5,fill=BG,color='#cad6df',lw=1).set_zorder(0)
txt(50,41,'Cada ramal usa o mesmo fluido B; temperatura, vazão e limites definem sua abertura.',11,c=MUTED)
line([(7,37),(92,37)],B);arrow((7,37),(13,37),B)
line([(16,16),(92,16)],B);arrow((16,16),(7,16),B)
txt(7,34.4,'De A/B',10,B,ha='left')
txt(7,13.1,'Para bomba B',10,B,ha='left')
for x,label in [(27,'V1'),(49,'V2'),(71,'V3')]:
    line([(x,37),(x,30)],B);valve(x,33.7,label)
    line([(x,23),(x,16)],B);arrow((x,21.8),(x,17.1),B)
    ax.plot(x,37,'o',color=B,ms=4,zorder=5);ax.plot(x,16,'o',color=B,ms=4,zorder=5)
box(17,23,20,7,'Placa térmica\nda bateria',B,'white',12)
box(39,23,20,7,'Superfície + dreno\npassagens internas',B,'white',12)
box(61,23,20,7,'Radiador colmeia\ninterface com ar',B,'white',12)
# Bypass é um caminho de líquido B, sem impor entrega de calor.
line([(92,37),(92,16)],B);valve(92,33.7,'V4')
arrow((92,28),(92,21),B)
txt(87.7,25.3,'Bypass',11,B,rotation=90)
ax.plot(92,37,'o',color=B,ms=4,zorder=5);ax.plot(92,16,'o',color=B,ms=4,zorder=5)
txt(50,13.1,'Coletor de retorno',10,B)
# Setas pontuais de energia nas interfaces, sem ligação de massa aos destinos externos.
arrow((18.7,28.8),(18.7,25),HEAT,lw=1.5,style='--')
arrow((40.7,28.8),(40.7,25),HEAT,lw=1.5,style='--')
arrow((62.7,28.8),(62.7,25),HEAT,lw=1.5,style='--')

# Legenda e opções de continuidade
line([(3,6.8),(8,6.8)],A);txt(9,6.8,'líquido A',10,A,ha='left')
line([(24,6.8),(29,6.8)],B);txt(30,6.8,'líquido B',10,B,ha='left')
arrow((45,6.8),(50,6.8),HEAT,lw=1.5,style='--');txt(51,6.8,'transferência de calor',10,HEAT,ha='left')
txt(76,6.8,'V: passagem regulada',10,B,ha='left')
txt(3,3.9,'Água de degelo permanece fora de B. A colmeia usa caminho de ar separado das turbinas na configuração de referência.',10,ha='left',c=MUTED)
txt(3,1.1,'Opção de ensaio: terceiro circuito de água/glicol em placas frias protegidas, acoplado por outro trocador; acrescentar somente com ganho demonstrado.',10,ha='left',c=MUTED)

fig.savefig(OUT/'arquitetura_dois_fluidos.png',dpi=180,facecolor='white')
fig.savefig(OUT/'arquitetura_dois_fluidos.svg',facecolor='white')
plt.close(fig)
print(OUT/'arquitetura_dois_fluidos.png')
