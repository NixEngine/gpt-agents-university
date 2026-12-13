#!/usr/bin/env python3
"""Synthetic role scheduling, conditional power/thermal accounting and learned ARX.
No LLM inference, device power measurement or physical robot is represented as run.
"""
import csv, json, math, random, statistics, time
from pathlib import Path
R=Path(__file__).resolve().parent
def save(name,rows):
    with (R/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def dump(name,obj): (R/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
MODES={'walk':{'period_b':.2,'work_b':14.,'period_c':.01,'work_c':.5,'aux':.6,'sensors_radio_network':3.,'body_w':100.},
       'explore':{'period_b':.1,'work_b':32.,'period_c':.01,'work_c':.9,'aux':.6,'sensors_radio_network':4.,'body_w':150.},
       'idle_alert':{'period_b':1.,'work_b':6.,'period_c':.1,'work_c':.03,'aux':.6,'sensors_radio_network':1.,'body_w':0.},
       'emergency':{'period_b':.5,'work_b':2.,'period_c':.1,'work_c':.03,'aux':.6,'sensors_radio_network':.5,'body_w':0.}}
PHASES=[(0.,3.,'walk'),(3.,6.,'explore'),(6.,8.,'idle_alert'),(8.,10.,'emergency')]
POLICIES=['SINGLE_FIFO','SINGLE_EDF','SPLIT_FIXED','SPLIT_DYNAMIC']
DT=.005; RATE=20.; SEED=2031009
config={'schema':'GPT2031.R009.dual.v2','date':'2026-12-13','dt_s':DT,'seconds':10,'synthetic_work_units_per_s_per_assumed_w':RATE,
 'seed':SEED,'power_bundles':{'brain_cerebellum':'assumed aggregate SoC, RAM and associated storage; no measured breakdown','aux':'0.6W protection/BMS aggregate: 0.3W supervisor/BMS per biceps; central 0.6W in reference','sensor_radio_network':'assumed sensors, radio and network aggregate','thermal_gaps':'main pack heating, transient cold-start and active cooling power not modeled'},'policies':POLICIES,'phases':PHASES,'mode_assumptions':MODES,'nominal_peak_brain_w':18.,'nominal_peak_cerebellum_w':7.,
 'all_watt_values_are_assumptions':True,'no_llm_inference':True,'no_hardware_power_measurement':True,
 'pack_wh':{'main_right':350,'main_left':350,'pelvic':80,'central_capsule':20,'calf_each':100,'biceps_each':100},
 'layouts':{'BASE_CALVES':1000,'BICEPS_REPLACE':1000,'BICEPS_ADD':1200},
 'reference_hardware_mass_kg':1.8,'reference_pack_density_wh_kg':200.,
 'reference_mass_assumptions_from_mechanics':'same 1.8 kg compute/aux hardware; symmetric 0.9/0.9 or asymmetric brainR1.2/cerebellumL0.6; ADD adds1kg battery',
 'energy_factors':{'soh':.8,'soc_window':.8,'availability':.7,'conversion':.9,'transition_wh':1.},
 'thermal':{'tmin_c':5.,'tmax_c':45.,'recovered_compute_fraction':.8,'central_UA':.12,'arm_UA_each':.06,'calf_UA_each':.03,'central_aux_UA':.01},
 'auxiliary_placement':{'reference':'0.6W central supervisor/BMS','biceps':'0.3W local supervisor/BMS in each surviving arm','right_arm':'brain + local supervisor + sensor/radio/network','left_arm':'cerebellum + local supervisor','central_capsule':'0.1W signaling/BMS/backup only; no inference'},
 'thermal_limits':'Stationary local-zone screen; no heat transfer between severed domains, no cold start/transients/cooling power; no chemistry-selected battery model.',
 'routine_reserves':'Emergency modules excluded from routine energy pool. Only main/pelvic780Wh used routinely. Emergency uses connected dedicated reserves.',
 'body_power':'100W walk/150W explore placeholders at nominal multiplier, NOT derived from biomechanics and NOT measured total gait demand.',
 'comparison_limits':'No SINGLE_EDF_DYNAMIC comparator. Routine body demand is equal across layouts; it does not incorporate extra locomotor cost of added mass.',
 'scheduler':'Time-driven synthetic work service; FIFO nonpreemptive baseline, EDF preemptive control, two independent lanes for split. Allocation updated every50ms for dynamic.'}
dump('configuracao_dual.json',config)

def mode_at(t): return next(m for a,b,m in PHASES if a<=t<b)
all_jobs=[];all_steps=[];summary=[];mode_power={}
for policy in POLICIES:
    jobs=[];next_release={'brain':0.,'cerebellum':0.};lastmode=None;current=None;pb,pc=6.,3.;counter=0
    for tick in range(round(10/DT)):
        t=tick*DT;m=mode_at(t);spec=MODES[m]
        if m!=lastmode:
            for j in jobs:
                if j['status']=='pending':j['status']='cancelled_mode_change';j['end_s']=t
            current=None;next_release={'brain':t,'cerebellum':t};lastmode=m
        for role,suffix in [('brain','b'),('cerebellum','c')]:
            if t+1e-10>=next_release[role]:
                counter+=1;period=spec['period_'+suffix];work=spec['work_'+suffix]
                jobs.append({'policy':policy,'id':counter,'mode':m,'role':role,'release_s':t,'deadline_s':t+period,'work_units':work,'remaining':work,'status':'pending','start_s':None,'end_s':None,'late':False})
                next_release[role]+=period
        if policy=='SPLIT_DYNAMIC' and tick%10==0:
            # Admission estimates current mode demand, and raises provision for observed backlog.
            demb=spec['work_b']/spec['period_b'];demc=spec['work_c']/spec['period_c']
            backlogb=sum(j['remaining'] for j in jobs if j['status']=='pending' and j['role']=='brain')
            backlogc=sum(j['remaining'] for j in jobs if j['status']=='pending' and j['role']=='cerebellum')
            pb=min(18.,max(1.5,1.15*demb/RATE,backlogb/(spec['period_b']*RATE)))
            pc=min(7.,max(.2,1.15*demc/RATE,backlogc/(spec['period_c']*RATE)))
        elif policy!='SPLIT_DYNAMIC':pb,pc=(25.,0.) if policy.startswith('SINGLE') else (18.,7.)
        # Preserve unused service within a tick. Otherwise quantization would
        # unfairly penalize one shared lane for short motor jobs.
        lanes=[(None,25.)] if policy.startswith('SINGLE') else [('brain',pb),('cerebellum',pc)]
        for role,power in lanes:
            capacity=power*RATE*DT;used=0.
            while capacity>1e-10:
                pending=[j for j in jobs if j['status']=='pending' and (role is None or j['role']==role)]
                if policy=='SINGLE_FIFO':
                    if current is None or current['status']!='pending':current=min(pending,key=lambda j:j['id'],default=None)
                    j=current
                else:j=min(pending,key=lambda j:(j['deadline_s'],j['id']),default=None)
                if j is None:break
                if j['start_s'] is None:j['start_s']=t+used/(power*RATE)
                supplied=min(j['remaining'],capacity);j['remaining']-=supplied;capacity-=supplied;used+=supplied
                if j['remaining']<1e-9:
                    j['status']='complete';j['end_s']=t+used/(power*RATE);j['late']=j['end_s']>j['deadline_s']+1e-9
        all_steps.append({'policy':policy,'tick':tick,'time_s':t,'mode':m,'brain_assumed_w':pb,'cerebellum_assumed_w':pc,'aux_assumed_w':spec['aux'],'sensor_radio_network_assumed_w':spec['sensors_radio_network'],'pending':sum(j['status']=='pending' for j in jobs),'exploration_enabled':m=='explore','policy_promotion_enabled':m=='explore'})
    for j in jobs:
        if j['status']=='pending':j['status']='pending_end';j['late']=10.>j['deadline_s']+1e-9
        j['latency_s']=None if j['end_s'] is None else j['end_s']-j['release_s']
    all_jobs.extend(jobs)
    for m in MODES:
        steps=[s for s in all_steps if s['policy']==policy and s['mode']==m]
        jp=[j for j in jobs if j['mode']==m]
        meanb=statistics.mean(s['brain_assumed_w'] for s in steps);meanc=statistics.mean(s['cerebellum_assumed_w'] for s in steps)
        mode_power[policy,m]=(meanb,meanc)
        summary.append({'policy':policy,'mode':m,'jobs_released':len(jp),'jobs_completed':sum(j['status']=='complete' for j in jp),'late_completed':sum(j['status']=='complete' and j['late'] for j in jp),'cerebellum_late_completed':sum(j['role']=='cerebellum' and j['status']=='complete' and j['late'] for j in jp),'cancelled':sum(j['status']=='cancelled_mode_change' for j in jp),'pending_end':sum(j['status']=='pending_end' for j in jp),'brain_assumed_w':meanb,'cerebellum_assumed_w':meanc,'computation_assumed_wh':sum((s['brain_assumed_w']+s['cerebellum_assumed_w'])*DT/3600 for s in steps)})
save('escalonamento_passos_completos.csv',all_steps);save('escalonamento_jobs_completos.csv',all_jobs);save('escalonamento_resumo.csv',summary)

def energy_and_zones(layout,fault,mode,pb,pc,ua_scale):
    arms=layout!='BASE_CALVES';calves=layout!='BICEPS_REPLACE';brain_alive=not(arms and fault=='LOSS_RIGHT_ARM')
    leftarm=fault!='LOSS_LEFT_ARM';rightarm=fault!='LOSS_RIGHT_ARM';leftleg=fault!='LOSS_LEFT_LEG'
    lone=fault=='BRAIN_MODULE_ONLY';central=not(lone and arms)
    if lone:
        routine=0.;reserve=100. if arms else 20.
    else:
        routine=350.+(350. if leftleg else 0.)+80.
        reserve=20.+(100.*(int(leftleg)+1) if calves else 0.)+(100.*(int(leftarm)+int(rightarm)) if arms else 0.)
    spec=MODES[mode];overhead=spec['aux']+spec['sensors_radio_network'];zones=[]
    if arms:
        if rightarm:zones.append(('brain_arm',pb+spec['sensors_radio_network']+spec['aux']/2,.06*ua_scale))
        if leftarm and not lone:zones.append(('cerebellum_arm',pc+spec['aux']/2,.06*ua_scale))
        if central:zones.append(('aux_capsule',.1,.01*ua_scale))
    else:zones.append(('central_compute',pb+pc+overhead,.12*ua_scale))
    if calves and not lone:
        zones.append(('calf_R',.05,.03*ua_scale))
        if leftleg:zones.append(('calf_L',.05,.03*ua_scale))
    # Loss of L cerebellar module removes dual motor coordination; inference in R can remain if its own dependencies survive.
    motion_available=not(lone or fault in ('LOSS_LEFT_ARM','LOSS_RIGHT_ARM','LOSS_LEFT_LEG','NETWORK_ONLY_LOSS'))
    return routine,reserve,zones,brain_alive,motion_available
energy=[];zone_rows=[]
for layout in config['layouts']:
 for policy in POLICIES:
  for mode in MODES:
   pb,pc=mode_power[policy,mode]
   for fault in ['INTACT','LOSS_LEFT_ARM','LOSS_RIGHT_ARM','LOSS_LEFT_LEG','NETWORK_ONLY_LOSS','BRAIN_MODULE_ONLY']:
    for temp in [-20.,-40.,-60.]:
     for ua_scale in [.5,1.,2.]:
      routine,reserve,zones,alive,motion=energy_and_zones(layout,fault,mode,pb,pc,ua_scale)
      nonheat=sum(p for n,p,u in zones);heating=sum(max(0.,u*(5-temp)-.8*p) for n,p,u in zones)
      extra_rejection=sum(max(0.,.8*p-u*(45-temp)) for n,p,u in zones)
      for body_multiplier in ([.5,1.,2.] if mode in ('walk','explore') else [1.]):
       body=MODES[mode]['body_w']*body_multiplier
       nominal=reserve if mode=='emergency' else routine
       available=max(0.,nominal*.8*.8*.7*.9-1.)
       total=nonheat+heating+body;duration=available/total if total>0 else None
       service_valid=alive and (motion or mode in ('idle_alert','emergency')) and extra_rejection<1e-9 and nominal>0
       case=len(energy)
       energy.append({'case':case,'layout':layout,'policy':policy,'mode':mode,'fault':fault,'ambient_c':temp,'ua_scale':ua_scale,'body_power_multiplier':body_multiplier,'routine_nominal_wh':routine,'reserve_nominal_wh':reserve,'selected_pool_nominal_wh':nominal,'bus_energy_after_transition_wh':available,'brain_assumed_w':pb,'cerebellum_assumed_w':pc,'electronics_w':nonheat,'heater_w':heating,'additional_body_assumed_w':body,'total_assumed_w':total,'required_extra_heat_rejection_w':extra_rejection,'energy_only_h':duration,'essential_executor_present':alive,'motion_available':motion,'conditional_service_h':duration if service_valid else None,'real_agent_service_verified':False,'local_dependencies_assumed_present':True})
       for name,p,u in zones:zone_rows.append({'case':case,'zone':name,'electronics_w':p,'UA_W_K':u,'ambient_c':temp,'heater_w':max(0.,u*(5-temp)-.8*p),'required_extra_rejection_w':max(0.,.8*p-u*(45-temp))})
save('energia_termica_completo.csv',energy);save('zonas_termicas_completo.csv',zone_rows)

# A genuine parameter-learning algorithm, trained only on synthetic scalar dynamics.
rng=random.Random(SEED);theta=[.85,.01];P=[[1000.,0.],[0.,1000.]];a=.96;b=.04;y=0.;learn=[]
cpu_start=time.process_time_ns();wall_start=time.perf_counter_ns()
for i in range(1200):
    if i==600:a,b=.90,.06
    phase='train_initial' if i<400 else 'test_initial' if i<600 else 'test_changed_without_retrain' if i<800 else 'retrain_changed' if i<1000 else 'test_changed_after_retrain'
    training=phase in ('train_initial','retrain_changed');u=rng.uniform(-1,1);nexty=a*y+b*u+rng.gauss(0,.0005)
    pred=theta[0]*y+theta[1]*u;baseline=.85*y+.01*u
    if training:
        x=[y,u];px=[P[0][0]*x[0]+P[0][1]*x[1],P[1][0]*x[0]+P[1][1]*x[1]];den=.995+x[0]*px[0]+x[1]*px[1];gain=[v/den for v in px]
        err=nexty-pred;theta=[theta[j]+gain[j]*err for j in range(2)]
        xp=[x[0]*P[0][j]+x[1]*P[1][j] for j in range(2)];P=[[(P[j][k]-gain[j]*xp[k])/.995 for k in range(2)] for j in range(2)]
    learn.append({'sample':i,'phase':phase,'training_enabled':training,'state':y,'command':u,'observed_next_state':nexty,'prediction_before_update':pred,'baseline_prediction':baseline,'learned_a_after':theta[0],'learned_b_after':theta[1],'true_a':a,'true_b':b,'prediction_error':nexty-pred,'baseline_error':nexty-baseline});y=nexty
cpu_ns=time.process_time_ns()-cpu_start;wall_ns=time.perf_counter_ns()-wall_start
save('aprendizagem_arx_completo.csv',learn)
learn_summary={phase:{'n':sum(r['phase']==phase for r in learn),'rmse_model':math.sqrt(statistics.mean(r['prediction_error']**2 for r in learn if r['phase']==phase)),'rmse_initial_model':math.sqrt(statistics.mean(r['baseline_error']**2 for r in learn if r['phase']==phase))} for phase in dict.fromkeys(r['phase'] for r in learn)}
checks={
 'normal_energy_pools_exclude_emergency_reserve':all(abs(r['routine_nominal_wh']-780)<1e-8 for r in energy if r['fault']=='INTACT'),
 'dedicated_reserve_replace_equals_baseline':all(r['reserve_nominal_wh']==220 for r in energy if r['fault']=='INTACT' and r['layout']!='BICEPS_ADD'),
 'dedicated_reserve_add_420Wh':all(r['reserve_nominal_wh']==420 for r in energy if r['fault']=='INTACT' and r['layout']=='BICEPS_ADD'),
 'right_arm_loss_does_not_claim_active_service':all(r['conditional_service_h'] is None for r in energy if r['layout']!='BASE_CALVES' and r['fault']=='LOSS_RIGHT_ARM'),
 'extra_heat_rejection_screened':all(r['conditional_service_h'] is None for r in energy if r['required_extra_heat_rejection_w']>1e-9),
 'emergency_exploration_and_promotion_off':all(not s['exploration_enabled'] and not s['policy_promotion_enabled'] for s in all_steps if s['mode']=='emergency'),
 'nonnegative_energy_and_heat':all(min(r['bus_energy_after_transition_wh'],r['heater_w'],r['required_extra_heat_rejection_w'])>=0 for r in energy),
 'energy_balance':all(abs(r['electronics_w']+r['heater_w']+r['additional_body_assumed_w']-r['total_assumed_w'])<1e-9 for r in energy),
 'heldout_learning_improves_initial':learn_summary['test_initial']['rmse_model']<learn_summary['test_initial']['rmse_initial_model'],
 'recalibration_improves_changed_plant':learn_summary['test_changed_after_retrain']['rmse_model']<learn_summary['test_changed_without_retrain']['rmse_model']}
assert all(checks.values()),checks
selected=[r for r in energy if r['fault']=='INTACT' and r['mode']=='emergency' and r['ambient_c']==-40 and r['ua_scale']==1 and r['policy'] in ('SPLIT_FIXED','SPLIT_DYNAMIC')]
res={'scope':'Executed synthetic scheduler, conditional energy/thermal grid and learned scalar predictor. No LLM or hardware power benchmark.',
 'step_rows':len(all_steps),'job_rows':len(all_jobs),'energy_cases':len(energy),'zone_rows':len(zone_rows),'learning_rows':len(learn),'scheduler_summary':summary,
 'learning_summary':learn_summary,'learning_cpu_time_ns_measured':cpu_ns,'learning_wall_time_ns_measured':wall_ns,'real_device_energy_measured':False,
 'checks':checks,'selected_emergency_cases':selected}
dump('resultado_dual.json',res)
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axs=plt.subplots(1,2,figsize=(12,5));modes=list(MODES)
for policy in POLICIES:
 vals=[sum(mode_power[policy,m]) for m in modes];axs[0].plot(modes,vals,marker='o',label=policy)
axs[0].set_ylabel('Potência computacional hipotética (W)');axs[0].set_title('Orçamento por modo — modelo sintético');axs[0].legend(fontsize=7);axs[0].grid(alpha=.3)
ph=['test_initial','test_changed_without_retrain','test_changed_after_retrain'];axs[1].bar(range(3),[learn_summary[p]['rmse_model'] for p in ph]);axs[1].set_xticks(range(3),['Inicial\nfora do ajuste','Módulo alterado\nsem reajuste','Após\nrecalibração']);axs[1].set_ylabel('RMSE de previsão (unidade sintética)');axs[1].set_title('Preditor ARX aprendido; dados simulados');axs[1].grid(axis='y',alpha=.3)
fig.tight_layout();fig.savefig(R/'orcamento_aprendizagem.png',dpi=160);fig.savefig(R/'orcamento_aprendizagem.svg');plt.close(fig)
print(json.dumps({'energy_cases':len(energy),'checks':checks,'scheduler':summary,'learning':learn_summary,'selected':selected},ensure_ascii=False,indent=2))
