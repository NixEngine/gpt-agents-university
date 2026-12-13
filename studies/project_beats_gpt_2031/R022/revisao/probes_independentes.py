#!/usr/bin/env python3
"""Focused R022 review against preregistered requirements; no physical validation."""
from pathlib import Path
import hashlib, importlib.util, json, struct, sys

HERE = Path(__file__).resolve().parent
source = Path(sys.argv[1]).resolve()
destination = Path(sys.argv[2]).resolve()
producer_result = Path(sys.argv[3]).resolve()
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location('r022_reviewed', source)
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
checks = []

def check(case, name, actual, expected):
    checks.append(dict(case=case, name=name, actual=actual,
                       expected=expected, passed=actual == expected))

# A01: two accepted events among three intended events; fourth does not repair.
s = m.Selector()
s.event(); s.event()
first = [3, s.phase]
s.event()
check('A01', 'loss_then_common_event_preserves_phase_offset',
      [first, [0, s.phase]], [[3, 2], [0, 3]])
check('A01', 'analytic_modulo_four_aligned_masks',
      sum(mask.bit_count() % 4 == 0 for mask in range(256)), 72)

# A02: logical receiver without dedup and protected receiver differ.
s = m.Selector(); s.event(); s.event()
check('A02', 'two_unprotected_conversions_advance_twice', s.phase, 2)
c = m.ModelController()
p, _ = c.receive(m.command(), 1)
q, _ = c.receive(m.command(), 2)
c.apply(p, 3); c.apply(q, 4)
check('A02', 'identical_pending_duplicate_applied_once',
      [c.plant.events_applied, c.store.items[c.store.key(p.observation)].received_ns], [1, 1])
commands = [m.command(), m.command(seq=1, expected_phase=1)]
wire = b''.join(map(m.encode, commands))
whole = m.Framer().feed(wire)
parser = m.Framer(); pieces = []
for octet in wire:
    pieces.extend(parser.feed(bytes([octet])))
check('A02', 'one_byte_chunks_preserve_complete_frames',
      [whole == commands, pieces == commands, bytes(parser.buffer) == b''], [True, True, True])

def consume_prefix(chunks):
    parser = m.Framer(); complete = []; error = None
    for chunk in chunks:
        try:
            complete.extend(parser.feed(chunk))
        except ValueError as exc:
            # Explicit corrected API: valid prefix must be returned with the fault.
            complete.extend(getattr(exc, 'completed_frames', ()))
            error = type(exc).__name__
            break
    return complete, parser, error

valid, invalid = m.encode(m.command()), struct.pack('!I', 0)
joined, jparser, jerr = consume_prefix([valid + invalid])
split, sparser, serr = consume_prefix([valid, invalid])
check('A02', 'valid_prefix_survives_same_stream_any_partition',
      [len(joined), len(split)], [1, 1])
still_failed = False
try:
    jparser.feed(valid)
except ValueError:
    still_failed = True
check('A02', 'framing_fault_requires_explicit_reset',
      [jparser.failed, sparser.failed, still_failed], [True, True, True])

# A03: exact boundary, latest sequence, fresh but wrong reference, use-time checks.
D = 1602000
c = m.ModelController(deadline_ns=D)
p, _ = c.receive(m.command(), 1000000)
check('A03', 'inclusive_deadline_at_application', c.apply(p, D)['reason'], 'APPLIED_IN_MODEL')
c = m.ModelController(deadline_ns=D)
p, _ = c.receive(m.command(), 1000000)
check('A03', 'one_ns_later_is_expired', c.apply(p, D + 1)['reason'], 'EXPIRED')
c = m.ModelController(deadline_ns=D)
_, r = c.receive(m.command(seq=100), 1700000)
check('A03', 'new_sequence_does_not_refresh_acquisition', r['reason'], 'EXPIRED')
c = m.ModelController(reference_epoch='r2')
_, r = c.receive(m.command(seq=100), 1)
check('A03', 'fresh_new_sequence_old_reference', r['reason'], 'REFERENCE_MISMATCH')
c = m.ModelController()
p, _ = c.receive(m.command(), 1)
c.reference_epoch = 'r2'
check('A03', 'reference_changed_after_admission_rechecked',
      c.apply(p, 2)['reason'], 'REFERENCE_MISMATCH')
c = m.ModelController()
p, _ = c.receive(m.command(), 1)
c.receive(m.command(acquired_hi_ns=1), 2)
check('A03', 'conflict_after_admission_rechecked', c.apply(p, 3)['reason'], 'CONFLICT_AT_USE')
c = m.ModelController()
_, r = c.receive(m.command(acquired_lo_ns=None, acquired_hi_ns=None), 1)
check('A03', 'unknown_clock_cannot_admit', r['reason'], 'CLOCK_UNRESOLVED')
c = m.ModelController()
p, _ = c.receive(m.command(), 1)
_, r = c.receive(m.command(seq=True), 2)
check('A03', 'boolean_sequence_does_not_quarantine_valid_record',
      [r['reason'], len(c.store.quarantine), c.apply(p, 3)['reason']],
      ['INVALID_SCHEMA', 0, 'APPLIED_IN_MODEL'])

# A04: sign convention adapted; equations remain independent of event ordering.
n0, n1 = m.Selector(phase=0), m.Selector(phase=2)
equal_now = m.MOTION[n0.phase] == m.MOTION[n1.phase]
n0.event(); n1.event(); n0.tick(); n1.tick()
check('A04', 'two_neutrals_have_opposite_next_motion',
      [equal_now, n0.rudder_step, n1.rudder_step], [True, -1, 1])
s = m.Selector(); trace = []
for dwell in [2, 1, 1, 1]:
    s.event()
    for _ in range(dwell):
        s.tick(); trace.append(s.rudder_step)
check('A04', 'restored_phase_not_restored_state_or_history',
      [s.phase, s.rudder_step, trace, s.steering_exposure],
      [0, -1, [-1, -2, -2, -1, -1], -7])

# A05: ordinary reconnection, absent grant, and retired epoch ABA.
c = m.ModelController(); p, _ = c.receive(m.command(), 1)
c.disconnect(2); c.reconnect('link2', 3)
check('A05', 'old_pending_rejected_after_reconnect', c.apply(p, 4)['reason'], 'SESSION_MISMATCH')
_, r = c.receive(m.command(session_epoch='link2', acquired_lo_ns=3, acquired_hi_ns=3), 5)
check('A05', 'fresh_command_after_reconnect_still_needs_grant',
      [r['reason'], c.plant.events_applied, r['hardware_authority']],
      ['LOGICAL_GRANT_UNAVAILABLE', 0, False])
c = m.ModelController(); p, _ = c.receive(m.command(), 1)
c.disconnect(2); c.reconnect('link2', 3); c.disconnect(4)
reuse_denied = False
try:
    c.reconnect('link1', 5)
except ValueError:
    reuse_denied = True
if not reuse_denied:
    c.grant_for_model(6); c.apply(p, 7)
check('A05', 'retired_session_cannot_reactivate_old_pending',
      c.plant.events_applied, 0)

# A06: stated boolean dependency graph, not connection to the command controller.
producer = json.loads(producer_result.read_text())
rows = producer['cases']['A06']['rows']
expected = []
for row in rows:
    failures = set(row['failed'].split(',')) - {''}
    shared = not bool(failures & {'clock_shared', 'power_shared'})
    expected.append([shared and 'path_a' not in failures,
                     shared and 'path_b' not in failures])
check('A06', 'each_declared_fault_row_matches_boolean_oracle',
      [[r['A'], r['B']] for r in rows], expected)

# A07: input qualification deliberately stops before a local control law.
store = m.EvidenceStore()
state = m.Observation('state', 's1', 'c1', 'clk1', 0, 0, 0, 1, 'state0')
reference = m.Observation('reference', 'r1', 'c1', 'clk1', 0, 0, 0, 1, 'reference0')
store.receive(state); store.receive(reference)
expected = {'state': ('state', 's1', 'c1', 'clk1'),
            'reference': ('reference', 'r1', 'c1', 'clk1')}
r = m.fallback_decision(state, reference, 2, 100, expected, store)
check('A07', 'qualified_inputs_are_not_a_controller',
      [r['status'], r['reason'], r['hardware_authority']],
      ['INPUTS_QUALIFIED_ONLY', 'controller_not_implemented', False])
bad_expected = dict(expected, reference=('reference', 'r2', 'c1', 'clk1'))
r = m.fallback_decision(state, reference, 2, 100, bad_expected, store)
check('A07', 'reference_generation_is_checked_locally',
      r['reason'], 'reference_IDENTITY_OR_EPOCH_MISMATCH')
store.receive(m.Observation('state', 's1', 'c1', 'clk1', 0, 0, 0, 2, 'conflict'))
r = m.fallback_decision(state, reference, 3, 100, expected, store)
check('A07', 'shared_state_conflict_blocks_fallback_qualification',
      r['reason'], 'state_CONFLICT_AT_USE')

result = dict(kind='focused_independent_synthetic_review',
              physical_validation=False, source=str(source),
              source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
              probe_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              vendor_sha256=hashlib.sha256((HERE/'vendor'/'message_age_r021.py').read_bytes()).hexdigest(),
              requirements_sha256=hashlib.sha256((HERE/'REQUIREMENTS.md').read_bytes()).hexdigest(),
              cases=sorted({c['case'] for c in checks}), checks=checks,
              checks_passed=sum(c['passed'] for c in checks), checks_total=len(checks),
              framing_errors=[jerr, serr], retired_session_reuse_denied=reuse_denied,
              limits=['No device, Ethernet stack, authenticated grant, concurrent atomicity or hydrodynamics',
                      'A06 is a declared independent dependency table; no end-to-end coupling is asserted',
                      'A07 qualifies inputs only; it implements neither steering nor stability',
                      'Current source/reference/configuration epochs are supplied premises'])
destination.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['source_sha256','checks_passed','checks_total','framing_errors','retired_session_reuse_denied']}))
