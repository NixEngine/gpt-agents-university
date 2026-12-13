const CFG = {"project": "Project Beats GPT 2031", "round": "R002", "study": "W001", "version": "0.1", "nature": "Hypothetical preliminary model; no device curve, CFD or physical validation", "reference": {"air_density_kg_m3": 1.225, "local_velocity_factor": 0.85, "performance_scenario": "base", "yaw_deg": 0, "supervisor_budget_W": 0.2, "cut_in_relative_speed_m_s": 3.0, "cut_out_relative_speed_m_s": 25.0, "electrical_cap_reference_incident_speed_m_s": 15.0, "rotor_thrust_coefficient_reference": 0.7, "annulus_drag_coefficient_reference": 1.0, "closed_face_drag_coefficient_reference": 1.2, "tip_speed_ratio_reference": 3.0, "dynamic_viscosity_reference_Pa_s": 1.8e-05}, "performance_scenarios": {"baixo": {"Cp": 0.1, "electromechanical_efficiency": 0.6}, "base": {"Cp": 0.2, "electromechanical_efficiency": 0.7}, "alto": {"Cp": 0.3, "electromechanical_efficiency": 0.8}}, "modules": {"M80": {"rotor_diameter_mm": 80, "outer_diameter_mm": 110, "depth_mm": 65, "control_budget_W": 0.03}, "M120": {"rotor_diameter_mm": 120, "outer_diameter_mm": 160, "depth_mm": 85, "control_budget_W": 0.05}, "M180": {"rotor_diameter_mm": 180, "outer_diameter_mm": 230, "depth_mm": 115, "control_budget_W": 0.08}, "M240": {"rotor_diameter_mm": 240, "outer_diameter_mm": 300, "depth_mm": 145, "control_budget_W": 0.12}, "M360": {"rotor_diameter_mm": 360, "outer_diameter_mm": 440, "depth_mm": 185, "control_budget_W": 0.2}}, "layouts": {"T1_240": {"M240": 1}, "T2_180": {"M180": 2}, "T4_120": {"M120": 4}, "T9_80": {"M80": 9}, "T1_360": {"M360": 1}, "H6": {"M180": 2, "M80": 4}, "D6": {"M180": 2, "M120": 4}, "H9": {"M360": 1, "M80": 8}}, "grid": {"incident_speeds_m_s": [0, 2, 3, 4, 6, 8, 10, 12, 15, 20, 25, 30], "air_densities_kg_m3": [0.95, 1.225, 1.4], "yaw_angles_deg": [0, 30, 60, 90, 180], "local_velocity_factors": [0.65, 0.85, 1.0], "performance_scenarios": ["baixo", "base", "alto"]}, "motion_appendix": {"external_wind_x_m_s": [0, 6, 10, 15], "body_velocity_x_m_s": [-5, -1.5, 0, 1.5, 5], "note": "+x is the reference incoming airflow direction. Negative body velocity moves against that flow. This is not a locomotion simulation."}};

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
