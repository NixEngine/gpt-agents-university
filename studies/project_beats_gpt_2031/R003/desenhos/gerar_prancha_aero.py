#!/usr/bin/env python3
"""Prancha conceitual exata quanto à conectividade; contornos não fabricáveis."""
from pathlib import Path
import csv
import hashlib
import json
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse, Polygon, FancyArrowPatch, Arc, PathPatch
from matplotlib.path import Path as MPath
from matplotlib import transforms

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'desenhos'
DEST.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'svg.fonttype': 'none', 'font.size': 10})
BLUE = '#11658a'
ORANGE = '#bc5d17'
INK = '#1f2937'
GRAY = '#6b7280'
PALE = '#e9f2f7'
GREEN = '#277253'

fig = plt.figure(figsize=(16.54, 11.69), facecolor='white')
fig.text(.04, .963, 'PROJECT BEATS GPT 2031  |  R003', color=BLUE, fontsize=18, weight='bold')
fig.text(.04, .934, 'Pás variáveis + insertos de colmeia + canais orientados', fontsize=15, color=INK)
fig.text(.04, .912, 'Conceito de bancada externa • sem escala geométrica • nenhuma curva, fabricação ou integração corporal validada', fontsize=10, color=GRAY)

def panel(rect, title, ymax=100):
    ax = fig.add_axes(rect)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, ymax)
    ax.axis('off')
    ax.text(0, ymax, title, ha='left', va='top', fontsize=12, fontweight='bold', color=INK)
    return ax

def arrow(ax, xy1, xy2, color=BLUE, lw=1.5, style='-|>', ms=12, **kw):
    ax.add_patch(FancyArrowPatch(xy1, xy2, arrowstyle=style, mutation_scale=ms, color=color, lw=lw, **kw))

def txt(ax, x, y, s, fs=9, color=INK, ha='center', va='center', **kw):
    return ax.text(x, y, s, fontsize=fs, color=color, ha=ha, va=va, **kw)

def box(ax, xy, w, h, edge=INK, fill='white', lw=1.3, **kw):
    p = Rectangle(xy, w, h, facecolor=fill, edgecolor=edge, lw=lw, **kw)
    ax.add_patch(p)
    return p

# A: Connected duct and a separate common bypass. The symbols are not axial dimensions.
a = panel([.04, .60, .92, .29], 'A  |  Bancos em série e porta removível de ensaios', 30)
box(a, (7, 9), 86, 10, edge=GRAY, fill=PALE)
arrow(a, (0, 14), (6.8, 14))
txt(a, 2.8, 10.5, 'vento', 9)
arrow(a, (93, 14), (99.6, 14))
txt(a, 97, 10.5, 'saída', 9)

# Bypass physically connected before the first and after the final rotor bank.
a.plot([11, 11, 89, 89], [14, 24, 24, 14], color=GRAY, lw=2)
arrow(a, (18, 24), (27, 24), color=GRAY)
arrow(a, (71, 24), (80, 24), color=GRAY)
arrow(a, (89, 20.5), (89, 14.2), color=GRAY)
box(a, (48, 22.5), 4, 3, edge=GRAY, fill='white')
a.plot([48.4, 51.6], [22.8, 25.2], color=GRAY, lw=1.4)
txt(a, 50, 27, 'Bypass comum + registro — capacidade a dimensionar', 10)

# Fixed inlet lip thermal zones.
a.plot([7.4, 7.4], [9.3, 12], color=ORANGE, lw=5)
a.plot([7.4, 7.4], [16, 18.7], color=ORANGE, lw=5)
txt(a, 8, 5.5, 'lábio\nfixo', 9, color=ORANGE)

# First rotor: an actuator-disk style envelope, no real blade planform.
box(a, (21, 9.5), 3.4, 9, edge=BLUE, fill='#bedbe7')
a.add_patch(Ellipse((22.7, 14), 1.7, 8.5, facecolor='none', edgecolor=BLUE, lw=1.3))
txt(a, 22.7, 6.4, 'B1: 1 × M240', 10, color=BLUE)
txt(a, 22.7, 3.7, 'pitch β / variante', 9)
txt(a, 22.7, 20.4, 'pá móvel*', 9, color=ORANGE)

# Plenum and interchangeable cassette. Draw horizontal channels in side view.
txt(a, 30, 17.2, 'plenum', 9, color=GRAY)
box(a, (36, 9.5), 5, 9, edge=ORANGE, fill='#fff1e5')
for yy in [11, 12.5, 14, 15.5, 17]:
    a.plot([36, 41], [yy, yy], color=ORANGE, lw=1.1)
arrow(a, (38.5, 19), (38.5, 22), color=ORANGE, lw=1.3)
txt(a, 38.5, 6.4, 'I1 removível', 10, color=ORANGE)
txt(a, 38.5, 3.7, 'H / V / vazio', 9)

# Downstream bank symbols, counts are true grouping only.
for yy in [11.6, 16.4]:
    box(a, (51, yy - 1.7), 3, 3.4, edge=BLUE, fill='#bedbe7')
txt(a, 52.5, 6.4, 'B2: 4 × M120', 10, color=BLUE)
txt(a, 52.5, 3.7, 'banco 2 × 2', 9)
box(a, (64, 9.5), 2.5, 9, edge=GRAY, fill='none', ls='--')
txt(a, 65.3, 20.4, 'I2: porta opcional', 9, color=GRAY)
for yy in [11, 14, 17]:
    box(a, (76, yy - 1.1), 2.2, 2.2, edge=BLUE, fill='#bedbe7')
txt(a, 77.1, 6.4, 'B3: 9 × M80', 10, color=BLUE)
txt(a, 77.1, 3.7, 'banco 3 × 3', 9)
for x1, x2 in [(12, 19.5), (25, 34.5), (42, 49.5), (55, 62.7), (67.5, 74.5), (79.6, 86.5)]:
    arrow(a, (x1, 14), (x2, 14), lw=1.2, ms=10)
for px, lab in [(16, 'P0'), (29, 'P1'), (46, 'P2'), (59, 'P3'), (84, 'P4')]:
    a.plot([px, px], [9, 7.7], color=INK, lw=.8)
    a.plot(px, 9, 'o', color=INK, markersize=2.5)
    txt(a, px, 8, lab, 7, ha='left', va='top')
txt(a, 50, .5, 'P0–P4: estações de medição • comparar Q, pressão total, direção, ω, τ, P_el e consumo dos auxiliares', 9)
fig.text(.04, .592, '295 mm: soma dos cartuchos R002, antes de plenums/insertos/atuadores • tórax de referência: 250 mm • integração compacta ainda a projetar', fontsize=9, color=GRAY)

# B: four illustrative 2-D sections. No aerodynamic performance implied by these outlines.
fig.text(.04, .565, 'B  |  Quatro comandos geométricos a comparar — contornos ilustrativos de seções', fontsize=12, weight='bold', color=INK)

def blade_ax(left, title, subtitle):
    ax = fig.add_axes([left, .353, .215, .197])
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis('off')
    txt(ax, 50, 91, title, 11, color=BLUE, weight='bold')
    txt(ax, 50, 10, subtitle, 9)
    return ax

def lens(ax, x0=15, x1=85, y=55, h=9, **kw):
    verts = [(x0, y), (x0+8, y+h), (x1-20, y+h*.35), (x1, y),
             (x1-20, y-h*.35), (x0+8, y-h), (x0, y)]
    codes = [MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4,
             MPath.CURVE4, MPath.CURVE4, MPath.CURVE4]
    p = PathPatch(MPath(verts, codes), facecolor=PALE, edgecolor=BLUE, lw=1.5, **kw)
    ax.add_patch(p)
    return p

b1 = blade_ax(.04, 'A1  |  Passo integral', 'β muda a orientação\nda pá inteira')
lens(b1, y=55, linestyle='--', alpha=.45)
p = lens(b1, y=55)
p.set_transform(transforms.Affine2D().rotate_deg_around(32, 55, -18) + b1.transData)
b1.plot(32, 55, 'o', color=ORANGE, markersize=5)
b1.add_patch(Arc((32, 55), 37, 37, theta1=310, theta2=355, color=ORANGE, lw=1.6))
txt(b1, 52, 35, 'β', 13, color=ORANGE)
txt(b1, 28, 76, 'eixo de passo', 8, color=GRAY)

b2 = blade_ax(.275, 'A2  |  Flap articulado', 'δ muda o bordo de fuga\nfração de corda a definir')
lens(b2, x0=12, x1=64, y=55, h=9)
box(b2, (62, 52), 22, 6, edge=GRAY, fill='none', ls='--')
p = box(b2, (62, 52), 22, 6, edge=BLUE, fill=PALE)
p.set_transform(transforms.Affine2D().rotate_deg_around(62, 55, -25) + b2.transData)
b2.plot(62, 55, 'o', color=ORANGE, markersize=5)
txt(b2, 85, 43, 'δ', 13, color=ORANGE)
txt(b2, 64, 75, 'articulação', 8, color=GRAY)

b3 = blade_ax(.51, 'A3  |  Bordo flexível', 'curvatura contínua\nrigidez + histerese + atuação')
lens(b3, x0=12, x1=87, y=55, h=9, linestyle='--', alpha=.45)
verts = [(12,55), (23,67), (52,60), (63,52), (72,46), (79,39), (87,36),
         (75,39), (65,45), (58,47), (39,47), (19,45), (12,55)]
codes = [MPath.MOVETO] + [MPath.CURVE4]*12
b3.add_patch(PathPatch(MPath(verts,codes), facecolor=PALE, edgecolor=BLUE, lw=1.5))
b3.plot([58,64,70], [49,45,41], color=ORANGE, lw=3, solid_capstyle='round')
txt(b3, 54, 75, 'forma realizada sob carga', 8, color=GRAY)

b4 = blade_ax(.745, 'A4  |  Lamelas sobrepostas', 'recobrimento + abertura\nmovimento relativo a definir')
for xx, yy, angle in [(14,54,0),(31,53,-8),(48,50,-16),(65,44,-25)]:
    p = box(b4, (xx, yy), 25, 6, edge=BLUE, fill=PALE)
    p.set_transform(transforms.Affine2D().rotate_deg_around(xx,yy,angle) + b4.transData)
    b4.plot(xx+2, yy+2.5, 'o', color=ORANGE, markersize=3)
txt(b4, 50, 75, 'segmentos de uma mesma pá', 8, color=GRAY)

fig.text(.04, .339, '* Pás móveis: zona-alvo térmica. Aquecimento elétrico ou transferência via cubo são hipóteses; interfaces girantes e de passo ainda precisam de projeto.', fontsize=9, color=ORANGE)

# C: honeycomb roles are intentionally distinguished.
fig.text(.04, .31, 'C  |  “Colmeia” pode designar três funções diferentes', fontsize=12, weight='bold', color=INK)

def honey(ax, ox, oy, r, rows, cols, rotor=False):
    for i in range(rows):
        for j in range(cols):
            xx = ox + j*1.5*r
            yy = oy + i*math.sqrt(3)*r + (j%2)*math.sqrt(3)*r/2
            pts=[(xx+r*math.cos(k*math.pi/3), yy+r*math.sin(k*math.pi/3)) for k in range(6)]
            ax.add_patch(Polygon(pts, fill=False, edgecolor=ORANGE if not rotor else BLUE, lw=1.2))
            if rotor:
                ax.add_patch(Circle((xx,yy), r*.6, fill=False, edgecolor=BLUE, lw=.8))
                ax.add_patch(Circle((xx,yy), r*.14, color=BLUE))

c1=fig.add_axes([.04,.077,.28,.218]);c1.set_xlim(0,100);c1.set_ylim(0,100);c1.axis('off')
txt(c1,50,92,'H1  |  Canais estacionários',11,color=ORANGE,weight='bold')
honey(c1,19,43,6.5,3,4)
box(c1,(64,43),23,26,edge=ORANGE,fill='#fff1e5')
for yy in [49.5,56,62.5]: c1.plot([64,87],[yy,yy],color=ORANGE,lw=.9)
arrow(c1,(58,56),(92,56),color=ORANGE,lw=1,ms=9)
arrow(c1,(64,34),(87,34),color=GRAY,lw=.9,style='<->',ms=8)
txt(c1,75.5,28,'L',9,color=GRAY)
txt(c1,50,13,'φ = A_aberta / A_bruta   |   L / D_h\nΔp e direção do fluxo devem ser medidos',9)

c2=fig.add_axes([.36,.077,.28,.218]);c2.set_xlim(0,100);c2.set_ylim(0,100);c2.axis('off')
txt(c2,50,92,'H3  |  Conversor em cada célula',11,color=BLUE,weight='bold')
honey(c2,32,43,6.5,3,4,rotor=True)
txt(c2,50,13,'cubo + rotor + gerador + controle\nmesma abertura externa; áreas úteis explícitas',9)

c3=fig.add_axes([.68,.077,.28,.218]);c3.set_xlim(0,100);c3.set_ylim(0,100);c3.axis('off')
txt(c3,50,92,'H4  |  Núcleo estrutural',11,color=GREEN,weight='bold')
box(c3,(17,41),66,5,edge=GREEN,fill='#dfeee7')
box(c3,(17,69),66,5,edge=GREEN,fill='#dfeee7')
for x in range(20,80,12):
    c3.plot([x,x+6,x+12],[46,69,46],color=GREEN,lw=1.3)
txt(c3,50,13,'faces + células + interfaces\nrigidez/deformação; pode não atravessar ar',9)

fig.text(.04,.05,'Laranja: zonas fixas candidatas a receber calor e alvos de integração térmica. Azul: conversão/controle aerodinâmico. Verde: função estrutural.',fontsize=9,color=GRAY)
fig.text(.04,.027,'Leitura: cadernos/01_aero_geometria_colmeia.md • Fontes: DOE; Gomez Gonzalez et al. (WES, 2021); DTU; NASA-CR-159189; NASA-TM-81868.',fontsize=9,color=GRAY)

svg=DEST/'geometria_variavel_colmeia.svg'
png=DEST/'geometria_variavel_colmeia.png'
fig.savefig(svg, facecolor='white')
fig.savefig(png, dpi=180, facecolor='white')
plt.close(fig)

receipt={
    'title':'Pás variáveis, insertos e três funções de colmeia',
    'format':'A3 landscape concept plate',
    'dimensions_mm':[420,297],
    'geometric_scale':None,
    'units':'Símbolos não dimensionados; referência de profundidade em mm.',
    'drawing_scope':'Conectividade conceitual e classificação de mecanismos; sem perfis fabricáveis.',
    'main_path':['entrada','B1:1xM240','I1 removível','B2:4xM120','I2 porta opcional','B3:9xM80','saída'],
    'bypass':{'branch':'antes de B1','join':'depois de B3','capacity_validated':False},
    'thermal_fixed_zones':['lábio de entrada','inserto H1 e suporte'],
    'thermal_moving_zones':['pás de B1: apenas alvo; interface girante/pitch a projetar'],
    'same_sum_rotor_area_each_bank_m2':math.pi*.240**2/4,
    'original_cartridge_depth_sum_mm':145+85+65,
    'thorax_reference_depth_mm':250,
    'length_of_ducts_inserts_actuators_mm':None,
    'fit_verified':False,
    'files':[]
}
for p in [svg,png]:
    b=p.read_bytes()
    receipt['files'].append({'name':p.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(DEST/'prancha_aero_manifesto.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'outputs':[str(svg),str(png)],'status':'generated'},ensure_ascii=False))
