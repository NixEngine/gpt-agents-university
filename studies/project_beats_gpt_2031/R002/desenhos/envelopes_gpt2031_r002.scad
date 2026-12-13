/*
 Project Beats GPT 2031 — R002 — ENVELOPES CONCEITUAIS, unidades: mm.
 Sem pás, grade projetada, materiais, tolerâncias ou promessa de fabricação.
 x lateral; +y anterior; z vertical. Vento incidente em -y.
 Centro torácico z=1350; face anterior y=125; altura referência 1800.
 Escolha layout abaixo, ou scene="pod" para inspecionar um cartucho.
 As áreas de descarga são metas geométricas, não previsões de vazão/Cp.
*/

scene = "layout";            // "layout" ou "pod"
layout = "H6";               // T1_240,T2_180,T4_120,T9_80,T1_360,H6,D6,H9
pod_type = "M240";
outlet_mode = "lateral";     // "lateral" ou "axial"
show_body = true;
show_reference_disks = true;
show_flow_volume = false;
cutaway = false;              // corta metade local do cartucho para inspeção
display_wall_mm = 2;          // apenas visualização: NÃO é espessura projetada
$fn = 128;

names = ["M80","M120","M180","M240","M360"];
dimensions = [[80,110,65],[120,160,85],[180,230,115],[240,300,145],[360,440,185]];
palette = [[.74,.48,.09],[.07,.51,.43],[.15,.45,.69],[.47,.33,.68],[.71,.27,.40]];
function index_of(name) = search([name], names)[0];
function dims(name) = dimensions[index_of(name)];
// Entries: [type, x, z, location]; mount plane y=125 for all reference pods.
function torso_pair() = [["M180",-125,1350,"torax"],["M180",125,1350,"torax"]];
function limb_four(name) = [[name,-390,1385,"braco"],[name,390,1385,"braco"],
                           [name,-135,865,"coxa"],[name,135,865,"coxa"]];
function arrangement(name) =
    name=="T1_240" ? [["M240",0,1350,"torax"]] :
    name=="T2_180" ? torso_pair() :
    name=="T4_120" ? [for(z=[1260,1440], x=[-90,90]) ["M120",x,z,"torax"]] :
    name=="T9_80" ? [for(z=[1225,1350,1475], x=[-125,0,125]) ["M80",x,z,"torax"]] :
    name=="T1_360" ? [["M360",0,1350,"torax"]] :
    name=="H6" ? concat(torso_pair(),limb_four("M80")) :
    name=="D6" ? concat(torso_pair(),limb_four("M120")) :
    name=="H9" ? concat([["M360",0,1350,"torax"]],
                        [["M80",-390,1385,"braco"],["M80",390,1385,"braco"],
                         ["M80",-455,1170,"braco"],["M80",455,1170,"braco"]],
                        [for(x=[-135,135],z=[790,940]) ["M80",x,z,"coxa"]]) : [];

module sector(radius, angle) {
    polygon(concat([[0,0]], [for(a=[-angle/2:angle/60:angle/2]) [radius*cos(a),radius*sin(a)]]));
}

module pod_shell(d,od,h,mode) {
    w=display_wall_mm;
    rotor_z=.78*h;
    outlet_length=.30*d;
    assert(w>0 && w<od/2,"Espessura de visualização inválida");
    assert(w+outlet_length<rotor_z,"Banda de saída invade o plano de rotor");
    difference() {
        cylinder(h=h,d=od);
        // Plenum conectado ao orifício de entrada. Degrau é só conexão de envelopes.
        translate([0,0,mode=="lateral"?w:-1])
            cylinder(h=rotor_z-(mode=="lateral"?w:-1)+.02,d=od-2*w);
        translate([0,0,rotor_z-.01]) cylinder(h=h-rotor_z+1,d=d);
        if(mode=="lateral")
            for(a=[0:90:270])
                translate([0,0,w]) rotate([0,0,a])
                    linear_extrude(height=outlet_length)
                        sector(od,76.5);
        if(cutaway) translate([-od,-od,-1]) cube([2*od,od,h+2]);
    }
}

module pod(name,mode="lateral") {
    v=dims(name); d=v[0];od=v[1];h=v[2];
    assert(mode=="lateral" || mode=="axial","Modo de descarga desconhecido");
    color(palette[index_of(name)]) pod_shell(d,od,h,mode);
    // Referências translúcidas: não integram a geometria exportada para STL.
    if(show_reference_disks) {
        %color([.15,.45,.70,.25]) translate([0,0,.78*h]) cylinder(h=.6,d=d);
        %color([.6,.4,.7,.30]) translate([0,0,.78*h-.20*h]) cylinder(h=.20*h,d=.17*d);
        // Reserva para proteção de entrada; não é uma grade desenhada.
        %color([.65,.70,.75,.20]) translate([0,0,h-5]) cylinder(h=5,d=d);
    }
    if(show_flow_volume) {
        %color([.1,.65,.8,.15]) translate([0,0,display_wall_mm])
            cylinder(h=.78*h-display_wall_mm,d=od-2*display_wall_mm);
    }
    echo(pod_name=name, rotor_D_mm=d, outer_D_mm=od, depth_mm=h,
         target_free_lateral_area_ratio=4*od*.30*.85*.85/d);
}

module body_segment(a,b,r) {hull(){translate(a)sphere(r=r);translate(b)sphere(r=r);}}
module reference_body() {
    // Corpo fantasma; sem validação de anatomia, resistência ou colisões articulares.
    %color([.7,.76,.81,.28]) union() {
        translate([-250,-125,1100])cube([500,250,500]);
        translate([-195,-115,960])cube([390,230,140]);
        translate([0,0,1700])sphere(r=100);
        translate([-65,-70,1575])cube([130,140,70]);
        for(s=[-1,1]) {
            body_segment([s*255,0,1510],[s*390,0,1385],65);
            body_segment([s*390,0,1385],[s*455,0,1170],65);
            body_segment([s*455,0,1170],[s*500,0,1000],55);
            body_segment([s*135,0,1000],[s*150,0,600],80);
            body_segment([s*150,0,600],[s*160,0,125],70);
            translate([s*160-65,-100,0])cube([130,200,95]);
        }
    }
}

assert(len(arrangement(layout))>0 || scene=="pod","Arranjo desconhecido");
if(scene=="pod") pod(pod_type,outlet_mode);
else {
    assert(outlet_mode=="lateral", "Para a pose junto ao corpo, use descarga lateral. Saída axial precisa suporte posterior livre; inspecione em scene=pod.");
    if(show_body) reference_body();
    for(p=arrangement(layout))
        translate([p[1],125,p[2]]) rotate([-90,0,0]) pod(p[0],outlet_mode);
}

// Este CAD NÃO inclui cascadeamento. A prancha cascata_serie é uma hipótese
// funcional separada, a desenvolver em W002, com plenums ainda não dimensionados.
