"""R030: exact finite observational equivalence; no collected sensor data.

Run with Python 3: python identificabilidade_chegada.py [output_directory]
All Fractions are serialized as exact strings. Decimal columns are display aids.
The interval robustness calculation is exact because each policy loss is affine
in pi and regret against the minimum of affine losses is convex in pi.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv
import hashlib
import json
import sys

Q = F(9, 10)
COST = F(1, 1000)
X = F(1, 10)  # P(S0, on-time)
Y = F(9, 20)  # P(S1, on-time)
PI_LOW, PI_HIGH = Y, 1-X

def wire(obj):
    if isinstance(obj, F):
        return str(obj)
    if isinstance(obj, dict):
        return {k: wire(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [wire(v) for v in obj]
    return obj

def dump(path, data):
    path.write_text(json.dumps(wire(data), indent=2, ensure_ascii=False)+"\n")

def write_csv(path, rows):
    with path.open('w', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(wire(rows))

def world(pi, name):
    if not PI_LOW <= pi <= PI_HIGH:
        raise ValueError('pi outside compatible family')
    return {'world': name, 'pi': pi, 'rho0': X/(1-pi), 'rho1': Y/pi, 'q': Q, 'cost': COST}

def raw_loss(action, state):
    return F(1, 10) if action == 'A' else F(11, 100)-F(1, 25)*state

POLICIES = [
    {'policy': 'sem_aquisicao_A', 'purchase': False, 'H': 'A', 'L': 'A', 'timeout': 'A'},
    {'policy': 'sem_aquisicao_M', 'purchase': False, 'H': 'M', 'L': 'M', 'timeout': 'M'},
]
for h, l, t in product(('A','M'), repeat=3):
    POLICIES.append({'policy': 'adquirir_'+h+l+t, 'purchase': True, 'H': h, 'L': l, 'timeout': t})

def joint(w):
    rows = []
    for state, signal, on_time in product((0, 1), ('H', 'L'), (True, False)):
        prior = w['pi'] if state else 1-w['pi']
        accuracy = w['q'] if (signal == 'H') == bool(state) else 1-w['q']
        rho = w['rho1'] if state else w['rho0']
        arrived = rho if on_time else 1-rho
        rows.append({'world': w['world'], 'state': state, 'signal': signal,
            'on_time': on_time, 'history': signal if on_time else 'timeout',
            'prior_mass': prior, 'signal_given_state': accuracy,
            'arrival_given_state': arrived, 'joint_mass': prior*accuracy*arrived})
    return rows

def posterior(j):
    out = []
    for h in ('H','L','timeout'):
        mass = sum((r['joint_mass'] for r in j if r['history'] == h), F(0))
        high = sum((r['joint_mass'] for r in j if r['history'] == h and r['state'] == 1), F(0))
        p = high/mass
        a, m = F(1,10), F(11,100)-F(1,25)*p
        out.append({'world': j[0]['world'], 'history': h, 'mass': mass,
            'posterior_state1': p, 'risk_A': a, 'risk_M': m,
            'optimal_action': 'A' if a <= m else 'M', 'tie': a == m})
    return out

def evaluate(w, pol, j):
    terms = []
    for r in j:
        action = pol[r['history']]
        loss = raw_loss(action, r['state'])
        cost = w['cost'] if pol['purchase'] else F(0)
        terms.append({'world': w['world'], 'policy': pol['policy'],
            'state': r['state'], 'latent_signal': r['signal'], 'latent_on_time': r['on_time'],
            'admitted_history': r['history'] if pol['purchase'] else 'not_requested',
            'action': action, 'joint_mass': r['joint_mass'], 'conditional_risk': loss,
            'conditional_cost': cost, 'weighted_risk': r['joint_mass']*loss,
            'weighted_cost': r['joint_mass']*cost})
    raw = sum((r['weighted_risk'] for r in terms), F(0))
    paid = sum((r['weighted_cost'] for r in terms), F(0))
    return {'world': w['world'], **pol, 'raw_risk': raw, 'paid_cost': paid, 'total_loss': raw+paid}, terms

def choose(rows):
    return min(rows, key=lambda r: (r['total_loss'], r['purchase'], r['policy']))

def inverse(h, l, q, pi):
    if q == F(1,2) or not 0 < pi < 1:
        raise ValueError('noninvertible or absent state stratum')
    x = (q*l-(1-q)*h)/(2*q-1)
    y = (q*h-(1-q)*l)/(2*q-1)
    rho0, rho1 = x/(1-pi), y/pi
    if not (0 <= rho0 <= 1 and 0 <= rho1 <= 1):
        raise ValueError('observations incompatible with declared model')
    return {'x': x, 'y': y, 'rho0': rho0, 'rho1': rho1}

def main(out):
    out.mkdir(parents=True, exist_ok=True)
    named = [world(F(1,2), 'W1'), world(F(4,5), 'W2')]
    pi_values = sorted({F(90+i,200) for i in range(91)} | {F(43,80), F(9,16)})
    family = [world(pi, 'F%03d'%i) for i, pi in enumerate(pi_values)]
    worlds = named+family
    cells, posts, evaluations, all_terms, summaries = [], [], [], [], []
    lookup = {}
    for w in worlds:
        j = joint(w)
        p = posterior(j)
        erows = []
        for pol in POLICIES:
            e, terms = evaluate(w, pol, j)
            erows.append(e)
            all_terms.extend(terms)
        optimal, buyer = choose(erows), choose([e for e in erows if e['purchase']])
        summary = {**w, 'global_policy': optimal['policy'], 'global_loss': optimal['total_loss'],
            'buyer_policy': buyer['policy'], 'buyer_loss': buyer['total_loss'],
            'timeout_posterior': p[2]['posterior_state1']}
        cells.extend(j)
        posts.extend(p)
        evaluations.extend(erows)
        summaries.append(summary)
        lookup[w['world']] = {'world': w, 'joint': j, 'post': p, 'eval': erows, 'summary': summary}

    def robust(label, ids):
        rows = []
        for pol in POLICIES:
            losses = []
            regrets = []
            for wid in ids:
                item = lookup[wid]
                loss = next(e['total_loss'] for e in item['eval'] if e['policy'] == pol['policy'])
                losses.append(loss)
                regrets.append(loss-item['summary']['global_loss'])
            rows.append({'set': label, 'policy': pol['policy'], 'purchase': pol['purchase'],
                'max_total_loss': max(losses), 'max_regret': max(regrets)})
        minimax_loss = min(rows, key=lambda r: (r['max_total_loss'], r['purchase'], r['policy']))
        minimax_regret = min(rows, key=lambda r: (r['max_regret'], r['purchase'], r['policy']))
        return {'scope': label, 'worlds_evaluated': ids, 'policies': rows,
            'minimax_total_loss': minimax_loss, 'minimax_regret': minimax_regret}

    robustness = [robust('two_worlds_W1_W2', ['W1','W2']),
        robust('full_continuous_equivalent_family_endpoints', [family[0]['world'], family[-1]['world']])]
    expected_h, expected_l, expected_t = F(83,200), F(27,200), F(9,20)
    checks = []
    def check(name, passed):
        checks.append({'name': name, 'passed': bool(passed)})
    check('W1_parameter_match', named[0]['rho0'] == F(1,5) and named[0]['rho1'] == F(9,10))
    check('W2_parameter_match', named[1]['rho0'] == F(1,2) and named[1]['rho1'] == F(9,16))
    check('every_joint_normalized', all(sum((r['joint_mass'] for r in lookup[w['world']]['joint']), F(0)) == 1 for w in worlds))
    check('all_worlds_observationally_equivalent', all([r['mass'] for r in lookup[w['world']]['post']] == [expected_h,expected_l,expected_t] for w in worlds))
    check('W1_timeout_posterior', lookup['W1']['post'][2]['posterior_state1'] == F(1,9))
    check('W2_timeout_posterior', lookup['W2']['post'][2]['posterior_state1'] == F(7,9))
    check('received_posteriors_invariant', all([r['posterior_state1'] for r in lookup[w['world']]['post'][:2]] == [F(81,83),F(1,3)] for w in worlds))
    check('W1_acquire_MMA_matches_R029', lookup['W1']['summary']['global_policy'] == 'adquirir_MMA' and lookup['W1']['summary']['global_loss'] == F(177,2000))
    check('W2_no_acquisition_M', lookup['W2']['summary']['global_policy'] == 'sem_aquisicao_M' and lookup['W2']['summary']['global_loss'] == F(39,500))
    check('known_prior_inverse_W1', inverse(expected_h,expected_l,Q,F(1,2))['rho0'] == F(1,5) and inverse(expected_h,expected_l,Q,F(1,2))['rho1'] == F(9,10))
    check('known_prior_inverse_W2', inverse(expected_h,expected_l,Q,F(4,5))['rho0'] == F(1,2) and inverse(expected_h,expected_l,Q,F(4,5))['rho1'] == F(9,16))
    boundary = next(w for w in family if w['pi'] == F(9,16))
    check('timeout_boundary_tie_at_9_16', lookup[boundary['world']]['post'][2]['tie'])
    boundary_global = next(w for w in family if w['pi'] == F(43,80))
    eb = lookup[boundary_global['world']]['eval']
    check('global_boundary_tie_43_80_no_acquire_tiebreak', lookup[boundary_global['world']]['summary']['global_policy'] == 'sem_aquisicao_M' and next(e['total_loss'] for e in eb if e['policy']=='adquirir_MMA') == F(177,2000))
    check('closed_form_buyer_MMA_constant', all(next(e['total_loss'] for e in lookup[w['world']]['eval'] if e['policy']=='adquirir_MMA') == F(177,2000) for w in worlds))
    check('closed_form_no_acquire_M', all(next(e['total_loss'] for e in lookup[w['world']]['eval'] if e['policy']=='sem_aquisicao_M') == F(11,100)-F(1,25)*w['pi'] for w in worlds))
    check('two_worlds_minimax_loss', robustness[0]['minimax_total_loss']['policy']=='adquirir_MMA' and robustness[0]['minimax_total_loss']['max_total_loss']==F(177,2000))
    check('two_worlds_minimax_regret', robustness[0]['minimax_regret']['policy']=='sem_aquisicao_M' and robustness[0]['minimax_regret']['max_regret']==F(3,2000))
    check('family_minimax_regret', robustness[1]['minimax_regret']['policy']=='sem_aquisicao_M' and robustness[1]['minimax_regret']['max_regret']==F(7,2000))
    check('endpoint_robustness_matches_entire_grid', all(max(next(e['total_loss'] for e in lookup[w['world']]['eval'] if e['policy']==pol['policy'])-lookup[w['world']]['summary']['global_loss'] for w in family) == next(r['max_regret'] for r in robustness[1]['policies'] if r['policy']==pol['policy']) for pol in POLICIES))
    for label,args in [('q_half',(expected_h,expected_l,F(1,2),F(1,2))),('impossible_prior',(expected_h,expected_l,Q,F(1,4)))]:
        rejected = False
        try:
            inverse(*args)
        except ValueError:
            rejected = True
        check('reject_'+label, rejected)
    results = {'study':'GPT.2031 R030', 'kind':'exact declared model; no sensor samples',
        'named_worlds': [lookup[x]['summary'] for x in ('W1','W2')],
        'observed_probabilities': {'H':expected_h,'L':expected_l,'timeout':expected_t},
        'compatible_pi_interval':[PI_LOW,PI_HIGH], 'timeout_action_threshold_pi':F(9,16),
        'global_acquisition_threshold_pi':F(43,80), 'robustness':robustness,
        'coverage':{'named_worlds':len(named),'family_grid_worlds':len(family),'total_evaluated_worlds':len(worlds),
        'joint_cells':len(cells),'posteriors':len(posts),'policy_evaluations':len(evaluations),'risk_terms':len(all_terms),
        'unique_pi_values':len(pi_values),'checks':len(checks)},
        'passed': all(c['passed'] for c in checks)}
    dump(out/'INPUTS.json', {'q':Q,'cost':COST,'named_worlds':named,'family':{'x':X,'y':Y,'pi_interval':[PI_LOW,PI_HIGH],'grid_pi':pi_values},'policies':POLICIES})
    write_csv(out/'JOINT_ALL_CELLS.csv',cells)
    write_csv(out/'POSTERIORS.csv',posts)
    write_csv(out/'ALL_POLICIES.csv',evaluations)
    write_csv(out/'ALL_RISK_TERMS.csv',all_terms)
    write_csv(out/'WORLD_SUMMARY.csv',summaries)
    dump(out/'RESULTS.json',results)
    dump(out/'CHECKS.json',checks)
    manifest = []
    for p in sorted(out.iterdir()):
        if p.is_file() and p.name!='MANIFEST.json':
            manifest.append({'name':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    dump(out/'MANIFEST.json',manifest)
    print(json.dumps(wire(results),indent=2,ensure_ascii=False))
    if not results['passed']:
        raise SystemExit(1)

if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'resultados')
