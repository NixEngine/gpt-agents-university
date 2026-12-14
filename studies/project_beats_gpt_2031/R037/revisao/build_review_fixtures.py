"""Independent, hand-specified finite R037 cases. Does not import producer."""
from pathlib import Path
from datetime import datetime, timezone
import copy, json, hashlib
P=Path(__file__).resolve().parent
OUT=P/'fixtures'
OUT.mkdir(exist_ok=True)
payload=b''.join(i.to_bytes(8,'big')+bytes([13+61*i])*248 for i in range(4))
assert len(payload)==1024
assert len({payload[i:i+256] for i in range(0,1024,256)})==4
(P/'payload_independente.bin').write_bytes(payload)
H=lambda b:hashlib.sha256(b).hexdigest()
def write(cid, offset=0, requested=768, returned=256, status='progress'):
 return dict(kind='write',call_id=cid,offset=offset,requested=requested,offered_hex=payload[offset:offset+requested].hex(),status=status,returned=returned if status=='progress' else None,errno=None if status=='progress' else (11 if status=='would_block' else 32),accepted_hex=payload[offset:offset+returned].hex() if status=='progress' else '')
def read(rid='r1',start=0,count=256,ack=True):return dict(kind='read_command',read_id=rid,start=start,count=count,ack_expected=ack)
def ack(aid='a1',rid='r1',start=0,count=256,attempt='independent-R037'):
 b=payload[start:start+count];return dict(kind='ack',ack_id=aid,attempt_id=attempt,read_id=rid,start=start,count=count,sha256=H(b),data_hex=b.hex())
def ex(code=0):return dict(kind='child_exit',returncode=code,protocol='ordered_exact_reads_before_exit.v1')
def base(events,maxcalls=8,maxretries=3):return dict(schema='R037.write-contract.v1',attempt_id='independent-R037',payload_hex=payload.hex(),payload_sha256=H(payload),block_bytes=256,max_write_calls=maxcalls,max_retries=maxretries,events=copy.deepcopy(events))
def perm(w='w2',a='a1'):return dict(kind='retry_permit',after_call=w,basis_ack_id=a)
rows=[]
def add(i,description,doc,accepted,expected=None,reason=''):
 name=i+'.json';(OUT/name).write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n');rows.append(dict(id=i,description=description,path='fixtures/'+name,accepted=accepted,expected_state=expected or {},reason=reason))
add('P01','empty prefix: absence stays unknown',base([]),True,dict(accepted_prefix_bytes=0,direct_ack_coverage_bytes=0,direct_ack_count_unique=0,physical_consumed_bytes=None))
add('P02','partial progress and unresolved would-block',base([write('w1'),write('w2',256,512,status='would_block')]),True,dict(accepted_prefix_bytes=256,calls=2,retries_consumed=0,direct_ack_coverage_bytes=0))
add('P03','authorized retry preserves offset',base([write('w1'),write('w2',256,512,status='would_block'),read(),ack(),perm(),write('w3',256,512,256)]),True,dict(accepted_prefix_bytes=512,calls=3,retries_consumed=1,direct_ack_coverage_bytes=256))
add('N04','write while blocked without permit',base([write('w1'),write('w2',256,512,status='would_block'),write('w3',256,512,256)]),False)
add('N05','call budget exceeded',base([write('w1'),write('w2',256,256,256)],1,0),False)
add('N06','write after EPIPE',base([write('w1'),write('w2',256,512,status='terminal'),write('w3',256,256,256)]),False)
add('N07','cursor displacement',base([write('w1'),write('w2',512,256,256)]),False)
n=write('w1',0,256,257);add('N08','return above offered count',base([n]),False)
add('P09','late ACK after EPIPE preserves earlier progress',base([write('w1'),read(),write('w2',256,512,status='terminal'),ack()]),True,dict(accepted_prefix_bytes=256,terminal_write=True,direct_ack_coverage_bytes=256,direct_ack_count_unique=1))
add('N10','call identity reused',base([write('w1'),write('w1',256,256,256)]),False)
add('P11','direct ACK of accepted prefix',base([write('w1'),read(),ack()]),True,dict(accepted_prefix_bytes=256,direct_ack_coverage_bytes=256,direct_ack_count_unique=1))
add('N12','ACK belongs to different attempt',base([write('w1'),read(),ack(attempt='other')]),False)
add('N13','ACK extends beyond accepted prefix',base([write('w1'),read(),ack(count=512)]),False)
n=ack();n['sha256']='0'*64;add('N14','ACK hash mismatch',base([write('w1'),read(),n]),False)
n=write('w1');n['accepted_hex']=payload[256:512].hex();add('N15','equal length shifted accepted block',base([n]),False)
n=write('w1',0,512,512);n['offered_hex']=(payload[:256]*2).hex();n['accepted_hex']=n['offered_hex'];add('N16','equal length repeated offered block',base([n]),False)
add('P17','identical ACK duplicate is idempotent',base([write('w1'),read(),ack(),ack()]),True,dict(direct_ack_count_unique=1,direct_ack_duplicates=1,direct_ack_coverage_bytes=256))
add('N18','conflicting ACK under same identity',base([write('w1',0,512,512),read(),ack(),read('r2',256,256),ack('a1','r2',256,256)]),False)
add('P19','different ACK identities, same and overlapping intervals',base([write('w1',0,512,512),read(),ack(),read('r2'),ack('a2','r2'),read('r3',128),ack('a3','r3',128)]),True,dict(direct_ack_count_unique=3,direct_ack_duplicates=0,direct_ack_coverage_bytes=384))
add('N20','fresh identity without new coverage cannot permit retry',base([write('w1'),read(),ack(),write('w2',256,512,status='would_block'),read('r2'),ack('a2','r2'),perm('w2','a2')]),False)
add('P21','inference requires declared ordered protocol and exit',base([write('w1'),read(ack=False),ex(),dict(kind='inferred',evidence_id='i1',read_id='r1')]),True,dict(direct_ack_coverage_bytes=0,inferred_coverage_bytes=256,retrospective_coverage_bytes=0,physical_consumed_bytes=None))
b=payload[:256];add('P22','retrospective evidence leaves earlier snapshots intact',base([write('w1'),read(ack=False),ex(),dict(kind='retrospective',evidence_id='e1',read_id='r1',sha256=H(b),data_hex=b.hex())]),True,dict(direct_ack_coverage_bytes=0,inferred_coverage_bytes=0,retrospective_coverage_bytes=256,physical_consumed_bytes=None))
n=write('w1',0,256,1);n['returned']=True;add('N23','boolean used as returned count',base([n]),False)
add('N24','top-level type is not object',[],False)
n=write('w1');n['physical_consumed_bytes']=256;add('N25','unknown nested claim',base([n]),False)
assert len(rows)==25
plan=dict(recorded_at_utc=datetime.now(timezone.utc).isoformat(),producer_implementation_read=False,producer_results_read=False,expected_from='CRITERIOS_PREVIOS.md plus CONTRATO_R037.md read before execution',payload_construction='Four 256-byte blocks. Header i.to_bytes(8,big), remainder repeated byte13+61*i. Independent of producer fixture generator. Exact byte identity is the oracle.',payload_sha256=H(payload),payload_bytes=len(payload),cases=rows,grammar_resolutions={'atomic_write':'N09 result without call cannot be encoded; P09 late ACK after terminal substituted before execution.','coverage':'P19 three different ACK ids, lengths256+256+256, set union0..383=384.','zero_physical':'No positive known-zero encoding in this grammar; physical_consumed_bytes always null, read intervals nonempty. S20 replaced by N20 no-new-coverage permit. This does not test a physical zero observer.','evidence':'Inference and retrospective counts stay in separate channels, snapshots prefix-specific.'})
(P/'EXPECTED_PRE_EXECUTION.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'cases':len(rows),'positive':sum(x['accepted'] for x in rows),'negative':sum(not x['accepted'] for x in rows),'expected_sha256':H((P/'EXPECTED_PRE_EXECUTION.json').read_bytes()),'payload_sha256':H(payload)},indent=2))
