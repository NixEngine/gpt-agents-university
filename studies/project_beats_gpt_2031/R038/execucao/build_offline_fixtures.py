#!/usr/bin/env python3
"""Build fixed R038 inputs without importing either validator."""
from pathlib import Path
import copy, hashlib, json
ROOT=Path(__file__).resolve().parent

def payload(n):
    return b''.join(i.to_bytes(8,'big')+hashlib.shake_256(b'R038 producer block '+i.to_bytes(8,'big')).digest(248) for i in range(n))

def doc(n=3):
    b=payload(n)
    return {'schema':'R038.write-contract.v1','attempt_id':'R038-offline','payload_hex':b.hex(),'payload_sha256':hashlib.sha256(b).hexdigest(),'block_bytes':256,'max_write_calls':3,'max_retries':1,'events':[]}

def with_permit():
    d=doc();b=bytes.fromhex(d['payload_hex'])
    d['events']=[
      {'kind':'write','call_id':'w1','offset':0,'requested':768,'offered_hex':b.hex(),'status':'progress','returned':256,'errno':None,'accepted_hex':b[:256].hex()},
      {'kind':'write','call_id':'w2','offset':256,'requested':512,'offered_hex':b[256:].hex(),'status':'would_block','returned':None,'errno':11,'accepted_hex':''},
      {'kind':'read_command','read_id':'r1','start':0,'count':256,'ack_expected':True},
      {'kind':'ack','ack_id':'a1','attempt_id':d['attempt_id'],'read_id':'r1','start':0,'count':256,'sha256':hashlib.sha256(b[:256]).hexdigest(),'data_hex':b[:256].hex()},
      {'kind':'retry_permit','after_call':'w2','basis_ack_id':'a1'}]
    return d

def main():
    out=ROOT/'fixtures';out.mkdir(exist_ok=False)
    inputs=[]
    def add(name,d,accepted,reason,checks,validator='validator.py'):
        (out/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
        inputs.append({'id':name,'fixture':'fixtures/'+name+'.json','validator':validator,'accepted':accepted,'failure_code':reason,'checks':checks})
    add('P01_permit_both_budgets',with_permit(),True,None,{'calls':2,'accepted_prefix_bytes':256,'retry_permit_outstanding':True})
    d=with_permit();b=bytes.fromhex(d['payload_hex']);d['events'].append({'kind':'write','call_id':'w3','offset':256,'requested':512,'offered_hex':b[256:].hex(),'status':'progress','returned':256,'errno':None,'accepted_hex':b[256:512].hex()})
    add('P02_retry_consumes_permit',d,True,None,{'calls':3,'accepted_prefix_bytes':512,'retries_consumed':1,'retry_permit_outstanding':False})
    add('P03_exact_payload_limit',doc(512),True,None,{'calls':0,'remaining_unaccepted_bytes':131072})
    d=with_permit();d['max_write_calls']=2
    add('N01_no_call_budget',d,False,'call_budget_at_permit',{'calls':2,'retry_permit_outstanding':False})
    old=copy.deepcopy(d);old['schema']='R037.write-contract.v1'
    add('H01_R037_pending_permit',old,True,None,{'calls':2,'retry_permit_outstanding':True},'vendor/R037_validator.py')
    d=with_permit();d['max_retries']=0
    add('N02_no_retry_budget',d,False,'retry_budget',{'calls':2,'retry_permit_outstanding':False})
    d=with_permit();d['max_write_calls']=2;d['max_retries']=0
    add('N03_both_budgets_exhausted',d,False,'retry_budget',{'calls':2,'retry_permit_outstanding':False})
    add('N04_payload_limit_exceeded',doc(513),False,'payload_size',{})
    d=doc();d['schema']='R037.write-contract.v1'
    add('N05_old_schema',d,False,'schema',{})
    (ROOT/'EXPECTED_OFFLINE.json').write_text(json.dumps({'scope':'Eight new-profile cases plus one declared historical comparison','cases':inputs},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'fixtures':len(inputs),'R038_cases':8,'historical_comparisons':1}))
if __name__=='__main__':main()
