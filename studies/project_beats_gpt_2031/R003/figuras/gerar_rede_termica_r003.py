"""Diagrama funcional da rede térmica proposta; não é um esquema hidráulico dimensionado."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parent
plt.rcParams.update({'font.family': 'DejaVu Sans', 'svg.fonttype': 'none'})
fig, ax = plt.subplots(figsize=(15, 9), dpi=150)
fig.patch.set_facecolor('#F7FAFC')
ax.set_facecolor('#F7FAFC')
ax.set_xlim(0, 1500); ax.set_ylim(900, 0); ax.axis('off')
fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
INK, HEAT, CONTROL, ELECTRIC = '#17324D', '#D47928', '#307DA5', '#8157AC'

def box(x, y, w, h, title, lines, fill='#EAF4FA'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=12',
                              linewidth=1.2, edgecolor='#CAD8E1', facecolor=fill))
    ax.text(x+w/2, y+28, title, ha='center', va='center', fontsize=12.3,
            weight='bold', color=INK)
    for j, line in enumerate(lines):
        ax.text(x+w/2, y+56+j*22, line, ha='center', va='center', fontsize=10.3, color=INK)

def arrow(points, color=HEAT, style='-', head='-|>', lw=2.3):
    for a,b in zip(points[:-2], points[1:-1]):
        ax.plot([a[0],b[0]],[a[1],b[1]],color=color,lw=lw,linestyle=style)
    ax.add_patch(FancyArrowPatch(points[-2],points[-1],arrowstyle=head,
                                mutation_scale=13,lw=lw,color=color,linestyle=style))

ax.text(40, 40, 'Rede térmica distribuída proposta · R003', fontsize=23,
        weight='bold', color=INK, va='center')
ax.text(40, 76, 'Recuperar perdas reais, transportar calor útil e regular cada destino',
        fontsize=12.5, color='#51687A', va='center')
for x, color, label in [(40, HEAT, 'Calor'), (160, CONTROL, 'Controle'), (285, ELECTRIC, 'Eletricidade')]:
    ax.plot([x,x+26],[124,124],color=color,lw=2.7,linestyle='--' if color==CONTROL else '-')
    ax.text(x+34,124,label,fontsize=10,color=INK,va='center')

box(410,110,690,90,'Supervisão opcional + limites locais',
    ['Temperaturas · estado · vazão · reserva · limites independentes'], '#E5F2ED')

box(40,210,300,100,'Computação', ['Dissipação acessível', 'da eletrônica em operação'])
box(40,350,300,100,'Motores + inversores', ['Perdas locais de conversão', 'Trabalho útil segue separado'])
box(40,490,300,100,'Geradores + DC/DC', ['Perdas de conversão', 'Eletricidade útil segue separada'])

box(410,240,320,270,'Circuitos primários locais',
    ['Circuitos por fonte', 'Circulação e temperaturas próprias', '',
     'Trocadores para separar fluidos', 'e faixas de temperatura', '',
     'Interfaces térmicas definidas'], '#EAF4FA')
box(800,280,290,160,'Distribuição secundária',
    ['Dutos termorresponsivos', 'Retenção passiva por Δp', 'Limites térmicos por ramo'], '#FFF1DE')
box(800,500,290,100,'Reserva térmica', ['Capacidade e temperatura finitas', 'Armazena; não cria calor'], '#FFF1DE')

box(1170,210,290,100,'Componentes + baterias',
    ['Receber calor somente', 'conforme a faixa necessária'], '#FFF1DE')
box(1170,350,290,100,'Lábio · colmeia · dreno',
    ['Ramos fixos para', 'antigelo e degelo'], '#FFF1DE')
box(1170,490,290,100,'Radiador',
    ['Rejeitar calor conforme', 'as margens dos componentes'], '#EEF2F5')

arrow([(340,260),(410,280)])
arrow([(340,400),(410,375)])
arrow([(340,540),(410,470)])
arrow([(730,360),(800,360)])
arrow([(1090,360),(1125,360)],head='-')
ax.plot([1125,1125],[260,540],color=HEAT,lw=2.3)
for y in [260,400,540]: arrow([(1125,y),(1170,y)])
arrow([(945,440),(945,500)],head='<->')
arrow([(570,200),(570,240)],CONTROL,'--',lw=1.8)
arrow([(945,200),(945,280)],CONTROL,'--',lw=1.8)

box(40,680,300,100,'Bombas · sensores · atuadores',
    ['Quando usados, consumo explícito', 'no orçamento elétrico'], '#F1EAF7')
box(410,670,320,110,'Barramento elétrico',
    ['Fontes próprias + bateria', 'Limites de pico e energia'], '#F1EAF7')
box(800,670,290,110,'Pás / superfícies móveis',
    ['Aquecimento resistivo', 'com controle por zona'], '#F1EAF7')
arrow([(410,725),(340,725)],ELECTRIC)
arrow([(730,725),(800,725)],ELECTRIC)
ax.text(1168,700,'Levar fluido às pás exige',color=INK,fontsize=10.4)
ax.text(1168,723,'junta rotativa, vedação e',color=INK,fontsize=10.4)
ax.text(1168,746,'caminho térmico a demonstrar.',color=INK,fontsize=10.4)

ax.text(40,830,'Prioridade depende das temperaturas: limites dos componentes, necessidades locais e rejeição de excedentes.',
        fontsize=11,color=INK)
ax.text(40,855,'Topologia funcional. Retornos hidráulicos, sensores individuais e dimensionamento não estão representados.',
        fontsize=10.2,color='#51687A')

fig.savefig(OUT/'rede_termica_distribuida_r003.svg',facecolor=fig.get_facecolor())
fig.savefig(OUT/'rede_termica_distribuida_r003.png',facecolor=fig.get_facecolor())
plt.close(fig)
