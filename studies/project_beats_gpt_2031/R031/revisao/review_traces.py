#!/usr/bin/env python3
from pathlib import Path
import csv,json,math,hashlib

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'drenagem'
reports=json.loads((BASE/'resultados/REPRODUCAO_CEDRO_JS.json').read_text())
by_id={x['id']:x for x in reports}
checks=[];derived=[]
def check(name,ok,detail):checks.append({'name':name,'passed':bool(ok),'detail':detail})
check('instrumented_stdout_identical',(BASE/'resultados/REPRODUCAO_CEDRO_JS.json').read_bytes()==(BASE/'resultados/REPRODUCAO_CEDRO_INSTRUMENTADA.json').read_bytes(),{'meaning':'Three-case summary unchanged; not a proof about all inputs.'})
for case_id in [1749,32,1560]:
    path=BASE/f'resultados/passos/case_{case_id}_steps.csv'
    with path.open() as f:rows=list(csv.DictReader(f))
    f=lambda r,k:float(r[k])
    sequence=len(rows)==48000 and all(int(r['case_id'])==case_id and int(r['k'])==i for i,r in enumerate(rows))
    time_errors=[i for i,r in enumerate(rows) if abs(f(r,'step_start_s')-i*.05)>1e-9 or abs(f(r,'step_end_s')-(i+1)*.05)>1e-9]
    increments=[f(r,'outlet_increment_kg') for r in rows]
    positive=[i for i,v in enumerate(increments) if v>0]
    choke=[i for i,r in enumerate(rows) if f(r,'min_open_begin_geometry')<.05]
    first95=next((i for i,r in enumerate(rows) if f(r,'collected_end_kg')>=.095),-1)
    first_choke=choke[0] if choke else -1
    bad_mass=[];bad_geometry=[];bad_ice=[];bad_markers=[]
    previous_collected=0.;previous_ice=0.
    for i,r in enumerate(rows):
        if not math.isfinite(increments[i]) or increments[i]<0 or abs(f(r,'collected_end_kg')-(previous_collected+increments[i]))>1e-12:bad_mass.append(i)
        if f(r,'min_open_begin_geometry')<.05 and increments[i]!=0:bad_geometry.append(i)
        if abs(f(r,'ice_begin_kg')-previous_ice)>1e-12:bad_ice.append(i)
        if int(r['first95_k_sofar'])!=(first95 if first95>=0 and i>=first95 else -1) or int(r['firstChoke_k_sofar'])!=(first_choke if first_choke>=0 and i>=first_choke else -1):bad_markers.append(i)
        previous_collected=f(r,'collected_end_kg');previous_ice=f(r,'ice_end_kg')
    check(f'case_{case_id}_complete_grid',sequence and not time_errors,{'rows':len(rows),'step_index_start':rows[0]['k'],'step_index_end':rows[-1]['k'],'time_tolerance_s':'1e-9','time_errors':time_errors})
    check(f'case_{case_id}_mass_and_state_continuity',not bad_mass and not bad_ice and abs(math.fsum(increments)-f(rows[-1],'collected_end_kg'))<=1e-12,{'mass_tolerance_kg':'1e-12','mass_errors':bad_mass,'ice_errors':bad_ice})
    check(f'case_{case_id}_geometry_and_latches',not bad_geometry and not bad_markers,{'geometry_errors':bad_geometry,'latch_errors':bad_markers,'first95_k':first95,'first_choke_k':first_choke})
    runs=[]
    for k in positive:
        if not runs or runs[-1][1]!=k-1:runs.append([k,k])
        else:runs[-1][1]=k
    old=by_id[case_id];thresholds=[{'above_kg':t,'count':sum(v>t for v in increments),'last_k':max((i for i,v in enumerate(increments) if v>t),default=None)} for t in [0,1e-9,1e-6]]
    matches=runs==old['consecutive_positive_k_inclusive'] and thresholds==old['step_thresholds'] and len(choke)==old['total_choked_steps'] and first_choke==old['first_choke_k'] and increments[positive[-1]]==old['last_positive_kg']
    check(f'case_{case_id}_independent_aggregation',matches,{'positive_count':len(positive),'positive_runs':runs,'last_positive_k':positive[-1],'last_positive_kg':increments[positive[-1]],'choke_count':len(choke),'zero_steps_after_last_positive':len(rows)-positive[-1]-1})
    check(f'case_{case_id}_final_mass_matches_archived_summary',abs(f(rows[-1],'collected_end_kg')-old['checks']['m_collected_kg']['archived'])<=1e-12 and abs(f(rows[-1],'ice_end_kg')-old['checks']['m_plug_drain_kg']['archived'])<=1e-12,{'tolerance_kg':'1e-12'})
    derived.append({'case_id':case_id,'path':str(path.relative_to(HERE.parent)),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rows':len(rows),'last_positive_step_start_s':str(positive[-1]/20),'last_positive_step_end_s':str((positive[-1]+1)/20),'first_choke_step_start_s':str(first_choke/20),'gap_end_last_positive_to_first_choke_s':format((first_choke-positive[-1]-1)/20,'.2f'),'last_positive_kg':increments[positive[-1]],'positive_count':len(positive),'zero_steps_after_last_positive':len(rows)-positive[-1]-1})
r={'scope':'Independent aggregation of passive JavaScript step exports; no per-step CUDA record exists in recovered original archive','checks':checks,'groups_passed':sum(c['passed'] for c in checks),'groups_total':len(checks),'passed':all(c['passed'] for c in checks),'rows_checked':sum(x['rows'] for x in derived),'cases':derived}
(HERE/'AUDIT_TRACES_R031.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':r['passed'],'groups':f"{r['groups_passed']}/{r['groups_total']}",'rows':r['rows_checked'],'cases':derived},ensure_ascii=False))
