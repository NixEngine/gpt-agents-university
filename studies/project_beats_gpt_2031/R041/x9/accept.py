"""Read-only verifier for the producer's CPU replay and optional returned stage envelope."""
import csv,hashlib,json,sys
from pathlib import Path
from collections import Counter
from jsonschema import Draft202012Validator,FormatChecker
base=Path(__file__).resolve().parents[1]
d=Path(sys.argv[1]).resolve()
def req(ok,msg):
    if not ok: raise ValueError(msg)
def load(p):return json.loads(p.read_text())
def check_schema(name,x):
    s=load(base/'x9'/(name+'.schema.json'))
    Draft202012Validator.check_schema(s)
    Draft202012Validator(s,format_checker=FormatChecker()).validate(x)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(newline='') as f: yield from csv.DictReader(f)
def count(p):return sum(1 for _ in rows(p))
plan=load(d/'campaign_r038.json')
check_schema('simulation_campaign',plan)
state=load(d/'execution.json')
req(state['status']=='passed' and plan['run_id']==state['run_id'],'no accepted cpu run')
req(sha(d/'source.json')==plan['input_manifest_sha256'],'source manifest')
for n,h in load(d/'source.json').items():req(sha(base/n)==h,n)
expected=load(base/'expected.json')
req(load(d/'fingerprints.json')==expected,'manifest mismatch')
for n,h in expected.items():req(sha(d/n)==h,n)
counts={m:count(d/m/'raw.csv') for m in load(base/'campaign.json')['modules']}
req(counts==dict(body=5184,sense=9600,care=3636,impact=3996,learn=15344,power=4078),'row count')
seen=Counter()
for r in rows(d/'care/raw.csv'):
    if r['case_id']=='grid' and r['in_A_d']==r['in_B_d']=='0':
        seen[r['issued']]+=1
    if r['done']=='1':req(r['post_observed']=='1' and r['applied']=='ARRIVED','unobserved close')
req(sum(seen.values())==900 and seen['ARRIVED']==49,'care')
modes=Counter();cross=Counter()
for j,(i,o,l) in enumerate(zip(*[rows(d/n) for n in ('inputs.csv','outputs.csv','origins.csv')],strict=True),1):
    req(i['id']==o['id']==l['id']==str(j),'row linkage')
    a=int(o['action']);modes[a]+=1
    if a==7:
        req([i[c] for c in ('peer','alert','rest_due','rest_site','stop_safe','group_ok')]==list('000111') and i['request'] in ('0','2'),'terminal predicate')
    if i['peer']!='0':
        req(a not in [1,5,7] and o['help_open']=='1' and (a==2 or o['relay']=='1'),'obligation dropped')
    if a==2:req(i['contact']==i['certificate']=='1' and i['peer']=='1' and i['budget']=='2' and i['request'] in ('0','2'),'support without clearance')
    if i['saturated']=='1':req(o['compute']=='0','unprotected load')
    if o['update']=='4':
        req(i['checks']=='63' and i['quiet']=='2' and a==0 and o['next_certificate']=='0','activation')
    if l['family']=='cross':
        cross[a]+=1
        for m in ('care','power','body','sense','learn'):req(0<int(l[m])<=counts[m],'missing origin')
req(len(cross)==9 and sum(cross.values())==864 and j==69984,'coverage')
if len(sys.argv)>2:
    receipt=load(Path(sys.argv[2]))
    check_schema('x9_deployment_receipt',receipt)
    req(receipt['implementation_commit']==plan['implementation_commit'],'commit mismatch')
    print('Stage receipt schema and implementation ID checked. Referenced evidence and device identity require review.')
print(json.dumps(dict(cpu_hashes=len(expected),modules=counts,at_destination=seen,cross=cross,mode_rows=j,physical_confirmation=False)))
