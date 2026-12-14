"""Audit archived simulator rows without promoting them to acquisition telemetry.
Run from any directory: python analisar_drenagem_r031.py
Python standard library only. Original inputs are never changed.
"""
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
import csv, json, hashlib, zipfile

BASE = Path(__file__).resolve().parent
OUT = BASE / 'resultados'
OUT.mkdir(exist_ok=True)

def read(name):
    with (BASE / 'gemini_original/outputs' / name).open(newline='') as f:
        return list(csv.DictReader(f))

def write(name, rows):
    with (OUT / name).open('w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader(); w.writerows(rows)

inputs, outputs = read('drain_cases_2048.csv'), read('drain_sweep_gpu2048.csv')
imap = {r['id']: r for r in inputs}
assert len(imap) == len(inputs) == len(outputs) == 2048
assert len({r['id'] for r in outputs}) == 2048
assert set(imap) == {r['id'] for r in outputs} == set(map(str, range(2048)))
for r in inputs + outputs:
    assert all(D(v).is_finite() for v in r.values())

dt, horizon = D('.05'), D(2400)
normalized, events, joint, pairs = [], [], Counter(), []
for row in outputs:
    r = {k: D(v) for k,v in row.items()}
    inp = imap[row['id']]
    assert all(D(row[k]) == D(inp[k]) for k in set(row) & set(inp))
    cleared = r['t_drain_cleared_s'] >= 0
    choked = r['choked_refreeze'] == 1
    assert choked == (r['min_open_frac'] < D('.05') and r['m_plug_drain_kg'] > D('1e-6'))
    assert (r['false_clear_hazard'] == 1) == (r['t_cavity_melt_s'] >= 0 and not cleared)
    joint[(cleared, choked)] += 1
    normalized.append({**inp, **row,
        'record_kind': 'numerical_simulation_case',
        'simulation_dt_s': str(dt), 'simulation_horizon_s': str(horizon),
        'simulation_cells': '40',
        'collection_95_status': 'threshold_observed' if cleared else 'not_observed_by_horizon',
        'attempt_id': '', 'request_time': '', 'deadline': '',
        'generation_time': '', 'receipt_time': '', 'clock_id': '', 'epoch_id': '',
        'time_used': '', 'transport_outcome': 'unknown_not_recorded',
        'missing_reason': 'archive_is_simulator_sweep_not_attempt_ledger'})
    for field, event, phase in [
        ('t_cavity_melt_s','cavity_melt','end_of_update_step'),
        ('t_drain_cleared_s','collection_95pct','end_of_update_step'),
        ('t_drain_choked_s','first_open_below_5pct','beginning_geometry_sample')]:
        value = r[field]
        assert value == -1 or (0 <= value <= horizon and value % dt == 0)
        observed = value >= 0
        # Step support is numerical bookkeeping, not a physical confidence interval.
        start = value-dt if phase == 'end_of_update_step' else value
        end = value if phase == 'end_of_update_step' else value+dt
        events.append({'case_id': row['id'], 'event': event,
            'original_field': field, 'original_value_s': row[field],
            'observed': str(observed).lower(),
            'simulation_timestamp_s': str(value) if observed else '',
            'simulation_step_start_s': str(start) if observed else '',
            'simulation_step_end_s': str(end) if observed else '',
            'stamp_phase': phase, 'clock_kind': 'case_relative_simulation_time',
            'clock_id': '', 'epoch_id': '', 'physical_uncertainty_s': '',
            'simulation_run_end_s': str(horizon),
            'last_event_evaluation_s': str(horizon if phase == 'end_of_update_step' else horizon-dt),
            'absence_semantics': '' if observed else 'threshold_not_observed_at_declared_evaluation_times',
            'receipt_time': '', 'time_used': ''})
    if cleared and choked:
        gap = r['t_drain_choked_s'] - r['t_drain_cleared_s']
        pairs.append({'case_id': row['id'], 't_collection95_s': str(r['t_drain_cleared_s']),
            't_first_choke_s': str(r['t_drain_choked_s']), 'difference_stamps_s': str(gap)})

pairs.sort(key=lambda p:D(p['difference_stamps_s']))
write('CASOS_NORMALIZADOS.csv', normalized)
write('EVENTOS_POR_CASO.csv', events)
write('DEZ_PARES_COLETA_E_ESTREITAMENTO.csv', pairs)

protocol = [
 ('attempt_id/sequence/origin','partial','2048 unique simulator case ids 0..2047, not initiated requests','no attempt ledger, no delivery sequence or origin signature'),
 ('configuration/version/mode','partial','10 input columns + preserved source hashes + 40 cells, dt=.05, horizon=2400','no physical configuration, no acquisition mode ledger'),
 ('request_time/deadline','missing','','simulated horizon is not a consumer deadline'),
 ('generation_time/receipt_time','missing','','threshold timestamps are not generation/receipt timestamps'),
 ('clock_id/epoch_id/unit','partial','case-relative numerical seconds and step size','no qualified host epoch, boot id or clock relation'),
 ('clock_transform/uncertainty','missing','','hypothetical Cedro intervals are not clock calibration'),
 ('state_reference/origin/confidence','partial','states and flags computed by archived numerical model','no physical reference or independent instrument validation'),
 ('state_reference_time/validity','partial','event timestamps and beginning/end-step semantics from code','historical minimum and final mass have different temporal supports'),
 ('signal/quality','partial','original simulated outputs preserved','no raw sensor packet, sequence loss accounting or physical calibration'),
 ('attempt_outcome','missing','','negative-one sentinel denotes unobserved model threshold, not timeout/cancel/error'),
 ('admitted_information/action','missing','','no consumer decision or time-used log'),
 ('later_review','partial','Cedro script and R031 replays preserved separately','new replay does not reconstruct information available to an earlier agent')]
write('COBERTURA_PROTOCOLO.csv', [dict(zip(['field','coverage','evidence','gap'],p)) for p in protocol])

archive = BASE / 'fontes/degelo_drenagem_x9_completo.zip'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    archive_entries = [{'path':i.filename, 'bytes':i.file_size,
        'sha256':hashlib.sha256(z.read(i.filename)).hexdigest()} for i in z.infolist() if not i.is_dir()]
js = json.loads((OUT/'REPRODUCAO_CEDRO_JS.json').read_text())
assert len(js)==3 and sum(len(r['checks']) for r in js)==45
summary = {'scope':'archived numerical model, not physical telemetry',
    'simulation_cases':len(outputs), 'unique_inputs':len(imap), 'excluded_cases':0,
    'normalized_rows':len(normalized), 'event_rows_including_absences':len(events),
    'cavity_melt_observed':sum(D(r['t_cavity_melt_s'])>=0 for r in outputs),
    'collection95_observed':sum(D(r['t_drain_cleared_s'])>=0 for r in outputs),
    'collection95_not_observed_by_horizon':sum(D(r['t_drain_cleared_s'])<0 for r in outputs),
    'historical_choke_plus_final_ice_flag':sum(int(r['choked_refreeze']) for r in outputs),
    'joint_collection95_choke_flag':[{ 'collection95':a,'choke_flag':b,'count':n} for (a,b),n in sorted(joint.items())],
    'positive_final_collection_cases':sum(D(r['m_collected_kg'])>0 for r in outputs),
    'minimum_collection':min(({'case_id':r['id'],'kg':r['m_collected_kg']} for r in outputs),key=lambda p:D(p['kg'])),
    'both_event_pairs':pairs,
    'zip_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
    'zip_crc_valid':True, 'archive_entries':archive_entries,
    'cedro_local_replay_cases':[r['id'] for r in js], 'cedro_local_field_checks':45,
    'parameters_estimable_for_R030_arrival_law':[],
    'not_identified':['N0,N1 over physical attempts','K0,K1 by consumer deadline','arrival or transport distribution','physical prior','age at use','clock drift or epoch offset','packet loss/duplication','cancellation rate'],
    'gpu_runtime_archived_ms':'18630.4',
    'gpu_runtime_scope':'host steady_clock before kernel launch through cudaDeviceSynchronize; excludes subsequent DeviceToHost copy and output writing; no per-consumer receipt timestamps',
    'physical_validation_performed_in_R031':False, 'cuda_execution_performed_in_R031':False}
(OUT/'VERIFICACAO_R031.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:summary[k] for k in ['simulation_cases','excluded_cases','event_rows_including_absences','collection95_observed','collection95_not_observed_by_horizon','historical_choke_plus_final_ice_flag','joint_collection95_choke_flag','minimum_collection','cedro_local_field_checks']},ensure_ascii=False,indent=2))
