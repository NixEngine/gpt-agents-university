#!/usr/bin/env python3
"""Offline Linux CPU reference. Never installs software or addresses an actuator."""
import argparse,csv,datetime as dt,hashlib,json,os,platform,resource,subprocess,sys,time
from pathlib import Path
S=Path(__file__).resolve().parent
cfg=json.loads((S/'campaign.json').read_text())
b=cfg['budget']
ap=argparse.ArgumentParser()
ap.add_argument('output',type=Path)
ap.add_argument('--ubsan',action='store_true')
ap.add_argument('--commit',help='optional verified implementation commit for a deployed checkout')
a=ap.parse_args()
D=a.output.resolve()
D.mkdir(parents=True,exist_ok=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,data):p.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def enforce():
    resource.setrlimit(resource.RLIMIT_AS,(b['max_host_allocation_bytes'],)*2)
    resource.setrlimit(resource.RLIMIT_FSIZE,(b['max_output_bytes'],)*2)
def required(ok,code):
    if not ok:raise ValueError(code)
sources=[S/'campaign.json',S/'run.py']+[S/m/'main.cpp' for m in cfg['modules']]+[S/'supervisor'/n for n in ('matrix.py','replay.cpp','policy.hpp')]
dump(D/'source.json',{p.relative_to(S).as_posix():sha(p) for p in sources})
run_id='r041-'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
manifest=sha(D/'source.json')
clock=time.monotonic_ns
t0=clock()
plan=dict(schema='R038.simulation-campaign.v1',campaign_id='GPT2031-X9-R041-20261217',run_id=run_id,
    scenario_id='R041-reference-all',implementation_commit=a.commit or 'content-sha256:'+manifest,
    model_id='GPT2031.R041',model_revision=cfg['version'],config_sha256=sha(S/'campaign.json'),
    input_manifest_sha256=manifest,accepted_input_contracts=['R041.case-matrix.v1','R041.compiled-fixtures.v1'],
    seed=0,reference_backend='cpu',candidate_backend='cpu',device_uuids=[],dtype='mixed_explicit',
    fast_math=False,clock_domain='host-monotonic',clock_epoch=run_id,time_unit='ns',budget={**b,'max_device_allocation_bytes':0},
    numeric_tolerances=[dict(quantity='sagittal state residual oracle',unit='m',absolute=1e-9,relative=0)],
    discrete_states_require_exact_match=True,retain_all_raw_inputs_outputs=True,physical_validation_claim=False,
    stop_conditions=['nonzero check','unexpected input','timeout or budget excess','replay hash mismatch if reference supplied'],
    restart_checkpoint_uri=None)
dump(D/'campaign_r038.json',plan)
(D/'logs').mkdir()
def invoke(key,cmd,cwd=D,negative=False):
    start=clock()
    remain=(b['max_wall_ns']-(start-t0))/1e9
    required(remain>0,'deadline')
    code=None
    with (D/'logs'/(key+'.out')).open('wb') as out,(D/'logs'/(key+'.err')).open('wb') as err:
        try:
            code=subprocess.run(cmd,stdout=out,stderr=err,check=False,cwd=cwd,
                 timeout=remain,preexec_fn=enforce,env={**os.environ,'LC_ALL':'C'}).returncode
        finally:
            end=clock()
            norm=lambda v:str(v).replace(str(D),'$OUT').replace(str(S),'$SRC')
            with (D/'events.jsonl').open('a') as f:
                f.write(json.dumps(dict(seq=key,cmd=list(map(norm,cmd)),cwd=norm(cwd),start_ns=start-t0,
                      stop_ns=end-t0,returncode=code,negative=negative))+'\n')
    required(code==(1 if negative else 0),key)
    required(end-t0<=b['max_wall_ns'],'time budget')
    required(sum(p.stat().st_size for p in D.rglob('*') if p.is_file())<=b['max_output_bytes'],'combined output')
def run():
    invoke('compiler',['g++','--version'])
    opt=['-O1','-D_GLIBCXX_ASSERTIONS','-fsanitize=undefined','-fno-sanitize-recover=undefined'] if a.ubsan else ['-O2']
    c=['g++','-std=c++20','-Wall','-Wextra','-Wpedantic','-Werror','-fno-fast-math','-ffp-contract=off']+opt
    binaries={}
    for m in cfg['modules']+['supervisor']:
        q=D/m;q.mkdir();exe=q/'model'
        src=S/m/('replay.cpp' if m=='supervisor' else 'main.cpp')
        invoke(m+'_build',c+[src,'-o',exe],q)
        binaries[m]=sha(exe)
        if m!='supervisor':
            invoke(m,[exe],q)
            json.loads((q/'summary.json').read_text())
            required((q/'raw.csv').stat().st_size>0,m)
        else:
            matrix=S/m/'matrix.py'
            invoke('input',[sys.executable,matrix,'generate',D])
            invoke('policy',[exe,'inputs.csv','outputs.csv'])
            invoke('evaluator',[sys.executable,matrix,'audit',D])
            required(json.loads((D/'summary.json').read_text())['rows']==cfg['supervisor_rows'],'matrix length')
            with open(D/'inputs.csv') as f:header=f.readline();one=f.readline()
            for kind,s in {'empty':'','duplicate':one+one,'missing':one.replace('1,',',',1),
                    'invalid':one.replace('1,0,','1,4,',1),'short':'1,0\n','negative':'-1'+one[1:]}.items():
                bad=q/(kind+'.csv');bad.write_text(header+s)
                invoke('reject_'+kind,[exe,bad,q/(kind+'.out')],negative=True)
        exe.unlink()
    dump(D/'builds.json',binaries)
    objects=[p for m in cfg['modules'] for p in ((D/m/'raw.csv'),(D/m/'summary.json'))]
    objects+=[D/p for p in ('inputs.csv','origins.csv','outputs.csv','oracle.csv','summary.json')]
    digests={p.relative_to(D).as_posix():sha(p) for p in objects}
    dump(D/'fingerprints.json',digests)
    ref=S/'expected.json'
    if ref.exists():
        want=json.loads(ref.read_text())
        diff=[k for k in sorted(set(digests)|set(want)) if want.get(k)!=digests.get(k)]
        dump(D/'differences.json',diff)
        required(not diff,'byte discrepancy, retain outputs for review: '+str(diff))
    required(all(sha(S/k)==v for k,v in json.loads((D/'source.json').read_text()).items()),'source changed')
state=dict(run_id=run_id,start_utc=stamp(),physical_confirmation=False,physical_consumed_bytes=None,
           independent_observation=None,measurement_validity='not_assessed',host_claim=None,
           mode='ubsan' if a.ubsan else 'cpu',system=platform.system(),machine=platform.machine(),
           python=platform.python_version(),gpu_executed=False,reference_present=(S/'expected.json').exists(),
           enforced=['child address space','file size','aggregate size after subprocess','subprocess deadline','supervisor row count'],
           declared_only=['compiled model internal iteration caps'],status='incomplete')
try:
    run()
    state['status']='passed'
except BaseException as exc:
    state.update(status='failed',error=str(exc));raise
finally:
    state.update(end_utc=stamp(),elapsed_ns=clock()-t0)
    dump(D/'execution.json',state)
    print(json.dumps(state,ensure_ascii=False))
