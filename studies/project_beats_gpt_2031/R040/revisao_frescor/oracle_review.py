"""Independent bounded oracle from possible integer instants and accepted history.

Does not import or execute the producer evaluator. Applicable to the supplied
finite, well-shaped synthetic fixtures. Enumerates declared time windows and
their Cartesian products instead of calling the producer interval formulas.
"""
import argparse, datetime, hashlib, itertools, json, platform
from pathlib import Path

def digest(data): return hashlib.sha256(data).hexdigest()
def key(s):return tuple(s[k] for k in ('source_id','channel_id','acquisition_epoch','sample_id'))
def seqkey(s):return tuple(s[k] for k in ('source_id','channel_id','acquisition_epoch','sequence'))
def immutable(s):
    a=s['acquisition']
    return (s['sequence'],s['object_id'],s['object_revision'],s['payload_encoding'],s['payload_sha256'],
            a['clock_domain'],a['clock_epoch'],a['start_ns'],a['end_ns'])
def same_frame(a,b):return (a['clock_domain'],a['clock_epoch'])==(b['clock_domain'],b['clock_epoch'])

def times(window):
    lo,hi=window['start_ns'],window['end_ns']
    assert type(lo) is int and type(hi) is int and 0<=lo<=hi<(1<<63)
    assert hi-lo<=2000, 'oracle scope is bounded finite fixtures'
    return range(lo,hi+1)

def age_by_possible_instants(window,judgment,limit):
    if not same_frame(window,judgment):return None,'indeterminate'
    values=[judgment['now_ns']-instant for instant in times(window)]
    bounds=[min(values),max(values)]
    if all(v<0 for v in values):state='inconsistent'
    elif any(v<0 for v in values):state='indeterminate'
    elif all(v<=limit for v in values):state='fresh'
    elif all(v>limit for v in values):state='stale'
    else:state='indeterminate'
    return bounds,state

def order_by_cartesian_product(acquisition,receipt):
    if not same_frame(acquisition,receipt):return 'incomparable'
    possibilities={a<=r for a,r in itertools.product(times(acquisition),times(receipt))}
    return {frozenset({True}):'ordered',frozenset({False}):'inconsistent',
            frozenset({True,False}):'overlap_indeterminate'}[frozenset(possibilities)]

def oracle_case(case):
    accepted_history=[];out=[]
    for s in case['samples']:
        # The present oracle intentionally does not certify arbitrary malformed
        # inputs: these are shape-checked bounded fixtures from the preregister.
        assert isinstance(s['payload'],str) and s['payload_encoding']=='utf-8'
        assert type(s['sequence']) is int and 0<=s['sequence']<(1<<63)
        times(s['acquisition']);times(s['receipt'])
        n=len(accepted_history)
        row=dict(record_accepted=False,rejection=None,identity_status='not_committed',
            counts_as_new_reported_sample=False,content_freshness='not_evaluated',arrival_freshness='not_evaluated',
            causal_order='not_evaluated',content_age_ns=None,arrival_age_ns=None,
            ledger_entries_before=n,ledger_entries_after=n,physical_confirmation=False,
            physical_consumed_bytes=None,independent_observation=None,measurement_validity='not_assessed',
            claim_scope='declared_metadata_and_local_ledger_only')
        identity_rows=[old for old in accepted_history if key(old)==key(s)]
        sequence_rows=[old for old in accepted_history if seqkey(old)==seqkey(s)]
        if digest(s['payload'].encode('utf-8'))!=s['payload_sha256']:
            row['rejection']='payload_hash_mismatch'
        elif any(immutable(old)!=immutable(s) for old in identity_rows):
            row['rejection']='identity_binding_conflict'
        elif any(key(old)!=key(s) for old in sequence_rows):
            row['rejection']='sequence_identity_conflict'
        else:
            ca,cf=age_by_possible_instants(s['acquisition'],case['judgment'],case['policy']['max_content_age_ns'])
            ra,rf=age_by_possible_instants(s['receipt'],case['judgment'],case['policy']['max_arrival_age_ns'])
            order=order_by_cartesian_product(s['acquisition'],s['receipt'])
            row.update(content_age_ns=ca,content_freshness=cf,arrival_age_ns=ra,arrival_freshness=rf,causal_order=order)
            if cf=='inconsistent':row['rejection']='acquisition_definitely_future'
            elif rf=='inconsistent':row['rejection']='receipt_definitely_future'
            elif order=='inconsistent':row['rejection']='acquisition_after_receipt'
            else:
                new=not identity_rows
                if new:accepted_history.append(s)
                row.update(record_accepted=True,identity_status='new_reported_identity' if new else 'repeated_reported_identity',
                    counts_as_new_reported_sample=new,ledger_entries_after=len(accepted_history))
        out.append(row)
    return out

def differences(a,b,path=''):
    if isinstance(a,dict) and isinstance(b,dict):
        result=[]
        for k in sorted(set(a)|set(b)):
            q=path+'/'+str(k).replace('~','~0').replace('/','~1')
            if k not in a or k not in b:result.append({'pointer':q,'oracle':a.get(k),'producer':b.get(k),'missing_key':True})
            else:result+=differences(a[k],b[k],q)
        return result
    if isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        return [z for i,(x,y) in enumerate(zip(a,b)) for z in differences(x,y,path+'/'+str(i))]
    return [] if type(a)==type(b) and a==b else [{'pointer':path,'oracle':a,'producer':b}]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--results',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    if args.output.exists():raise SystemExit('Output exists; preserve it')
    rows=[]
    for f in sorted((args.source/'fixtures').glob('*.json')):
        case=json.loads(f.read_bytes());raw=(args.results/(case['case_id']+'.result.json')).read_bytes();record=json.loads(raw)
        oracle=oracle_case(case);actual=record['actual']
        diffs=differences(oracle,actual)
        rows.append({'case_id':case['case_id'],'fixture_sha256':digest(f.read_bytes()),'producer_result_sha256':digest(raw),
                     'oracle':oracle,'producer':actual,'oracle_matches_producer':not diffs,'differences':diffs,
                     'oracle_matches_initial_expectation':oracle==case['expected']})
    total=sum(len(r['oracle']) for r in rows)
    matches=sum(o==a for r in rows for o,a in zip(r['oracle'],r['producer']))
    result={'schema':'GPT2031.R040.freshness-independent-oracle.v1','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'python':platform.python_version(),'oracle_code_sha256':digest(Path(__file__).read_bytes()),
            'source_variant':args.source.name,'cases':len(rows),'matching_cases':sum(r['oracle_matches_producer'] for r in rows),
            'sample_judgments':total,'matching_sample_judgments':matches,
            'producer_code_imported':False,'producer_code_executed':False,
            'oracle_method':'Finite sets of possible integer instants; Cartesian products for acquisition/receipt order; independent accepted-history reconstruction.',
            'scope_limit':'Only the finite well-shaped fixture set. Same model-family review is not statistical independence or physical validation.',
            'physical_confirmation':False,'rows':rows}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=False))
    print(json.dumps({'differences':[{ 'case_id':r['case_id'],'differences':r['differences']} for r in rows if r['differences']]},ensure_ascii=False))

if __name__=='__main__':main()
