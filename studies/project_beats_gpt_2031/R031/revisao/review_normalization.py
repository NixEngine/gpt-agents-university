"""Independent rowwise check of the frozen R031 normalization against originals."""
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
import csv, hashlib, json

B = Path(__file__).resolve().parents[1]
P = B / 'drenagem'
def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))
inputs = rows(P/'gemini_original/outputs/drain_cases_2048.csv')
outputs = rows(P/'gemini_original/outputs/drain_sweep_gpu2048.csv')
norm = rows(P/'resultados/CASOS_NORMALIZADOS.csv')
events = rows(P/'resultados/EVENTOS_POR_CASO.csv')
imap, omap = ({r['id']:r for r in data} for data in (inputs,outputs))
checks = []
def check(name, condition):
    checks.append({'name':name,'passed':bool(condition)})

check('case ids complete and unique', len(norm)==2048 and Counter(r['id'] for r in norm)==Counter(imap.keys()))
lexical_differences = [{'id':r['id'],'field':k,'input':v,'normalized':r[k]}
    for r in norm for k,v in imap[r['id']].items() if r[k]!=v]
check('original numeric values and output serialization preserved', all(
    all(D(r[k])==D(v) for source in (imap[r['id']],omap[r['id']]) for k,v in source.items())
    and all(r[k]==v for k,v in omap[r['id']].items()) for r in norm))
check('simulation identity and numerical setup explicit', all(
    r['record_kind']=='numerical_simulation_case' and D(r['simulation_dt_s'])==D('.05')
    and D(r['simulation_horizon_s'])==2400 and r['simulation_cells']=='40' for r in norm))
unknown_case = ['attempt_id','request_time','deadline','generation_time','receipt_time','clock_id','epoch_id','time_used']
check('unobserved acquisition fields remain blank with reason', all(
    all(r[k]=='' for k in unknown_case) and r['transport_outcome']=='unknown_not_recorded'
    and r['missing_reason']=='archive_is_simulator_sweep_not_attempt_ledger' for r in norm))
check('collection status agrees with original sentinel', all(
    r['collection_95_status']==('threshold_observed' if D(r['t_drain_cleared_s'])>=0 else 'not_observed_by_horizon') for r in norm))
mapping = {
    'cavity_melt':('t_cavity_melt_s','end_of_update_step',D(2400)),
    'collection_95pct':('t_drain_cleared_s','end_of_update_step',D(2400)),
    'first_open_below_5pct':('t_drain_choked_s','beginning_geometry_sample',D('2399.95')),
}
expected = Counter((i,e) for i in imap for e in mapping)
check('all case-event combinations retained once including absences', len(events)==6144 and Counter((r['case_id'],r['event']) for r in events)==expected)
identity, values, intervals, horizons, absence, clocks = (True,)*6
for r in events:
    field, phase, last = mapping[r['event']]
    original = omap[r['case_id']][field]
    value = D(original)
    observed = value>=0
    identity &= r['original_field']==field and r['original_value_s']==original and r['stamp_phase']==phase
    values &= r['observed']==str(observed).lower() and (D(r['simulation_timestamp_s'])==value if observed else r['simulation_timestamp_s']=='')
    if observed:
        start = value-D('.05') if phase=='end_of_update_step' else value
        end = start+D('.05')
        intervals &= D(r['simulation_step_start_s'])==start and D(r['simulation_step_end_s'])==end
        horizons &= D(0)<=start<end<=D(2400) and value<=last
    else:
        intervals &= r['simulation_step_start_s']==r['simulation_step_end_s']==''
    horizons &= D(r['simulation_run_end_s'])==2400 and D(r['last_event_evaluation_s'])==last
    absence &= r['absence_semantics']==('' if observed else 'threshold_not_observed_at_declared_evaluation_times')
    clocks &= r['clock_kind']=='case_relative_simulation_time' and all(r[k]=='' for k in ['clock_id','epoch_id','physical_uncertainty_s','receipt_time','time_used'])
for name, result in [
    ('event field, raw value and phase preserved',identity),
    ('observed flags and normalized timestamps match raw sentinels',values),
    ('step support uses correct beginning or end phase',intervals),
    ('last event evaluations distinguish 2399.95 from 2400',horizons),
    ('absence semantics do not convert censoring to transport failures',absence),
    ('event clocks and physical uncertainty remain qualified unknowns',clocks),
]: check(name,result)

protocol=rows(P/'resultados/COBERTURA_PROTOCOLO.csv')
coverage=Counter(r['coverage'] for r in protocol)
check('protocol map retains 12 entries with partial or missing coverage',len(protocol)==12 and coverage=={'partial':7,'missing':5})
manifest=json.loads((P/'MANIFESTO_SHA256.json').read_text())
entries=manifest if isinstance(manifest,list) else manifest.get('files',[])
check('frozen producer manifest hashes and sizes match', bool(entries) and all(
    (P/r['path']).stat().st_size==r['bytes'] and hashlib.sha256((P/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in entries))
result={'scope':'independent complete-row normalization review; no physical or transport inference',
    'case_rows':len(norm),'event_rows':len(events),'protocol_coverage':dict(coverage),
    'producer_manifest_entries':len(entries),'checks':checks,
    'groups_passed':sum(r['passed'] for r in checks),'groups_total':len(checks),
    'passed':all(r['passed'] for r in checks),
    'unknown_acquisition_case_fields':unknown_case,
    'lexical_input_differences':len(lexical_differences),
    'lexical_difference_examples':lexical_differences[:6],
    'reviewer_corrections':'First attempt used Counter(mapping) incorrectly and required both overlapping input/output serializations simultaneously. Corrected id counting and checked exact Decimal values plus output strings; 4608 lexical input differences are disclosed, raw input CSV remains preserved.',
    'input_hashes':{str(p.relative_to(B)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [
        P/'resultados/CASOS_NORMALIZADOS.csv',P/'resultados/EVENTOS_POR_CASO.csv',
        P/'resultados/COBERTURA_PROTOCOLO.csv',P/'MANIFESTO_SHA256.json']}}
(B/'revisao/AUDIT_NORMALIZATION_R031.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
if not result['passed']: raise SystemExit(1)
