"""Independent semantic review. Does not import or execute producer run_study.

Run: python review_clock_contract.py path/to/clock_contract.py output_prefix
Oracle expectations are supplied here using Fraction arithmetic and explicit cases.
"""
from dataclasses import replace, FrozenInstanceError
from fractions import Fraction as F
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
TARGET=Path(sys.argv[1]).resolve()
PREFIX=sys.argv[2]
spec=importlib.util.spec_from_file_location('independent_clock_target',TARGET)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
records=[]
serial=0

def ref(t=0, clock='ref',epoch='R',unit='s'):
    return m.RefInstant(clock,epoch,unit,t)

def raw(identity='event',tick=3,clock='sensor',epoch='S',available=5000,received=5001):
    return json.dumps({'record_type':'Observation','record':{
        'record_id':identity,'source_trace':'synthetic reviewer source',
        'observer_id':'observer','recipient_id':'recipient','value':'measurement',
        'source_kind':'physical_measurement',
        'event_time':{'clock':clock,'epoch':epoch,'tick':tick},
        'available_at':{'clock':'ref','epoch':'R','tick':available},
        'received_at':{'clock':'ref','epoch':'R','tick':received}}},sort_keys=True)

def cal(**kw):
    d=dict(calibration_id='map',version='1',source_clock='sensor',source_epoch='S',
           source_generation='G',source_unit='ticks',reference_clock='ref',
           reference_epoch='R',reference_unit='s',rate=m.Interval(1,1),
           offset=m.Interval(0,0),source_min=-100,source_max=10000,
           available_at=ref(0),received_at=ref(0),source_trace='reviewer calibration',modulus=None)
    d.update(kw);return m.Calibration(**d)

def context(raw_row=None,**kw):
    d=dict(generation='G',unit='ticks',available_at=ref(0),received_at=ref(0),
           source_trace='reviewer context',cycles=None)
    d.update(kw)
    # Final contract: cycle counts are bound to ID and exact raw-byte digest.
    if d.get('cycles') is not None and raw_row is not None:
        d['observation_id']=json.loads(raw_row)['record']['record_id']
        d['observation_sha256']=hashlib.sha256(raw_row.encode('utf-8')).hexdigest()
    return m.SourceContext(**d)

def translated(c=None,row=None,ctx=None,cutoff=None,sidecar=None):
    global serial
    c=c or cal();row=row or raw();ctx=ctx or context(row);cutoff=cutoff or ref(10000)
    s=sidecar or m.ClockSidecar()
    if sidecar is None:s.add_calibration(c)
    serial+=1
    return s,s.translate('receipt-'+str(serial),row,ctx,c.calibration_id,c.version,cutoff)

def bounds(i):return [str(i.low),str(i.high)]

def check(group,name,fn,expected=None,reject=False):
    rec={'group':group,'name':name,'expected':'ContractError' if reject else expected}
    try:
        actual=fn()
        rec['actual']=actual
        rec['passed']=False if reject else actual==expected
    except Exception as e:
        rec['exception_type']=type(e).__name__;rec['exception']=str(e)
        rec['passed']=reject and isinstance(e,m.ContractError)
    records.append(rec)

# 1. An affine image is checked against all four coefficient corners, including x<0.
for slope in ((F(1),F(1)),(F(1,2),F(3,2)),(F(2),F(3))):
 for intercept in ((F(-7),F(-2)),(F(0),F(0)),(F(4),F(6))):
  for x in (-5,0,4):
   values=[a*x+b for a in slope for b in intercept]
   expected=[str(min(values)),str(max(values))]
   def run(slope=slope,intercept=intercept,x=x):
    _,r=translated(cal(rate=m.Interval(*slope),offset=m.Interval(*intercept)),raw(tick=x))
    return bounds(r.reference_interval)
   check('affine_corners',f'{slope}/{intercept}/x={x}',run,expected)

# 2. Shared affine parameters and endpoint-only bounds answer distinct questions.
s=m.ClockSidecar();c=cal(rate=m.Interval(2,3),offset=m.Interval(100,200));s.add_calibration(c)
_,a=translated(c,raw('a',2),sidecar=s);_,b=translated(c,raw('b',5),sidecar=s)
check('shared_parameters','offset cancels for fixed shared map',lambda:bounds(s.duration_shared_mapping(a,b)),['6','9'])
check('shared_parameters','endpoint enclosure retains correlation ignorance',lambda:bounds(s.difference_by_endpoint_bounds(a,b)),['-96','111'])
check('shared_parameters','reversed source endpoints rejected',lambda:s.duration_shared_mapping(b,a),reject=True)
c2=cal(version='2',rate=m.Interval(2,3),offset=m.Interval(300,400));s.add_calibration(c2)
_,d=translated(c2,raw('d',5),sidecar=s)
check('independent_parameters','independent offset retained',lambda:bounds(s.difference_by_endpoint_bounds(a,d)),['104','311'])
check('independent_parameters','different map cannot use shared cancellation',lambda:s.duration_shared_mapping(a,d),reject=True)

# 3. Source identity, generation and unit must agree.
for field,bad in (('clock','other'),('epoch','other')):
 check('source_identity',field,lambda field=field,bad=bad:translated(row=raw(**{field:bad})),reject=True)
for field,bad in (('generation','other'),('unit','other')):
 check('source_identity',field,lambda field=field,bad=bad:translated(ctx=context(**{field:bad})),reject=True)
for field,bad in (('clock','other'),('epoch','other'),('unit','ms')):
 check('reference_identity',field,lambda field=field,bad=bad:translated(cutoff=ref(10000,**{field:bad})),reject=True)
check('reference_identity','nested source-context reference',lambda:translated(ctx=context(available_at=ref(0,epoch='other'))),reject=True)

# 4. Cyclic counters require cycle context; no cycle reconstruction is guessed.
cy=cal(modulus=10,source_min=0,source_max=100)
_,amb=translated(cy,raw(tick=3),context(cycles=None))
check('cycles','missing cycles is explicit ambiguity',lambda:[amb.status,amb.reference_interval,amb.unwrapped_tick],['ambiguous_counter',None,None])
_,known=translated(cy,raw(tick=3),context(raw(tick=3),cycles=2))
check('cycles','known cycle count',lambda:[known.unwrapped_tick,bounds(known.reference_interval)],[23,['23','23']])
check('cycles','raw phase outside modulus',lambda:translated(cy,raw(tick=10),context(raw(tick=10),cycles=0)),reject=True)
check('cycles','cycle count on nonperiodic source',lambda:translated(ctx=context(raw(),cycles=1)),reject=True)
check('cycles','negative cycle count',lambda:context(cycles=-1),reject=True)

# 5. Six availability axes are checked independently against an explicit cutoff.
for axis in ('available_at','received_at'):
 check('asof','calibration '+axis,lambda axis=axis:translated(cal(**{axis:ref(10001)})),reject=True)
 check('asof','source context '+axis,lambda axis=axis:translated(ctx=context(**{axis:ref(10001)})),reject=True)
for axis in ('available','received'):
 check('asof','observation '+axis,lambda axis=axis:translated(row=raw(**{axis:10001})),reject=True)

# 6. An interval touching the boundary is not treated like one strictly after it.
sd,rd=translated(cal(rate=m.Interval(1,1),offset=m.Interval(5,9)),raw(tick=3))
for deadline,status in ((7,'late'),(8,'indeterminate'),(10,'indeterminate'),(12,'within_deadline'),(13,'within_deadline')):
 check('deadline',f'deadline={deadline}',lambda deadline=deadline:sd.assess_deadline(rd,ref(deadline))['status'],status)
check('deadline','assessment never authorizes action',lambda:sd.assess_deadline(rd,ref(20))['authorizes_action'],False)
check('deadline','deadline reference mismatch',lambda:sd.assess_deadline(rd,ref(20,epoch='other')),reject=True)

# 7. New calibration versions do not revise old receipts or nested contexts.
sv=m.ClockSidecar();v1=cal();sv.add_calibration(v1)
_,old=translated(v1,raw(),sidecar=sv);before=old.digest
v2=cal(version='2',offset=m.Interval(10,10));sv.add_calibration(v2)
_,new=translated(v2,raw(),sidecar=sv)
check('immutable_receipts','old digest unchanged',lambda:old.digest,before)
check('immutable_receipts','versions preserve separate translations',lambda:[bounds(old.reference_interval),bounds(new.reference_interval)],[['3','3'],['13','13']])
check('immutable_receipts','duplicate calibration version',lambda:sv.add_calibration(v1),reject=True)
check('immutable_receipts','reuse record ID with changed raw bytes',lambda:translated(v1,raw(tick=4),sidecar=sv),reject=True)
check('immutable_receipts','receipt copy is not registered object',lambda:sv.assess_deadline(replace(old),ref(100)),reject=True)
def nested_mutation():
 try:old.source_context.available_at.tick=F(999)
 except FrozenInstanceError:return 'frozen'
 return 'mutable'
check('immutable_receipts','nested reference is immutable through normal API',nested_mutation,'frozen')

# 8. Invalid domains include Python bool, floats and JSON non-finite values.
for label,value in (('bool',True),('float',1.0),('nan',float('nan')),('positive infinity',float('inf')),('negative infinity',float('-inf'))):
 check('numeric_domain','interval '+label,lambda value=value:m.Interval(value,2),reject=True)
 check('numeric_domain','reference '+label,lambda value=value:ref(value),reject=True)
 check('numeric_domain','source tick '+label,lambda value=value:translated(row=raw(tick=value)),reject=True)
check('numeric_domain','cycle bool',lambda:context(cycles=True),reject=True)
check('numeric_domain','zero slope interval',lambda:cal(rate=m.Interval(0,1)),reject=True)
check('numeric_domain','negative slope interval',lambda:cal(rate=m.Interval(-2,-1)),reject=True)
check('numeric_domain','reversed interval',lambda:m.Interval(2,1),reject=True)
check('numeric_domain','negative modulus',lambda:cal(modulus=-1),reject=True)
check('numeric_domain','bool modulus',lambda:cal(modulus=True),reject=True)
check('numeric_domain','bool source minimum',lambda:cal(source_min=False),reject=True)

# 9. Malformed or aliased inputs are rejected, preserving caller identities.
check('schema','duplicate nested JSON key',lambda:translated(row=raw().replace('"tick": 3','"tick": 3, "tick": 4')),reject=True)
check('schema','empty observer ID',lambda:translated(row=raw().replace('"observer"','""')),reject=True)
check('schema','unregistered foreign receipt',lambda:m.ClockSidecar().assess_deadline(old,ref(100)),reject=True)
check('schema','source outside validity range',lambda:translated(cal(source_max=2),raw(tick=3)),reject=True)

# 10. Physical-measurement causal contradiction is detectable with mapped bounds.
check('causality','mapped event wholly after arrival',lambda:translated(cal(offset=m.Interval(20,20)),raw(tick=5,available=8,received=9),cutoff=ref(30)),reject=True)
check('causality','mapped event wholly after availability',lambda:translated(cal(offset=m.Interval(20,20)),raw(tick=5,available=8,received=29),cutoff=ref(30)),reject=True)
def crossed():
 _,r=translated(cal(offset=m.Interval(0,20)),raw(tick=5,available=8,received=9),cutoff=ref(30))
 return bounds(r.reference_interval)
check('causality','crossing interval preserved, not silently conditioned',crossed,['5','25'])

# 11. Cycle count belongs to an observation; generic generation context may be shared.
def reused_cycles():
 c=cal(modulus=10,source_min=0,source_max=100);s=m.ClockSidecar();s.add_calibration(c)
 first=raw('cycle-event-1',3);ctx=context(first,cycles=1)
 translated(c,first,ctx,sidecar=s)
 return translated(c,raw('cycle-event-2',4),ctx,sidecar=s)
check('cycle_binding','cycle context from first observation cannot be reused for another',reused_cycles,reject=True)

# Additional final-schema probes exercise binding independently of known-ID reuse.
check('cycle_binding','cycles require an observation binding',lambda:context(cycles=0),reject=True)
check('cycle_binding','ID-only binding rejected',lambda:context(observation_id='event'),reject=True)
check('cycle_binding','hash-only binding rejected',lambda:context(observation_sha256='0'*64),reject=True)
def wrong_bound_hash():
 row=raw();ctx=m.SourceContext('G','ticks',ref(0),ref(0),'reviewer context',1,'event','0'*64)
 return translated(cal(modulus=10),row,ctx)
check('cycle_binding','wrong hash with correct ID',wrong_bound_hash,reject=True)
def changed_raw_bytes():
 row=raw();ctx=context(row,cycles=1)
 return translated(cal(modulus=10),row+' ',ctx)
check('cycle_binding','same parsed record different raw bytes',changed_raw_bytes,reject=True)
def generic_reused():
 c=cal();s=m.ClockSidecar();s.add_calibration(c);ctx=context()
 _,a=translated(c,raw('generic-a',3),ctx,sidecar=s)
 _,b=translated(c,raw('generic-b',4),ctx,sidecar=s)
 return a.source_context is b.source_context
check('cycle_binding','generic context without cycles can be shared',generic_reused,True)

for r in records:
 # Avoid serializing arbitrary producer objects on a failed rejection check.
 if 'actual' in r:
  try:json.dumps(r['actual'],allow_nan=False)
  except (TypeError,ValueError):r['actual']=repr(r['actual'])
groups=sorted(set(r['group'] for r in records))
summary={'target_path':str(TARGET),'target_sha256':hashlib.sha256(TARGET.read_bytes()).hexdigest(),
 'reviewer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'producer_runner_imported_or_executed':False,'groups':len(groups),'group_names':groups,
 'probes':len(records),'passed':sum(r['passed'] for r in records),
 'failed':sum(not r['passed'] for r in records),'failures':[r for r in records if not r['passed']]}
(ROOT/(PREFIX+'_PROBES.jsonl')).write_text(''.join(json.dumps(r,ensure_ascii=False,allow_nan=False)+'\n' for r in records))
(ROOT/(PREFIX+'_SUMMARY.json')).write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
