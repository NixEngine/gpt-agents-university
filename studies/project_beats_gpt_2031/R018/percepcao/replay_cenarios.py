"""Fault-oriented synthetic replay. All inputs and decisions are preserved."""
from copy import deepcopy
import json
from pathlib import Path
from contrato_v2 import (qualify_component, qualify_sum_route,
                         compare_failure_domains, qualify_transfer_budget)

ROOT = Path(__file__).resolve().parent
NOW = 10_000_000_000
EXPECTED = dict(component_id='direct-foot-ground',epoch='boot-1', module_version='body-1', frame='ground',
                unit='m/s', target='foot-ground-speed', clock_map='map-1',
                max_age_ns=20_000_000)
EVENT = dict(**{k: EXPECTED[k] for k in EXPECTED if k != 'max_age_ns'},
             valid=True, envelope_verified=True, processing='filtered',
             processing_evidence=True, freshness_evidence='acquisition_counter',
             held_last_value=False, acquired_ns=NOW-5_000_000, uncertainty_ns=1_000_000,
             acquisition_seq=8, previous_acquisition_seq=7,
             value=0.0, error_bound=0.005, derivative_bound=0.4,
             bounds_qualified=True, coefficients=[0, 1, -1])


def main():
    records = []
    def component(name, changes, status, reason=None, expectation=EXPECTED):
        event = dict(EVENT, **changes)
        out = qualify_component(event, expectation, NOW)
        passed = out['status'] == status and (reason is None or out['reason'] == reason)
        records.append(dict(name=name, input=event, expectation=expectation,
                            now_ns=NOW, output=out, expected_status=status,
                            expected_reason=reason, passed=passed))
    component('fresh_filtered_measurement', {}, 'qualified_conditionally')
    component('healthy_repeated_value_new_acquisition', {'value': 0.0, 'acquisition_seq': 9}, 'qualified_conditionally')
    component('new_packet_old_acquisition', {'received_ns': NOW, 'acquired_ns': NOW-100_000_000}, 'stale')
    component('held_height_with_new_packet', {'received_ns': NOW, 'held_last_value': True}, 'inconclusive')
    alt_expectation = dict(EXPECTED, unit='m', target='height-above-ground')
    lon_expectation = dict(EXPECTED, unit='rad', target='longitude')
    component('fresh_height_synthetic', {'value': 2.0, 'unit':'m', 'target':'height-above-ground'}, 'qualified_conditionally', expectation=alt_expectation)
    component('longitude_stopped_while_height_updates_synthetic', {'acquisition_seq': 7, 'unit':'rad', 'target':'longitude'}, 'inconclusive', 'acquisition_sequence_not_advanced', expectation=lon_expectation)
    component('packet_counter_misused', {'freshness_evidence': 'packet_counter'}, 'inconclusive')
    component('unknown_hold_semantics', {'held_last_value': None}, 'inconclusive')
    component('unknown_processing_even_when_named_raw', {'processing': 'RAW'}, 'inconclusive')
    component('raw_claim_without_evidence', {'processing': 'physical_unfiltered', 'processing_evidence': False}, 'inconclusive')
    component('unmapped_clock', {'clock_map': 'map-0'}, 'inconclusive')
    component('reboot_epoch', {'epoch': 'boot-0'}, 'inconclusive')
    component('sensor_remounted', {'module_version': 'body-0'}, 'inconclusive')
    component('different_sensor_same_metadata', {'component_id':'another-sensor'}, 'inconclusive', 'mismatch_component_id')
    component('frd_neu_not_converted', {'frame': 'FRD'}, 'inconclusive')
    component('unknown_validity', {'valid': None}, 'inconclusive')
    component('dark_textureless_vision', {'envelope_verified': False}, 'inconclusive')
    component('absent_not_zero', {'value': None}, 'inconclusive')
    component('future_clock_error', {'acquired_ns': NOW+2_000_000, 'uncertainty_ns': 1}, 'inconclusive')
    component('clock_uncertainty_crosses_age_limit', {'uncertainty_ns': 20_000_000}, 'stale')
    component('negative_bound', {'error_bound': -1.0}, 'invalid')
    component('unqualified_noise_sigma', {'bounds_qualified': False}, 'inconclusive')
    component('boolean_sequence_rejected', {'acquisition_seq': True}, 'inconclusive')
    component('epoch_nanoseconds_remain_exact', {'acquired_ns': NOW-1, 'uncertainty_ns': 0}, 'qualified_conditionally')

    for name, events, expected in (
        ('direct_foot_ground', [EVENT], 'within_bound'),
        ('encoder_duplicated_still_unobservable', [dict(EVENT, coefficients=[-1,1,0])]*2, 'inconclusive'),
        ('complementary_encoder_vision', [dict(EVENT, component_id='encoder', coefficients=[-1,1,0]), dict(EVENT, component_id='body-vision', coefficients=[1,0,-1])], 'within_bound'),
        ('one_stale_route_term', [dict(EVENT, acquired_ns=NOW-500_000_000)], 'inconclusive'),
        ('observed_slip_above_threshold', [dict(EVENT, value=0.12)], 'outside_bound'),
    ):
        expectations=[dict(EXPECTED,component_id=e['component_id']) for e in events]
        out = qualify_sum_route(events, expectations, NOW, [0,1,-1], .05)
        records.append(dict(name=name, input=events, output=out, expected_status=expected, passed=out['status']==expected))

    domains = dict(sensors=['imu-a'], power=['rail-a'], clock=['clk-a'],
                   compute=['mcu-a'], link=['bus-a'], mounting=['mount-a'], environment=['ice'])
    domains_b = {key: [value[0]+'-b'] for key, value in domains.items()}
    for name, b, expected in (
        ('different_brand_common_mount_and_power', dict(domains_b, mounting=['mount-a'], power=['rail-a']), 'shared_dependencies'),
        ('disjoint_declarations_not_proof', domains_b, 'no_declared_overlap'),
        ('unknown_dependency_not_independent', dict(domains_b, clock=[]), 'independence_unknown'),
        ('same_environment_common_failure', dict(domains_b, environment=['ice']), 'shared_dependencies'),
    ):
        out=compare_failure_domains(domains,b)
        records.append(dict(name=name, input=[domains,b], output=out, expected_status=expected, passed=out['status']==expected and out.get('independence_proven',False) is False))

    budget=dict(energy_lower_J=200.0,power_upper_W=3.0,wake_energy_J=5.0,
                transfer_energy_J=3.0,time_remaining_s=1.0,wake_time_upper_s=.2,
                transfer_time_upper_s=.1,service_duration_s=50.0,reserve_J=20.0,
                energy_boundary_qualified=True,transition_energy_complete=True,transition_service_valid=True,
                post_transfer_service_valid=True,phase='supported',preserves_support=True)
    for name, changes, expected in (
        ('qualified_synthetic_budget',{},'budget_consistent'),
        ('nameplate_not_deliverable_energy',{'energy_boundary_qualified':False},'inconclusive'),
        ('transition_background_load_missing',{'transition_energy_complete':False},'inconclusive'),
        ('wake_cost_unknown_not_zero',{'wake_energy_J':None},'inconclusive'),
        ('late_fallback',{'wake_time_upper_s':1.1},'budget_insufficient'),
        ('energy_insufficient',{'energy_lower_J':100.0},'budget_insufficient'),
        ('support_cannot_drop_during_motion',{'phase':'moving','preserves_support':False},'inconclusive'),
        ('stationary_does_not_prove_passive_support',{'phase':'supported','preserves_support':False},'inconclusive'),
        ('transition_service_not_proved',{'transition_service_valid':False},'inconclusive'),
        ('after_transfer_service_unknown',{'post_transfer_service_valid':None},'inconclusive'),
    ):
        inp=dict(budget,**changes);out=qualify_transfer_budget(inp)
        records.append(dict(name=name,input=inp,output=out,expected_status=expected,passed=out['status']==expected))
    # Also check exact time arithmetic above IEEE754's exact integer range.
    big=9_007_199_254_741_001
    event=dict(EVENT,acquired_ns=big-1,uncertainty_ns=0)
    out=qualify_component(event,EXPECTED,big)
    records.append(dict(name='integer_ns_above_2pow53', input=event, now_ns=big, output=out,
                        passed=out.get('age_upper_ns')==1))
    event=dict(EVENT,value=10**400)
    out=qualify_component(event,EXPECTED,NOW)
    records.append(dict(name='unrepresentable_numeric_input',input=event,output=out,passed=out['status']=='inconclusive'))
    event=dict(EVENT,acquired_ns=0,uncertainty_ns=0)
    expectation=dict(EXPECTED,max_age_ns=10**410)
    out=qualify_component(event,expectation,10**400)
    records.append(dict(name='integer_age_to_float_overflow',input=event,expectation=expectation,now_ns=10**400,output=out,passed=out['status']=='inconclusive'))
    all_no_actuation=all(r['output'].get('actuator_authority') is False for r in records)
    report=dict(schema='GPT2031-R018/synthetic-replay/v1', physical_validation=False,
                measured_latency_s=None, measured_energy_J=None,
                thresholds='Constructed examples; not calibrated for the roupagem',
                source_of_fault_cases=['DJI OSDK telemetry held values and filtered RAW',
                                      'R017 target observability and independent age bounds'],
                total=len(records), passed=sum(r['passed'] for r in records),
                no_actuator_authority=all_no_actuation, scenarios=records)
    (ROOT/'RESULTADOS_REPLAY.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k: report[k] for k in ('schema','total','passed','no_actuator_authority','physical_validation')}))
    assert all(r['passed'] for r in records) and all_no_actuation


if __name__=='__main__':
    main()
