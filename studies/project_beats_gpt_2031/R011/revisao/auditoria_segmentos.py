#!/usr/bin/env python3
"""Independent accounting of recorded service segments; never runs a scheduler."""
from pathlib import Path
from collections import defaultdict, Counter
import csv
import hashlib
import json
import math

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'reserva'
DT = .005
DURATION = 10.0
TIME_TOL = 1e-9
WORK_TOL = 1e-7
SINGLE_RATE = 500.0
QUOTA = {'cerebellum': .7, 'brain': 1.8}
RESERVED = 'SINGLE_RESERVED_BORROW'
POLICIES = ['SINGLE_EDF', 'SPLIT_FIXED', RESERVED]
LOADS = [1.0, 1.25, 1.5, 2.0]

def read_csv(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def number(row, name, fallback=None):
    value = row.get(name, fallback)
    return None if value in ('', None) else float(value)

def job_id(row):
    return int(row.get('id', row.get('job_id')))

def tick_id(row):
    return int(row.get('tick_id', row.get('tick')))

def truth(value):
    return value is True or str(value).lower() == 'true'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    input_paths = [DATA / n for n in ['segmentos_completos.csv', 'tarefas_completas.csv', 'passos_completos.csv', 'configuracao.json']]
    input_paths += sorted(DATA.glob('*.py'))
    input_paths += [DATA / 'entrada_r010' / n for n in ['configuracao.json', 'tarefas_completas.csv']]
    hashes = {str(p.relative_to(HERE.parent)): digest(p) for p in input_paths}
    segments, jobs, steps = [read_csv(DATA / n) for n in ['segmentos_completos.csv', 'tarefas_completas.csv', 'passos_completos.csv']]
    reference = read_csv(DATA / 'entrada_r010' / 'tarefas_completas.csv')
    source_config = json.loads((DATA / 'entrada_r010' / 'configuracao.json').read_text())
    assert source_config['dt_s'] == DT and source_config['seconds_per_scenario'] == DURATION
    issues = Counter()
    examples = []
    def fail(kind, **detail):
        issues[kind] += 1
        if len(examples) < 40: examples.append({'kind': kind, **detail})
    def near(left, right, tolerance=WORK_TOL):
        return abs(left - right) <= tolerance
    def key(row):
        return row['policy'], float(row['load_multiplier'])

    sj, ss, st = defaultdict(list), defaultdict(list), defaultdict(list)
    for row in jobs: sj[key(row)].append(row)
    for row in segments: ss[key(row)].append(row)
    for row in steps: st[key(row)].append(row)
    expected_scenarios = {(p, load) for p in POLICIES for load in LOADS}
    if set(sj) != expected_scenarios or set(ss) != expected_scenarios or set(st) != expected_scenarios:
        fail('scenario_inventory')

    reference_input = {job_id(j): j for j in reference if j['policy'] == 'SINGLE_EDF' and float(j['load_multiplier']) == 1.0}
    old_baselines = {(r['policy'], float(r['load_multiplier']), job_id(r)): r for r in reference if r['policy'] in ['SINGLE_EDF', 'SPLIT_FIXED']}
    source_matches = 0
    baseline_matches = 0
    scenario_results = []
    role_results = []
    global_max_single_overlap_s = 0.0
    global_max_single_tick_work = 0.0
    global_max_segment_work_residual = 0.0

    for policy, load in sorted(expected_scenarios):
        js, segs, ticks = sj[policy, load], ss[policy, load], st[policy, load]
        jmap = {job_id(j): j for j in js}
        if len(jmap) != len(js) or set(jmap) != set(reference_input): fail('job_inventory', policy=policy, load=load)
        for ident, j in jmap.items():
            old = reference_input[ident]
            matches = j['role'] == old['role'] and j['mode'] == old['mode'] and near(number(j, 'release_s'), number(old, 'release_s'), TIME_TOL) and near(number(j, 'deadline_s'), number(old, 'deadline_s'), TIME_TOL) and near(number(j, 'work_units'), load * number(old, 'work_units'))
            if not matches: fail('arrival_work_deadline_changed', policy=policy, load=load, job=ident)
            else: source_matches += 1
            if abs(number(j, 'release_s') / DT - round(number(j, 'release_s') / DT)) * DT > TIME_TOL:
                fail('arrival_not_tick_aligned', policy=policy, load=load, job=ident)
            old_baseline = old_baselines.get((policy, load, ident))
            if old_baseline:
                same = j['status'] == old_baseline['status']
                for field in ['start_s', 'end_s', 'remaining']:
                    x, y = number(j, field), number(old_baseline, field)
                    same = same and ((x is None and y is None) or (x is not None and y is not None and near(x, y, TIME_TOL if field.endswith('_s') else WORK_TOL)))
                if not same: fail('R010_baseline_changed', policy=policy, load=load, job=ident)
                else: baseline_matches += 1

        resources = defaultdict(list)
        by_tick = defaultdict(list)
        served = Counter()
        first_service, last_service = {}, {}
        for s in segs:
            ident, tick = int(s['job_id']), tick_id(s)
            a, b, units, rate = [float(s[f]) for f in ['start_s', 'end_s', 'service_units', 'capacity_rate_units_s']]
            if ident not in jmap:
                fail('unknown_job', policy=policy, load=load, job=ident); continue
            j = jmap[ident]
            expected_rate = SINGLE_RATE if policy != 'SPLIT_FIXED' else (360.0 if s['role'] == 'brain' else 140.0)
            if b <= a or units <= 0 or not near(rate, expected_rate): fail('segment_rate_or_duration', policy=policy, load=load, job=ident)
            residual = abs(units - expected_rate * (b - a))
            global_max_segment_work_residual = max(global_max_segment_work_residual, residual)
            if residual > WORK_TOL: fail('work_not_rate_times_duration', policy=policy, load=load, job=ident)
            if a < tick * DT - TIME_TOL or b > (tick + 1) * DT + TIME_TOL or not (0 <= tick < round(DURATION / DT)):
                fail('segment_crosses_tick_or_horizon', policy=policy, load=load, job=ident)
            if s['role'] != j['role'] or a < number(j, 'release_s') - TIME_TOL:
                fail('role_mismatch_or_service_before_arrival', policy=policy, load=load, job=ident)
            close = number(j, 'end_s')
            if close is not None and b > close + TIME_TOL: fail('service_after_job_close', policy=policy, load=load, job=ident)
            resources[s['resource_id']].append(s)
            by_tick[tick].append(s)
            served[ident] += units
            first_service[ident] = min(first_service.get(ident, a), a)
            last_service[ident] = max(last_service.get(ident, b), b)
        if policy != 'SPLIT_FIXED' and len(resources) != 1: fail('multiple_resources_disguised_as_single', policy=policy, load=load)
        if policy == 'SPLIT_FIXED' and len(resources) != 2: fail('split_resource_inventory', load=load)
        for resource, rsegs in resources.items():
            ordered = sorted(rsegs, key=lambda x: (float(x['start_s']), float(x['end_s'])))
            for prev, cur in zip(ordered, ordered[1:]):
                overlap = max(0.0, float(prev['end_s']) - float(cur['start_s']))
                if policy != 'SPLIT_FIXED': global_max_single_overlap_s = max(global_max_single_overlap_s, overlap)
                if overlap > TIME_TOL: fail('simultaneous_service_on_same_resource', policy=policy, load=load, resource=resource, overlap_s=overlap)
            if policy == 'SPLIT_FIXED' and len({s['role'] for s in ordered}) != 1: fail('split_lane_changes_role', load=load, resource=resource)

        # Independent remaining-work ledger, only advanced by recorded service.
        remaining = {ident: number(j, 'work_units') for ident, j in jmap.items()}
        def eligible(at, role=None):
            result = []
            for ident, j in jmap.items():
                if role is not None and j['role'] != role: continue
                if number(j, 'release_s') > at + TIME_TOL or remaining[ident] <= WORK_TOL: continue
                if j['status'] == 'cancelled_mode_change' and number(j, 'end_s') <= at + TIME_TOL: continue
                result.append(ident)
            return result
        own_totals, borrowed_totals = Counter(), Counter()
        ceded_when_donor_busy = 0
        per_tick = []
        stepmap = {tick_id(s): s for s in ticks}
        if set(stepmap) != set(range(round(DURATION / DT))): fail('tick_inventory', policy=policy, load=load)
        for tick in range(round(DURATION / DT)):
            t = tick * DT
            demand = {role: sum(remaining[i] for i in eligible(t, role)) for role in QUOTA}
            this = sorted(by_tick[tick], key=lambda s: (float(s['start_s']), float(s['end_s']), s['resource_id']))
            own, borrowed = Counter(), Counter()
            phase_rank = -1
            total = sum(float(s['service_units']) for s in this)
            if policy != 'SPLIT_FIXED': global_max_single_tick_work = max(global_max_single_tick_work, total)
            if total > 2.5 + WORK_TOL: fail('tick_capacity_exceeded', policy=policy, load=load, tick=tick, units=total)
            for s in this:
                ident, role, at, units, cls = int(s['job_id']), s['role'], float(s['start_s']), float(s['service_units']), s['service_class']
                role_filter = None if policy == 'SINGLE_EDF' else role
                pending = eligible(at, role_filter)
                expected_job = min(pending, key=lambda i: (number(jmap[i], 'deadline_s'), i)) if pending else None
                if expected_job != ident: fail('service_not_eligible_EDF_job', policy=policy, load=load, tick=tick, job=ident, expected=expected_job)
                if policy == RESERVED:
                    rank = {'reserved_fast': 0, 'reserved_brain': 1, 'borrow_idle': 2}.get(cls, -1)
                    if rank < phase_rank or rank < 0: fail('reserved_stage_order', load=load, tick=tick)
                    phase_rank = max(phase_rank, rank)
                    if cls in ['reserved_fast', 'reserved_brain']:
                        required_role = 'cerebellum' if cls == 'reserved_fast' else 'brain'
                        if role != required_role: fail('quota_wrong_owner', load=load, tick=tick)
                        own[role] += units
                    elif cls == 'borrow_idle':
                        donor = 'brain' if role == 'cerebellum' else 'cerebellum'
                        if s.get('quota_donor_role') != donor:
                            fail('borrow_donor_label_mismatch', load=load, tick=tick)
                        if eligible(at, donor):
                            ceded_when_donor_busy += 1
                            fail('borrowing_while_donor_has_backlog', load=load, tick=tick, donor=donor)
                        borrowed[role] += units
                remaining[ident] -= units
                if remaining[ident] < -WORK_TOL: fail('job_overserved', policy=policy, load=load, job=ident)
            if policy == RESERVED:
                for role in QUOTA:
                    if not near(own[role], min(QUOTA[role], demand[role])): fail('own_reservation_not_exercised_exactly', load=load, tick=tick, role=role)
                    donor = 'brain' if role == 'cerebellum' else 'cerebellum'
                    if borrowed[role] > QUOTA[donor] - own[donor] + WORK_TOL: fail('borrow_exceeds_idle_donor_quota', load=load, tick=tick, role=role)
                    own_totals[role] += own[role]; borrowed_totals[role] += borrowed[role]
                if not near(total, min(2.5, sum(demand.values()))): fail('reserved_not_work_conserving', load=load, tick=tick)
            step = stepmap.get(tick, {})
            if 'supplied_work_units' in step and not near(total, number(step, 'supplied_work_units')): fail('tick_ledger_disagrees_with_segments', policy=policy, load=load, tick=tick)
            basic_fields = {
                'time_s': t, 'tick_end_s': t + DT,
                'resource_count': 2 if policy == 'SPLIT_FIXED' else 1,
                'available_work_units': 2.5, 'unused_capacity_work_units': 2.5 - total,
                'total_compute_assumed_w': 25.0, 'compute_assumed_wh': 25 * DT / 3600,
                'brain_pending_before_units': demand['brain'], 'fast_pending_before_units': demand['cerebellum'],
                'credit_carried_to_next_tick': 0.0}
            for field, expected in basic_fields.items():
                value = number(step, field)
                if value is None or not near(value, expected, TIME_TOL if field.endswith('_s') or field.endswith('_wh') else WORK_TOL):
                    fail('tick_field_disagrees', policy=policy, load=load, tick=tick, field=field)
            supplied_by_role = {role: sum(float(s['service_units']) for s in this if s['role'] == role) for role in QUOTA}
            for role, prefix in [('brain', 'brain'), ('cerebellum', 'fast')]:
                if not near(number(step, prefix + '_pending_end_units'), max(0.0, demand[role] - supplied_by_role[role])):
                    fail('end_backlog_disagrees', policy=policy, load=load, tick=tick, role=role)
            if policy != 'SPLIT_FIXED':
                busy_end = max((float(s['end_s']) for s in this), default=t)
                if not near(busy_end, t + total / SINGLE_RATE, TIME_TOL) or not near(number(step, 'serial_busy_end_s'), busy_end, TIME_TOL):
                    fail('serial_elapsed_time_not_conserved', policy=policy, load=load, tick=tick)
            if policy == RESERVED:
                reserved_fields = {
                    'brain_quota_units': 1.8, 'fast_quota_units': .7,
                    'brain_reserved_served_units': own['brain'], 'fast_reserved_served_units': own['cerebellum'],
                    'brain_quota_unused_units': 1.8 - own['brain'], 'fast_quota_unused_units': .7 - own['cerebellum'],
                    'brain_pending_before_borrow_units': max(0.0, demand['brain'] - own['brain']),
                    'fast_pending_before_borrow_units': max(0.0, demand['cerebellum'] - own['cerebellum']),
                    'brain_borrowed_from_fast_units': borrowed['brain'], 'fast_borrowed_from_brain_units': borrowed['cerebellum'],
                    'borrow_stage_start_s': t + sum(own.values()) / SINGLE_RATE}
                for field, expected in reserved_fields.items():
                    value = number(step, field)
                    if value is None or not near(value, expected, TIME_TOL if field.endswith('_s') else WORK_TOL):
                        fail('quota_ledger_disagrees_with_segments', policy=policy, load=load, tick=tick, field=field)
            per_tick.append({'tick': tick, 'supplied': total, 'unused_capacity': max(0.0, 2.5 - total)})

        missed, late_completed, cancelled, pending_end = 0, 0, 0, 0
        for ident, j in jmap.items():
            work, left = number(j, 'work_units'), number(j, 'remaining')
            if not near(work, served[ident] + left) or not near(left, remaining[ident]): fail('job_work_conservation', policy=policy, load=load, job=ident)
            if 'completed_work_units' in j and not near(number(j, 'completed_work_units'), served[ident]): fail('reported_completed_work_disagrees', policy=policy, load=load, job=ident)
            first, end = number(j, 'start_s'), number(j, 'end_s')
            if (first is None) != (ident not in first_service) or (first is not None and not near(first, first_service[ident], TIME_TOL)):
                fail('job_start_disagrees_with_segments', policy=policy, load=load, job=ident)
            if j['status'] == 'complete' and (not near(left, 0) or end is None or not near(end, last_service.get(ident, -1), TIME_TOL)):
                fail('completion_disagrees_with_service', policy=policy, load=load, job=ident)
            on_time = j['status'] == 'complete' and end <= number(j, 'deadline_s') + TIME_TOL
            missed += not on_time
            late_completed += j['status'] == 'complete' and not on_time
            cancelled += j['status'] == 'cancelled_mode_change'
            pending_end += j['status'] == 'pending_end'
            if 'deadline_missed' in j and truth(j['deadline_missed']) != (not on_time): fail('deadline_metric_hides_unfinished', policy=policy, load=load, job=ident)
            if j['status'] == 'cancelled_mode_change':
                boundaries = [float(x[1]) for x in source_config['phases'][:-1]]
                if not any(near(end, b, TIME_TOL) for b in boundaries): fail('cancellation_not_at_mode_transition', policy=policy, load=load, job=ident)
                if number(j, 'cancel_s') is not None and not near(number(j, 'cancel_s'), end, TIME_TOL): fail('cancel_time_disagrees', policy=policy, load=load, job=ident)
                if not j.get('cancel_reason'): fail('missing_cancel_reason', policy=policy, load=load, job=ident)
            close = end if end is not None else DURATION
            if truth(j['deadline_due_at_close']) != (number(j, 'deadline_s') <= close + TIME_TOL): fail('deadline_due_at_close_mismatch', policy=policy, load=load, job=ident)
            if truth(j['already_late_at_close']) != (number(j, 'deadline_s') < close - TIME_TOL): fail('already_late_at_close_mismatch', policy=policy, load=load, job=ident)
        for mode in source_config['modes']:
            for role in QUOTA:
                selected = [j for j in js if j['mode'] == mode and j['role'] == role]
                role_results.append({'policy': policy, 'load': load, 'mode': mode, 'role': role, 'released': len(selected),
                                     'on_time': sum(j['status'] == 'complete' and number(j, 'end_s') <= number(j, 'deadline_s') + TIME_TOL for j in selected),
                                     'late_completed': sum(j['status'] == 'complete' and number(j, 'end_s') > number(j, 'deadline_s') + TIME_TOL for j in selected),
                                     'cancelled': sum(j['status'] == 'cancelled_mode_change' for j in selected),
                                     'pending_end': sum(j['status'] == 'pending_end' for j in selected),
                                     'requested_work_units': sum(number(j, 'work_units') for j in selected),
                                     'served_work_units': sum(served[job_id(j)] for j in selected)})
        scenario_results.append({'policy': policy, 'load': load, 'jobs': len(js), 'segments': len(segs), 'ticks': len(ticks),
                                 'resource_count': len(resources), 'served_work_units': sum(served.values()),
                                 'unused_tick_capacity_work_units': sum(r['unused_capacity'] for r in per_tick),
                                 'on_time': len(js) - missed, 'missed_including_cancelled_pending': missed,
                                 'late_completed': late_completed, 'cancelled': cancelled, 'pending_end': pending_end,
                                 'reservation_own_service_units': dict(own_totals), 'borrowed_service_units': dict(borrowed_totals),
                                 'borrow_events_with_busy_donor': ceded_when_donor_busy})

    unchanged = all(digest(HERE.parent / name) == sha for name, sha in hashes.items())
    if not unchanged: fail('inputs_changed_during_audit')
    result = {'status': 'PASS' if not issues else 'FAIL', 'method': 'Independent segment and job ledger; no import or execution of examined scheduling code.',
              'time_tolerance_s': TIME_TOL, 'work_tolerance_units': WORK_TOL, 'scenario_count': len(scenario_results),
              'jobs_checked': len(jobs), 'segments_checked': len(segments), 'ticks_checked': len(steps),
              'R010_input_rows_matched_with_scaled_work': source_matches, 'R010_fixed_baseline_rows_matched': baseline_matches,
              'max_single_resource_overlap_s': global_max_single_overlap_s,
              'max_single_tick_service_units': global_max_single_tick_work,
              'max_segment_work_rate_duration_residual_units': global_max_segment_work_residual,
              'issue_counts': dict(issues), 'issue_examples': examples, 'scenarios': scenario_results, 'roles': role_results,
              'inputs_sha256': hashes, 'input_files_unchanged': unchanged,
              'limits': ['Synthetic work units and linear rates; no measured CPU/NPU power, inference, context-switch or memory cost.',
                         'Release times in this trace align with the 5 ms grid; arbitrary asynchronous releases not tested.',
                         'Logical reservation does not establish physical fault isolation or persistence after loss of the shared executor.',
                         'Canceled or unfinished jobs count as missed service, independently of whether cancellation protects the system.']}
    (HERE / 'auditoria_segmentos.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({k: result[k] for k in ['status', 'scenario_count', 'jobs_checked', 'segments_checked', 'ticks_checked', 'R010_input_rows_matched_with_scaled_work', 'R010_fixed_baseline_rows_matched', 'max_single_resource_overlap_s', 'max_single_tick_service_units', 'max_segment_work_rate_duration_residual_units', 'issue_counts', 'issue_examples', 'scenarios']}, indent=2, ensure_ascii=False))
    if issues: raise SystemExit(1)

if __name__ == '__main__':
    main()
