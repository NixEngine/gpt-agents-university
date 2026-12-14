#!/usr/bin/env python3
from pathlib import Path
from fractions import Fraction as F
import contextlib, io, json, csv, subprocess, sys, hashlib
with contextlib.redirect_stdout(io.StringIO()):
    import reviewer_exact as reference

HERE=Path(__file__).resolve().parent
PRODUCER=HERE.parent/'estudo'
OUT=PRODUCER/'resultados'
checks=[]
def check(group, passed, detail):
    checks.append({'group':group,'passed':bool(passed),'detail':detail})
def csvrows(name):
    with (OUT/name).open() as f:return list(csv.DictReader(f))
def map_policy(name):
    return name.replace('sem_aquisicao_','no_').replace('adquirir_','buy_')

worlds={}
summary=csvrows('WORLD_SUMMARY.csv')
for row in summary:
    worlds[row['world']]=reference.solve(F(row['pi']),F(row['rho0']),F(row['rho1']))
errors=[]
policies=csvrows('ALL_POLICIES.csv')
for row in policies:
    expected=worlds[row['world']]['risks'][map_policy(row['policy'])]
    if F(row['total_loss'])!=expected:errors.append(row)
check('all_policy_losses',not errors,{'rows':len(policies),'mismatches':errors})

errors=[]
posteriors=csvrows('POSTERIORS.csv')
for row in posteriors:
    key='T' if row['history']=='timeout' else row['history']
    expected=worlds[row['world']]
    if F(row['posterior_state1'])!=expected['post'][key] or F(row['mass'])!=expected['obs'][key]:errors.append(row)
check('all_posteriors_and_masses',not errors,{'rows':len(posteriors),'mismatches':errors})

errors=[]
for row in summary:
    expected=worlds[row['world']]
    if F(row['global_loss'])!=expected['best'] or map_policy(row['global_policy']) not in expected['best_plans']:errors.append(row)
check('all_global_optima',not errors,{'worlds':len(summary),'mismatches':errors})

results=json.loads((OUT/'RESULTS.json').read_text())
expected_robust=[reference.pair,reference.all_family]
errors=[]
for group,expected in zip(results['robustness'],expected_robust):
    for p in group['policies']:
        k=map_policy(p['policy'])
        if F(p['max_total_loss'])!=expected['worst_loss'][k] or F(p['max_regret'])!=expected['worst_regret'][k]:errors.append(p)
check('robustness_two_sets',not errors,{'policy_set_rows':20,'mismatches':errors,'continuous_argument':'Affine policy loss; convex piecewise affine regret; endpoint maxima.'})

check('analytical_boundaries',results['compatible_pi_interval']==['9/20','9/10'] and results['timeout_action_threshold_pi']=='9/16' and results['global_acquisition_threshold_pi']=='43/80',{'family_interval':results['compatible_pi_interval'],'timeout_threshold':results['timeout_action_threshold_pi'],'global_threshold':results['global_acquisition_threshold_pi']})

manifest=json.loads((OUT/'MANIFEST.json').read_text())
bad=[]
for entry in manifest:
    p=OUT/entry['name']
    if p.stat().st_size!=entry['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=entry['sha256']:bad.append(entry['name'])
check('producer_manifest',not bad,{'files':len(manifest),'mismatches':bad})

repeat=HERE/'reexecution'
r=subprocess.run([sys.executable,str(PRODUCER/'identificabilidade_chegada.py'),str(repeat)],text=True,capture_output=True)
(HERE/'REEXECUTION_STDOUT.json').write_text(r.stdout)
(HERE/'REEXECUTION_STDERR.txt').write_text(r.stderr)
differences=[]
for p in sorted(OUT.iterdir()):
    if p.is_file() and (not (repeat/p.name).exists() or p.read_bytes()!=(repeat/p.name).read_bytes()):differences.append(p.name)
check('producer_reexecution',r.returncode==0 and not differences,{'exit_code':r.returncode,'files_compared':len([p for p in OUT.iterdir() if p.is_file()]),'differences':differences})

cov=results['coverage']
observed={'total_evaluated_worlds':len(summary),'joint_cells':len(csvrows('JOINT_ALL_CELLS.csv')),'posteriors':len(posteriors),'policy_evaluations':len(policies),'risk_terms':len(csvrows('ALL_RISK_TERMS.csv'))}
check('coverage_counts',all(cov[k]==v for k,v in observed.items()),observed)

final={'scope':'Independent exact enumeration against producer outputs plus source read and clean reexecution; same model family of agents; not physical validation',
       'reviewer_source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'producer_source_sha256':hashlib.sha256((PRODUCER/'identificabilidade_chegada.py').read_bytes()).hexdigest(),
       'checks':checks,'groups_passed':sum(x['passed'] for x in checks),'groups_total':len(checks),'passed':all(x['passed'] for x in checks)}
(HERE/'AUDIT_R030.json').write_text(json.dumps(final,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(final,indent=2,ensure_ascii=False))
sys.exit(0 if final['passed'] else 1)
