#!/usr/bin/env python3
"""Four requested R392 boundary phases; no 100000-phase sweep."""
from pathlib import Path
import csv, hashlib, importlib.util, json, sys

HERE = Path(__file__).resolve().parent
VENDOR = HERE.parents[2] / 'event_control' / 'vendor' / 'message_age_r021.py'
EXPECTED_HASH = 'fcc2813bcd4dbfba250ba390caca2a82aa3ede2906112debd03b254a453dbd93'
assert hashlib.sha256(VENDOR.read_bytes()).hexdigest() == EXPECTED_HASH
spec = importlib.util.spec_from_file_location('r021_boundary_vendor', VENDOR)
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
H, S, D = 100000, 71170, 1602000
PAUSE = [(5000000, 7000000)]
requested = [(7889, 17), (7890, 16), (28830, 16), (28831, 17)]
rows = []; all_records = []; all_segments = []
for phase, expected in requested:
    messages = [m.Message(i, phase+i*H, phase+i*H, S) for i in range(200)]
    records, segments = m.simulate(messages, PAUSE, D)
    all_records.extend({'phase_ns':phase, **r} for r in records)
    all_segments.extend({'phase_ns':phase, **r} for r in segments)
    expired = [r for r in records if not r['qualifies_at_use']]
    edge = [r for r in records if abs(r['age_use_ns']-D) <= 1]
    rows.append({'phase_ns':phase, 'expected_expired':expected,
                 'observed_expired':len(expired), 'passed':len(expired)==expected,
                 'expired_sequences':[r['seq'] for r in expired],
                 'deadline_boundary_messages':edge,
                 'message_49':records[49], 'message_50':records[50]})
result = {'kind':'four_boundary_checks_only', 'physical_validation':False,
          'vendor_path':str(VENDOR), 'vendor_sha256':EXPECTED_HASH,
          'probe_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'parameters':{'H_ns':H,'S_ns':S,'D_ns':D,'message_count_per_phase':200,
                        'pause_ns':PAUSE,'acquisition_and_arrival':'phase + i*H',
                        'use':'immediate at completion','deadline_inclusive':True},
          'phase_executions':len(rows), 'records_simulated':len(rows)*200,
          'checks_passed':sum(r['passed'] for r in rows),'results':rows,
          'analytic_not_swept':{'phase_domain_integer_ns':[0,H-1],
                              'sixteen_expired_interval_inclusive_ns':[7890,28830],
                              'number_of_phases_with_16':28830-7890+1,
                              'number_of_phases_with_17':H-(28830-7890+1),
                              'new_100000_phase_execution':False}}
previous = json.loads((HERE.parent/'run01_summary'/'RESULTADOS_4_FASES.json').read_text())
result['pass_id'] = 'run02_full'
result['repeated_same_four_cases'] = True
result['results_identical_to_run01'] = result['results'] == previous['results']
assert result['results_identical_to_run01']
for name, data in [('mensagens_completas',all_records),('segmentos_servico_completos',all_segments)]:
    with (HERE/(name+'.csv')).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    (HERE/(name+'.jsonl')).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in data))
result['complete_message_rows'] = len(all_records)
result['complete_service_segment_rows'] = len(all_segments)
(HERE/'RESULTADOS_4_FASES.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'checks_passed':result['checks_passed'],'phase_executions':4,
                  'counts':[[r['phase_ns'],r['observed_expired']] for r in rows]}))
