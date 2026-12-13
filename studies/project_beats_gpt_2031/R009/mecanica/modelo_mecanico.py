#!/usr/bin/env python3
"""R009: prescribed supported-limb inverse dynamics, not free walking simulation."""
from pathlib import Path
import csv,json,hashlib,itertools
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
G=9.80665
CFG={'gravity_m_s2':G,'empty_body_kg':40,'torso_kg':18,'pelvis_kg':6,'thigh_each_kg':4.5,'shank_each_kg':2,'upperarm_effective_each_kg':1.5,'hip_height_m':.90,'shoulder_height_m':1.42,'thigh_length_m':.42,'shank_length_m':.42,'upperarm_length_m':.30,'central_compute_height_m':1.30,'support_half_length_m':.12,'support_half_width_m':.17,'hip_amplitude_rad':.35,'knee_mean_rad':-.35,'knee_amplitude_rad':.30,'knee_phase_rad':.60,'drive_efficiency':.85,'regeneration_fractions':[0,.4,.7],'pack_specific_energy_Wh_kg':[150,200,250],'compute_mass_scales':[.5,1,1.5],'calf_module_from_knee_m':[.10,.22,.34],'biceps_module_from_shoulder_m':[.08,.15,.23],'cadence_steps_min':[60,90,120,150],'postures':{'FREE':{'arm_mean_rad':0,'arm_amplitude_rad':.35,'lateral_arm_m':.25},'TUCKED':{'arm_mean_rad':.2,'arm_amplitude_rad':.05,'lateral_arm_m':.19}},'compute_splits_kg':{'SYMMETRIC':[.9,.9],'ASYMMETRIC':[1.2,.6]},'variants':{'BASE_CALVES':{'nominal_Wh':1000,'calf_reserve_Wh':200,'biceps_reserve_Wh':0,'compute_location':'central'},'BICEPS_REPLACE':{'nominal_Wh':1000,'calf_reserve_Wh':0,'biceps_reserve_Wh':200,'compute_location':'biceps'},'BICEPS_ADD':{'nominal_Wh':1200,'calf_reserve_Wh':200,'biceps_reserve_Wh':200,'compute_location':'biceps'}},'samples_per_cycle':801,'limitations':['Prescribed fixed-base limb motion; no foot contacts, impact, forward progression, torso oscillation or contact-force solution','No demonstrated stable gait, fall risk, real total motor/thermal/LLM power or measured hardware','Uniform rod intrinsic inertia for nominal empty segments, point-mass battery/compute payloads','Static support margin is a geometric quasi-static bound under zero angular-momentum-rate approximation','200 Wh/kg is a pack-level hypothetical value, not a cell or selected product specification','Replacing calves means relocating emergency modules, preserving the physical shank structure']}

def point(q1,q2,d1,d2,dd1,dd2,L,r,m,basez):
    q=q1+q2;d=d1+d2;dd=dd1+dd2
    x=L*np.sin(q1)+r*np.sin(q);z=basez-L*np.cos(q1)-r*np.cos(q)
    vx=L*np.cos(q1)*d1+r*np.cos(q)*d;vz=L*np.sin(q1)*d1+r*np.sin(q)*d
    ax=L*(np.cos(q1)*dd1-np.sin(q1)*d1*d1)+r*(np.cos(q)*dd-np.sin(q)*d*d)
    az=L*(np.sin(q1)*dd1+np.cos(q1)*d1*d1)+r*(np.sin(q)*dd+np.cos(q)*d*d)
    fx=m*ax;fz=m*(az+G)
    j1x=L*np.cos(q1)+r*np.cos(q);j1z=L*np.sin(q1)+r*np.sin(q)
    j2x=r*np.cos(q);j2z=r*np.sin(q)
    return j1x*fx+j1z*fz,j2x*fx+j2z*fz,x,z,.5*m*(vx*vx+vz*vz)+m*G*z

def run(variant,posture,split,density,scale,rc,rb,cadence,n=801,trace=False):
    conf=CFG['variants'][variant];pa=CFG['postures'][posture];T=120/cadence;w=2*np.pi/T;t=np.linspace(0,T,n)
    comp=np.array(CFG['compute_splits_kg'][split])*scale; mb_calf=conf['calf_reserve_Wh']/2/density;mb_arm=conf['biceps_reserve_Wh']/2/density
    mass=40+(conf['nominal_Wh']/density)+comp.sum()
    joint=[];Es=np.zeros(n);comx=np.zeros(n);comz=np.full(n,18*1.23+6*.90+80/density*.90+20/density*1.30);comy=np.zeros(n)
    if variant=='BASE_CALVES':comz+=comp.sum()*1.30
    base_fixed_energy=G*(18*1.23+6*.90+80/density*.90+20/density*1.30)+(G*comp.sum()*1.30 if variant=='BASE_CALVES' else 0)
    Es+=base_fixed_energy
    static_x=0.;static_y=0.;static_z=18*1.23+6*.90+80/density*.90+20/density*1.30+(comp.sum()*1.30 if variant=='BASE_CALVES' else 0)
    Ihip_payload=0.;Ishoulder_payload=0.
    for side in range(2):
        ph=w*t+side*np.pi;sign=-1 if side==0 else 1
        qh=.35*np.sin(ph);dh=.35*w*np.cos(ph);ddh=-.35*w*w*np.sin(ph)
        qk=-.35+.30*np.sin(ph+.60);dk=.30*w*np.cos(ph+.60);ddk=-.30*w*w*np.sin(ph+.60)
        qa=pa['arm_mean_rad']-pa['arm_amplitude_rad']*np.sin(ph);da=-pa['arm_amplitude_rad']*w*np.cos(ph);dda=pa['arm_amplitude_rad']*w*w*np.sin(ph)
        zh=np.zeros(n);th=np.zeros(n);tk=np.zeros(n);ta=np.zeros(n)
        # Empty thigh and common principal battery: both at segment midpoint.
        for m,r in [(4.5,.21),(350/density,.21)]:
            a,b,x,z,E=point(qh,zh,dh,zh,ddh,zh,0,r,m,.90);th+=a;comx+=m*x;comz+=m*z;comy+=m*sign*.10;Es+=E;static_z+=m*(.90-r);static_y+=m*sign*.10
        # Empty shank and calf emergency payload, separate positions.
        for m,r in [(2,.21),(mb_calf,rc)]:
            a,b,x,z,E=point(qh,qk,dh,dk,ddh,ddk,.42,r,m,.90);th+=a;tk+=b;comx+=m*x;comz+=m*z;comy+=m*sign*.10;Es+=E;static_z+=m*(.90-.42-r);static_y+=m*sign*.10
        I1=4.5*.42**2/12;I2=2*.42**2/12
        th+=I1*ddh+I2*(ddh+ddk);tk+=I2*(ddh+ddk);Es+=.5*I1*dh**2+.5*I2*(dh+dk)**2
        arm_payload=(comp[side] if variant!='BASE_CALVES' else 0)+mb_arm
        for m,r in [(1.5,.15),(arm_payload,rb)]:
            a,b,x,z,E=point(qa,zh,da,zh,dda,zh,0,r,m,1.42);ta+=a;comx+=m*x;comz+=m*z;comy+=m*sign*pa['lateral_arm_m'];Es+=E
            static_x+=m*r*np.sin(pa['arm_mean_rad']);static_z+=m*(1.42-r*np.cos(pa['arm_mean_rad']));static_y+=m*sign*pa['lateral_arm_m']
        Ia=1.5*.30**2/12;ta+=Ia*dda;Es+=.5*Ia*da**2
        joint.extend([(f'hip_{side}',th,dh),(f'knee_{side}',tk,dk),(f'shoulder_{side}',ta,da)])
        Ihip_payload+=mb_calf*(.42+rc)**2
        Ishoulder_payload+=arm_payload*rb**2
    powers=np.array([tau*dq for _,tau,dq in joint]);wp=np.trapezoid(np.maximum(powers,0).sum(axis=0),t);wn=np.trapezoid(np.maximum(-powers,0).sum(axis=0),t)
    net=np.trapezoid(powers.sum(axis=0),t); closure=float(net-(Es[-1]-Es[0]))
    cx=static_x/mass;cy=static_y/mass;cz=static_z/mass;mx=.12-abs(cx);my=.17-abs(cy)
    out={'variant':variant,'posture':posture,'mass_split':split,'pack_Wh_kg':density,'compute_mass_scale':scale,'calf_r_m':rc,'biceps_r_m':rb,'cadence_steps_min':cadence,'cycle_s':T,'total_nominal_Wh':conf['nominal_Wh'],'total_mass_kg':mass,'compute_total_kg':comp.sum(),'calf_battery_total_kg':2*mb_calf,'biceps_battery_total_kg':2*mb_arm,'static_com_x_m':cx,'static_com_y_m':cy,'static_com_z_m':cz,'support_margin_x_m':mx,'support_margin_y_m':my,'quasistatic_ax_bound_m_s2':G*mx/cz,'quasistatic_ay_bound_m_s2':G*my/cz,'calf_payload_hip_inertia_kg_m2':Ihip_payload,'biceps_payload_shoulder_inertia_kg_m2':Ishoulder_payload,'work_positive_J_cycle':wp,'work_negative_abs_J_cycle':wn,'signed_work_J_cycle':net,'energy_identity_residual_J':closure,'peak_hip_torque_Nm':max(float(abs(v).max()) for name,v,_ in joint if name.startswith('hip')),'peak_knee_torque_Nm':max(float(abs(v).max()) for name,v,_ in joint if name.startswith('knee')),'peak_shoulder_torque_Nm':max(float(abs(v).max()) for name,v,_ in joint if name.startswith('shoulder')),'static_support_inside':mx>0 and my>0,'dynamic_com_z_min_m':float(comz.min()/mass),'dynamic_com_z_max_m':float(comz.max()/mass)}
    for regen in CFG['regeneration_fractions']:
        tag=str(int(regen*100));out[f'shaft_bus_energy_regen{tag}_Wh_cycle']=(wp/.85-regen*wn)/3600;out[f'shaft_bus_mean_regen{tag}_W']=(wp/.85-regen*wn)/T
    raw=[]
    if trace:
        for i,ti in enumerate(t):
            row={k:out[k] for k in ['variant','posture','mass_split','pack_Wh_kg','compute_mass_scale','calf_r_m','biceps_r_m','cadence_steps_min']};row.update(time_s=ti,com_x_m=comx[i]/mass,com_y_m=comy[i]/mass,com_z_m=comz[i]/mass,energy_J=Es[i],shaft_power_total_W=powers[:,i].sum())
            for name,tau,dq in joint:row[name+'_torque_Nm']=tau[i];row[name+'_velocity_rad_s']=dq[i];row[name+'_power_W']=tau[i]*dq[i]
            raw.append(row)
    out={k:(v.item() if isinstance(v,np.generic) else v) for k,v in out.items()}
    return out,raw

def save_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    (ROOT/'configuracao.json').write_text(json.dumps(CFG,indent=2,ensure_ascii=False)+'\n')
    rows=[]
    for v,p,s,d,k,rc,rb,c in itertools.product(CFG['variants'],CFG['postures'],CFG['compute_splits_kg'],CFG['pack_specific_energy_Wh_kg'],CFG['compute_mass_scales'],CFG['calf_module_from_knee_m'],CFG['biceps_module_from_shoulder_m'],CFG['cadence_steps_min']):
        row,_=run(v,p,s,d,k,rc,rb,c);rows.append(row)
    save_csv(ROOT/'varredura_completa.csv',rows)
    nom=[];raw=[]
    for v,p,s in itertools.product(CFG['variants'],CFG['postures'],CFG['compute_splits_kg']):
        row,tr=run(v,p,s,200,1,.22,.15,90,trace=True);nom.append(row);raw+=tr
    save_csv(ROOT/'nominais.csv',nom);save_csv(ROOT/'trajetorias_nominais_completas.csv',raw)
    # Checks on exact physical invariants and periodic energy closure.
    checks=[]
    for r in nom:
        high,_=run(r['variant'],r['posture'],r['mass_split'],200,1,.22,.15,90,n=1601)
        checks.append({'variant':r['variant'],'posture':r['posture'],'split':r['mass_split'],'mass_matches_energy_budget':abs(r['total_mass_kg']-(40+r['total_nominal_Wh']/200+1.8))<1e-10,'energy_closure_abs_J':abs(r['energy_identity_residual_J']),'work_positive_resolution_relative_error':abs(high['work_positive_J_cycle']-r['work_positive_J_cycle'])/high['work_positive_J_cycle']})
    assert all(x['mass_matches_energy_budget'] and x['energy_closure_abs_J']<1e-9 and x['work_positive_resolution_relative_error']<2e-4 for x in checks)
    # Closed-form single pendulum torque independent expression equals Jacobian force.
    t=np.linspace(0,1,100);q=.3*np.sin(2*np.pi*t);dq=.3*2*np.pi*np.cos(2*np.pi*t);ddq=-.3*(2*np.pi)**2*np.sin(2*np.pi*t);z=np.zeros(100)
    calc,*_=point(q,z,dq,z,ddq,z,0,.2,.8,1.4);truth=.8*.2**2*ddq+.8*G*.2*np.sin(q);err=float(abs(calc-truth).max());assert err<1e-12
    check={'nominal_resolution_checks':checks,'single_pendulum_torque_max_error_Nm':err,'all_pass':True,'scope':'Arithmetic/physical identities and quadrature resolution; no gait stability or hardware verification'}
    (ROOT/'verificacao.json').write_text(json.dumps(check,indent=2)+'\n')
    (ROOT/'resumo.json').write_text(json.dumps({'cases':len(rows),'nominal_cases':len(nom),'raw_nominal_rows':len(raw),'nominal_results':nom,'max_periodic_energy_identity_residual_J':max(abs(r['energy_identity_residual_J']) for r in rows),'limitations':CFG['limitations']},indent=2,ensure_ascii=False)+'\n')
    fig,axs=plt.subplots(1,3,figsize=(14,4.5));names=['BASE_CALVES','BICEPS_REPLACE','BICEPS_ADD'];colors=['#426b91','#c67738','#479a86']
    for ax,key,label in zip(axs,['static_com_z_m','peak_shoulder_torque_Nm','shaft_bus_mean_regen40_W'],['Altura do centro de massa (m)','Torque pico ombro (Nm)','Potência de eixos estimada (W)']):
        for j,post in enumerate(['FREE','TUCKED']):
            vals=[next(r[key] for r in nom if r['variant']==v and r['posture']==post and r['mass_split']=='ASYMMETRIC') for v in names]
            ax.bar(np.arange(3)+(j-.5)*.35,vals,width=.35,color=colors,alpha=1 if j==0 else .45,label='Soltos' if j==0 else 'Recolhidos',hatch=None if j==0 else '//')
        ax.set_xticks(range(3),['Referência','Substituição','Adição']);ax.set_ylabel(label);ax.grid(axis='y',alpha=.2);ax.legend()
    fig.suptitle('R009 — Cinemática prescrita; não é marcha livre validada\n1,8 kg computação; 200 Wh/kg; 90 passos/min; regeneração 40%');fig.tight_layout();fig.savefig(ROOT/'comparacao_nominal.png',dpi=180);fig.savefig(ROOT/'comparacao_nominal.svg');plt.close(fig)
    print(json.dumps({'cases':len(rows),'nominal_rows':len(raw),'residual_max':max(abs(r['energy_identity_residual_J']) for r in rows),'reference_nominal':nom[1],'sub_nominal':nom[5],'add_nominal':nom[9]},indent=2))
if __name__=='__main__':main()
