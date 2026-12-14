#!/usr/bin/env python3
"""Independent bounded review of recovered Gemini CSVs and source semantics."""
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
import csv, json, hashlib, zipfile

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'drenagem'
ORIG=BASE/'gemini_original'
checks=[]
def check(name,passed,detail):
    checks.append({'name':name,'passed':bool(passed),'detail':detail})
def rows(name):
    with (ORIG/'outputs'/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

archive=BASE/'fontes/degelo_drenagem_x9_completo.zip'
check('archive_identity',hashlib.sha256(archive.read_bytes()).hexdigest()=='5288989d85fddc016f41903739754911eb24be0d41151db78381fe0e0673da76',{'bytes':archive.stat().st_size})
with zipfile.ZipFile(archive) as z:
    check('archive_crc',z.testzip() is None,{'entries':len(z.namelist())})
    same=[n for n in z.namelist() if not n.endswith('/') and z.read(n)==(ORIG/n).read_bytes()]
    check('extraction_matches_archive',len(same)==len([n for n in z.namelist() if not n.endswith('/')]),{'files':len(same)})
inputs=rows('drain_cases_2048.csv');out=rows('drain_sweep_gpu2048.csv')
inp={int(x['id']):x for x in inputs};res={int(x['id']):x for x in out}
check('unique_identity_join',len(inputs)==len(out)==len(inp)==len(res)==2048 and set(inp)==set(res),{'inputs':len(inputs),'outcomes':len(out),'input_unique':len(inp),'output_unique':len(res)})
keys=['delta_K','D_trace_W','L_drain_m','d_drain_m','G_drain_W_K']
config_errors=[(i,k) for i in inp for k in keys if D(inp[i][k])!=D(res[i][k])]
check('configuration_join',not config_errors,{'fields_per_case':len(keys),'mismatches':config_errors})

counts=Counter();pairs=[];by_trace={};grid_bad=[];threshold_bad=[];flag_bad=[];final=Counter();final_both=Counter()
for i,r in res.items():
    t=D(r['t_drain_cleared_s']);u=D(r['t_drain_choked_s']);mass=D(r['m_collected_kg']);initial=D(inp[i]['m_ice_kg'])
    counts[str((t>=0,u>=0))]+=1
    if t>=0 and u>=0:pairs.append({'id':i,'collection_s':str(t),'choke_s':str(u),'gap_s':str(u-t)})
    if (t>=0)!=(mass>=D('.95')*initial):threshold_bad.append(i)
    if int(r['choked_refreeze'])!=int(D(r['min_open_frac'])<D('.05') and D(r['m_plug_drain_kg'])>D('.000001')):flag_bad.append(i)
    for field in ['t_drain_cleared_s','t_drain_choked_s','t_cavity_melt_s']:
        v=D(r[field])
        if v != -1 and not (v>=0 and v<=2400 and v%D('.05')==0):grid_bad.append([i,field,str(v)])
    trace=r['D_trace_W'];b=by_trace.setdefault(trace,{'cases':0,'cleared':0,'false_clear':0,'flag_choked':0});b['cases']+=1;b['cleared']+=int(t>=0);b['false_clear']+=int(r['false_clear_hazard']);b['flag_choked']+=int(r['choked_refreeze'])
    factor=D('.95')*917*D(r['d_drain_m'])**2*D(r['L_drain_m'])/4
    limits=[factor*pi for pi in [D('3.14159265358979'),D('3.14159265358980')]]
    def classify(limit):
        ice=D(r['m_plug_drain_kg'])
        return 'some_below_5pct' if ice>limit else ('none_below_5pct' if ice<=limit/40 else 'unknown_from_sum')
    a,b=map(classify,limits)
    assert a==b
    final[a]+=1
    if t>=0 and u>=0:final_both[a]+=1
check('event_grid',not grid_bad,{'dt_s':'0.05','horizon_s':'2400','violations':grid_bad})
check('collection_threshold',not threshold_bad,{'violations':threshold_bad,'threshold':'0.95 * initial mass'})
check('compound_choke_flag',not flag_bad,{'violations':flag_bad,'rule':'historical min_open_frac <0.05 AND final plug mass >1e-6 kg'})
expected={'(True, True)':10,'(True, False)':1072,'(False, True)':573,'(False, False)':393}
check('event_cross_table',dict(counts)==expected,dict(counts))
pairs.sort(key=lambda x:D(x['gap_s']))
check('event_order_and_gaps',len(pairs)==10 and pairs[0]['id']==1749 and D(pairs[0]['gap_s'])==4 and D(pairs[1]['gap_s'])==D('13.25') and all(D(x['gap_s'])>0 for x in pairs),pairs)
check('clock_error_examples',[sum(D(x['gap_s'])>b for x in pairs) for b in [2,4,6]]==[10,9,9],{'strict_order_counts_B2_B4_B6':[sum(D(x['gap_s'])>b for x in pairs) for b in [2,4,6]],'nature':'hypothetical error intervals on simulation times'})
minimum=min((D(r['m_collected_kg'])*1000,i) for i,r in res.items())
check('all_collectors_received_mass',all(D(r['m_collected_kg'])>0 for r in out) and minimum==(D('4.37145941391'),1560),{'minimum_g':str(minimum[0]),'id':minimum[1]})
check('final_geometry_classes',dict(final)=={'some_below_5pct':399,'none_below_5pct':1184,'unknown_from_sum':465},dict(final))
check('final_geometry_both_events',dict(final_both)=={'some_below_5pct':6,'unknown_from_sum':4},dict(final_both))
summary=json.loads((ORIG/'outputs/cuda_summary.json').read_text())
counted={'cav_melted_count':sum(D(r['t_cavity_melt_s'])>=0 for r in out),'drain_cleared_count':sum(D(r['t_drain_cleared_s'])>=0 for r in out),'choked_refreeze_count':sum(int(r['choked_refreeze']) for r in out),'false_clear_hazard_count':sum(int(r['false_clear_hazard']) for r in out)}
check('published_summary_counts',all(summary[k]==v for k,v in counted.items()),counted)
check('trace_level_counts',all(by_trace[k]==v for k,v in {'0':{'cases':256,'cleared':26,'false_clear':230,'flag_choked':179},'6':{'cases':256,'cleared':145,'false_clear':111,'flag_choked':65},'12':{'cases':256,'cleared':183,'false_clear':73,'flag_choked':25},'15':{'cases':256,'cleared':195,'false_clear':61,'flag_choked':14}}.items()),by_trace)
header=list(out[0])
forbidden=['request_time','receipt_time','deadline','clock_id','epoch_id','state_reference_time','attempt_id']
check('not_message_delivery_dataset',not any(k in header for k in forbidden),{'fields_not_present':forbidden,'note':'Rows enumerate simulated physical configurations, not communication attempts.'})
model=(ORIG/'src/degelo_drenagem_model.hpp').read_text();cuda=(ORIG/'src/degelo_drenagem_x9_cuda.cu').read_text()
check('source_timestamp_semantics',all(s in model for s in ['t_drain_choked_s = t_now;','t_drain_cleared_s = t_now + dt;','m_collected += flux_m;','min_eps_now >= 0.05 && m_liq_j[j] > cap_liq']),{'choke':'start of current numerical step','collection':'end of accumulated-mass update','step_interval_1749':['1230.20','1230.25']})
check('runtime_scope',cuda.index('auto t2 = std::chrono::steady_clock::now();')<cuda.index('kernel_drain_sweep<<<')<cuda.index('auto t3 = std::chrono::steady_clock::now();')<cuda.index('cudaMemcpy(drain_out.data()'),{'duration_ms_reported':summary['drain_sweep_cuda_fp64_ms'],'scope':'host steady_clock around kernel launch and synchronize, excludes result copy and later delivery'})
result={'scope':'Independent data recount and source-semantics review; no CUDA run or physical measurement','checks':checks,'passed':all(c['passed'] for c in checks),'groups_passed':sum(c['passed'] for c in checks),'groups_total':len(checks),'all_cases':2048,'dt_s':'0.05','horizon_s':'2400','states_are_simulated':True,'message_arrival_rho_estimated':False,'pi_estimated':False}
(HERE/'AUDIT_DATASET_R031.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
with (HERE/'BOTH_EVENTS_RECOUNT.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(pairs[0]));w.writeheader();w.writerows(pairs)
print(json.dumps({'passed':result['passed'],'groups_passed':result['groups_passed'],'groups_total':result['groups_total'],'failed':[c['name'] for c in checks if not c['passed']]}))
