#!/usr/bin/env python3
"""Finite algebraic study, hypothetical profiles. No hardware/LLM access."""
from pathlib import Path
import csv, json, math
from itertools import product

R=Path(__file__).resolve().parent
PROFILES=[
 {'id':'ECO','active_W':8.,'task_s':.024,'idle_W':.8,'sleep_W':.1,'transition_s':.004,'wake_s':.003,'transition_J':.006},
 {'id':'BALANCED','active_W':18.,'task_s':.010,'idle_W':1.2,'sleep_W':.2,'transition_s':.003,'wake_s':.002,'transition_J':.012},
 {'id':'FAST','active_W':45.,'task_s':.004,'idle_W':2.5,'sleep_W':.4,'transition_s':.002,'wake_s':.0015,'transition_J':.025}]
CONFIG={'scope':'Hypothetical equal-service periodic task, not a chip benchmark. All profiles are assumed to complete the same task with identical output quality.','profiles':PROFILES,'period_s':[.01,.02,.05,.1,.5,2.], 'deadline_fraction':[.25,1.], 'ambient_C':[-50.,-20.,20.], 'UA_W_per_K':[.05,.2], 'heat_recovery_fraction':[0.,.7,1.], 'target_C':5., 'essential_continuous_W':1.5, 'usable_reserve_Wh':87.704, 'heater_efficiency':1., 'transition_energy_semantics':'Total entry plus exit energy; transition time is excluded from the sleep plateau. Wake latency contributes to event response; early speculative waking is not credited.','authority':'Energy mode selection is subordinate to existing execution authority. No transition out of SHUTDOWN/ISOLATED is modeled.','limitations':['Stationary average heating only; no thermal capacitance, cold start, batteries discharge curve or cooldown limit.','Task quality equality, powers and timings are assumptions awaiting X9 calibration.','Common always-on sensor/controller power is assumed external to the recovered compute-heat term.','No motors, eolic generation, LLM weights, training or new X9 experiment.']}

def write_csv(name,rows):
 with (R/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
 rows=[]
 for period,frac,ambient,ua,beta,profile,policy in product(CONFIG['period_s'],CONFIG['deadline_fraction'],CONFIG['ambient_C'],CONFIG['UA_W_per_K'],CONFIG['heat_recovery_fraction'],PROFILES,['awake','sleep']):
  deadline=period*frac;task=profile['task_s'];transition=profile['transition_s'] if policy=='sleep' else 0.
  wake=profile['wake_s'] if policy=='sleep' else 0.;response=task+wake
  rest=period-task-transition
  cycle_fits=rest>=-1e-14;deadline_met=response<=deadline+1e-14
  heating_demand=ua*max(CONFIG['target_C']-ambient,0)
  comp_J=comp_W=recovered=heater=total=duration=per_service=None
  if cycle_fits:
   rest=max(0.,rest)
   comp_J=profile['active_W']*task+(profile['transition_J']+profile['sleep_W']*rest if policy=='sleep' else profile['idle_W']*rest)
   comp_W=comp_J/period;recovered=min(heating_demand,beta*comp_W)
   heater=(heating_demand-recovered)/CONFIG['heater_efficiency']
   total=CONFIG['essential_continuous_W']+comp_W+heater
   if deadline_met:duration=CONFIG['usable_reserve_Wh']/total;per_service=total*period
  rows.append({'case':len(rows),'period_s':period,'deadline_fraction':frac,'deadline_s':deadline,'ambient_C':ambient,'UA_W_per_K':ua,'recovery_fraction':beta,'profile':profile['id'],'policy':policy,'active_W':profile['active_W'],'task_s':task,'transition_s':transition,'transition_J':profile['transition_J'] if policy=='sleep' else 0.,'wake_s':wake,'response_s':response,'idle_or_sleep_s':rest,'cycle_fits':cycle_fits,'deadline_met':deadline_met,'service_feasible':cycle_fits and deadline_met,'compute_J_per_cycle':comp_J,'compute_average_W':comp_W,'heating_demand_W':heating_demand,'heat_reused_W':recovered,'heater_W':heater,'total_average_W':total,'J_per_completed_on_time_service':per_service,'conditional_service_h':duration})
 groups={}
 for r in rows:groups.setdefault(tuple(r[k] for k in ['period_s','deadline_fraction','ambient_C','UA_W_per_K','recovery_fraction']),[]).append(r)
 winners=[]
 for key,items in groups.items():
  good=[r for r in items if r['service_feasible']]
  best=min(good,key=lambda r:r['total_average_W']) if good else None
  winners.append(dict(zip(['period_s','deadline_fraction','ambient_C','UA_W_per_K','recovery_fraction'],key))|{'feasible_candidates':len(good),'selected_profile':best['profile'] if best else None,'selected_policy':best['policy'] if best else None,'selected_total_W':best['total_average_W'] if best else None,'selected_response_s':best['response_s'] if best else None})
 break_even=[]
 for p in PROFILES:
  idle_gap=(p['transition_J']-p['sleep_W']*p['transition_s'])/(p['idle_W']-p['sleep_W'])
  break_even.append({'profile':p['id'],'minimum_idle_gap_for_energy_tie_s':idle_gap,'minimum_period_for_energy_tie_s':p['task_s']+idle_gap,'minimum_period_for_cycle_s':p['task_s']+p['transition_s'],'minimum_response_deadline_sleep_s':p['task_s']+p['wake_s'],'interpretation':'Energy tie only; positive gain requires longer gap, cycle fit and service deadline. No hardware target residency measured.'})
 checks={'1296_rows':len(rows)==1296,'216_scenario_groups':len(groups)==216,'no_negative_power':all(r['total_average_W'] is None or r['total_average_W']>=0 for r in rows),'no_service_energy_for_missed_deadline':all(r['J_per_completed_on_time_service'] is None for r in rows if not r['service_feasible']),'recovery_never_above_demand_or_available':all(r['heat_reused_W'] is None or r['heat_reused_W']<=min(r['heating_demand_W'],r['recovery_fraction']*r['compute_average_W'])+1e-12 for r in rows),'heater_balance':all(r['heater_W'] is None or abs(r['heat_reused_W']+r['heater_W']-r['heating_demand_W'])<1e-12 for r in rows),'all_numbers_finite':all(not isinstance(v,float) or math.isfinite(v) for r in rows for v in r.values())}
 assert all(checks.values()),checks
 write_csv('todos_casos.csv',rows);write_csv('melhores_por_servico.csv',winners);write_csv('limiares_repouso.csv',break_even)
 (R/'configuracao.json').write_text(json.dumps(CONFIG,ensure_ascii=False,indent=2)+'\n')
 out={'cases':len(rows),'scenario_groups':len(groups),'feasible_candidates':sum(r['service_feasible'] for r in rows),'infeasible_candidates':sum(not r['service_feasible'] for r in rows),'groups_without_feasible_candidate':sum(r['selected_profile'] is None for r in winners),'checks':checks,'all_rows_preserved':True,'scope':CONFIG['scope']}
 (R/'resultado.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
