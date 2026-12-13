#!/usr/bin/env python3
"""Independent algebra/data audit by GPT/rap1_c18_r024; imports no producer."""
from pathlib import Path
from fractions import Fraction as F
import csv, json, hashlib

BASE=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent

def main():
    rows=list(csv.DictReader((BASE/'results/risks_independent_long.csv').open()))
    raw=list(csv.DictReader((BASE/'results/joint_all_cases.csv').open()))
    declared=json.loads((BASE/'results/RESULTS.json').read_text())
    checks=[]
    def ck(name,ok,detail=None): checks.append({'name':name,'passed':bool(ok),'detail':detail})
    ck('denominators',len(rows)==21*256 and len(raw)==21*2*8,{'risk_rows':len(rows),'joint_rows':len(raw)})
    seen={(int(r['t_per_1000']),int(r['mask'])) for r in rows}
    ck('distinct_grid_and_rules',seen=={(k,m) for k in range(21) for m in range(256)})
    errors=[]
    for r in rows:
        k=int(r['t_per_1000']);mask=int(r['mask']);t=F(k,1000)
        # Explicit four complement pairs from pairwise marginal constraints.
        pairs=[(0,7,F(51,100)-t,t),(1,6,F(21,100)+t,F(2,100)-t),
               (2,5,F(12,100)+t,F(3,100)-t),(3,4,F(6,100)-t,F(5,100)+t)]
        predicted=F(0)
        for u,v,qu,qv in pairs:
            du=(mask>>u)&1;dv=(mask>>v)&1
            predicted+=(qu*(du+1-dv)+qv*(dv+1-du))/2
        if F(r['risk_fraction'])!=predicted or int(r['risk_per_2000'])!=predicted*2000:
            errors.append({'t':str(t),'mask':mask,'closed':str(predicted),'reported':r['risk_fraction']})
    ck('four_pair_closed_risks_all_5376',not errors,errors)
    phase_errors=[]
    for k in range(21):
        t=F(k,1000);bayes=min(F(1,10),F(11,100)-2*t)
        subset=[r for r in rows if int(r['t_per_1000'])==k]
        minima=min(F(r['risk_fraction']) for r in subset)
        winners=[int(r['mask']) for r in subset if F(r['risk_fraction'])==minima]
        want=[240] if t<F(1,200) else [232] if t>F(1,200) else [224,232,240,248]
        if minima!=bayes or winners!=want:phase_errors.append({'k':k,'winners':winners})
    ck('closed_bayes_and_transition',not phase_errors,phase_errors)
    zero=[r for r in raw if F(r['joint_mass'])==0]
    ck('all_zero_weight_rows_retained',len(zero)==4 and {int(r['t_per_1000']) for r in zero}=={0,20},zero)
    ck('producer_133_checks_consistent',declared['checks_total']==declared['passed']==len(declared['checks'])==133 and all(c['passed'] for c in declared['checks']))
    ck('received_reconstructed_risk_bytes_equal',(BASE/'results/risks_received.csv').read_bytes()==(BASE/'results/risks_independent_wide.csv').read_bytes())
    result={'reviewer':'GPT/rap1_c18_r024','scope':'algebra and retained artifact audit; no producer imported or executed','original_deduction_credit':'Coordenação R395','groups':len(checks),'passed':sum(c['passed'] for c in checks),'checks':checks,'continuous_minimax_proof':'Risk of every fixed rule is affine in t. Bayes risk at t=0 is 1/10, a lower bound on any minimax risk including randomized rules. First channel realizes 1/10 for all t. Its strict Bayes optimality at t=0 gives uniqueness among deterministic rules.','reviewed_code_sha256':hashlib.sha256((BASE/'reproduce.py').read_bytes()).hexdigest(),'reviewed_results_sha256':hashlib.sha256((BASE/'results/RESULTS.json').read_bytes()).hexdigest()}
    (OUT/'AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    return 0 if result['passed']==result['groups'] else 1

if __name__=='__main__':raise SystemExit(main())
