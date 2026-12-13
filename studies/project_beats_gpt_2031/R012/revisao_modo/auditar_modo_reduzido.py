#!/usr/bin/env python3
"""Read-only audit of supplied results; received source is parsed, never executed."""
from pathlib import Path
from collections import Counter
import ast
import hashlib
import json
import math
import statistics

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'recebido' / 'extraido' / 'GPT2031-X9-R009-20261213'

def read_json(relative):
    return json.loads((SOURCE / relative).read_text())

def read_jsonl(relative):
    return [json.loads(line) for line in (SOURCE / relative).read_text().splitlines()]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    names = [
        'scripts/ensaio_modo_reduzido.py', 'scripts/hook_modo_reduzido.json',
        '05_modo_reduzido/queries.jsonl', '05_modo_reduzido/resumo_modo_reduzido.json',
        '05_modo_reduzido/service_stats.json', '05_modo_reduzido/worker_exploration.json',
        '05_modo_reduzido/worker_nonessential.json', '05_telemetria_modo_reduzido/resumo.json',
        '05_telemetria_modo_reduzido/eventos.jsonl', '05_telemetria_modo_reduzido/hook.stdout',
        '05_telemetria_modo_reduzido/hook.stderr', '06_inventario_fisico_e_limites.json']
    hashes = {n: sha(SOURCE / n) for n in names}
    queries = read_jsonl('05_modo_reduzido/queries.jsonl')
    summary = read_json('05_modo_reduzido/resumo_modo_reduzido.json')
    service = read_json('05_modo_reduzido/service_stats.json')
    exploration = read_json('05_modo_reduzido/worker_exploration.json')
    nonessential = read_json('05_modo_reduzido/worker_nonessential.json')
    telemetry = read_json('05_telemetria_modo_reduzido/resumo.json')
    events = read_jsonl('05_telemetria_modo_reduzido/eventos.jsonl')
    inventory = read_json('06_inventario_fisico_e_limites.json')
    stdout_summary = read_json('05_telemetria_modo_reduzido/hook.stdout')
    source_text = (SOURCE / 'scripts/ensaio_modo_reduzido.py').read_text()
    tree = ast.parse(source_text)  # Static parsing only; no import/exec of received code.

    def expected(seq):
        return 'NOMINAL' if seq < 15 else 'REDUCED_CONTAINMENT' if seq < 40 else 'RECOVERED'

    phase_counts = Counter(q['mode'] for q in queries)
    rtts = [q['rtt_ms'] for q in queries]
    mode_stats = {}
    for mode in ['NOMINAL', 'REDUCED_CONTAINMENT', 'RECOVERED']:
        rows = [q for q in queries if q['mode'] == mode]
        mode_stats[mode] = {'queries': len(rows), 'verified_flags_true': sum(q['verified'] is True for q in rows),
                            'first_query_s': min(q['t_s'] for q in rows), 'last_query_s': max(q['t_s'] for q in rows),
                            'rtt_recorded_ms': {'min': min(q['rtt_ms'] for q in rows), 'median': statistics.median(q['rtt_ms'] for q in rows), 'max': max(q['rtt_ms'] for q in rows)}}
    static_workers = []
    for func in [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ['exploration_worker', 'nonessential_worker']]:
        phases = sorted({n.value.value for n in ast.walk(func) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str) and any(isinstance(t, ast.Name) and t.id == 'phase' for t in n.targets)})
        paused_continue = any(isinstance(n, ast.If) and ast.unparse(n.test) == "phase == 'paused'" and any(isinstance(x, ast.Continue) for x in n.body) for n in ast.walk(func))
        static_workers.append({'function': func.name, 'phase_values_assigned': phases, 'paused_branch_continues_before_work_and_counters': paused_continue,
                               'interpretation': 'Zero paused-work counter follows the branch structure; it is not a timestamped measurement of quiescence immediately after the coordinator signal.'})
    ok_assignments = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'ok' for t in n.targets)]
    checked_reply_fields = sorted({n.slice.value for assignment in ok_assignments for n in ast.walk(assignment.value) if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and n.value.id == 'resp' and isinstance(n.slice, ast.Constant)})
    hook_ends = [e for e in events if e['kind'] == 'hook_end']
    checks = {
        '50_unique_contiguous_query_sequences': len(queries) == 50 and [q['seq'] for q in queries] == list(range(50)),
        '50_recorded_verified_flags': all(q['verified'] is True for q in queries),
        'modes_15_25_10': dict(phase_counts) == {'NOMINAL': 15, 'REDUCED_CONTAINMENT': 25, 'RECOVERED': 10},
        'sequence_mode_and_pause_flags_consistent': all(q['mode'] == expected(q['seq']) and q['exploration_paused'] == (15 <= q['seq'] < 40) and q['nonessential_paused'] == (15 <= q['seq'] < 40) for q in queries),
        'query_times_increase': all(a['t_s'] < b['t_s'] for a, b in zip(queries, queries[1:])),
        'rtt_values_finite_positive': all(math.isfinite(v) and v > 0 for v in rtts),
        'summary_counts_reconciled': summary['queries_sent'] == len(queries) and summary['queries_verified'] == sum(q['verified'] for q in queries) and summary['reduced_mode_queries_verified'] == mode_stats['REDUCED_CONTAINMENT']['verified_flags_true'] == 25,
        'service_count_matches_queries': service['requests_handled'] == len(queries) == 50,
        'reported_worker_counters_match_summary': summary['exploration_worker'] == exploration and summary['nonessential_worker'] == nonessential and summary['perception_service'] == service,
        'reported_pause_counters_zero': exploration['ticks_while_paused'] == 0 and nonessential['ops_while_paused'] == 0,
        'workers_have_nominal_and_recovery_work': exploration['ticks_nominal'] > 0 and exploration['ticks_recovered'] > 0 and nonessential['ops_nominal'] > 0 and nonessential['ops_recovered'] > 0,
        'summary_rtt_matches_recorded_rtt': all(abs(summary['rtt_ms'][key] - value) < 1e-12 for key, value in [('min', min(rtts)), ('median', statistics.median(rtts)), ('max', max(rtts))]),
        'hook_stdout_matches_saved_summary': stdout_summary == summary,
        'three_child_exits_zero_aggregate_reported': summary['all_own_processes_exit_zero'] is True,
        'hook_and_collector_exit_zero': telemetry['collector_exit_code'] == 0 and telemetry['hook']['exit_code'] == 0 and len(hook_ends) == 1 and hook_ends[0]['exit_code'] == 0,
        'hook_finished_before_cleanup_without_signals': telemetry['hook']['completed_before_cleanup'] is True and telemetry['hook']['signals_to_own_process_group'] == [],
        'hook_stderr_empty': (SOURCE / '05_telemetria_modo_reduzido/hook.stderr').read_text() == '',
        'static_pause_guard_present_in_both_workers': len(static_workers) == 2 and all(x['paused_branch_continues_before_work_and_counters'] for x in static_workers),
        'inputs_unchanged': all(sha(SOURCE / n) == digest for n, digest in hashes.items())}
    physical = inventory['step6_physical_robotics_hardware']
    result = {
        'status': 'CONSISTENT_WITH_DECLARED_SYNTHETIC_SERVICE_SCOPE' if all(checks.values()) else 'INCONSISTENCY_FOUND',
        'scope': 'Read-only review of received logs and static source. No received script imported or executed; no repeat of the experiment.',
        'checks': checks, 'mode_stats': mode_stats,
        'all_queries_recorded_rtt_ms': {'min': min(rtts), 'median': statistics.median(rtts), 'max': max(rtts)},
        'worker_exploration': exploration, 'worker_nonessential': nonessential, 'service_stats': service,
        'static_analysis': {'workers': static_workers, 'reply_fields_checked_by_received_verifier': checked_reply_fields,
                            'query_log_fields': sorted(queries[0]), 'raw_full_reply_not_preserved_in_query_log': 'synthetic_perception' not in queries[0],
                            'service_pause_flags_source': 'Coordinator pause/resume Events, not worker acknowledgement.',
                            'perception_values_source': 'Constant synthetic joint angle (0.0 or 0.15) and heartbeat_ok=True; no physical sensor input.'},
        'process_evidence': {'child_process_count_from_source': 3, 'aggregate_all_exit_zero': summary['all_own_processes_exit_zero'],
                             'per_child_pid_exit_records_available': False, 'hook_exit_code': telemetry['hook']['exit_code'],
                             'collector_exit_code': telemetry['collector_exit_code'], 'collector_samples': telemetry['samples'],
                             'collector_elapsed_s': telemetry['elapsed_collection_and_cleanup_s'],
                             'caution': 'Collector observation lasts 13 s; query records cover approximately 0–9.8 s. Collector elapsed is not proof of 13 s continuous service.'},
        'physical_scope_from_inventory': {k: physical[k] for k in ['ttyACM0_present', 'ttyACM0_probed', 'motors_connected', 'encoders_connected', 'imu_connected', 'torque_sensors_connected', 'battery_packs_connected', 'controlled_psu_connected', 'electronic_load_connected', 'external_wall_meter_active_in_session']},
        'local_llm_runner_reported_executed': inventory['step4_local_llm_runner_check']['executed'],
        'what_persisted': 'Synthetic UDP state/perception reply service on localhost while two synthetic workers were logically paused and later resumed.',
        'not_demonstrated': ['LLM inference or conversational agent persistence', 'RAM/weight/state migration or model failover',
                             'Zero work after the exact pause signal or a bound on worker quiescence latency',
                             'Continuous availability beyond the sampled 50 requests', 'Physical perception, gait, torque, battery survival or actuator isolation',
                             'Energy savings of reduced mode attributable to this service'],
        'evidence_gaps': ['No timestamped worker pause acknowledgements or execution segments; paused-work counters are structurally zero once the paused branch is entered.',
                          'A pause signal arriving during one math iteration may be noticed only on the next loop; that iteration remains labeled nominal.',
                          'Per-query log preserves verification result and selected fields, not full reply/heartbeat/service_seq or raw send/receive timestamps.',
                          'Child success is aggregated in a boolean; separate per-child exit records are not supplied.'],
        'input_sha256': hashes}
    (HERE / 'auditoria_modo_reduzido.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ['status', 'checks', 'mode_stats', 'process_evidence', 'static_analysis']}, ensure_ascii=False, indent=2))
    if not all(checks.values()): raise SystemExit(1)

if __name__ == '__main__':
    main()
