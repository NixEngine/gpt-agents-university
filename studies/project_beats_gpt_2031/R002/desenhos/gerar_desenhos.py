#!/usr/bin/env python3
"""R002 — geometria conceitual auditável; sem projeto de pás/fabricação."""
from pathlib import Path
import itertools
import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch, Polygon
from matplotlib.lines import Line2D

OUT = Path(__file__).resolve().parent
MODS = {
    "M80": (80, 110, 65), "M120": (120, 160, 85),
    "M180": (180, 230, 115), "M240": (240, 300, 145),
    "M360": (360, 440, 185),
}
COLORS = {"M80":"#bc7a16", "M120":"#12836e", "M180":"#2673af",
          "M240":"#7955ad", "M360":"#b54567"}
LAYOUTS = {}

def module(name, x, z, site="torax"):
    d, od, h = MODS[name]
    return {"type": name, "site": site, "center_mm": [x, 125+h/2, z],
            "mount_plane_y_mm":125, "front_plane_y_mm":125+h,
            "axis_outward_unit": [0,1,0], "rotor_diameter_mm":d,
            "outer_diameter_mm":od, "depth_mm":h}

def torso_pair():
    return [module("M180", x, 1350) for x in (-125,125)]

def limb_four(name):
    return [module(name,x,1385,"braco_anterior") for x in (-390,390)] + [
        module(name,x,865,"coxa_anterior") for x in (-135,135)]

LAYOUTS["T1_240"] = [module("M240",0,1350)]
LAYOUTS["T2_180"] = torso_pair()
LAYOUTS["T4_120"] = [module("M120",x,z) for z in (1260,1440) for x in (-90,90)]
LAYOUTS["T9_80"] = [module("M80",x,z) for z in (1225,1350,1475) for x in (-125,0,125)]
LAYOUTS["T1_360"] = [module("M360",0,1350)]
LAYOUTS["H6"] = torso_pair()+limb_four("M80")
LAYOUTS["D6"] = torso_pair()+limb_four("M120")
LAYOUTS["H9"] = [module("M360",0,1350)] + [
    module("M80",x,z,"braco_anterior") for x,z in ((-390,1385),(390,1385),(-455,1170),(455,1170))] + [
    module("M80",x,z,"coxa_anterior") for x in (-135,135) for z in (790,940)]

MODULE_INFO = {}
for k,(d,od,h) in MODS.items():
    area = math.pi*d*d/4
    length = .30*d
    gross_windows = math.pi*od*length*.85
    free_area = gross_windows*.85
    MODULE_INFO[k] = {
        "rotor_diameter_mm":d, "outer_diameter_mm":od, "depth_mm":h,
        "rotor_area_mm2":area, "lateral_window_axial_length_mm":length,
        "lateral_window_total_circumference_fraction":.85,
        "guard_target_free_area_fraction":.85,
        "lateral_window_gross_area_mm2":gross_windows,
        "lateral_window_target_free_area_mm2":free_area,
        "target_free_outlet_to_rotor_area_ratio":free_area/area,
        "guard_geometry_designed":False,
        "display_wall_mm":2,
        "display_wall_is_structural_design":False,
    }

CHECKS = {"scope":"Projeções frontais dos envelopes circulares; pose fixa; sem movimento articular, CFD ou resistência mecânica.",
          "layouts":{}, "outlet_targets":{}, "all_checks_pass":True}
for key, pods in LAYOUTS.items():
    for i,p in enumerate(pods,1): p["id"] = f"{key}_{i:02d}"
    pairs = []
    for a,b in itertools.combinations(pods,2):
        ax,_,az=a["center_mm"]; bx,_,bz=b["center_mm"]
        gap = math.hypot(ax-bx,az-bz)-(a["outer_diameter_mm"]+b["outer_diameter_mm"])/2
        pairs.append({"a":a["id"],"b":b["id"],"edge_gap_mm":round(gap,6),"passes":gap>=-1e-9})
    bounds = []
    for p in pods:
        if p["site"] != "torax": continue
        x,_,z=p["center_mm"]; r=p["outer_diameter_mm"]/2
        margins={"left":x-r+250,"right":250-x-r,"bottom":z-r-1100,"top":1600-z-r}
        bounds.append({"id":p["id"],"margins_mm":margins,"passes":min(margins.values())>=-1e-9})
    passed=all(p["passes"] for p in pairs+bounds)
    CHECKS["layouts"][key]={"module_count":len(pods),"pair_checks":pairs,
                            "minimum_edge_gap_mm":min((p["edge_gap_mm"] for p in pairs),default=None),
                            "thorax_bounds_checks":bounds,"passes":passed}
    CHECKS["all_checks_pass"] &= passed
for k,m in MODULE_INFO.items():
    # Local CAD coordinates: rear at 0, front at h; output band starts at display wall.
    band_end=m["display_wall_mm"]+m["lateral_window_axial_length_mm"]
    rotor_station=.78*m["depth_mm"]
    passed=(m["target_free_outlet_to_rotor_area_ratio"]>=1 and band_end<rotor_station)
    CHECKS["outlet_targets"][k]={"target_area_ratio":m["target_free_outlet_to_rotor_area_ratio"],
                               "window_band_end_from_back_mm":band_end,
                               "reference_rotor_station_from_back_mm":rotor_station,
                               "band_fits_upstream_of_rear_and_downstream_of_rotor":band_end<rotor_station,
                               "passes":passed}
    CHECKS["all_checks_pass"] &= passed
assert CHECKS["all_checks_pass"], CHECKS

DATA={"project":"Project Beats GPT 2031", "round":"R002", "units":"mm",
      "status":"Envelopes e canais conceituais; não é desenho de fabricação.",
      "coordinates":{"x":"lateral (direita da prancha positiva)","y":"anterior positivo",
                     "z":"altura sobre o piso", "incident_flow_unit":[0,-1,0]},
      "reference_body":{"height_mm":1800,"thorax_center_mm":[0,0,1350],
                        "thorax_useful_width_mm":500,"thorax_useful_height_mm":500,
                        "reference_depth_mm":250,"front_mount_plane_y_mm":125,
                        "all_limb_mount_planes_coplanar_for_concept":True,
                        "joint_motion_validated":False},
      "outlet_hypothesis":{"formula":"A_livre_alvo = pi * OD * (0.30 * D) * 0.85 * 0.85",
                           "circumference_windows_total_fraction":.85,"guard_free_area_target_fraction":.85,
                           "number_of_window_sectors":4,"window_sector_angle_deg":76.5,
                           "solid_sector_between_windows_deg":13.5,
                           "notes":"Área de janelas na superfície cilíndrica externa, multiplicada por meta de área livre de grade ainda não projetada. Não garante área mínima interna, vazão, perdas ou Cp."},
      "module_definitions":MODULE_INFO,"layouts":LAYOUTS,
      "limitations":["A ausência de sobreposição frontal não prova ausência de esteira ou de interação aerodinâmica.",
                     "Não foram avaliados movimento articular, cabos, tolerâncias, massa, cargas, gelo ou proteção contra fragmentos.",
                     "Todos os módulos estão anteriores e normais ao vento nesta pose; módulos traseiros não foram acrescentados.",
                     "A saída axial exige traseira livre e suporte afastado; a superfície sólida do tórax a bloquearia.",
                     "A espessura de parede de 2 mm é apenas recurso de visualização."]}
(OUT/"layouts_modules.json").write_text(json.dumps(DATA,ensure_ascii=False,indent=2)+"\n")
(OUT/"verificacao_geometrica.json").write_text(json.dumps(CHECKS,ensure_ascii=False,indent=2)+"\n")

plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"none","font.size":11,
                     "axes.titleweight":"bold","figure.facecolor":"#f8fafc"})

def body(ax):
    # Envelope de pose esquemático; não é modelo anatômico ou estrutura projetada.
    color="#e3e8ee"; edge="#a6b0bc"
    ax.add_patch(Rectangle((-250,1100),500,500,facecolor=color,edgecolor=edge,lw=1))
    ax.add_patch(Polygon([[-250,1100],[-195,960],[195,960],[250,1100]],closed=True,facecolor=color,edgecolor=edge,lw=1))
    ax.add_patch(Rectangle((-65,1575),130,70,facecolor=color,edgecolor=edge,lw=1))
    ax.add_patch(Circle((0,1700),100,facecolor=color,edgecolor=edge,lw=1))
    for sign in (-1,1):
        xs=[sign*255,sign*390,sign*455,sign*500]
        zs=[1510,1385,1170,1000]
        ax.plot(xs,zs,color=edge,lw=24,solid_capstyle="round",zorder=1)
        ax.plot(xs,zs,color=color,lw=22,solid_capstyle="round",zorder=2)
        ax.plot([sign*135,sign*150,sign*160],[1000,600,125],color=edge,lw=30,solid_capstyle="round",zorder=1)
        ax.plot([sign*135,sign*150,sign*160],[1000,600,125],color=color,lw=28,solid_capstyle="round",zorder=2)
        ax.add_patch(Rectangle((sign*160-65,0),130,95,facecolor=color,edgecolor=edge,lw=1,zorder=2))
    ax.add_patch(Rectangle((-250,1100),500,500,fill=False,ls=(0,(4,3)),ec="#58707f",lw=1,zorder=5))
    ax.plot([-575,575],[0,0],color="#bac3cb",lw=.7)

def count_string(pods):
    counts={k:sum(p["type"]==k for p in pods) for k in MODS}
    return " + ".join(f"{n} × {k}" for k,n in counts.items() if n)

fig,axes=plt.subplots(2,4,figsize=(22,15.8))
fig.subplots_adjust(top=.85,bottom=.11,left=.035,right=.99,hspace=.18,wspace=.08)
fig.suptitle("GPT.2031  |  Captação eólica na roupagem",fontsize=25,fontweight="bold",x=.035,ha="left",y=.976)
fig.text(.035,.941,"R002 • oito arranjos em pose frontal fixa • referência de altura 1 800 mm",fontsize=15,color="#314354")
fig.text(.035,.912,"Vento perpendicular à prancha, entrando no corpo (−y). Anel: envelope externo. Disco colorido: diâmetro do rotor.",fontsize=12,color="#435969")
for ax,(name,pods) in zip(axes.flat,LAYOUTS.items()):
    body(ax)
    for p in pods:
        x,_,z=p["center_mm"];d=p["rotor_diameter_mm"];od=p["outer_diameter_mm"];c=COLORS[p["type"]]
        ax.add_patch(Circle((x,z),od/2,facecolor="white",edgecolor=c,lw=1.7,zorder=6))
        ax.add_patch(Circle((x,z),d/2,facecolor=c,edgecolor=c,alpha=.20,lw=1,zorder=7))
        ax.plot([x-7,x+7],[z,z],color=c,lw=.6,zorder=8)
        ax.plot([x,x],[z-7,z+7],color=c,lw=.6,zorder=8)
        ax.text(x,z,str(d),ha="center",va="center",fontsize=9 if d<150 else 11,color="#233849",fontweight="bold",zorder=9)
    ax.set_title(name+"\n"+count_string(pods),fontsize=14,pad=12)
    gap=CHECKS["layouts"][name]["minimum_edge_gap_mm"]
    note="1 envelope" if gap is None else f"menor folga entre envelopes: {gap:g} mm"
    ax.text(0,-115,note,ha="center",va="center",fontsize=10,color="#526371")
    ax.set_xlim(-620,620);ax.set_ylim(-160,1870);ax.set_aspect("equal");ax.axis("off")
first=axes.flat[0]
first.annotate("",xy=(-570,1800),xytext=(-570,0),arrowprops=dict(arrowstyle="|-|",color="#5c6f7d",lw=.8))
first.text(-600,900,"1 800 mm",ha="right",va="center",rotation=90,fontsize=10,color="#526371")
handles=[Line2D([0],[0],marker="o",color="none",markerfacecolor=COLORS[k],markeredgecolor=COLORS[k],markersize=9,
                label=f"{k}: rotor / externo / profundidade = {d} / {od} / {h} mm") for k,(d,od,h) in MODS.items()]
fig.legend(handles=handles,loc="lower center",ncol=3,bbox_to_anchor=(.51,.037),frameon=False,fontsize=10)
fig.text(.035,.018,"Tórax útil: 500 × 500 mm, centro z = 1 350 mm; espessura de referência: 250 mm. Distribuídos na face anterior de braços e coxas.",fontsize=11,color="#314354")
fig.text(.035,.002,"Somente ocupação geométrica na pose mostrada. Não valida articulações, estrutura, escoamento, potência ou fabricação.",fontsize=10,color="#6c5262")
for ext in ("svg","png"): fig.savefig(OUT/f"prancha_layouts.{ext}",dpi=180,bbox_inches="tight",facecolor=fig.get_facecolor())
plt.close(fig)

def flow_arrow(ax, start, end, color="#1788a3", width=2.2, style="-|>"):
    ax.add_patch(FancyArrowPatch(start,end,arrowstyle=style,mutation_scale=14,color=color,lw=width,zorder=10))

def pod_section(ax,lateral=True):
    d,od,h=MODS["M240"];r=od/2;rr=d/2;wall=2
    rotor=(1-.78)*h
    start=h-(wall+.30*d);end=h-wall
    # View in a meridional plane. Absolute dimensions, no blade or grille profile.
    ax.add_patch(Rectangle((0,-r),h,od,fc="#758394",ec="#415264",lw=1.1))
    ax.add_patch(Rectangle((rotor,-r+wall),h-rotor-(wall if lateral else -1),od-2*wall,fc="#e7f4f8",ec="none"))
    ax.add_patch(Rectangle((-1,-rr),rotor+2,d,fc="#eef9fc",ec="none"))
    if lateral:
        for sy in (-1,1):
            y= r-wall if sy==1 else -r
            ax.add_patch(Rectangle((start,y),end-start,wall,fc="#d2eff5",ec="none",zorder=5))
        ax.add_patch(Rectangle((h+5,-r-25),16,od+50,fc="#e5ddd2",ec="#b7aa98",hatch="///",lw=.6,zorder=1))
        ax.text(h+27,0,"corpo / suporte\natrás do pod",ha="center",va="center",rotation=90,fontsize=10,color="#786d5b")
        for sy in (-1,1):
            flow_arrow(ax,(rotor+25,sy*65),(99,sy*100))
            flow_arrow(ax,(105,sy*100),(105,sy*184))
        ax.annotate("janela lateral\nconectada ao plenum",xy=(110,150),xytext=(153,190),fontsize=10,
                    ha="center",va="center",color="#146e83",arrowprops=dict(arrowstyle="-",color="#146e83"))
        ax.annotate("",xy=(start,-172),xytext=(end,-172),arrowprops=dict(arrowstyle="|-|",lw=.8,color="#315d70"))
        ax.text((start+end)/2,-188,"banda axial = 0,30D = 72 mm",ha="center",fontsize=9,color="#315d70")
    else:
        ax.add_patch(Rectangle((h,-r+wall),62,od-2*wall,fc="#eef9fc",ec="#73aab8",lw=.9,ls=(0,(3,3))))
        for sy in (-1,1): flow_arrow(ax,(rotor+20,sy*65),(200,sy*65))
        ax.text(179,0,"saída\nlivre",ha="center",va="center",fontsize=11,color="#146e83")
        ax.text(106,-186,"Suporte afastado: manter passagem\nposterior aberta e sem parede corporal.",ha="center",va="center",fontsize=10,color="#6b5262")
    # Rotor disk is only a plane; generator reserved volume illustrative.
    ax.plot([rotor,rotor],[-rr,rr],color="#2673af",lw=3,zorder=7)
    ax.add_patch(Rectangle((rotor+3,-18),29,36,fc="#b8a0cf",ec="#6d5688",lw=.8,zorder=8))
    ax.plot([rotor,rotor+4],[0,0],color="#6d5688",lw=2,zorder=9)
    ax.add_patch(Rectangle((1,-rr),7,d,fill=False,ec="#96a2ad",lw=.8,ls=(0,(2,2)),zorder=8))
    for sy in (-1,1): flow_arrow(ax,(-31,sy*65),(rotor-7,sy*65))
    ax.text(-18,0,"vento",ha="center",va="center",rotation=90,fontsize=10,color="#146e83")
    ax.text(rotor+70,0 if lateral else -110,"plenum",ha="center",fontsize=12,color="#315d70")
    ax.annotate("rotor: plano de referência\nsem pás",xy=(rotor,105),xytext=(46,180),ha="center",fontsize=10,color="#245f8c",
                arrowprops=dict(arrowstyle="-",color="#245f8c"))
    ax.annotate("gerador: volume reservado",xy=(rotor+20,15),xytext=(50,-210),ha="center",fontsize=9.5,color="#6d5688",
                arrowprops=dict(arrowstyle="-",color="#6d5688",connectionstyle="arc3,rad=.12"))
    ax.annotate("proteção de entrada\na desenvolver",xy=(5,-100),xytext=(-27,-175),ha="center",fontsize=9.5,color="#63717f",
                arrowprops=dict(arrowstyle="-",color="#63717f"))
    ax.annotate("",xy=(0,215),xytext=(h,215),arrowprops=dict(arrowstyle="|-|",lw=.8,color="#526371"))
    ax.text(h/2,225,"profundidade = 145 mm",ha="center",fontsize=10,color="#526371")
    ax.annotate("",xy=(-54,-r),xytext=(-54,r),arrowprops=dict(arrowstyle="|-|",lw=.8,color="#526371"))
    ax.text(-63,0,"Ø externo = 300 mm",ha="right",va="center",rotation=90,fontsize=10,color="#526371")
    ax.set_xlim(-85,225);ax.set_ylim(-235,245);ax.set_aspect("equal");ax.axis("off")

fig=plt.figure(figsize=(19,12.4),facecolor="#f8fafc")
fig.text(.04,.964,"Pod eólico: caminho do ar e envelopes",fontsize=24,fontweight="bold",color="#243a4b")
fig.text(.04,.931,"Exemplo M240 • corte conceitual em milímetros • não define pás, grade, rolamentos ou espessura estrutural",fontsize=12,color="#526371")
ax1=fig.add_axes([.025,.29,.30,.59]);ax2=fig.add_axes([.355,.29,.30,.59]);info=fig.add_axes([.69,.31,.29,.56]);info.axis("off")
pod_section(ax1,True);pod_section(ax2,False)
ax1.set_title("A | Descarga lateral",fontsize=16,pad=14)
ax2.set_title("B | Descarga axial alternativa",fontsize=16,pad=14)
info.text(0,1,"Meta geométrica da descarga lateral",fontsize=14,fontweight="bold",va="top",color="#243a4b")
info.text(0,.92,"D = diâmetro do rotor\nOD = diâmetro externo\nComprimento axial das janelas = 0,30D\nSoma das janelas = 85% do perímetro\nÁrea livre desejada da grade = 85%",fontsize=12,va="top",linespacing=1.65,color="#314a5c")
info.text(0,.63,r"$A_{livre,alvo}=\pi\,OD\,(0,30D)\,0,85^2$",fontsize=17,va="top",color="#146e83")
info.text(0,.55,r"$A_{rotor}=\pi D^2/4$",fontsize=17,va="top",color="#245f8c")
cells=[[k,f"{v['lateral_window_axial_length_mm']:g}",f"{v['target_free_outlet_to_rotor_area_ratio']:.3f}"] for k,v in MODULE_INFO.items()]
table=info.table(cellText=cells,colLabels=["Módulo","Banda (mm)","A livre / A rotor"],cellLoc="center",bbox=[0,.18,1,.30],colWidths=[.24,.31,.45])
table.auto_set_font_size(False);table.set_fontsize(11)
for (row,col),cell in table.get_celld().items():
    cell.set_edgecolor("#d5dfe6");cell.set_facecolor("#e6eef3" if row==0 else "white")
    if row==0:cell.set_text_props(fontweight="bold",fontsize=10)
info.text(0,.11,"Área na superfície externa do cilindro.\nMeta sujeita ao gargalo interno, grade, suportes,\ncurvatura e perdas. Não garante vazão ou Cp.",fontsize=11,va="top",linespacing=1.4,color="#6b5262")
# Functional path and separate electrical enclosure: intentionally not dimensional.
fig.text(.04,.23,"Percurso funcional",fontsize=14,fontweight="bold",color="#243a4b")
fig.text(.04,.198,"Entrada protegida  →  rotor / gerador  →  plenum  →  janelas laterais abertas ao exterior",fontsize=13,color="#314a5c")
box=fig.add_axes([.04,.075,.40,.085]);box.axis("off")
box.add_patch(Rectangle((0,0),1,1,fc="#f1ebf7",ec="#806497",lw=1.3))
box.text(.5,.5,"Eletrônica separada do fluxo principal\nRetificação, conversão e proteção em compartimento próprio",ha="center",va="center",fontsize=11.5,color="#604775")
fig.text(.48,.118,"Ligação elétrica ao gerador: cabos/passagem a projetar.\nO alojamento elétrico não é incluído no diâmetro externo do pod.",fontsize=11.5,color="#604775",linespacing=1.5)
fig.text(.04,.036,"CAD: quatro janelas de 76,5° cada; setores sólidos de 13,5° entre janelas. Grade e proteção frontal apenas reservadas, sem detalhamento.",fontsize=10.5,color="#526371")
fig.text(.04,.012,"Os canais são conexões conceituais. Não há validação aerodinâmica, estrutural, de retenção de fragmentos, gelo, manutenção ou fabricabilidade.",fontsize=10.5,color="#6b5262")
for ext in ("svg","png"):fig.savefig(OUT/f"pod_corte.{ext}",dpi=180,bbox_inches="tight",facecolor=fig.get_facecolor())
plt.close(fig)
print(json.dumps({"layouts":{k:{"count":v["module_count"],"min_gap_mm":v["minimum_edge_gap_mm"],"passes":v["passes"]} for k,v in CHECKS["layouts"].items()},"all_checks_pass":CHECKS["all_checks_pass"]},ensure_ascii=False,indent=2))
