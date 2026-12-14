"""Record old and new judgments, stdout/stderr and all rejected bytes."""
import contextlib,hashlib,io,json,traceback
from pathlib import Path
from vendor.r034_lifecycle import validate_lifecycle
from validator import inspect_bytes
B=Path(__file__).resolve().parent;M=json.loads((B/'MATRIZ.json').read_text());O=B/'julgamentos';O.mkdir(exist_ok=True);results=[]
for item in M['fixtures']:
    raw=(B/item['path']).read_bytes();oldout=io.StringIO();olderr=io.StringIO();h=[];status='accepted';exception=None
    with contextlib.redirect_stdout(oldout),contextlib.redirect_stderr(olderr):
        try:
            for line in raw.splitlines(keepends=True):
                if not line.endswith(b'\n'):raise ValueError('truncated line')
                e=json.loads(line);validate_lifecycle(e,h);h.append(e)
            print(json.dumps({'status':'accepted','events':len(h)}))
        except Exception as error:
            status='rejected' if isinstance(error,ValueError) else 'unhandled_error';exception={'type':type(error).__name__,'message':str(error)};traceback.print_exc();print(json.dumps({'status':status,'verified_prefix_events':len(h)}))
    old={'validator':'unmodified_R034','validator_sha256':hashlib.sha256((B/'vendor/r034_lifecycle.py').read_bytes()).hexdigest(),'status':status,'exception':exception,'verified_prefix_events':len(h),'source_sha256':hashlib.sha256(raw).hexdigest()}
    new=inspect_bytes(raw);folder=O/item['name'];folder.mkdir(exist_ok=True)
    (folder/'ANTIGO.json').write_text(json.dumps(old,indent=2)+'\n');(folder/'ANTIGO.stdout.txt').write_text(oldout.getvalue());(folder/'ANTIGO.stderr.txt').write_text(olderr.getvalue());(folder/'NOVO.json').write_text(json.dumps(new,indent=2)+'\n');(folder/'NOVO.stdout.txt').write_text(json.dumps(new)+'\n');(folder/'NOVO.stderr.txt').write_text('')
    (folder/'PREFIXO_VERIFICADO.jsonl').write_bytes(raw[:new['verified_prefix_bytes']]);(folder/'TAIL_PRESERVADO.bin').write_bytes(raw[new['verified_prefix_bytes']:])
    results.append({'name':item['name'],'expected_new_acceptance':item['expected_new_acceptance'],'old_status':status,'new_accepted':new['accepted'],'new_failure_code':new['failure']['code'] if new['failure'] else None,'comparison_passed':new['accepted']==item['expected_new_acceptance'],'all_input_bytes_preserved':(folder/'PREFIXO_VERIFICADO.jsonl').read_bytes()+(folder/'TAIL_PRESERVADO.bin').read_bytes()==raw})
summary={'results':results,'passed':sum(x['comparison_passed'] and x['all_input_bytes_preserved'] for x in results),'total':len(results),'old_accepted_negative':sum(not x['expected_new_acceptance'] and x['old_status']=='accepted' for x in results),'old_unhandled_errors':sum(x['old_status']=='unhandled_error' for x in results),'producer_or_model_executions':0,'hash_checks_are_not_authentication':True}
(B/'RESULTADOS.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
