#!/usr/bin/env python3
"""Independent reconstruction of R395 from constraints, without executing its code."""
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
import csv, hashlib, io, json

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
P=(F(1,10),F(1,5),F(3,10))
ERRORS=list(product((0,1),repeat=3))

def law(t):
    q={}
    for e in ERRORS:
        on=[i for i,b in enumerate(e) if b]
        if len(on)==3: v=t
        elif len(on)==2: v=P[on[0]]*P[on[1]]-t
        elif len(on)==1:
            i=on[0]; v=P[i]-sum(P[i]*P[j] for j in range(3) if j!=i)+t
        else: v=1-sum(P)+sum(P[i]*P[j] for i,j in combinations(range(3),2))-t
        q[e]=v
    return q

def word(e): return sum(b*(2**(2-i)) for i,b in enumerate(e))

def risk(mask,q):
    total=F(0)
    for truth in (0,1):
        for e,mass in q.items():
            observed=tuple(truth^bit for bit in e)
            predicted=(mask>>word(observed))&1
            if predicted!=truth:total+=mass/2
    return total

def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

def main():
    OUT.mkdir(exist_ok=True)
    source=json.loads((ROOT/'received_source.json').read_text())['content']
    received={}
    expected_hashes={'PHASES':'486a78351a1cbd75258cbda53c42b83f6ebaf175e26814b03566371cfadf502d','RISKS':'8d738bc78d4d2dd4dceaaa423be1b9473e01b36671457d267121bb0b87b2290b'}
    checks=[]
    def check(name,ok,detail=None):checks.append({'name':name,'passed':bool(ok),'detail':detail})
    for name in ('PHASES','RISKS'):
        text=source.split(name+'_CSV_BEGIN',1)[1].split(name+'_CSV_END',1)[0].replace('\r\n','\n').strip('\n')+'\n'
        (OUT/(name.lower()+'_received.csv')).write_text(text)
        received[name]=list(csv.DictReader(io.StringIO(text)))
        digest=hashlib.sha256(text.encode()).hexdigest()
        check(name+'_source_hash',digest==expected_hashes[name],digest)
    all_risks=[];joint=[];summaries=[];phases=[];wide=[]
    for k in range(21):
        t=F(k,1000);q=law(t)
        check(f'{k}:probability_law',sum(q.values())==1 and min(q.values())>=0)
        check(f'{k}:marginals',all(sum(v for e,v in q.items() if e[i])==P[i] for i in range(3)))
        check(f'{k}:pairwise_independence',all(sum(v for e,v in q.items() if e[i] and e[j])==P[i]*P[j] for i,j in combinations(range(3),2)))
        for truth in (0,1):
            for e,v in q.items():joint.append({'t_per_1000':k,'truth':truth,'error_bits':''.join(map(str,e)),'observed_bits':''.join(str(truth^b) for b in e),'joint_mass':str(v/2)})
        rr=[risk(mask,q) for mask in range(256)]
        optimum=min(rr);winners=[m for m,r in enumerate(rr) if r==optimum]
        for mask,r in enumerate(rr):all_risks.append({'t_per_1000':k,'mask':mask,'risk_fraction':str(r),'risk_per_2000':int(r*2000)})
        check(f'{k}:first_majority_bayes',rr[240]==F(1,10) and rr[232]==F(11,100)-2*t and optimum==min(F(1,10),F(11,100)-2*t))
        row={'t_per_1000':k,**{'p'+''.join(map(str,e))+'_per_1000':int(v*1000) for e,v in q.items()},'first_per_2000':int(rr[240]*2000),'majority_per_2000':int(rr[232]*2000),'bayes_per_2000':int(optimum*2000),'optimal_masks':';'.join(map(str,winners))}
        phases.append(row);wr={'t_per_1000':k,**{'m'+str(m):int(r*2000) for m,r in enumerate(rr)}};wide.append(wr)
        check(f'{k}:all_received_phase_cells',all(str(v)==received['PHASES'][k][key] for key,v in row.items()))
        check(f'{k}:all256_received_risk_cells',all(str(v)==received['RISKS'][k][key] for key,v in wr.items()))
        summaries.append({'t':str(t),'first':str(rr[240]),'majority':str(rr[232]),'bayes':str(optimum),'optimal_masks':winners,'jointly_independent':all(v==__import__('functools').reduce(lambda a,b:a*b,(P[i] if e[i] else 1-P[i] for i in range(3)),F(1)) for e,v in q.items())})
    worst=[max(risk(m,law(F(0))),risk(m,law(F(1,50)))) for m in range(256)]
    minimax=min(worst);minimizers=[m for m,v in enumerate(worst) if v==minimax]
    check('continuous_minimax_endpoints',minimax==F(1,10) and minimizers==[240],{'risk':str(minimax),'masks':minimizers})
    check('transition_t005_has_four_minimizers',summaries[5]['optimal_masks']==[224,232,240,248])
    check('joint_independence_only_t006_on_grid',[x['t'] for x in summaries if x['jointly_independent']]==[str(F(6,1000))])
    write_csv(OUT/'risks_independent_long.csv',all_risks);write_csv(OUT/'joint_all_cases.csv',joint)
    write_csv(OUT/'phases_independent.csv',phases);write_csv(OUT/'risks_independent_wide.csv',wide)
    for name in ('phases','risks'):
        independent=OUT/(name+'_independent.csv' if name=='phases' else 'risks_independent_wide.csv')
        check(name+'_byte_identical_after_declared_normalization',independent.read_bytes()==(OUT/(name+'_received.csv')).read_bytes())
    result={'status':'PASS' if all(c['passed'] for c in checks) else 'FAIL','checks':checks,'passed':sum(c['passed'] for c in checks),'checks_total':len(checks),'laws':21,'rules':256,'risk_rows':len(all_risks),'joint_rows':len(joint),'zero_joint_rows':sum(F(x['joint_mass'])==0 for x in joint),'source_code_executed':False,'hardware_effects':False,'summaries':summaries,'continuous_reason':'Every deterministic risk is affine in t, so its maximum over the interval occurs at an endpoint. Randomized rules cannot improve below Bayes risk 1/10 at t=0; first sensor attains 1/10 throughout.'}
    (OUT/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','summaries')},ensure_ascii=False))
    return 0 if result['status']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
