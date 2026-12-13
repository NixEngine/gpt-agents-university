#!/usr/bin/env python3
"""Cross-artifact delivery checks; no transport, plant or scheduling rerun."""
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

R = Path(__file__).resolve().parent
checks = {}
details = {}

def read(name):
    return json.loads((R / name).read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rows(name):
    with (R / name).open() as f:
        return list(csv.DictReader(f))

def lines(name):
    with (R / name).open() as f:
        return [json.loads(line) for line in f]

dual = read('dual/resultado.json')
checks['dual_internal_checks_all_pass'] = all(dual['checks'].values())
jobs = rows('dual/tarefas_completas.csv')
steps = rows('dual/passos_completos.csv')
scenarios = rows('dual/resumo_cenarios.csv')
checks['complete_scheduling_row_inventory'] = len(jobs) == dual['jobs'] == 10365 and len(steps) == dual['steps'] == 30000 and len(scenarios) == dual['scenarios'] == 15
grouped_jobs = defaultdict(list)
grouped_energy = defaultdict(float)
for row in jobs:
    grouped_jobs[(row['policy'], row['load_multiplier'])].append(row)
for row in steps:
    grouped_energy[(row['policy'], row['load_multiplier'])] += float(row['compute_assumed_wh'])
discrepancies = []
for row in scenarios:
    key = row['policy'], row['load_multiplier']
    group = grouped_jobs[key]
    if len(group) != int(row['jobs_released']) or sum(x['deadline_missed'] == 'True' for x in group) != int(row['missed_deadlines_including_unfinished']):
        discrepancies.append({'key': key, 'reason': 'job_count_or_missed_deadline'})
    if not math.isclose(grouped_energy[key], float(row['compute_assumed_wh']), rel_tol=1e-12, abs_tol=1e-12):
        discrepancies.append({'key': key, 'reason': 'energy_aggregation'})
checks['summary_matches_full_jobs_and_step_energy'] = not discrepancies
details['scheduling_discrepancies'] = discrepancies
nominal = {r['policy']: r for r in scenarios if float(r['load_multiplier']) == 1.0}
a, b = nominal['SPLIT_DYNAMIC'], nominal['SINGLE_EDF_DYNAMIC']
checks['equal_dynamic_nominal_service_and_energy'] = int(a['on_time']) == int(b['on_time']) == 691 and float(a['compute_assumed_wh']) == float(b['compute_assumed_wh'])
manifest = read('dual/entrada_r009/manifesto_origem.json')
checks['all_five_reference_snapshots_match'] = len(manifest) == 5 and all(digest(R / 'dual/entrada_r009' / f['name']) == f['sha256'] for f in manifest)

transport = read('rede/execucao_01/resumo_transporte.json')
replay = read('rede/execucao_01/resumo_replay_causal.json')
audit = read('notas/revisao_rede.json')
checks['transport_conservation_and_ack_reconciliation'] = transport['sent'] - transport['deliberate_drops'] + transport['duplicate_forwards'] == transport['received_including_duplicates'] == 745 and transport['forwarded_receipts_reconciled'] and transport['receipts_acks_reconciled']
checks['own_transport_processes_closed_successfully'] = all(p['exitcode'] == 0 and not p['alive_after_join'] for p in read('rede/execucao_01/processos.json')['children'])
checks['independent_audit_all_pass_no_errors'] = audit['status'] == 'PASS' and all(audit['checks'].values()) and not audit['errors']
checks['audited_inputs_still_exact'] = all(digest(R / p) == h for p, h in audit['input_sha256'].items())
intervals = lines('rede/execucao_01/intervalos_controle.jsonl')
admissions = lines('rede/execucao_01/admissoes_replay.jsonl')
samples = lines('rede/execucao_01/planta_replay_causal.jsonl')
checks['complete_network_row_inventory'] = len(intervals) == replay['counts']['intervals'] == 11856 and len(admissions) == replay['counts']['admissions_replayed'] == 2235 and len(samples) == 9600
durations = Counter()
invalid = Counter()
for row in intervals:
    durations[row['policy']] += row['end_ns'] - row['start_ns']
    if row['remote_contract_active'] and row['active_contract_violations']:
        invalid[row['policy']] += row['end_ns'] - row['start_ns']
checks['three_complete_timelines_match_replay_and_auditor'] = len(durations) == 3 and all(d == 16000000000 for d in durations.values()) and all(invalid[p] == replay['policies'][p]['usage']['invalid_remote_active_ns'] == audit['policies'][p]['independent_active_invalid_ns_by_reason'].get('union_any_invalid', 0) for p in durations)
checks['strict_validity_and_fresh_generation_coverage'] = invalid['strict_contract_during_use'] == 0 and invalid['gated_r009_causal_replay'] == 100573974 and replay['fresh_command_before_generation_change']['covered_by_actual_receipt']
fixtures = read('rede/testes_fronteira.json')
checks['two_focal_boundary_cases_pass'] = fixtures['passed'] == 2 and fixtures['failed'] == 0 and all(t['passed'] for t in fixtures['tests'])
checks['evidence_scope_flags_preserved'] = not transport['X9_measured'] and not transport['physical_Ethernet_measured'] and not transport['model_inference_executed'] and not replay['physical_termination_latency_measured'] and not replay['online_plant_was_executed']

prior_hashes = {
    'Project_Beats_GPT_2031_R008_Completo.zip': 'da46902d42ea650ce3a661e1efa2d73b1cd68954a19762dcb6c4c9f2e267b8c7',
    'Project_Beats_GPT_2031_R008A_Completo.zip': '5ef2b790d297267e8d2c76963195b1ea61f5a51b56a9a9a00f0961258b83a6c1',
    'Project_Beats_GPT_2031_R008B_Completo.zip': '484fc96692184cc11298b06491f73f3b5142df853ed862ff7be1977f95a22330',
    'Project_Beats_GPT_2031_R009_Completo.zip': 'fe988d685c24381636144271863ee83600c61e8a1fc3e7e32c717ab70b0f32c8',
}
prior = {name: {'present': (R.parent / name).exists(), 'unchanged': digest(R.parent / name) == h if (R.parent / name).exists() else None} for name, h in prior_hashes.items()}
checks['available_prior_archives_unchanged'] = all(r['unchanged'] is True for r in prior.values() if r['present'])
details['prior_archive_observations'] = prior
details['counts'] = {'jobs': len(jobs), 'steps': len(steps), 'network_intervals': len(intervals), 'replayed_admissions': len(admissions), 'plant_samples': len(samples)}
out = {'round': 'R010', 'status': 'PASS' if all(checks.values()) else 'FAIL', 'checks': checks, 'passed': sum(checks.values()), 'failed': sum(not x for x in checks.values()), 'details': details, 'method': 'Artifact consistency and immutable-input hashes; no new experiment executed.'}
(R / 'VERIFICACAO_INTEGRACAO.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(out, ensure_ascii=False, indent=2))
if not all(checks.values()):
    raise SystemExit(1)
