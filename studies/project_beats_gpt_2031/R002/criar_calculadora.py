#!/usr/bin/env python3
"""Gera calculadora local dos arranjos PARALELOS W001; nao resolve a cascata W002."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
cfg = json.loads((ROOT / 'modelo/configuracao.json').read_text())
js = 'const CFG = ' + json.dumps(cfg, ensure_ascii=False) + ';\n' + r'''
function calc(counts, wind, rho, k, yaw, scenario) {
  const ref=CFG.reference, perf=CFG.performance_scenarios[scenario];
  let A=0, outer=0, aux=0, cap=0, n=0;
  for(const [key,count] of Object.entries(counts)){
    const m=CFG.modules[key], a=Math.PI*(m.rotor_diameter_mm/1000)**2/4;
    A+=count*a; outer+=count*Math.PI*(m.outer_diameter_mm/1000)**2/4;
    aux+=count*m.control_budget_W;n+=count;
    cap+=count*.5*ref.air_density_kg_m3*a*(ref.local_velocity_factor*ref.electrical_cap_reference_incident_speed_m_s)**3*CFG.performance_scenarios.base.Cp*CFG.performance_scenarios.base.electromechanical_efficiency;
  }
  if(!n) return {A:0,outer:0,aux:0,cap:0,n:0,gross:0,net:0,force:0,potential:0,state:'Sem modulos'};
  aux+=ref.supervisor_budget_W;
  let normal=Math.max(0,wind*Math.cos(yaw*Math.PI/180));if(normal<1e-10)normal=0;
  const vn=k*normal;
  const potential=.5*rho*A*vn**3*perf.Cp*perf.electromechanical_efficiency;
  const active=wind>=ref.cut_in_relative_speed_m_s&&wind<ref.cut_out_relative_speed_m_s&&vn>0;
  const gross=active?Math.min(potential,cap):0;
  const force=.5*rho*vn**2*(ref.rotor_thrust_coefficient_reference*A+ref.annulus_drag_coefficient_reference*(outer-A));
  return {A,outer,aux,cap,n,gross,net:gross-aux,force,potential,state:!active?'Geracao desativada':potential>cap?'Geracao limitada':'Geracao'};
}
if(typeof module!=='undefined') module.exports={calc,CFG};
if(typeof document!=='undefined'){
  const $=id=>document.getElementById(id);
  const fmt=(v,d=2)=>v.toLocaleString('pt-BR',{minimumFractionDigits:d,maximumFractionDigits:d});
  const layout=$('layout');
  for(const key of Object.keys(CFG.layouts))layout.add(new Option(key+' · '+Object.entries(CFG.layouts[key]).map(([m,n])=>n+'×'+m).join(' + '),key));
  layout.add(new Option('Composicao personalizada','custom'));layout.value='T2_180';
  for(const [key,m] of Object.entries(CFG.modules)){
    const row=document.createElement('label');row.innerHTML=`<span>${key}<small>Rotor ${m.rotor_diameter_mm} mm · externo ${m.outer_diameter_mm} mm</small></span><input id="n_${key}" type="number" min="0" max="30" step="1" value="0">`;
    $('counts').appendChild(row);
    $('n_'+key).addEventListener('input',()=>{layout.value='custom';render();});
  }
  function useLayout(){if(layout.value!=='custom')for(const key of Object.keys(CFG.modules))$('n_'+key).value=CFG.layouts[layout.value][key]||0;render();}
  function counts(){const r={};for(const key of Object.keys(CFG.modules)){const n=Math.max(0,Math.min(30,Math.floor(Number($('n_'+key).value)||0)));if(n)r[key]=n;}return r;}
  function inputs(){return {wind:Number($('wind').value),rho:Number($('rho').value),k:Number($('local').value),yaw:Number($('yaw').value),scenario:$('scenario').value};}
  function result(c,p,v=p.wind){return calc(c,v,p.rho,p.k,p.yaw,p.scenario);}
  function lineplot(c,p){
    const data=Array.from({length:61},(_,i)=>({v:i/2,p:result(c,p,i/2).net}));
    const W=800,H=290,L=65,R=22,T=20,B=50;
    const mn=Math.min(-.2,...data.map(x=>x.p))*1.15,mx=Math.max(1,...data.map(x=>x.p))*1.15;
    const X=x=>L+x/30*(W-L-R),Y=y=>T+(mx-y)/(mx-mn)*(H-T-B);
    let svg=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Potencia liquida hipotetica por velocidade do vento">`;
    for(let i=0;i<5;i++){let y=mn+(mx-mn)*i/4;svg+=`<line x1="${L}" x2="${W-R}" y1="${Y(y)}" y2="${Y(y)}" stroke="#dbe5e8"/><text x="${L-10}" y="${Y(y)+4}" text-anchor="end">${fmt(y,1)}</text>`;}
    for(let v=0;v<=30;v+=5)svg+=`<text x="${X(v)}" y="${H-25}" text-anchor="middle">${v}</text>`;
    svg+=`<line x1="${L}" x2="${W-R}" y1="${Y(0)}" y2="${Y(0)}" stroke="#71858d" stroke-dasharray="4 3"/>`;
    svg+=`<polyline fill="none" stroke="#117c80" stroke-width="3" points="${data.map(x=>X(x.v)+','+Y(x.p)).join(' ')}"/>`;
    const sel=result(c,p);svg+=`<circle cx="${X(p.wind)}" cy="${Y(sel.net)}" r="5" fill="#db792b"/>`;
    svg+=`<text x="${W/2}" y="${H-4}" text-anchor="middle">Vento incidente (m/s)</text><text x="15" y="20">W</text></svg>`;
    $('plot').innerHTML=svg;
  }
  function render(){
    const c=counts(),p=inputs(),r=result(c,p);
    $('windValue').textContent=fmt(p.wind,1)+' m/s · '+fmt(p.wind*3.6,1)+' km/h';
    $('net').textContent=fmt(r.net)+' W';$('net').className=r.net<0?'negative':'';
    $('gross').textContent=fmt(r.gross)+' W';$('aux').textContent=fmt(r.aux)+' W';$('area').textContent=fmt(r.A,4)+' m²';
    $('force').textContent=fmt(r.force)+' N';$('num').textContent=r.n;
    $('status').textContent=r.state;
    $('geometry').textContent=layout.value==='custom'?'A composicao personalizada altera a contabilidade. Seu encaixe corporal e a exposicao ao vento ainda precisam ser verificados.':'O desenho do arranjo usa uma pose frontal fixa; os movimentos das articulacoes ainda precisam ser avaliados.';
    let html='';for(const [key,co] of Object.entries(CFG.layouts)){const a=result(co,p);html+=`<tr><td>${key}</td><td>${a.n}</td><td>${fmt(a.A,4)}</td><td>${fmt(a.gross)}</td><td>${fmt(a.aux)}</td><td><strong>${fmt(a.net)}</strong></td></tr>`;}$('comparison').innerHTML=html;
    lineplot(c,p);
  }
  layout.addEventListener('change',useLayout);for(const id of ['wind','rho','local','yaw','scenario'])$(id).addEventListener('input',render);
  $('export').addEventListener('click',()=>{
    const c=counts(),p=inputs();let lines=['wind_m_s,gross_W,aux_W,net_W,rotor_area_m2,normal_force_reference_N'];
    for(let i=0;i<=60;i++){const v=i/2,r=result(c,p,v);lines.push([v,r.gross,r.aux,r.net,r.A,r.force].join(','));}
    const u=URL.createObjectURL(new Blob([lines.join('\n')+'\n'],{type:'text/csv'}));const a=document.createElement('a');a.href=u;a.download='GPT2031_curva_hipotetica.csv';a.click();URL.revokeObjectURL(u);
  });useLayout();
}
'''
(ROOT/'calculadora_w001.js').write_text(js)
html='''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GPT.2031 · Captação eólica modular</title>
<style>
:root{color-scheme:light;--ink:#173442;--teal:#117c80;--muted:#607783}*{box-sizing:border-box}body{margin:0;background:#eef3f4;color:var(--ink);font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}header{background:#173442;color:white;padding:36px max(22px,calc((100vw - 1150px)/2));border-bottom:6px solid #db792b}header p{max-width:880px;color:#d8e9ed}.tag{font-weight:700;letter-spacing:.15em;color:#84d6cf;font-size:12px}h1{font-size:clamp(27px,4vw,42px);line-height:1.15;margin:12px 0}h2{font-size:21px;margin:0 0 16px}main{max-width:1200px;margin:26px auto;padding:0 20px}.grid{display:grid;grid-template-columns:330px 1fr;gap:22px}.card{background:white;border-radius:14px;padding:24px;box-shadow:0 3px 18px #1734420b;margin-bottom:22px}label{display:block;margin:15px 0}select,input[type=number]{padding:9px;border:1px solid #afc5cb;border-radius:7px;background:white;color:var(--ink);font:inherit}select{width:100%}input[type=range]{width:100%;accent-color:var(--teal)}small,.note{font-size:13px;color:var(--muted)}#counts label{display:flex;align-items:center;justify-content:space-between}#counts small{display:block}#counts input{width:70px} .metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.metric{border-left:3px solid #8dd4cf;padding-left:12px}.metric span{display:block;color:var(--muted);font-size:13px}.metric strong{font-size:24px}#net{font-size:43px;color:var(--teal)}#net.negative{color:#9e4634}.lead{display:flex;justify-content:space-between;gap:20px;align-items:center;margin-bottom:24px} .badge{padding:5px 10px;border-radius:20px;background:#e0f1ef;font-size:12px}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:right;padding:9px 6px;border-bottom:1px solid #e1e9ec}th:first-child,td:first-child{text-align:left}th{color:var(--muted)}.overflow{overflow:auto}svg{width:100%;height:auto;font-family:inherit;font-size:13px;fill:var(--muted)}button{background:var(--teal);color:white;border:0;border-radius:8px;padding:10px 16px;font:inherit;cursor:pointer}.notice{border-left:4px solid #db792b;background:#fff7ec;padding:12px 15px}footer{padding:20px 0 40px;font-size:13px;color:var(--muted)}a{color:#0c6d75}@media(max-width:850px){.grid{grid-template-columns:1fr}.metrics{grid-template-columns:repeat(2,1fr)}header{padding:25px 22px}.card{padding:20px}}
</style><header><div class="tag">PROJECT BEATS GPT 2031 · R002 / W001</div><h1>Captação eólica modular</h1><p>Compare tamanhos, quantidades e exposição ao vento. Os resultados são cenários de pré-dimensionamento com parâmetros hipotéticos.</p></header><main><div class="grid"><aside><section class="card"><h2>Configuração</h2><label>Arranjo<select id="layout"></select></label><div id="counts"></div><p id="geometry" class="note"></p></section><section class="card"><h2>Condições do cálculo</h2><label>Vento incidente<strong id="windValue" style="display:block"></strong><input id="wind" type="range" min="0" max="30" step=".5" value="10"></label><label>Desempenho hipotético<select id="scenario"><option value="baixo">Baixo · Cp 0,10 / eficiência 60%</option><option value="base" selected>Base · Cp 0,20 / eficiência 70%</option><option value="alto">Alto · Cp 0,30 / eficiência 80%</option></select></label><label>Densidade do ar<select id="rho"><option>0.95</option><option selected>1.225</option><option>1.4</option></select><small>kg/m³</small></label><label>Fração da velocidade no local do rotor<select id="local"><option>0.65</option><option selected>0.85</option><option>1</option></select></label><label>Ângulo do vento em relação à frente<select id="yaw"><option>0</option><option>30</option><option>60</option><option>90</option><option>180</option></select><small>graus; projeção normal simplificada</small></label></section></aside><div><section class="card"><div class="lead"><div><span class="note">Potência elétrica líquida no barramento</span><div id="net"></div></div><span class="badge" id="status"></span></div><div class="metrics"><div class="metric"><span>Geração bruta</span><strong id="gross"></strong></div><div class="metric"><span>Consumo próprio previsto</span><strong id="aux"></strong></div><div class="metric"><span>Área total dos rotores</span><strong id="area"></strong></div><div class="metric"><span>Força frontal de referência</span><strong id="force"></strong></div><div class="metric"><span>Quantidade de módulos</span><strong id="num"></strong></div></div><p class="note">Corpo parado; entradas independentes, alinhadas e sem sobreposição. As forças não incluem o corpo inteiro ou as laterais dos dutos. Valores líquidos negativos indicam déficit para manter os controles previstos.</p></section><section class="card"><h2>Resposta ao vento</h2><div id="plot"></div><p class="note">Entrada em 3 m/s e corte em 25 m/s são hipóteses de controle. O patamar corresponde ao teto elétrico definido pelo caso base a 15 m/s. A limitação pressupõe controle da extração; não demonstra um mecanismo já construído.</p><button id="export">Baixar curva em CSV</button></section><section class="card"><h2>Oito arranjos sob a mesma condição</h2><div class="overflow"><table><thead><tr><th>Arranjo</th><th>N</th><th>Área m²</th><th>Bruta W</th><th>Própria W</th><th>Líquida W</th></tr></thead><tbody id="comparison"></tbody></table></div></section><section class="card notice"><strong>Esta calculadora trata dos módulos em paralelo.</strong><p>A cascata sequencial solicitada é estudada separadamente em W002, com vazão comum e orçamento de pressão. Somar as potências desta tela para turbinas uma atrás da outra não representa esse sistema.</p></section></div></div><footer><p>Elaboração: GPT, com colaboração e revisão por agentes da mesma família. Modelo reduzido; sem CFD, curva medida, massa validada ou previsão de autonomia. Os parâmetros e o código completos acompanham o relatório R002. A configuração não seleciona componentes comerciais.</p><p>Fundamentação: <a href="https://www.energy.gov/cmei/systems/windexchange/small-wind-guidebook">DOE — Small Wind Guidebook</a> · <a href="https://doi.org/10.1016/j.renene.2023.03.093">Bourhis et al. — Reynolds e microturbinas</a>.</p></footer></main><script>__JS__</script></html>'''
(ROOT/'Calculadora_Eolica_R002.html').write_text(html.replace('__JS__',js),encoding='utf-8')
print('Calculadora_Eolica_R002.html e calculadora_w001.js gerados')
