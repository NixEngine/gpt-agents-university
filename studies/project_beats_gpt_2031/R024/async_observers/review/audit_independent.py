"""Independent artifact audit: integer masks and closed final-state constraints.
Does not import or execute async_observers.py.
"""
from pathlib import Path
import json, csv, hashlib
from itertools import product
from collections import defaultdict, Counter

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent
def read(stem): return [json.loads(s) for s in (ROOT/'results'/f'{stem}.jsonl').read_text().splitlines()]
def bits(i): return [(i>>k)&1 for k in (3,2,1,0)]
def code(mask): return mask[0]*8+mask[1]*4
def back_value(target,masks,t,channel,ref):
    # Undo only changes after acquisition, beginning at the final state.
    state=target
    for k in range(t,2): state ^= code(masks[k])
    return ((state>>(3-channel))&1)^ref

R=json.loads((ROOT/'results/RESULTS.json').read_text())
I=read('inferences_all'); O=read('observations_all'); H=read('hypotheses_all_including_rejected');T=read('trajectories_all');S=read('summaries')
checks=[]
def check(name,ok,detail): checks.append(dict(name=name,passed=bool(ok),detail=detail))

check('producer_identity',hashlib.sha256((ROOT/'async_observers.py').read_bytes()).hexdigest()==R['source_sha256'],R['source_sha256'])
check('all_record_denominators',[len(T),len(O),len(I),len(H),len(S)]==[32,768,256,9472,16],[len(T),len(O),len(I),len(H),len(S)])

# Closed-form constraints from the written model, independent of producer enumeration.
exact={'stationary_naive','stationary_transport','dynamic_transport_known','dynamic_ref_inverted_known','dynamic_simultaneous'}
wrong_b={'dynamic_naive_all','dynamic_wrong_time_B','dynamic_ref_inverted_wrong'}
only_c={'dynamic_fresh_only_age0','dynamic_arbitrary_ab_steps'}
only_ac={'dynamic_time_interval_B','dynamic_unknown_transition_family','dynamic_ref_inverted_unknown','dynamic_time_and_ref_unknown'}
wrong_bc={'dynamic_fresh_only_age1','dynamic_ref_inverted_fresh_age0_wrong'}
all_names=exact|wrong_b|only_c|only_ac|wrong_bc
check('declared_scenario_names',{r['case'] for r in I}==all_names,sorted(all_names))
violations=[]
for r in I:
    s=r['initial_id']; name=r['case']; base=s&14
    if name in exact: expected=[base,base+1]
    elif name in wrong_b: expected=sorted([base^4,(base+1)^4])
    elif name in only_c: expected=[v for v in range(16) if ((v^s)&2)==0]
    elif name in only_ac: expected=[v for v in range(16) if ((v^s)&10)==0]
    else: expected=[v for v in range(16) if ((v^s)&6)==4]
    if expected!=r['compatible_target_ids'] or r['true_target_id']!=s or r['truth_retained']!=(s in expected) or r['candidate_count']!=len(expected): violations.append([name,s,expected,r])
check('all256_sets_by_closed_form',not violations,{'rows':len(I),'violations':violations})

configs={x['name']:x for x in R['scenarios']}
lookup={(r['case'],r['initial_id']):r for r in I}
badobs=[]
for r in O:
    sid=r['initial_id'];name=r['case']; j=r['component']; n='ABC'.index(r['channel'])
    ref=1 if j==1 and ('ref_inverted' in name or name=='dynamic_time_and_ref_unknown') else 0
    time=2 if name=='dynamic_simultaneous' or (j==1 and 'ref_inverted' in name) else j
    state=sid^(12 if not name.startswith('stationary') and time%2 else 0)
    value=((state>>(3-j))&1)^ref
    deadline=0 if 'age0' in name else (1 if 'age1' in name else None)
    retained=True if deadline is None else 2-time<=deadline
    exp=[j,time,2-time,ref,value,retained,deadline,2,2]
    got=[n,r['acquired_at'],r['age_at_target'],r['reference_flip'],r['observed_value'],r['retained'],r['declared_deadline'],r['arrived_at'],r['target_at']]
    if exp!=got: badobs.append([name,sid,j,exp,got])
check('all768_observations_reconstructed',not badobs,{'rows':len(O),'violations':badobs})

badtr=[]
for r in T:
    i=r['initial_id']; mask=12 if r['model']=='dynamic' else 0
    exp=[bits(i),bits(i^mask),bits(i)]
    if r['states']!=exp or r['initial']!=bits(i): badtr.append(r)
check('all32_generator_trajectories',not badtr,{'rows':len(T),'violations':badtr})

bad=[]; union=defaultdict(set); kept=Counter(); totals=Counter(); keys=set();duplicate=0
for h in H:
    key=(h['case'],h['generated_initial_id']);r=lookup[key];cfg=configs[h['case']]
    target=h['assumed_initial_id']^code(h['masks'][0])^code(h['masks'][1])
    predicted=[back_value(target,h['masks'],h['acquisition_times'][j],j,h['reference_flips'][j]) for j in range(3)]
    match=[predicted[j]==r['observations'][j] for j in range(3)]
    accepted=all(match[j] for j in h['retained_channels'])
    allowed=(h['masks'] in cfg['assumed_masks'] and all(h['acquisition_times'][j] in cfg['time_choices'][j] and h['reference_flips'][j] in cfg['ref_choices'][j] for j in range(3)))
    k=(key,h['assumed_initial_id'],tuple(map(tuple,h['masks'])),tuple(h['acquisition_times']),tuple(h['reference_flips']))
    duplicate+=k in keys;keys.add(k)
    if not allowed or predicted!=h['predicted_values'] or match!=h['per_channel_match'] or accepted!=h['compatible'] or target!=h['proposed_target_id'] or h['retained_channels']!=cfg['keep'] or h['target_at']!=2: bad.append(h)
    totals[key]+=1
    if accepted: union[key].add(target);kept[key]+=1
check('all9472_hypotheses_reverse_time',not bad and duplicate==0,{'rows':len(H),'duplicates':duplicate,'violations':bad})
miss=[]
for key,r in lookup.items():
    cfg=configs[key[0]];expected_n=16*len(cfg['assumed_masks'])
    for choices in cfg['time_choices']+cfg['ref_choices']:expected_n*=len(choices)
    if totals[key]!=expected_n or totals[key]!=r['all_hypotheses'] or kept[key]!=r['compatible_hypotheses'] or sorted(union[key])!=r['compatible_target_ids']:miss.append(key)
check('complete_hypothesis_domains_and_unions',not miss,{'inferences':len(lookup),'violations':miss})

badcsv=[]
for stem,rows in [('inferences_all',I),('observations_all',O),('hypotheses_all_including_rejected',H),('trajectories_all',T),('summaries',S)]:
    cs=list(csv.DictReader((ROOT/'results'/f'{stem}.csv').open()))
    if len(cs)!=len(rows):badcsv.append([stem,'count']);continue
    for k,(a,b) in enumerate(zip(cs,rows)):
        for key,v in b.items():
            expected=json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else ('' if v is None else str(v))
            if a[key]!=expected:badcsv.append([stem,k,key])
check('csv_jsonl_equivalence',not badcsv,{'files':5,'violations':badcsv})

check('unobserved_d_pairing',all(all((x^1) in r['compatible_target_ids'] for x in r['compatible_target_ids']) for r in I),'d does not enter acquisition or dynamics; paired alternatives remain')
check('non_simultaneous_tuple',all(r['observations'] not in [x[:3] for x in r['true_trajectory']] for r in I if r['case']=='dynamic_naive_all'),'All16 asynchronous triples occur in none of their3 generator states')

# Additional counterexample: the allowed family omits a single flip of a.
observed=[0,0,0];actual_target=8;allowed=[[[0,0],[0,0]],[[1,1],[1,1]]]
counter_candidates=sorted({v for v in range(16) for masks in allowed
    if all(back_value(v,masks,t,j,0)==observed[j] for j,t in enumerate([0,1,2]))})
counter={'true_initial':[0,0,0,0],'true_trajectory':[[0,0,0,0],[1,0,0,0],[1,0,0,0]],
         'observations':observed,'assumed_dynamics':allowed,'target_id':actual_target,
         'compatible_target_ids':counter_candidates,'truth_retained':actual_target in counter_candidates,
         'conclusion':'Union over a family that omits the generating dynamics can exclude truth.'}
check('out_of_family_counterexample',counter_candidates==[0,1,4,5] and actual_target not in counter_candidates,counter)
(OUT/'COUNTEREXAMPLE_MODEL_OMISSION.json').write_text(json.dumps(counter,indent=2)+'\n')

result={'review_kind':'independent closed-form and reverse-time reconstruction','producer_imported_or_executed':False,'checks_total':len(checks),'checks_passed':sum(x['passed'] for x in checks),'checks':checks,'source_sha256':R['source_sha256'],'scope':'Finite noiseless model only; no physical inference, calibration learning or control validation'}
(OUT/'AUDIT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'groups':len(checks),'passed':result['checks_passed']}))
assert all(x['passed'] for x in checks),'See AUDIT.json; results preserved'
