"""GPT.2031 R018: evidence qualification on synthetic replay, no actuator IO.

Extends R017's task-specific bounds with component acquisition provenance.
External declarations are checked for consistency, not physically certified.
"""
from __future__ import annotations

import math
from collections.abc import Mapping


def finite_number(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except (OverflowError, ValueError):
        return False


def integer(value):
    return type(value) is int


def result(status, reason, **fields):
    return dict(status=status, reason=reason, actuator_authority=False, **fields)


def qualify_component(event: Mapping, expectation: Mapping, now_ns: int):
    """One component, one acquisition time, one versioned physical meaning.

    Time is already mapped to the decision clock by a separately qualified map.
    uncertainty_ns includes that mapping's error. Packet receipt is not used as
    acquisition time. Equal measured values are not proof of a frozen sensor.
    """
    if not integer(now_ns) or now_ns < 0:
        return result('invalid', 'decision_time')
    for key in ('component_id', 'epoch', 'module_version', 'frame', 'unit', 'target', 'clock_map'):
        if not isinstance(expectation.get(key), str) or not expectation[key]:
            return result('inconclusive', 'missing_expectation_' + key)
        if event.get(key) != expectation[key]:
            return result('inconclusive', 'mismatch_' + key)
    if event.get('valid') is not True:
        return result('inconclusive', 'provider_validity_missing_or_false')
    if event.get('envelope_verified') is not True:
        return result('inconclusive', 'operating_envelope_unverified')
    processing = event.get('processing')
    if processing not in ('physical_unfiltered', 'filtered', 'fused', 'model'):
        return result('inconclusive', 'processing_unknown')
    if event.get('processing_evidence') is not True:
        return result('inconclusive', 'processing_semantics_unverified')
    if event.get('freshness_evidence') not in ('acquisition_counter', 'acquisition_timestamp_verified'):
        return result('inconclusive', 'packet_freshness_is_not_acquisition')
    if event.get('held_last_value') is not False:
        return result('inconclusive', 'held_value_or_unknown_hold_semantics')
    t = event.get('acquired_ns')
    u = event.get('uncertainty_ns')
    max_age = expectation.get('max_age_ns')
    if not all(integer(v) and v >= 0 for v in (t, u, max_age)):
        return result('inconclusive', 'acquisition_time_or_bound_unknown')
    if t - u > now_ns:
        return result('inconclusive', 'acquisition_demonstrably_in_future')
    age = max(0, now_ns - t + u)
    if age > max_age:
        return result('stale', 'component_age_limit', age_upper_ns=age)
    if event['freshness_evidence'] == 'acquisition_counter':
        seq, prev = event.get('acquisition_seq'), event.get('previous_acquisition_seq')
        if not integer(seq) or seq < 0:
            return result('inconclusive', 'acquisition_sequence_unknown')
        if prev is not None and (not integer(prev) or prev < 0 or seq <= prev):
            return result('inconclusive', 'acquisition_sequence_not_advanced')
    # Deterministic error bounds; do not substitute standard deviations here.
    for key in ('value', 'error_bound', 'derivative_bound'):
        if not finite_number(event.get(key)):
            return result('inconclusive', 'nonfinite_or_missing_' + key)
    if event['error_bound'] < 0 or event['derivative_bound'] < 0:
        return result('invalid', 'negative_bound')
    if event.get('bounds_qualified') is not True:
        return result('inconclusive', 'unqualified_bound')
    try:
        radius = event['error_bound'] + event['derivative_bound'] * (age / 1e9)
    except (OverflowError, ValueError):
        return result('inconclusive', 'bound_overflow')
    if not math.isfinite(radius):
        return result('inconclusive', 'bound_overflow')
    return result('qualified_conditionally', 'declared_contract_satisfied',
                  value=event['value'], radius=radius, age_upper_ns=age,
                  processing=processing)


def qualify_sum_route(components, expectations, now_ns, target_coefficients, threshold):
    """Unit-weight R017 algebra; not a sensor fusion or flight controller."""
    if not finite_number(threshold) or threshold <= 0:
        return result('invalid', 'threshold')
    if not isinstance(target_coefficients, (list, tuple)) or not target_coefficients:
        return result('invalid', 'target_vector')
    if any(not integer(x) for x in target_coefficients):
        return result('invalid', 'target_vector')
    if not components or len(components) != len(expectations):
        return result('inconclusive', 'missing_components')
    identities = [e.get('component_id') for e in expectations]
    if any(not isinstance(x, str) or not x for x in identities):
        return result('inconclusive', 'missing_component_identity')
    if len(set(identities)) != len(identities):
        return result('inconclusive', 'same_component_counted_twice')
    expected_identity = ('epoch', 'module_version', 'frame', 'unit', 'clock_map')
    for key in expected_identity:
        if any(e.get(key) != expectations[0].get(key) for e in expectations):
            return result('inconclusive', 'route_identity_mismatch_' + key)
    rows = [0] * len(target_coefficients)
    estimate = radius = 0.0
    qualified = []
    for event, expected in zip(components, expectations):
        q = qualify_component(event, expected, now_ns)
        qualified.append(q)
        if q['status'] != 'qualified_conditionally':
            return result('inconclusive', 'component_not_qualified', components=qualified)
        row = event.get('coefficients')
        if not isinstance(row, (list, tuple)) or len(row) != len(rows) or any(not integer(x) for x in row):
            return result('inconclusive', 'coefficient_contract')
        rows = [a + b for a, b in zip(rows, row)]
        estimate += q['value']
        radius += q['radius']
    if rows != list(target_coefficients):
        return result('inconclusive', 'observations_do_not_identify_target')
    upper = abs(estimate) + radius
    lower = max(0.0, abs(estimate) - radius)
    if not all(math.isfinite(x) for x in (estimate, radius, upper, lower)):
        return result('inconclusive', 'aggregate_overflow')
    state = 'within_bound' if upper <= threshold else ('outside_bound' if lower > threshold else 'inconclusive')
    return result(state, 'conditional_interval', estimate=estimate, radius=radius,
                  absolute_bounds=[lower, upper], components=qualified)


def compare_failure_domains(route_a, route_b):
    """Detect declared common causes; disjoint lists do not prove independence."""
    keys = ('sensors', 'power', 'clock', 'compute', 'link', 'mounting', 'environment')
    overlaps = {}
    for key in keys:
        a, b = route_a.get(key), route_b.get(key)
        if not isinstance(a, list) or not a or not isinstance(b, list) or not b:
            return result('independence_unknown', 'missing_domain_' + key)
        if any(not isinstance(x, str) or not x for x in a + b):
            return result('independence_unknown', 'invalid_domain_' + key)
        common = sorted(set(a).intersection(b))
        if common:
            overlaps[key] = common
    return result('shared_dependencies' if overlaps else 'no_declared_overlap',
                  'declaration_review_only', overlaps=overlaps,
                  independence_proven=False, common_cause_probability=None)


def qualify_transfer_budget(budget):
    """Check timing and energy ledger only; never authorize shedding support.

    energy_lower_J must be a qualified lower bound of *deliverable* energy, not
    nameplate capacity. power_upper_W is an upper bound on the same boundary.
    Transition and post-transfer service are independently evidenced inputs.
    wake_energy_J + transfer_energy_J cover all concurrent loads and conversion
    losses during transition, without double counting; standby before this
    snapshot is reflected in the remaining deliverable energy lower bound.
    """
    required = ('energy_lower_J', 'power_upper_W', 'wake_energy_J',
                'transfer_energy_J', 'time_remaining_s', 'wake_time_upper_s',
                'transfer_time_upper_s', 'service_duration_s', 'reserve_J')
    for key in required:
        if not finite_number(budget.get(key)) or budget[key] < 0:
            return result('inconclusive', 'missing_or_invalid_' + key)
    if budget.get('energy_boundary_qualified') is not True:
        return result('inconclusive', 'energy_boundary_unqualified')
    if budget.get('transition_energy_complete') is not True:
        return result('inconclusive', 'concurrent_transition_loads_unaccounted')
    if budget.get('transition_service_valid') is not True:
        return result('inconclusive', 'transition_service_unproven')
    if budget.get('post_transfer_service_valid') is not True:
        return result('inconclusive', 'post_transfer_service_unproven')
    if budget.get('phase') not in ('moving', 'settling', 'supported'):
        return result('inconclusive', 'phase_unknown')
    # Being motionless does not establish passive independent support.
    if budget.get('preserves_support') is not True:
        return result('inconclusive', 'support_during_transition_unproven')
    elapsed = budget['wake_time_upper_s'] + budget['transfer_time_upper_s']
    required_energy = (budget['wake_energy_J'] + budget['transfer_energy_J'] +
                       budget['power_upper_W'] * budget['service_duration_s'] + budget['reserve_J'])
    if not math.isfinite(elapsed) or not math.isfinite(required_energy):
        return result('inconclusive', 'budget_overflow')
    timing_ok = elapsed <= budget['time_remaining_s']
    energy_ok = required_energy <= budget['energy_lower_J']
    return result('budget_consistent' if timing_ok and energy_ok else 'budget_insufficient',
                  'conditional_ledger_only', timing_ok=timing_ok, energy_ok=energy_ok,
                  energy_required_J=required_energy, transition_time_upper_s=elapsed)
