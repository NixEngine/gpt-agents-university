#!/usr/bin/env python3
"""Prancha separada da hipótese em série W002; sem dimensionar plenums."""
from pathlib import Path
import json, math, itertools
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch

OUT=Path(__file__).resolve().parent
STAGES=[
    {"id":"E1","module":"M240","n":1,"D_mm":240,"OD_mm":300,"depth_mm":145,"centers_uv_mm":[[0,0]],"color":"#7955ad"},
    {"id":"E2","module":"M120","n":4,"D_mm":120,"OD_mm":160,"depth_mm":85,"centers_uv_mm":[[x,z] for x in (-90,90) for z in (-90,90)],"color":"#12836e"},
    {"id":"E3","module":"M80","n":9,"D_mm":80,"OD_mm":110,"depth_mm":65,"centers_uv_mm":[[x,z] for x in (-125,0,125) for z in (-125,0,125)],"color":"#bc7a16"},
]
for s in STAGES:
    s["total_rotor_area_mm2"]=s["n"]*math.pi*s["D_mm"]**2/4
    s["group_outer_width_mm"]=max(x[0] for x in s["centers_uv_mm"])-min(x[0] for x in s["centers_uv_mm"])+s["OD_mm"]
    s["group_outer_height_mm"]=max(x[1] for x in s["centers_uv_mm"])-min(x[1] for x in s["centers_uv_mm"])+s["OD_mm"]
    gaps=[math.hypot(a[0]-b[0],a[1]-b[1])-s["OD_mm"] for a,b in itertools.combinations(s["centers_uv_mm"],2)]
    s["minimum_in_stage_projection_gap_mm"]=min(gaps,default=None)
    assert all(g>=0 for g in gaps)
assert max(s["total_rotor_area_mm2"] for s in STAGES)-min(s["total_rotor_area_mm2"] for s in STAGES)<1e-8
DATA={"project":"Project Beats GPT 2031","round":"R002","study":"W002 conceptual addition",
      "status":"Hipótese de estágios em série; plenums, transições e saídas ainda não dimensionados.",
      "units":"mm","stages":STAGES,"sum_cartridge_depths_mm":sum(s["depth_mm"] for s in STAGES),
      "reference_thorax_depth_mm":250,"depth_excess_before_plenums_mm":45,
      "plenum_lengths_mm":None,"serial_stream_total_disc_area_per_stage_mm2":STAGES[0]["total_rotor_area_mm2"],
      "areas_must_not_be_added_as_independent_capture_area":True,
      "stage_normal_coordinates":{"u":"horizontal na face de cada etapa","v":"vertical na face de cada etapa"},
      "global_stage_center_coordinates":None,
      "notes":["Centros registrados na face local de cada etapa; posições axiais dependem dos plenums ainda não definidos.",
               "São três etapas em série; dentro de E2 e E3 os respectivos módulos dividem a vazão em paralelo.",
               "Não se somam 1+4+9 áreas como três captações independentes de vento fresco.",
               "O esquema usa uma passagem serial hipoteticamente coletada; os pods laterais originais não formam essa passagem por simples empilhamento.",
               "Coletores, desvios, vedação, recuperação de pressão e saídas exigem projeto específico.",
               "295 mm é soma dos cartuchos existentes, antes de plenums e transições; integração compacta exigiria redesenho.",
               "Inércia menor é tema da resposta transiente; não se atribui energia adicional neste desenho.",
               "Sem curva de vazão/pressão, Cp ou ganho de potência nesta prancha."]}
(OUT/"cascata_serie.json").write_text(json.dumps(DATA,ensure_ascii=False,indent=2)+"\n")
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"none","font.size":11})
fig=plt.figure(figsize=(19,12.7),facecolor="#f8fafc")
fig.text(.04,.963,"Cascata eólica: três etapas no mesmo percurso de ar",fontsize=24,fontweight="bold",color="#243a4b")
fig.text(.04,.930,"R002 • hipótese W002 • M240 → 4M120 → 9M80 • plenums e desvios conectados, ainda sem dimensões de engenharia",fontsize=12.5,color="#526371")
ax=fig.add_axes([.035,.555,.655,.32]);ax.set_xlim(0,9);ax.set_ylim(-1.45,1.65);ax.axis("off")
stage_x=[1,4.2,6.9];stage_w=[1.45,.85,.65]
for x0,x1,label in [(2.45,4.2,"Plenum / desvio A"),(5.05,6.9,"Plenum / desvio B")]:
    ax.add_patch(Rectangle((x0,-1),x1-x0,2,fc="#e1f1f5",ec="#5b98a5",lw=1.5))
    ax.text((x0+x1)/2,-1.19,label,ha="center",fontsize=11,color="#326b7a")
    ax.text((x0+x1)/2,-1.37,"comprimento a definir",ha="center",fontsize=9.5,color="#607c86")
for i,(s,x,w) in enumerate(zip(STAGES,stage_x,stage_w)):
    n=s["n"]; ys=[0] if n==1 else [-.8+j*1.6/(n-1) for j in range(n)]
    hh=1.65 if n==1 else .26 if n==4 else .13
    for y in ys:
        ax.add_patch(Rectangle((x,y-hh/2),w,hh,fc=s["color"],alpha=.26,ec=s["color"],lw=1.4))
        ax.plot([x+.13*w,x+.13*w],[y-hh/2,y+hh/2],color=s["color"],lw=2.5)
        if i>0:
            ax.add_patch(FancyArrowPatch((x-1.6,0),(x-.03,y),arrowstyle="-|>",mutation_scale=8,color="#3e8c9d",lw=.8))
        if i<2:
            ax.add_patch(FancyArrowPatch((x+w+.01,y),(x+w+.35,y),arrowstyle="-|>",mutation_scale=8,color="#3e8c9d",lw=.8))
    ax.text(x+w/2,1.33,f"E{i+1} | {n} × {s['module']}",ha="center",fontsize=14,fontweight="bold",color=s["color"])
    ax.text(x+w/2,1.09,f"cartucho: {s['depth_mm']} mm",ha="center",fontsize=10.5,color="#526371")
for a,b in [((.05,0),(.91,0)),((7.65,0),(8.65,0))]:
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=17,color="#1788a3",lw=2.5))
ax.text(.42,.23,"entrada",ha="center",fontsize=11,color="#326b7a")
ax.text(8.15,.23,"saída",ha="center",fontsize=11,color="#326b7a")
fig.text(.04,.535,"Diagrama funcional: canais representados como ramos; a geometria real dos coletores e a vazão em cada ramo permanecem abertas.",fontsize=10.5,color="#526371")

notes=fig.add_axes([.73,.55,.25,.33]);notes.axis("off")
notes.text(0,1,"Uma sequência em série",fontsize=16,fontweight="bold",va="top",color="#243a4b")
notes.text(0,.87,"E2: quatro módulos em paralelo.\nE3: nove módulos em paralelo.\nCada etapa recebe o escoamento\nque atravessou a etapa anterior.",va="top",fontsize=12.5,linespacing=1.7,color="#314a5c")
notes.text(0,.53,r"$1\,(240)^2=4\,(120)^2=9\,(80)^2$",fontsize=16,va="top",color="#146e83")
notes.text(0,.40,"Área total de disco por etapa:\n45 239 mm² = 0,04524 m²\n\nEssa igualdade não multiplica\na área captadora independente.",va="top",fontsize=12.5,linespacing=1.5,color="#6b5262")

fig.text(.04,.485,"Seções frontais dos três grupos (mesma escala)",fontsize=15,fontweight="bold",color="#243a4b")
for i,s in enumerate(STAGES):
    a=fig.add_axes([.04+i*.218,.17,.20,.285]);a.set_xlim(-215,215);a.set_ylim(-240,215);a.set_aspect("equal");a.axis("off")
    width=s["group_outer_width_mm"]
    a.add_patch(Rectangle((-width/2,-width/2),width,width,fill=False,ec="#8193a1",lw=.9,ls=(0,(3,3))))
    for u,v in s["centers_uv_mm"]:
        a.add_patch(Circle((u,v),s["OD_mm"]/2,fc="white",ec=s["color"],lw=1.7))
        a.add_patch(Circle((u,v),s["D_mm"]/2,fc=s["color"],ec=s["color"],alpha=.2,lw=.8))
        a.text(u,v,str(s["D_mm"]),ha="center",va="center",fontsize=11,color="#243a4b")
    a.set_title(f"E{i+1}: {s['n']} × {s['module']}",fontsize=14,color=s["color"],fontweight="bold")
    a.text(0,-215,f"Envelope do grupo: {width:g} × {width:g} mm",ha="center",fontsize=10.5,color="#526371")
fig.text(.04,.135,"Passos entre centros: 180 mm em E2 e 125 mm em E3. Círculo interno: rotor; anel: envelope do cartucho.",fontsize=10.5,color="#526371")

b=fig.add_axes([.73,.175,.25,.285]);b.axis("off");b.set_xlim(0,340);b.set_ylim(-.2,3)
b.text(0,2.85,"Comparação axial",fontsize=15,fontweight="bold",color="#243a4b")
b.add_patch(Rectangle((0,1.7),250,.48,fc="#d9e0e7",ec="#8294a3"));b.text(125,1.94,"tórax: 250 mm",ha="center",va="center",fontsize=11,color="#314a5c")
x=0
for s in STAGES:
    b.add_patch(Rectangle((x,.7),s["depth_mm"],.48,fc=s["color"],alpha=.55,ec="white"))
    b.text(x+s["depth_mm"]/2,.94,str(s["depth_mm"]),ha="center",va="center",fontsize=11,color="#243a4b")
    x+=s["depth_mm"]
b.text(147.5,.46,"145 + 85 + 65 = 295 mm",ha="center",fontsize=12,color="#314a5c")
b.text(0,.06,"+ plenums e transições a dimensionar",fontsize=11,color="#6b5262")
fig.text(.73,.125,"Os cartuchos já excedem 250 mm em 45 mm.\nUma versão integrada e compacta exigirá\nnovo projeto; não há encaixe validado.",fontsize=11,linespacing=1.45,color="#6b5262")
fig.text(.04,.075,"A coleta em série exigirá conexões próprias: simplesmente empilhar pods com saídas laterais não conduz todo o ar à etapa seguinte.",fontsize=11,color="#6b5262")
fig.text(.04,.047,"Vazão, perdas, pressão disponível e potência pertencem ao estudo W002. Menor inércia afeta o transiente; o desenho não lhe atribui energia adicional.",fontsize=11,color="#526371")
fig.text(.04,.019,"Esboço conceitual; sem CFD, curvas de rotores, grade, projeto mecânico ou garantia de fabricabilidade. Espaçamentos dos plenums não estão em escala.",fontsize=10.5,color="#526371")
for ext in ("svg","png"):fig.savefig(OUT/f"cascata_serie.{ext}",dpi=180,bbox_inches="tight",facecolor=fig.get_facecolor())
plt.close(fig)
print(json.dumps({"equal_rotor_area_mm2":STAGES[0]["total_rotor_area_mm2"],"cartridge_depth_sum_mm":295,"group_widths_mm":[s["group_outer_width_mm"] for s in STAGES]},indent=2))
