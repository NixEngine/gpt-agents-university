"""Optional, explicit, single observed device. Run once per free GPU. No implicit CPU fallback."""
import argparse,datetime as dt,subprocess as sp,os,json,hashlib,pathlib,time,re,shutil
P=pathlib.Path
root=P(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('cpu',type=P)
parser.add_argument('out',type=P)
parser.add_argument('--uuid',required=True)
args=parser.parse_args()
d=args.out.resolve();d.mkdir(parents=True,exist_ok=False)
cpu=args.cpu.resolve()
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def require(b,why):
    if not b: raise RuntimeError(why)
start=time.monotonic_ns()
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def call(key,cmd,uuid=None):
    t=time.monotonic_ns();code=None
    env=os.environ.copy()
    if uuid:env.update(CUDA_VISIBLE_DEVICES=uuid)
    with (d/(key+'.out')).open('wb') as out,(d/(key+'.err')).open('wb') as err:
        try:
            rem=300-(t-start)/1e9
            require(rem>0,'expired')
            code=sp.run(cmd,check=False,env=env,timeout=rem,stdout=out,stderr=err).returncode
        finally:
            with (d/'steps.jsonl').open('a') as f:
                f.write(json.dumps([key,[str(c) for c in cmd],t-start,time.monotonic_ns()-start,code])+'\n')
    require(code==0,key)
    return (d/(key+'.out')).read_text()
def inventory(tag):
    raw=call(tag,['nvidia-smi','--query-gpu=uuid,name,driver_version,memory.total,memory.free,temperature.gpu,power.draw','--format=csv,noheader,nounits'])
    rows=[list(map(str.strip,s.split(','))) for s in raw.splitlines()]
    hits=[r for r in rows if r[0]==args.uuid]
    require(len(hits)==1,'GPU identity missing or ambiguous')
    return hits[0]
state={'status':'blocked','physical_confirmation':False,'device_claim':args.uuid,'start_utc':utc(),'gpu_cases':0}
try:
    require(re.fullmatch(r'GPU-[a-fA-F0-9-]{32,36}',args.uuid),'need full device UUID')
    require(os.environ.get('CUDA_VISIBLE_DEVICES') in (None,args.uuid),'respect existing device restriction')
    require(read(cpu/'execution.json')['status']=='passed','CPU reference did not pass')
    expected=read(root/'expected.json')
    for key,v in expected.items():require(sha(cpu/key)==v,'CPU drift '+key)
    for key,v in read(cpu/'source.json').items():require(sha(root/key)==v,'source drift '+key)
    require(shutil.which('nvcc') and shutil.which('nvidia-smi'),'missing GPU toolchain')
    call('nvcc_version',['nvcc','--version'])
    call('build',['nvcc','-arch=sm_86','-std=c++20','-O2','-x','cu',root/'supervisor/replay.cpp','-o',d/'kernel'])
    state['binary_sha256']=sha(d/'kernel')
    before=inventory('before')
    require('3060' in before[1] and int(before[4])>2080,'outside target or insufficient memory margin')
    plan=read(cpu/'campaign_r038.json')
    plan.update(candidate_backend='cuda',device_uuids=[args.uuid],scenario_id='R041-integer-supervisor-only',
       run_id='gpu-'+str(time.time_ns()),input_manifest_sha256=sha(cpu/'fingerprints.json'))
    plan['clock_epoch']=plan['run_id']
    plan['budget']['max_device_allocation_bytes']=33554432
    plan['numeric_tolerances']=[dict(quantity='integer decision',unit='code',absolute=0,relative=0)]
    (d/'campaign_r038.json').write_text(json.dumps(plan,indent=2)+'\n')
    state.update(status='attempted',scope='one frozen integer matrix, integer decisions only')
    call('execute',[d/'kernel',cpu/'inputs.csv',d/'outputs.csv'],args.uuid)
    state.update(gpu_cases=sum(1 for _ in (d/'outputs.csv').open())-1,sha256=sha(d/'outputs.csv'))
    inventory('after')
    require(state['sha256']==expected['outputs.csv'],'GPU disagreement')
    state['status']='matched'
finally:
    state.update(end_utc=utc(),wall_ns=time.monotonic_ns()-start)
    (d/'status.json').write_text(json.dumps(state,indent=2)+'\n')
    print(state)
