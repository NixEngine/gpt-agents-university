"""Directed ordinary-caller aliasing check. No network or model execution."""
from pathlib import Path
import argparse, importlib.util, json, tempfile, hashlib

HERE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('--module',type=Path,default=HERE.parent/'aquisicao/ledger.py');parser.add_argument('--output',default='ALIASING_INITIAL.json');args=parser.parse_args()
spec=importlib.util.spec_from_file_location('target_aliasing',args.module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def s(t):return {'ns':t,'clock_id':'alias-review','epoch_id':'alias-review-epoch'}
class C:
    def __init__(self):self.n=-10
    def now(self):self.n+=10;return s(self.n)
results=[]
for mode in ['input_data','returned_event','public_events']:
    with tempfile.TemporaryDirectory(prefix='alias_fixture_',dir=HERE) as temp:
        p=Path(temp)/'ledger.jsonl';l=m.Ledger(p,C())
        l.append('config',None,{'configuration_id':'alias-fixture','deadline_policy':'inclusive_scalar'})
        d={'configuration_id':'alias-fixture','request_time':s(10),'deadline':s(100),'horizon':s(200),'state_reference':{'value':0,'origin':'synthetic_fixture','confidence':'fixture','reference_time':s(10),'valid_from':s(10),'valid_to':s(200),'missing_reason':None}}
        e=l.append('started','A',d)
        before=m.snapshot(l.events,'A',s(100),1)['state_at_request_known_by_cutoff']
        if mode=='input_data':d['state_reference']['value']=1
        elif mode=='returned_event':e['data']['state_reference']['value']=1
        else:l.events[1]['data']['state_reference']['value']=1
        after=m.snapshot(l.events,'A',s(100),1)['state_at_request_known_by_cutoff']
        l.close();persisted=m.replay(p);disk=m.snapshot(persisted,'A',s(100),1)['state_at_request_known_by_cutoff']
        results.append({'boundary':mode,'state_before_mutation':before,'state_memory_after_mutation':after,'state_replayed_from_fsynced_file':disk,'history_preserved':before==after==disk,'file_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'raw_events':persisted})
out={'scope':'controlled mutation of ordinary Python references, not a UDP replay','module':str(args.module),'module_sha256':hashlib.sha256(args.module.read_bytes()).hexdigest(),'probes':results,'passed':sum(r['history_preserved'] for r in results),'total':len(results)}
(HERE/args.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='probes'}))
print(json.dumps([{k:v for k,v in r.items() if k!='raw_events'} for r in results],indent=2))
