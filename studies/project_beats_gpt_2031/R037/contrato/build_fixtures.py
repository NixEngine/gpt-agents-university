#!/usr/bin/env python3
"""Construct finite fixtures and declared expectations without invoking validator."""
from pathlib import Path
import copy,hashlib,json

ROOT=Path(__file__).resolve().parent
P=b''.join(i.to_bytes(8,'big')+hashlib.shake_256(b'GPT2031.R037.block.v1'+i.to_bytes(8,'big')).digest(248) for i in range(3))

def sha(b):return hashlib.sha256(b).hexdigest()
def w(call,offset,requested,returned=None,status='progress'):
 return dict(kind='write',call_id=call,offset=offset,requested=requested,offered_hex=P[offset:offset+requested].hex(),status=status,returned=returned,errno=None if status=='progress' else 11 if status=='would_block' else 32,accepted_hex=P[offset:offset+returned].hex() if status=='progress' else '')
def rd(read,start,count,ack=True):return dict(kind='read_command',read_id=read,start=start,count=count,ack_expected=ack)
def ack(a,r,start,count):
 b=P[start:start+count];return dict(kind='ack',ack_id=a,attempt_id='attempt-R037-A',read_id=r,start=start,count=count,sha256=sha(b),data_hex=b.hex())
def doc(events,retries=1):return dict(schema='R037.write-contract.v1',attempt_id='attempt-R037-A',payload_hex=P.hex(),payload_sha256=sha(P),block_bytes=256,max_write_calls=4,max_retries=retries,events=events)
def permit(a='A1',call='W2'):return dict(kind='retry_permit',after_call=call,basis_ack_id=a)
def exit0():return dict(kind='child_exit',returncode=0,protocol='ordered_exact_reads_before_exit.v1')
base=doc([w('W1',0,768,256),w('W2',256,512,status='would_block'),rd('R1',0,256),ack('A1','R1',0,256),permit(),w('W3',256,512,512),rd('R2',256,512),ack('A2','R2',256,512)])
full=doc([w('W1',0,768,768)])
cases=[]
def add(name,d,accepted,code=None,checks=None):
 cases.append((name,d,dict(accepted=accepted,failure_code=code,checks=checks or {})))
add('P01_partial_would_block_retry',base,True,checks={'accepted_prefix_bytes':768,'calls':3,'retries_consumed':1,'direct_ack_coverage_bytes':768})
add('P02_terminal_after_partial',doc([w('W1',0,768,256),w('W2',256,512,status='terminal')]),True,checks={'accepted_prefix_bytes':256,'terminal_write':True,'remaining_unaccepted_bytes':512})
x=copy.deepcopy(full);x['events'] += [rd('R1',0,768,False),exit0(),dict(kind='inferred',evidence_id='E1',read_id='R1'),dict(kind='retrospective',evidence_id='E2',read_id='R1',sha256=sha(P),data_hex=P.hex())]
add('P03_no_ack_indirect_and_retrospective',x,True,checks={'direct_ack_coverage_bytes':0,'inferred_coverage_bytes':768,'retrospective_coverage_bytes':768,'physical_consumed_bytes':None})
add('P04_no_consumption_evidence',copy.deepcopy(full),True,checks={'direct_ack_coverage_bytes':0,'inferred_coverage_bytes':0,'retrospective_coverage_bytes':0,'physical_consumed_bytes':None})
x=copy.deepcopy(base);x['events'].insert(4,copy.deepcopy(x['events'][3]));add('P05_exact_ack_duplicate',x,True,checks={'direct_ack_duplicates':1,'direct_ack_count_unique':2,'direct_ack_coverage_bytes':768})
x=copy.deepcopy(full);x['events'] += [rd('R1',0,512),ack('A1','R1',0,512),rd('R2',256,512),ack('A2','R2',256,512)];add('P06_overlapping_ack_coverage',x,True,checks={'direct_ack_count_unique':2,'direct_ack_coverage_bytes':768})
x=copy.deepcopy(base);del x['events'][4];add('N01_retry_without_permit',x,False,'retry_without_permit')
x=doc([w('W1',0,768,256),w('W2',256,512,status='terminal'),w('W3',256,512,512)]);add('N02_retry_after_terminal',x,False,'write_closed')
x=copy.deepcopy(base);x['events'][1]['offset']=0;add('N03_wrong_cursor',x,False,'cursor')
x=copy.deepcopy(full);x['events'][0]['returned']=769;add('N04_overstated_progress',x,False,'integer')
x=copy.deepcopy(base);x['events'][3]['attempt_id']='another-attempt';add('N05_wrong_ack_attempt',x,False,'ack_attempt')
x=copy.deepcopy(base);x['events'][3]['count']=512;add('N06_wrong_ack_span',x,False,'ack_span')
x=copy.deepcopy(base);x['events'][3]['sha256']='0'*64;add('N07_wrong_ack_hash',x,False,'ack_hash')
x=copy.deepcopy(full);x['events'] += [rd('R1',0,256),ack('A1','R1',0,256),rd('R2',256,256),ack('A1','R2',256,256)];add('N08_conflicting_ack_identity',x,False,'ack_conflict')
x=copy.deepcopy(base);x['events'][0]['accepted_hex']=P[256:512].hex();add('N09_shifted_accepted_block',x,False,'accepted_content')
x=copy.deepcopy(full);x['events'][0]['offered_hex']=(P[:256]*3).hex();add('N10_replayed_offered_blocks',x,False,'offered_content')
x=copy.deepcopy(base);x['max_retries']=0;add('N11_retry_budget_exhausted',x,False,'retry_budget')
x=copy.deepcopy(full);x['events'] += [rd('R1',0,768,False),dict(kind='inferred',evidence_id='E1',read_id='R1')];add('N12_inference_without_exit',x,False,'inference_basis')
x=copy.deepcopy(full);x['events'][0]['offset']=False;add('N13_bool_numeric',x,False,'integer')
x=doc([w('W1',0,768,256),rd('R1',0,768),ack('A1','R1',0,768)]);add('N14_ack_unaccepted_span',x,False,'read_unaccepted')

def main():
 (ROOT/'fixtures').mkdir(exist_ok=True);(ROOT/'payloads').mkdir(exist_ok=True)
 (ROOT/'payloads/payload.bin').write_bytes(P)
 for i in range(3):(ROOT/f'payloads/block_{i:02}.bin').write_bytes(P[i*256:(i+1)*256])
 (ROOT/'payloads/shifted_first_block.bin').write_bytes(P[256:512])
 (ROOT/'payloads/replayed_blocks.bin').write_bytes(P[:256]*3)
 expected=[]
 for name,d,expect in cases:
  (ROOT/f'fixtures/{name}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
  expected.append({'case':name,'file':f'fixtures/{name}.json',**expect})
 (ROOT/'EXPECTED.json').write_text(json.dumps({'origin':'Declared from written contract before validator execution','cases':expected},ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'cases':len(cases),'positive':sum(x[2]['accepted'] for x in cases),'payload_bytes':len(P),'payload_sha256':sha(P),'block_sha256':[sha(P[i:i+256]) for i in range(0,len(P),256)]},indent=2))
if __name__=='__main__':main()
