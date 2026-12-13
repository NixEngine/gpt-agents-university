#!/usr/bin/env python3
"""Independent read-only review. Does not import politica.py or execute transport/plant."""
from pathlib import Path
from bisect import bisect_right
from collections import Counter
import json
import hashlib

HERE = Path(__file__).resolve().parent
NET = HERE.parent / 'rede'
NS = 1_000_000_000

def jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines()]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    cfg_paths = list(NET.glob('execucao_*/configuracao.json'))
    if len(cfg_paths) != 1:
        raise RuntimeError(f'Expected one completed run configuration, got {len(cfg_paths)}')
    data = cfg_paths[0].parent
    config = json.loads(cfg_paths[0].read_text())
    cfg, epoch, session = config['experiment'], config['epoch_ns'], config['session']
    policies = config['policy_names']
    legacy = 'gated_r009_causal_replay'
    strict = 'strict_contract_during_use'
    phases = {name: (round(a * NS), round(b * NS)) for a, b, name in cfg['phases']}
    revoke0, revoke1 = phases['authority_revoked']
    emergency0, emergency1 = phases['emergency_no_exploration']
    local_cuts = [epoch + x for x in [cfg['generation_change_ns'], revoke0, revoke1, emergency0, emergency1]]

    def context(now):
        t = now - epoch
        return {'body_generation': int(t >= cfg['generation_change_ns']),
                'authority_generation': int(t >= emergency0),
                'authority_allowed': not (revoke0 <= t < revoke1),
                'mode': 'emergency' if emergency0 <= t < emergency1 else 'normal'}

    def violations(m, now, active_session=session, active_epoch=epoch):
        # Fixtures use the same elapsed schedule but a different clock origin/session.
        c = context(now - active_epoch + epoch)
        reasons = []
        if m['schema_version'] != 2: reasons.append('schema_mismatch')
        if m['session'] != active_session or m['clock_domain'] != active_session: reasons.append('clock_or_session_mismatch')
        if m['issuer'] != 'brain_stub' or m['receiver'] != 'joint_stub': reasons.append('endpoint_mismatch')
        if now < m['issued_mono_ns']: reasons.append('not_yet_valid')
        if now >= m['expires_mono_ns']: reasons.append('expired')
        if m['expires_mono_ns'] <= m['issued_mono_ns']: reasons.append('invalid_time_window')
        if m['body_generation'] != c['body_generation']: reasons.append('body_generation_mismatch')
        if not c['authority_allowed'] or m['authority_generation'] != c['authority_generation']: reasons.append('authority_revoked_or_generation_mismatch')
        if c['mode'] not in m['allowed_modes']: reasons.append('mode_not_allowed_by_contract')
        if c['mode'] == 'emergency' and m['kind'] == 'exploration': reasons.append('exploration_forbidden_in_emergency')
        if not isinstance(m['target_rad'], (float, int)) or not (-float('inf') < m['target_rad'] < float('inf')): reasons.append('nonfinite_target')
        return sorted(reasons)

    inputs = [cfg_paths[0], data / 'receiver.jsonl', data / 'admissoes_replay.jsonl', data / 'intervalos_controle.jsonl', NET / 'testes_fronteira.json', NET / 'politica.py', NET / 'ensaio_udp.py']
    hashes = {str(p.relative_to(HERE.parent)): digest(p) for p in inputs}
    receipts = [r for r in jsonl(data / 'receiver.jsonl') if r['event'] == 'received_and_evaluated']
    intervals = jsonl(data / 'intervalos_controle.jsonl')
    replay_admissions = jsonl(data / 'admissoes_replay.jsonl')
    errors = []
    accepted = {p: [] for p in policies}
    for policy in policies:
        last_seq, last_message, last_arrival = -1, None, None
        for row in receipts:
            m, arrival, actual = row['message'], row['mono_ns'], row['decisions'][policy]
            why = [] if policy == 'sequence_only_hold' else violations(m, arrival)
            if m['sequence'] <= last_seq: why.append('non_increasing_sequence')
            expected_accept = not why
            if actual['accepted'] != expected_accept or sorted(actual['reasons']) != sorted(why):
                errors.append({'type': 'admission_mismatch', 'policy': policy, 'sequence': m['sequence']})
            if expected_accept:
                last_seq, last_message, last_arrival = m['sequence'], m, arrival
                accepted[policy].append(row)
            cached = actual['cache']
            if cached['last_accepted_sequence'] != last_seq or cached['cached_contract'] != last_message or cached['accepted_arrival_ns'] != last_arrival:
                errors.append({'type': 'receipt_cache_mismatch_or_rejection_renewal', 'policy': policy, 'sequence': m['sequence']})

    original_admissions = {(r['mono_ns'], policy): r['decisions'][policy] for r in receipts for policy in policies}
    replay_keys = []
    for row in replay_admissions:
        key = row['mono_ns'], row['policy']
        replay_keys.append(key)
        original, replayed = original_admissions[key], row['decision']
        if original['accepted'] != replayed['accepted'] or sorted(original['reasons']) != sorted(replayed['reasons']):
            errors.append({'type': 'transport_replay_admission_mismatch', 'policy': row['policy'], 'mono_ns': row['mono_ns']})
        for field in ['cached_contract', 'accepted_arrival_ns', 'last_accepted_sequence']:
            if original['cache'][field] != replayed['cache'][field]:
                errors.append({'type': 'transport_replay_admitted_cache_mismatch', 'policy': row['policy'], 'mono_ns': row['mono_ns'], 'field': field})
    if len(replay_keys) != len(original_admissions) or set(replay_keys) != set(original_admissions):
        errors.append({'type': 'transport_replay_admission_inventory_mismatch'})

    summaries = {}
    generation = epoch + cfg['generation_change_ns']
    for policy in policies:
        rows = [r for r in intervals if r['policy'] == policy]
        times = [r['mono_ns'] for r in accepted[policy]]
        exposure = Counter()
        remote_ns = 0
        fresh_before = []
        previous_end = epoch
        tombstone = False
        previous_arrival = None
        mode_mismatches = 0
        cache_mismatches = 0
        for row in rows:
            a, b, cache = row['start_ns'], row['end_ns'], row['cache']
            if a != previous_end or b <= a:
                errors.append({'type': 'interval_gap_overlap_or_reversal', 'policy': policy, 'start_ns': a, 'previous_end_ns': previous_end})
            previous_end = b
            idx = bisect_right(times, a) - 1
            prior = accepted[policy][idx] if idx >= 0 else None
            m = prior['message'] if prior else None
            arrival = prior['mono_ns'] if prior else None
            if cache['cached_contract'] != m or cache['accepted_arrival_ns'] != arrival:
                cache_mismatches += 1
            if arrival != previous_arrival:
                tombstone = False
                previous_arrival = arrival
            c = context(a)
            if row['context_start'] != c or row['context_last_ns'] != context(b - 1):
                errors.append({'type': 'local_context_mismatch', 'policy': policy, 'start_ns': a})
            expected_mode = 'local_initial' if m is None else 'remote_reference_hold'
            if m is not None and policy != 'sequence_only_hold':
                ordinary_invalid = m['body_generation'] != c['body_generation'] or a >= arrival + cfg['legacy_watchdog_ns']
                if policy == strict:
                    tombstone = tombstone or ordinary_invalid or bool(violations(m, a))
                    ordinary_invalid = ordinary_invalid or tombstone
                if not c['authority_allowed']: expected_mode = 'authority_passive'
                elif c['mode'] == 'emergency': expected_mode = 'emergency_fallback'
                elif ordinary_invalid: expected_mode = 'local_fallback'
            expected_remote = expected_mode == 'remote_reference_hold'
            if row['mode'] != expected_mode or row['remote_contract_active'] != expected_remote:
                mode_mismatches += 1
            expected_target = m['target_rad'] if expected_remote and m else 0.0
            if row['target_rad'] != expected_target:
                errors.append({'type': 'setpoint_mode_inconsistency', 'policy': policy, 'start_ns': a})
            if not row['remote_contract_active']:
                continue
            remote_ns += b - a
            if m is None or arrival > a:
                errors.append({'type': 'remote_without_prior_admission', 'policy': policy, 'start_ns': a})
                continue
            # Split only in auditor arithmetic to detect invalid interiors, even if endpoints match.
            cuts = sorted(set([a, b] + [t for t in local_cuts + [m['issued_mono_ns'], m['expires_mono_ns']] if a < t < b]))
            found = set()
            for lo, hi in zip(cuts, cuts[1:]):
                why = violations(m, lo)
                if why: exposure['union_any_invalid'] += hi - lo
                for reason in why:
                    exposure[reason] += hi - lo
                    found.add(reason)
            if found != set(row['active_contract_violations']):
                errors.append({'type': 'reported_active_reasons_mismatch', 'policy': policy, 'start_ns': a, 'independent': sorted(found), 'reported': row['active_contract_violations']})
            if b == generation and a < generation and arrival < generation < m['expires_mono_ns']:
                fresh_before.append({'sequence': m['sequence'], 'arrival_ns': arrival, 'expires_ns': m['expires_mono_ns'], 'interval_start_ns': a, 'interval_end_ns': b})
        if previous_end != epoch + round(cfg['duration_s'] * NS):
            errors.append({'type': 'incomplete_run_coverage', 'policy': policy})
        if mode_mismatches or cache_mismatches:
            errors.append({'type': 'replay_state_mismatch', 'policy': policy, 'modes': mode_mismatches, 'cache': cache_mismatches})
        after_generation = [r for r in rows if r['start_ns'] == generation]
        summaries[policy] = {'intervals_checked': len(rows), 'receipts_checked': len(receipts), 'accepted_packets': len(accepted[policy]),
                             'accepted_semantic_violation_packets_independent': sum(bool(violations(r['message'], r['mono_ns'])) for r in accepted[policy]),
                             'active_remote_duration_ns': remote_ns, 'independent_active_invalid_ns_by_reason': dict(exposure),
                             'mode_mismatches': mode_mismatches, 'cache_mismatches': cache_mismatches,
                             'fresh_command_immediately_before_generation': fresh_before,
                             'generation_boundary_first_interval': [{k: r[k] for k in ['start_ns', 'end_ns', 'mode', 'remote_contract_active']} for r in after_generation]}

    fixtures = json.loads((NET / 'testes_fronteira.json').read_text())
    fixture_checks = []
    for fixture in fixtures['tests']:
        m = fixture['contract']
        rows = fixture['strict_intervals']
        invalid_ns = 0
        preserved_valid_service = all(r['remote_contract_active'] == (not violations(m, r['start_ns'], m['session'], 0)) for r in rows)
        for row in rows:
            if not row['remote_contract_active']: continue
            a, b = row['start_ns'], row['end_ns']
            cuts = sorted(set([a, b] + [x for x in [m['issued_mono_ns'], m['expires_mono_ns'], cfg['generation_change_ns'], revoke0, revoke1, emergency0, emergency1] if a < x < b]))
            for lo, hi in zip(cuts, cuts[1:]):
                if violations(m, lo, m['session'], 0): invalid_ns += hi - lo
        fixture_checks.append({'name': fixture['name'], 'strict_invalid_active_ns_independent': invalid_ns,
                               'admitted_before_use': fixture['arrival_ns'] <= rows[0]['start_ns'],
                               'valid_service_preserved_until_invalidation': preserved_valid_service,
                               'strict_full_contract_preserved': all(r['cache']['cached_contract'] == m for r in rows)})
    original_unchanged = all(digest(HERE.parent / name) == value for name, value in hashes.items())
    checks = {
        'independent_admission_cache_mode_and_context_match': not errors,
        'strict_zero_active_invalid_nanoseconds': not summaries[strict]['independent_active_invalid_ns_by_reason'],
        'strict_fresh_command_generation_case_observed': bool(summaries[strict]['fresh_command_immediately_before_generation']),
        'strict_generation_boundary_not_remote': bool(summaries[strict]['generation_boundary_first_interval']) and all(not r['remote_contract_active'] for r in summaries[strict]['generation_boundary_first_interval']),
        'legacy_exposes_TTL_lacuna': summaries[legacy]['independent_active_invalid_ns_by_reason'].get('expired', 0) > 0,
        'offline_boundary_fixtures_independently_valid': len(fixture_checks) == 2 and all(r['strict_invalid_active_ns_independent'] == 0 and r['admitted_before_use'] and r['strict_full_contract_preserved'] and r['valid_service_preserved_until_invalidation'] for r in fixture_checks),
        'original_files_unchanged': original_unchanged}
    output = {'status': 'PASS' if all(checks.values()) else 'FAIL', 'method': 'Independent integer-nanosecond audit; no imports of examined policy, no network or plant rerun.',
              'scope': 'Recorded admissions and active intervals in the numerical replay; not physical timing qualification.',
              'checks': checks, 'errors': errors, 'policies': summaries, 'replayed_admission_records_independently_compared': len(replay_admissions), 'fixture_checks': fixture_checks, 'input_sha256': hashes,
              'limitations': ['Generation and authority schedule are injected local test events.', 'Exact subinterval invalidation does not measure physical interrupt or actuation latency.', 'One finite network realization plus two deterministic boundary fixtures; no general real-time guarantee.']}
    (HERE / 'revisao_rede.json').write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': output['status'], 'checks': checks, 'errors': errors[:10], 'policies': summaries}, ensure_ascii=False, indent=2))
    if not all(checks.values()): raise SystemExit(1)

if __name__ == '__main__':
    main()
