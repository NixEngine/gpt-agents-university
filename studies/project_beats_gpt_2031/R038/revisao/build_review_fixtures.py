#!/usr/bin/env python3
"""Independent R038 finite inputs; no producer code import or execution."""
from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json

ROOT = Path(__file__).resolve().parent

def digest(b):
    return hashlib.sha256(b).hexdigest()

def payload(blocks):
    return b''.join(i.to_bytes(8, 'big') + bytes((19 + 53*i + 7*j) % 256 for j in range(248)) for i in range(blocks))

DATA = payload(4)

def base(events=None, calls=3, retries=1, data=DATA):
    return {'schema':'R038.write-contract.v1', 'attempt_id':'independent-R038',
            'payload_hex':data.hex(), 'payload_sha256':digest(data), 'block_bytes':256,
            'max_write_calls':calls, 'max_retries':retries, 'events':events or []}

def write(name, offset, requested, returned=None, status='progress'):
    offered = DATA[offset:offset+requested]
    return {'kind':'write','call_id':name,'offset':offset,'requested':requested,
            'offered_hex':offered.hex(),'status':status,'returned':returned,
            'errno':None if status=='progress' else (11 if status=='would_block' else 32),
            'accepted_hex':offered[:returned].hex() if status=='progress' else ''}

def read(name, start=0, count=256, ack=True):
    return {'kind':'read_command','read_id':name,'start':start,'count':count,'ack_expected':ack}

def ack(name, rid, start=0, count=256):
    b=DATA[start:start+count]
    return {'kind':'ack','ack_id':name,'attempt_id':'independent-R038','read_id':rid,
            'start':start,'count':count,'sha256':digest(b),'data_hex':b.hex()}

def permit(basis='A1', after='W2'):
    return {'kind':'retry_permit','after_call':after,'basis_ack_id':basis}

def main():
    fixtures=ROOT/'fixtures'
    if fixtures.exists():
        raise SystemExit('Refusing to overwrite fixtures')
    fixtures.mkdir()
    (ROOT/'payload_independente.bin').write_bytes(DATA)
    (ROOT/'payload_limite_512_blocos.bin').write_bytes(payload(512))
    (ROOT/'payload_invalido_513_blocos.bin').write_bytes(payload(513))
    common=[write('W1',0,1024,256),write('W2',256,768,status='would_block'),read('R1'),ack('A1','R1'),permit()]
    actual=common+[write('W3',256,768,256)]
    cases=[]
    def add(name,doc,accepted,code,checks=None,extra_checks=None):
        p=fixtures/(name+'.json')
        p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
        cases.append({'id':name,'file':p.relative_to(ROOT).as_posix(),'input_sha256':digest(p.read_bytes()),
                      'expected_accepted':accepted,'expected_failure_code':code,
                      'expected_final':checks or {},'extra_checks':extra_checks or []})
    shared={'accepted_prefix_bytes':256,'calls':2,'retries_consumed':0,'direct_ack_coverage_bytes':256,'retry_permit_outstanding':False}
    add('P01_joint_budget_then_write',base(actual),True,None,
        {'accepted_prefix_bytes':512,'calls':3,'retries_consumed':1,'retry_permit_outstanding':False,'direct_ack_coverage_bytes':256})
    add('N02_call_budget_at_permit',base(common,calls=2,retries=1),False,'call_budget_at_permit',shared)
    add('N03_retry_budget_at_permit',base(common,calls=3,retries=0),False,'retry_budget',shared)
    add('N04_both_budgets_exhausted',base(common,calls=2,retries=0),False,'retry_budget',shared)
    add('P05_pending_permit_has_both_budgets',base(common),True,None,{**shared,'retry_permit_outstanding':True})
    add('N06_call_after_last_budget',base(actual+[write('W4',512,512,256)]),False,'call_budget',
        {'accepted_prefix_bytes':512,'calls':3,'retries_consumed':1,'retry_permit_outstanding':False})
    no_new=[write('W1',0,1024,256),read('R1'),ack('A1','R1'),write('W2',256,768,status='would_block'),read('R2'),ack('A2','R2'),permit('A2')]
    add('N07_new_id_without_coverage',base(no_new),False,'permit_freshness',
        {**shared,'direct_ack_count_unique':2})
    old_ack=[write('W1',0,1024,256),read('R1'),ack('A1','R1'),write('W2',256,768,status='would_block'),ack('A1','R1'),permit()]
    add('N08_old_ack_duplicate_not_fresh',base(old_ack),False,'permit_freshness',
        {**shared,'direct_ack_count_unique':1,'direct_ack_duplicates':1})
    terminal=[write('W1',0,1024,256),write('W2',256,768,status='terminal')]
    add('N09_permit_after_terminal',base(terminal+[permit()]),False,'write_closed',
        {'accepted_prefix_bytes':256,'calls':2,'terminal_write':True,'retry_permit_outstanding':False})
    add('P10_ack_after_terminal',base([terminal[0],read('R1'),terminal[1],ack('A1','R1')]),True,None,
        {'accepted_prefix_bytes':256,'calls':2,'terminal_write':True,'direct_ack_coverage_bytes':256})
    add('N11_write_without_permit',base(common[:2]+[write('W3',256,768,256)]),False,'retry_without_permit',
        {'accepted_prefix_bytes':256,'calls':2,'retries_consumed':0,'retry_permit_outstanding':False})
    add('N12_boolean_call_budget',base([],calls=True,retries=0),False,'integer',extra_checks=['no_final'])
    legacy=base([]);legacy['schema']='R037.write-contract.v1'
    add('N13_old_schema_no_automatic_conversion',legacy,False,'schema',extra_checks=['no_final'])
    evidence=[write('W1',0,1024,256),read('R1',ack=False),
              {'kind':'child_exit','returncode':0,'protocol':'ordered_exact_reads_before_exit.v1'},
              {'kind':'inferred','evidence_id':'E1','read_id':'R1'},
              {'kind':'retrospective','evidence_id':'E2','read_id':'R1','sha256':digest(DATA[:256]),'data_hex':DATA[:256].hex()}]
    add('P14_evidence_channels_and_cuts',base(evidence),True,None,
        {'accepted_prefix_bytes':256,'calls':1,'inferred_coverage_bytes':256,'retrospective_coverage_bytes':256,'direct_ack_coverage_bytes':0},
        ['evidence_snapshots'])
    add('P15_upper_payload_limit',base([],data=payload(512)),True,None,
        {'accepted_prefix_bytes':0,'remaining_unaccepted_bytes':131072,'calls':0})
    add('N16_above_payload_limit',base([],data=payload(513)),False,'payload_size',extra_checks=['no_final'])
    baseline=[]
    for source,bid,accepted,code,checks in [
        ('P01_joint_budget_then_write','B01_existing_valid',True,None,{'accepted_prefix_bytes':512,'calls':3,'retries_consumed':1}),
        ('N02_call_budget_at_permit','B02_old_pending_without_call_budget',True,None,{**shared,'retry_permit_outstanding':True}),
        ('N03_retry_budget_at_permit','B03_existing_retry_rejection',False,'retry_budget',shared),
        ('P15_upper_payload_limit','B15_old_size_rejection',False,'payload_size',{})]:
        doc=json.loads((fixtures/(source+'.json')).read_text());doc['schema']='R037.write-contract.v1'
        p=fixtures/(bid+'.json');p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
        baseline.append({'id':bid,'file':p.relative_to(ROOT).as_posix(),'input_sha256':digest(p.read_bytes()),
                         'source_case':source,'expected_accepted':accepted,'expected_failure_code':code,
                         'expected_final':checks,'extra_checks':['no_final'] if code=='payload_size' else []})
    expected={'round':'R038','created_at_utc':datetime.now(timezone.utc).isoformat(),
              'new_code_read':False,'producer_results_read':False,'schema':'R038.write-contract.v1',
              'error_precedence':'retry_budget before call_budget_at_permit, as producer pre-registration communication',
              'payload_formula':'block i: i.to_bytes(8,big) followed by248bytes ((19+53*i+7*j)%256), j0..247',
              'new_cases':cases,'baseline_R037':baseline,
              'scope':'16new-contract cases (5positive11negative),4legacy comparisons; not OS campaigns or random samples'}
    (ROOT/'EXPECTED_PRE_EXECUTION.json').write_text(json.dumps(expected,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'new_cases':len(cases),'baseline_cases':len(baseline),'expected_sha256':digest((ROOT/'EXPECTED_PRE_EXECUTION.json').read_bytes())}))

if __name__=='__main__':
    main()
