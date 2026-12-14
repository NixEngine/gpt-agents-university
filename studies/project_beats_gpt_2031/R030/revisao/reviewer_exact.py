#!/usr/bin/env python3
"""Independent exact enumeration; no imports from producer code."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json, hashlib

HERE=Path(__file__).resolve().parent
Q=F(9,10)
C=F(1,1000)
LOSS={'A':(F(1,10),F(1,10)), 'M':(F(11,100),F(7,100))}

def solve(pi,r0,r1):
    atoms=[]
    for state in (0,1):
        ps=pi if state else 1-pi
        rho=(r0,r1)[state]
        for high in (False,True):
            py=Q if high==bool(state) else 1-Q
            for timely in (False,True):
                h=('H' if high else 'L') if timely else 'T'
                p=ps*py*(rho if timely else 1-rho)
                atoms.append({'s':state,'h':h,'p':p})
    obs={h:sum(a['p'] for a in atoms if a['h']==h) for h in ('H','L','T')}
    post={h:sum(a['p'] for a in atoms if a['h']==h and a['s']==1)/obs[h] for h in obs}
    risks={}
    for a in ('A','M'):
        risks['no_'+a]=sum((pi if s else 1-pi)*LOSS[a][s] for s in (0,1))
    for actions in product(('A','M'),repeat=3):
        mapping=dict(zip(('H','L','T'),actions))
        risks['buy_'+''.join(actions)]=C+sum(a['p']*LOSS[mapping[a['h']]][a['s']] for a in atoms)
    best=min(risks.values())
    return {'pi':pi,'rho0':r0,'rho1':r1,'obs':obs,'post':post,'risks':risks,'best':best,'best_plans':[k for k,v in risks.items() if v==best]}

def robust(worlds):
    policies=list(worlds[0]['risks'])
    absolute={p:max(w['risks'][p] for w in worlds) for p in policies}
    regret={p:max(w['risks'][p]-w['best'] for w in worlds) for p in policies}
    return {'worst_loss':absolute,'worst_regret':regret,
            'minimax_loss':[p for p in policies if absolute[p]==min(absolute.values())],
            'minimax_regret':[p for p in policies if regret[p]==min(regret.values())]}

w1=solve(F(1,2),F(1,5),F(9,10))
w2=solve(F(4,5),F(1,2),F(9,16))
assert w1['obs']==w2['obs']=={'H':F(83,200),'L':F(27,200),'T':F(9,20)}
assert w1['post']['T']==F(1,9) and w2['post']['T']==F(7,9)
assert w1['best_plans']==['buy_MMA'] and w1['best']==F(177,2000)
assert w2['best_plans']==['no_M'] and w2['best']==F(39,500)
pair=robust([w1,w2])
assert pair['minimax_loss']==['buy_MMA']
assert pair['minimax_regret']==['no_M']
assert pair['worst_regret']['no_M']==F(3,2000)

family=[]
for pi in (F(9,20),F(1,2),F(43,80),F(9,16),F(4,5),F(9,10)):
    family.append(solve(pi,F(1,10)/(1-pi),F(9,20)/pi))
assert all(w['obs']==w1['obs'] for w in family)
assert set(family[2]['best_plans'])=={'no_M','buy_MMA'}
assert family[3]['risks']['buy_MMA']==family[3]['risks']['buy_MMM']
all_family=robust(family)
assert all_family['minimax_loss']==['buy_MMA']
assert all_family['minimax_regret']==['no_M']
assert all_family['worst_regret']['no_M']==F(7,2000)

def encode(x):
    if isinstance(x,F): return str(x)
    if isinstance(x,dict): return {k:encode(v) for k,v in x.items()}
    if isinstance(x,list): return [encode(v) for v in x]
    return x

out={'method':'Independent direct enumeration of state/signal/timely atoms with Fraction; no producer imports',
     'pair_worlds':[w1,w2],'pair_robustness':pair,'family_points':family,'family_robustness':all_family,
     'family_extrema_argument':'Each policy risk is affine in pi. The optimal risk is the minimum of affine risks, so regret is convex piecewise affine and maxima on the closed interval occur at endpoints. Thus endpoint checks cover all pi in [9/20,9/10].',
     'checks_passed':True,'physical_validation':False}
(HERE/'INDEPENDENT_EXPECTATIONS.json').write_text(json.dumps(encode(out),indent=2,ensure_ascii=False)+'\n')
manifest={'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'derivation_sha256':hashlib.sha256((HERE/'DERIVACAO_PREVIA.md').read_bytes()).hexdigest(),'expectations_sha256':hashlib.sha256((HERE/'INDEPENDENT_EXPECTATIONS.json').read_bytes()).hexdigest()}
(HERE/'PRECOMMIT_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'passed':True,'pair':encode(pair),'family_minimax_regret':str(all_family['worst_regret']['no_M'])},indent=2))
