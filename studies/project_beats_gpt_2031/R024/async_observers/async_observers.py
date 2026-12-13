#!/usr/bin/env python3
"""Complete finite compatibility enumeration; no physical sensing or actuation."""
from pathlib import Path
from itertools import product
from collections import Counter
import csv
import hashlib
import json

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
WORLD = tuple(product((0, 1), repeat=4))
IDS = {x: i for i, x in enumerate(WORLD)}
MASKS = tuple(product((0, 1), repeat=2))
STILL = ((0, 0), (0, 0))
FLIP = ((1, 1), (1, 1))
TARGET = 2
CHECKS = []


def check(name, actual, expected):
    CHECKS.append(dict(name=name, actual=actual, expected=expected,
                       passed=actual == expected))


def trace(initial, masks):
    states = [initial]
    for ma, mb in masks:
        a, b, c, d = states[-1]
        states.append((a ^ ma, b ^ mb, c, d))
    return tuple(states)


def case(name, *, true_masks=FLIP, true_times=(0, 1, 2),
         true_refs=(0, 0, 0), assumed_masks=None, time_choices=None,
         ref_choices=None, keep=(0, 1, 2), deadline=None, target_read=False):
    if assumed_masks is None:
        assumed_masks = (true_masks,)
    if time_choices is None:
        time_choices = tuple((TARGET,) if target_read else (t,) for t in true_times)
    if ref_choices is None:
        ref_choices = tuple((r,) for r in true_refs)
    return dict(name=name, true_masks=true_masks, true_times=true_times,
                true_refs=true_refs, assumed_masks=assumed_masks,
                time_choices=time_choices, ref_choices=ref_choices,
                keep=keep, deadline=deadline, target_read=target_read)


def cases():
    # Every family is explicitly finite. Unknown masks are shared by all channels
    # of one candidate trajectory, not chosen independently per observation.
    arbitrary = tuple(product(MASKS, repeat=2))
    return [
        case('stationary_naive', true_masks=STILL, target_read=True),
        case('stationary_transport', true_masks=STILL),
        case('dynamic_naive_all', target_read=True),
        case('dynamic_transport_known'),
        case('dynamic_fresh_only_age0', keep=(2,), deadline=0, target_read=True),
        case('dynamic_fresh_only_age1', keep=(1, 2), deadline=1, target_read=True),
        case('dynamic_time_interval_B', time_choices=((0,), (0, 1), (2,))),
        case('dynamic_wrong_time_B', time_choices=((0,), (0,), (2,))),
        case('dynamic_unknown_transition_family', assumed_masks=(STILL, FLIP)),
        case('dynamic_arbitrary_ab_steps', assumed_masks=arbitrary),
        case('dynamic_ref_inverted_known', true_times=(0, 2, 2), true_refs=(0, 1, 0)),
        case('dynamic_ref_inverted_wrong', true_times=(0, 2, 2), true_refs=(0, 1, 0),
             ref_choices=((0,), (0,), (0,))),
        case('dynamic_ref_inverted_unknown', true_times=(0, 2, 2), true_refs=(0, 1, 0),
             ref_choices=((0,), (0, 1), (0,))),
        case('dynamic_ref_inverted_fresh_age0_wrong', true_times=(0, 2, 2),
             true_refs=(0, 1, 0), ref_choices=((0,), (0,), (0,)),
             keep=(1, 2), deadline=0, target_read=True),
        case('dynamic_simultaneous', true_times=(2, 2, 2)),
        case('dynamic_time_and_ref_unknown', true_refs=(0, 1, 0),
             time_choices=((0,), (0, 1), (2,)), ref_choices=((0,), (0, 1), (0,))),
    ]


def dump(name, rows):
    with (OUT / (name + '.jsonl')).open('w') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n')
    with (OUT / (name + '.csv')).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False)
                             if isinstance(v, (list, tuple, dict)) else v
                             for k, v in row.items()})


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    definitions = cases()
    raw, inputs, hypotheses, summaries = [], [], [], []
    by_case = {}
    trajectories = []
    for model, masks in [('stationary', STILL), ('dynamic', FLIP)]:
        for sid, initial in enumerate(WORLD):
            trajectories.append(dict(model=model, initial_id=sid, initial=initial,
                                     masks=masks, states=trace(initial, masks)))
    for cfg in definitions:
        rows = []
        for sid, initial in enumerate(WORLD):
            actual_trace = trace(initial, cfg['true_masks'])
            truth = actual_trace[TARGET]
            observations = tuple(actual_trace[t][channel] ^ ref
                                 for channel, (t, ref) in enumerate(
                                     zip(cfg['true_times'], cfg['true_refs'])))
            for channel, value in enumerate(observations):
                inputs.append(dict(case=cfg['name'], initial_id=sid,
                                   channel='ABC'[channel], component=channel,
                                   acquired_at=cfg['true_times'][channel], arrived_at=TARGET,
                                   target_at=TARGET, reference_flip=cfg['true_refs'][channel],
                                   observed_value=value, retained=channel in cfg['keep'],
                                   age_at_target=TARGET-cfg['true_times'][channel],
                                   declared_deadline=cfg['deadline']))
            compatible_ids = set()
            witnesses = 0
            total_hypotheses = 0
            for assumed_initial_id, candidate in enumerate(WORLD):
                for masks in cfg['assumed_masks']:
                    history = trace(candidate, masks)
                    for times in product(*cfg['time_choices']):
                        for refs in product(*cfg['ref_choices']):
                            predictions = tuple(history[times[j]][j] ^ refs[j]
                                                for j in range(3))
                            match = tuple(predictions[j] == observations[j]
                                          for j in range(3))
                            compatible = all(match[j] for j in cfg['keep'])
                            final_id = IDS[history[TARGET]]
                            if compatible:
                                compatible_ids.add(final_id)
                                witnesses += 1
                            total_hypotheses += 1
                            hypotheses.append(dict(
                                case=cfg['name'], generated_initial_id=sid,
                                assumed_initial_id=assumed_initial_id, masks=masks,
                                acquisition_times=times, reference_flips=refs,
                                predicted_values=predictions, per_channel_match=match,
                                retained_channels=cfg['keep'], compatible=compatible,
                                target_at=TARGET, proposed_target_id=final_id))
            row = dict(case=cfg['name'], initial_id=sid, initial=initial,
                       true_trajectory=actual_trace, true_masks=cfg['true_masks'],
                       true_acquisition_times=cfg['true_times'], arrival_times=(TARGET,)*3,
                       true_reference_flips=cfg['true_refs'], observations=observations,
                       retained_channels=cfg['keep'], target_at=TARGET,
                       true_target_id=IDS[truth], compatible_target_ids=sorted(compatible_ids),
                       candidate_count=len(compatible_ids), truth_retained=IDS[truth] in compatible_ids,
                       compatible_hypotheses=witnesses, all_hypotheses=total_hypotheses)
            rows.append(row)
            raw.append(row)
        by_case[cfg['name']] = rows
        summaries.append(dict(case=cfg['name'], cases=len(rows),
                              truth_retained_cases=sum(r['truth_retained'] for r in rows),
                              candidate_counts=sorted(set(r['candidate_count'] for r in rows)),
                              evaluated_hypotheses=sum(r['all_hypotheses'] for r in rows),
                              compatible_hypotheses=sum(r['compatible_hypotheses'] for r in rows)))
    expected = {
        'stationary_naive': (16, [2]), 'stationary_transport': (16, [2]),
        'dynamic_naive_all': (0, [2]), 'dynamic_transport_known': (16, [2]),
        'dynamic_fresh_only_age0': (16, [8]), 'dynamic_fresh_only_age1': (0, [4]),
        'dynamic_time_interval_B': (16, [4]), 'dynamic_wrong_time_B': (0, [2]),
        'dynamic_unknown_transition_family': (16, [4]), 'dynamic_arbitrary_ab_steps': (16, [8]),
        'dynamic_ref_inverted_known': (16, [2]), 'dynamic_ref_inverted_wrong': (0, [2]),
        'dynamic_ref_inverted_unknown': (16, [4]),
        'dynamic_ref_inverted_fresh_age0_wrong': (0, [4]),
        'dynamic_simultaneous': (16, [2]), 'dynamic_time_and_ref_unknown': (16, [4])}
    # These are complete-set invariants and explicit mathematical consequences,
    # not sampling tests or counts of independent physical experiments.
    for summary in summaries:
        check(summary['case'] + '_coverage_and_size',
              [summary['truth_retained_cases'], summary['candidate_counts']],
              list(expected[summary['case']]))
    check('complete_row_denominators', [len(definitions),len(trajectories),len(inputs),len(raw),len(hypotheses)],
          [16,32,768,256,9472])
    check('all_candidates_leave_d_unresolved',
          all(all((i ^ 1) in r['compatible_target_ids'] for i in r['compatible_target_ids']) for r in raw), True)
    check('stationary_naive_equals_transport',
          [r['compatible_target_ids'] for r in by_case['stationary_naive']],
          [r['compatible_target_ids'] for r in by_case['stationary_transport']])
    check('dynamic_transport_equals_simultaneous_for_same_initial',
          [r['compatible_target_ids'] for r in by_case['dynamic_transport_known']],
          [r['compatible_target_ids'] for r in by_case['dynamic_simultaneous']])
    check('dynamic_naive_tuple_never_existed_simultaneously',
          sum(tuple(r['observations']) not in tuple(x[:3] for x in r['true_trajectory'])
              for r in by_case['dynamic_naive_all']), 16)
    exact = by_case['dynamic_transport_known']
    check('unknown_time_keeps_all_exact_candidates',
          all(set(x['compatible_target_ids']) <= set(y['compatible_target_ids'])
              for x,y in zip(exact, by_case['dynamic_time_interval_B'])), True)
    check('unknown_model_keeps_all_exact_candidates',
          all(set(x['compatible_target_ids']) <= set(y['compatible_target_ids'])
              for x,y in zip(exact, by_case['dynamic_arbitrary_ab_steps'])), True)
    check('freshness_filters_match_acquisition_not_arrival',
          all(r['retained'] == (r['age_at_target'] <= r['declared_deadline'])
              for r in inputs if r['declared_deadline'] is not None), True)
    check('all_targets_and_arrivals_are_epoch2',
          all(r['target_at']==2 and r['arrived_at']==2 and r['acquired_at']<=2 for r in inputs), True)
    dump('trajectories_all', trajectories)
    dump('observations_all', inputs)
    dump('inferences_all', raw)
    dump('hypotheses_all_including_rejected', hypotheses)
    dump('summaries', summaries)
    result = dict(kind='exact_finite_asynchronous_observation', version='R024',
                  physical_experiment=False, probabilities_assigned=False,
                  target_epoch=TARGET, initial_states=16,
                  input_model='a,b toggle each step; c,d fixed, unless case explicitly changes masks',
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  requirements_sha256=hashlib.sha256((HERE/'REQUIREMENTS.md').read_bytes()).hexdigest(),
                  counts=dict(scenarios=16, generator_trajectories=len(trajectories),
                              observation_rows=len(inputs), inference_rows=len(raw),
                              hypothesis_rows=len(hypotheses)),
                  scenarios=definitions, summaries=summaries, checks=CHECKS,
                  checks_passed=sum(c['passed'] for c in CHECKS), checks_total=len(CHECKS),
                  interpretation='Counts describe this finite declared set; no empirical frequencies or physical rates.',
                  limits=['Known noise-free observation law; no fitted calibration',
                          'Integer acquisition epochs and shared epoch vocabulary',
                          'Uncertain times/references are finite alternatives, not probability distributions',
                          'Candidate dynamics share fixed c,d and may omit real-world possibilities',
                          'No timing transport, packet parser, state estimator or control law implemented'])
    (OUT/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(checks=result['checks_total'],passed=result['checks_passed'],counts=result['counts'])))
    assert all(c['passed'] for c in CHECKS), 'See complete RESULTS.json; no outputs discarded.'


if __name__ == '__main__':
    run()
