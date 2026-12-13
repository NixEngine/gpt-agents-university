#!/usr/bin/env python3
"""Read-only timing audit of recorded packet arrivals and existing plant traces.

Does not import or run the network experiment, change admission decisions,
rerun the plant, or modify existing evidence. Only writes this audit's outputs.
"""
from pathlib import Path
from bisect import bisect_right
from collections import Counter
import hashlib
import json

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'execucao_01'

def read(name):
    return [json.loads(s) for s in (OUT / name).read_text().splitlines()]

def conditions(t_ns):
    return {'body_generation': int(t_ns >= 8_000_000_000),
            'authority_generation': int(t_ns >= 11_000_000_000),
            'authority_allowed': not (9_500_000_000 <= t_ns < 11_000_000_000),
            'emergency': 11_000_000_000 <= t_ns < 13_000_000_000}

def main():
    cfg = json.loads((OUT / 'configuracao.json').read_text())
    net_cfg = cfg['experiment']
    assert net_cfg['duration_s'] == 16 and net_cfg['fallback_after_ms'] == 150
    start_ns = cfg['start_mono_ns']
    end_ns = round(net_cfg['duration_s'] * 1e9)
    fallback_ns = round(net_cfg['fallback_after_ms'] * 1e6)
    packets = [r for r in read('receiver.jsonl') if r['event'] == 'received_and_evaluated']
    replay = read('plant_causal_replay.jsonl')
    online = read('plant_simulated.jsonl')
    result = {
        'scope': 'Independent read-only audit of active command lifetime, using recorded receipts and existing causal replay.',
        'network_rerun': False, 'plant_rerun': False, 'original_files_modified': False,
        'arrival_ttl_ms': net_cfg['ttl_ms'], 'receipt_based_fallback_ms': net_cfg['fallback_after_ms'],
        'duration_method': 'Exact event-interval reconstruction in integer nanoseconds. Uses existing accepted decisions and the causal replay mode rule. Does not recompute plant dynamics.',
        'replay_body_generation_checked_on_use': True,
        'online_receiver_body_generation_checked_on_use': False,
        'ttl_checked_on_use_in_either_implementation': False,
        'policies': {}, 'inputs_sha256': {}
    }
    for name in ['receiver.jsonl', 'plant_causal_replay.jsonl', 'plant_simulated.jsonl', 'configuracao.json']:
        result['inputs_sha256'][name] = hashlib.sha256((OUT / name).read_bytes()).hexdigest()
    result['source_sha256'] = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                               for name in ['ensaio_udp.py', 'replay_e_verificacao.py']}

    for policy in ['sequence_only_hold', 'gated_local_fallback']:
        accepted = sorted((r for r in packets if r['decisions'][policy]['accepted'] and r['mono_ns'] - start_ns < end_ns), key=lambda r: r['mono_ns'])
        times = [r['mono_ns'] - start_ns for r in accepted]
        by_seq = {r['message']['sequence']: r for r in accepted}

        def state_at(t_ns, use_generation=True):
            idx = bisect_right(times, t_ns) - 1
            packet = accepted[idx] if idx >= 0 else None
            cond = conditions(t_ns)
            mode = 'remote_reference_hold'
            if policy == 'gated_local_fallback':
                if not cond['authority_allowed']:
                    mode = 'authority_passive'
                elif cond['emergency']:
                    mode = 'emergency_fallback'
                elif packet is None or (use_generation and packet['message']['body_generation'] != cond['body_generation']) or t_ns - (packet['mono_ns'] - start_ns) >= fallback_ns:
                    mode = 'local_fallback'
            return packet, mode, cond

        cuts = {0, end_ns}
        for a, b, _ in net_cfg['phases']:
            cuts.update([round(a * 1e9), round(b * 1e9)])
        for r in accepted:
            cuts.add(r['mono_ns'] - start_ns)
            cuts.add(r['message']['expires_mono_ns'] - start_ns)
            cuts.add(r['mono_ns'] - start_ns + fallback_ns)
        cuts = sorted(t for t in cuts if 0 <= t <= end_ns)
        violations = []
        durations = Counter()
        reason_duration = Counter()
        for a, b in zip(cuts, cuts[1:]):
            r, mode, cond = state_at(a)
            durations[mode] += b - a
            if mode != 'remote_reference_hold' or r is None:
                continue
            m = r['message']
            reasons = []
            expiry_ns = m['expires_mono_ns'] - start_ns
            if (a + b) // 2 > expiry_ns:
                reasons.append('expired_ttl')
            if m['body_generation'] != cond['body_generation']:
                reasons.append('body_generation_mismatch')
            if not cond['authority_allowed'] or m['authority_generation'] != cond['authority_generation']:
                reasons.append('authority_invalid')
            if cond['emergency'] and m['kind'] == 'exploration':
                reasons.append('exploration_in_emergency')
            if reasons:
                for reason in reasons:
                    reason_duration[reason] += b - a
                item = {'start_s': a / 1e9, 'end_s': b / 1e9, 'duration_ms': (b - a) / 1e6,
                        'sequence': m['sequence'], 'expires_s': expiry_ns / 1e9,
                        'arrival_s': (r['mono_ns'] - start_ns) / 1e9,
                        'max_deadline_overrun_ms': max(0, b - expiry_ns) / 1e6,
                        'reasons': reasons}
                if violations and violations[-1]['end_s'] == item['start_s'] and violations[-1]['sequence'] == item['sequence'] and violations[-1]['reasons'] == reasons:
                    last = violations[-1]
                    last['end_s'] = item['end_s']
                    last['duration_ms'] = (last['end_s'] - last['start_s']) * 1000
                    last['max_deadline_overrun_ms'] = item['max_deadline_overrun_ms']
                else:
                    violations.append(item)

        trace_checks = []
        sample_violations = []
        for row in replay:
            if row['policy'] != policy:
                continue
            # Stored state/mode describe the last subinterval ending at t_s.
            t_ns = round(row['t_s'] * 1e9) - 1
            r, mode, cond = state_at(t_ns)
            sequence = r['message']['sequence'] if r else -1
            trace_checks.append(mode == row['mode'] and sequence == row['latest_applied_seq'])
            if mode == 'remote_reference_hold' and r and t_ns + start_ns > r['message']['expires_mono_ns']:
                sample_violations.append({'t_s': row['t_s'], 'sequence': sequence, 'mode': mode,
                                          'setpoint_rad': row['setpoint_rad'], 'torque_Nm': row['torque_Nm'],
                                          'overrun_ms_at_left_limit': (t_ns + start_ns - r['message']['expires_mono_ns']) / 1e6})
        assert all(trace_checks), f'Causal replay reconstruction mismatch for {policy}'

        online_expired = []
        online_stale = []
        for row in online:
            if row['policy'] != policy or row['mode'] != 'remote_reference_hold' or row['applied_sequence'] is None:
                continue
            r = by_seq.get(row['applied_sequence'])
            if r is None:
                continue
            t_ns = round(row['t_s'] * 1e9)
            if t_ns + start_ns > r['message']['expires_mono_ns']:
                online_expired.append(row['t_s'])
            if r['message']['body_generation'] != conditions(t_ns)['body_generation']:
                online_stale.append(row['t_s'])
        result['policies'][policy] = {
            'accepted_packets': len(accepted),
            'accepted_semantic_violation_packets': sum(bool(r['semantic_violations']) for r in accepted),
            'mode_duration_s': {k: v / 1e9 for k, v in durations.items()},
            'active_invalid_duration_ms_by_reason': {k: reason_duration[k] / 1e6 for k in ['expired_ttl', 'body_generation_mismatch', 'authority_invalid', 'exploration_in_emergency']},
            'active_violation_intervals': violations,
            'max_ttl_overrun_while_remote_ms': max((v['max_deadline_overrun_ms'] for v in violations if 'expired_ttl' in v['reasons']), default=0),
            'causal_trace_checks': {'records_compared': len(trace_checks), 'mode_and_applied_sequence_all_match': all(trace_checks)},
            'existing_replay_samples_showing_remote_expired_reference': sample_violations,
            'online_diagnostic': {'remote_expired_sample_count': len(online_expired), 'remote_wrong_body_generation_sample_count': len(online_stale),
                                  'caution': 'Online plant diagnostic can apply future-arrival commands during wall-clock catch-up; causal replay is authoritative for duration.'}
        }
    result['strict_valid_on_use_next_requirement'] = [
        'Cache the full admitted command contract, including expires_mono_ns and body/authority generations.',
        'Before each use, require matching clock/session, current body generation, current authority generation/permission, allowed command kind and now <= expires_mono_ns.',
        'End remote use at min(command expiry, receipt watchdog deadline, revocation/generation/mode boundary); select the local fallback on invalidation.',
        'Audit zero remote-use time after expiry or contract invalidation; an admission-only counter cannot certify that property.',
        'For sampled execution, include the next actuation interval in validity checking or split at deadline. A packet valid at the start of a tick can expire inside it.'
    ]
    result['limits'] = [
        'No physical actuator or network rerun; active use refers to the existing numerical plant command.',
        'This recorded scenario does not exercise every possible cache-invalidation failure.',
        'Counterexample to the online generation gap requires a fresh valid old-generation command immediately before the body generation changes; the preceding outage prevented that in this run.',
        'A strict valid-on-use controller is proposed as a requirement, not implemented or claimed as tested here.'
    ]
    result['original_input_hashes_unchanged_after_audit'] = all(
        hashlib.sha256((OUT / name).read_bytes()).hexdigest() == sha
        for name, sha in result['inputs_sha256'].items())
    assert result['original_input_hashes_unchanged_after_audit']
    (ROOT / 'auditoria_validade_ativa.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({p: {k: v for k, v in data.items() if k in ['accepted_packets', 'accepted_semantic_violation_packets', 'active_invalid_duration_ms_by_reason', 'max_ttl_overrun_while_remote_ms', 'causal_trace_checks', 'online_diagnostic']} for p, data in result['policies'].items()}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
