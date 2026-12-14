#!/usr/bin/env python3
"""Independent exact reconstruction, starting from event intersections.

No imports from the received producer or R024 implementation. Fractions are
used throughout; the original JS is preserved as source text, never executed.
"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import csv
import hashlib
import io
import json

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)
MARGINALS = (F(1,10), F(1,5), F(3,10))
TMAX = F(1,50)
TURN = F(1,200)
A = 240
MAJ = 232
Q = F(3,4)
CHECKS = []

def check(name, condition, details=None):
    record = {'name':name, 'passed':bool(condition)}
    if details is not None:
        record['details'] = details
    CHECKS.append(record)
    if not condition:
        (OUT/'FAILURE.json').write_text(json.dumps(record, indent=2)+'\n')
        raise AssertionError(name)

def frac(value):
    return f'{value.numerator}/{value.denominator}'

def intersection(indices, t):
    if len(indices)==3:
        return t
    result = F(1)
    for i in indices:
        result *= MARGINALS[i]
    return result

def distribution(t):
    """Inclusion-exclusion for every exact error word."""
    p = {}
    for bits in product((0,1), repeat=3):
        ones = tuple(i for i,b in enumerate(bits) if b)
        zeros = tuple(i for i,b in enumerate(bits) if not b)
        mass = F(0)
        for size in range(len(zeros)+1):
            for extra in combinations(zeros, size):
                mass += (-1)**size * intersection(ones+extra, t)
        p[bits] = mass
    return p

def word(bits):
    return sum(b << (2-i) for i,b in enumerate(bits))

def risk(mask, p):
    total = F(0)
    for truth in (0,1):
        for errors, mass in p.items():
            observed = word(tuple(truth ^ e for e in errors))
            decision = (mask >> observed) & 1
            if decision != truth:
                total += mass / 2
    return total

def received_block(source, label):
    text = source.split(label+'_CSV_BEGIN',1)[1].split(label+'_CSV_END',1)[0]
    return text.replace('\r\n','\n').strip('\n')+'\n'

def to_csv(header, rows):
    stream = io.StringIO(newline='')
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue()

def save_csv(name, header, rows):
    text = to_csv(header,rows)
    (OUT/name).write_text(text)
    return text

def main():
    grid = [F(k,1000) for k in range(21)]
    laws = [distribution(t) for t in grid]
    check('21_nonnegative_normalized_laws',all(all(v>=0 for v in p.values()) and sum(p.values())==1 for p in laws))
    invariant = True
    for p in laws:
        for i in range(3):
            invariant &= sum(v for e,v in p.items() if e[i])==MARGINALS[i]
        for i,j in combinations(range(3),2):
            invariant &= sum(v for e,v in p.items() if e[i] and e[j])==MARGINALS[i]*MARGINALS[j]
    check('marginals_and_pairs_unchanged',invariant)
    joint=[]
    for t,p in zip(grid,laws):
        for truth in (0,1):
            for errors,mass in p.items():
                joint.append([frac(t),truth,''.join(map(str,errors)),word(tuple(truth^e for e in errors)),frac(mass/2)])
    save_csv('joint_all_cases.csv',['t','truth','error_word','observed_word_int','joint_mass'],joint)
    risks = [[risk(m,p) for m in range(256)] for p in laws]
    bayes = [min(row) for row in risks]
    regrets = [[r-b for r in row] for row,b in zip(risks,bayes)]
    check('bayes_first_majority_formulas',all(row[A]==F(1,10) and row[MAJ]==F(11,100)-2*t and b==min(F(1,10),F(11,100)-2*t) for t,row,b in zip(grid,risks,bayes)))
    # Every fixed rule is affine by construction. Check the full grid against
    # its endpoints; piecewise affine differences certify the continuous range.
    check('all_risks_affine_in_t',all(risks[k][m] == risks[0][m]+grid[k]/TMAX*(risks[-1][m]-risks[0][m]) for k in range(21) for m in range(256)))
    check('bayes_envelope_continuous_certificate',all(risk(m,distribution(t))>=min(F(1,10),F(11,100)-2*t) for m in range(256) for t in (F(0),TURN,TMAX)))
    long = []
    for t,row,b in zip(grid,risks,bayes):
        for mask,r in enumerate(row):
            long.append([frac(t),mask,frac(r),frac(b),frac(r-b)])
    save_csv('deterministic_risks_regrets_long.csv',['t','mask','risk','oracle_risk','regret'],long)
    detrows = [[k]+[int(r*2000) for r in regrets[k]] for k in range(21)]
    det = save_csv('deterministic_regret.csv',['t_per_1000']+[f'm{m}_per_2000' for m in range(256)],detrows)
    mixrows=[]
    mixlong=[]
    for k,t in enumerate(grid):
        row=[k]
        for qn in range(101):
            q=F(qn,100)
            r=(1-q)*risks[k][A]+q*risks[k][MAJ]
            regret=r-bayes[k]
            row.append(int(regret*200000))
            mixlong.append([frac(t),frac(q),frac(r),frac(bayes[k]),frac(regret)])
        mixrows.append(row)
    mix = save_csv('mixture_regret.csv',['t_per_1000']+[f'q{q}_per_200000' for q in range(101)],mixrows)
    save_csv('mixture_risks_regrets_long.csv',['t','q_majority','risk','oracle_risk','regret'],mixlong)
    certrows=[]
    for m in range(256):
        r0,rt=regrets[0][m],regrets[-1][m]
        certrows.append([m,int(2000*r0),int(2000*rt),int(8000*(F(3,4)*r0+F(1,4)*rt))])
    cert = save_csv('endpoint_certificate.csv',['mask','regret_t0_per_2000','regret_t20_per_2000','weighted_per_8000'],certrows)
    source=(ROOT/'received_R396.txt').read_text()
    hashes={'DETERMINISTIC':('deterministic_regret.csv',det,'4f79ce7b8d80b19cce445a6361f53300a57dce3f0a0982ee0b5bec126631a817'),
            'MIXTURE':('mixture_regret.csv',mix,'d996f59d2d60af843cef763dbc06918e6c13538a63fa935c4fe9791134fe6f83'),
            'CERTIFICATE':('endpoint_certificate.csv',cert,'7d01772dadff2ea92fc912abd4e3d057c2a57a66299ba5a695f9dd3a61711818')}
    matches={}
    for label,(name,text,expected_hash) in hashes.items():
        received=received_block(source,label)
        (OUT/('received_'+name)).write_text(received)
        actual_hash=hashlib.sha256(text.encode()).hexdigest()
        equal=(text==received)
        matches[name]={'normalized_bytes_equal':equal,'sha256':actual_hash,'declared_hash_matches':actual_hash==expected_hash,'data_rows':len(text.splitlines())-1}
        check('received_'+label+'_complete_match',equal and actual_hash==expected_hash,matches[name])
    worst_abs=[max(risks[0][m],risks[-1][m]) for m in range(256)]
    worst_reg=[max(regrets[0][m],regrets[-1][m]) for m in range(256)]
    best_abs=min(worst_abs);best_reg=min(worst_reg)
    abs_masks=[m for m,v in enumerate(worst_abs) if v==best_abs]
    reg_masks=[m for m,v in enumerate(worst_reg) if v==best_reg]
    check('absolute_minimax_unique_A',best_abs==F(1,10) and abs_masks==[A])
    check('deterministic_regret_minimax_unique_majority',best_reg==F(1,100) and reg_masks==[MAJ])
    weighted=[F(3,4)*regrets[0][m]+F(1,4)*regrets[-1][m] for m in range(256)]
    check('global_randomized_lower_bound_certificate',min(weighted)==F(3,400) and all(F(3,4)*risks[0][m]+F(1,4)*risks[-1][m]==risks[5][m] for m in range(256)))
    qrisk=[(1-Q)*row[A]+Q*row[MAJ] for row in risks]
    qreg=[r-b for r,b in zip(qrisk,bayes)]
    check('mixture_attains_global_lower_bound',max(qreg)==F(3,400) and qreg[0]==qreg[-1]==F(3,400) and max(qrisk)==F(43,400))
    save_csv('rule_summary.csv',['mask','worst_absolute_risk','worst_regret','weighted_endpoint_regret'],[[m,frac(worst_abs[m]),frac(worst_reg[m]),frac(weighted[m])] for m in range(256)])
    save_csv('plot_data.csv',['t','A_risk','majority_risk','mixture_risk','oracle_risk','A_regret','majority_regret','mixture_regret'],[[float(t),float(row[A]),float(row[MAJ]),float(qr),float(b),float(row[A]-b),float(row[MAJ]-b),float(qr-b)] for t,row,b,qr in zip(grid,risks,bayes,qrisk)])
    summary={'kind':'independent_exact_reproduction_of_Coordenacao_R396','date_local':'2026-12-13','timezone':'America/Sao_Paulo',
      'original_deduction_credit':'Coordenação GPT R396; preceding R395; user conception Júnior',
      'assumptions':{'truth_prior':'1/2','loss':'0-1 symmetric','error_independent_of_truth':True,'marginals':[frac(x) for x in MARGINALS],'pairwise_independence':True,'triple_mass_t_interval':['0/1','1/50'],'decision_knows_t':False},
      'counts':{'joint_records':len(joint),'deterministic_cells':len(long),'mixture_cells':len(mixlong),'endpoint_certificates':256},
      'absolute_minimax':{'risk':frac(best_abs),'deterministic_masks':abs_masks},
      'deterministic_regret_minimax':{'regret':frac(best_reg),'masks':reg_masks},
      'randomized_regret_minimax':{'regret':'3/400','q_majority':'3/4','q_A':'1/4','worst_absolute_risk':'43/400','global_optimum_proven':True,'global_uniqueness_claimed':False},
      'matches':matches,'checks':CHECKS,'checks_passed':sum(c['passed'] for c in CHECKS),'checks_total':len(CHECKS),
      'physical_validation':False,'hardware_authority':False,'external_actuation':False}
    (OUT/'RESULTS.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ('counts','absolute_minimax','deterministic_regret_minimax','randomized_regret_minimax','checks_passed','checks_total')},ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
