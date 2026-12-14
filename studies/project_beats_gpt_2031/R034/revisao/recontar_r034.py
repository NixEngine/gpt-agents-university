"""Independent complete recount of the one R034 campaign; no effects executed."""
from pathlib import Path
from collections import Counter
import base64,hashlib,json

HERE=Path(__file__).resolve().parent;BASE=HERE.parent/'adaptador';RUN=BASE/'run_001'
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def readlines(p):return [json.loads(x) for x in p.read_bytes().splitlines()]
raw=(RUN/'ledger.jsonl').read_bytes();es=readlines(RUN/'ledger.jsonl');returns=readlines(RUN/'APPEND_RETURNS.jsonl');truth=readlines(RUN/'CONTROLLER_ORACLE.jsonl');plan=json.loads((BASE/'PLANO.json').read_text());summary=json.loads((RUN/'RESUMO.json').read_text())
checks=[]
def check(name,value):checks.append({'name':name,'passed':bool(value)})
starts={e['attempt_id']:e for e in es if e['kind']=='started'};kinds=Counter(e['kind'] for e in es);ret={r['seq']:r for r in returns}
check('all eight predeclared starts retained',set(starts)=={c['attempt_id'] for c in plan['cases']} and kinds['started']==8)
check('all 84 envelopes sequence chain and timestamp order',len(es)==84 and all(e['seq']==i and e['prev_hash']==(es[i-1]['hash'] if i else '0'*64) and e['hash']==sha(canon({k:v for k,v in e.items() if k!='hash'})) and (i==0 or e['recorded_time']['ns']>=es[i-1]['recorded_time']['ns']) for i,e in enumerate(es)))
check('append-return trail covers every envelope with matching domain and hash',len(returns)==len(es)==len(ret) and all(ret[e['seq']]['event_hash']==e['hash'] and ret[e['seq']]['observed_after_append_fsync_return']['ns']>=e['recorded_time']['ns'] and all(ret[e['seq']]['observed_after_append_fsync_return'][k]==e['recorded_time'][k] for k in ['clock_id','epoch_id']) for e in es))
runid=es[0]['data']['run_id'];epoch=es[0]['recorded_time']['epoch_id']
check('one explicit run identity distinct from source epoch',runid!=epoch and all(s['data']['run_id']==runid for s in starts.values()) and len({(e['recorded_time']['clock_id'],e['recorded_time']['epoch_id']) for e in es})==1)
rows=[];bytes_ok=True;order_ok=True;snap_ok=True;write_ok=True
for aid,st in starts.items():
 group=[e for e in es if e['attempt_id']==aid];work=RUN/'processes'/aid;pr=json.loads((work/'PROCESS_RESULT.json').read_text());stdin=(work/'stdin_intended.bin').read_bytes();stdout=(work/'stdout.bin').read_bytes();stderr=(work/'stderr.bin').read_bytes()
 spawn=[e for e in group if e['kind']=='process_started'];intent=[e for e in group if e['kind']=='spawn_intent'];writes=[e for e in group if e['kind']=='write_intent'];progress=[e for e in group if e['kind']=='write_progress'];failed=[e for e in group if e['kind']=='write_failed'];ack=[e for e in group if e['kind']=='child_ack'];snaps=[e for e in group if e['kind'] in ['decision','horizon']]
 bytes_ok &= len(stdout)==pr['stdout_bytes'] and len(stderr)==pr['stderr_bytes'] and b''.join(base64.b64decode(e['data']['raw_base64']) for e in group if e['kind']=='stdout_chunk')==stdout and b''.join(base64.b64decode(e['data']['raw_base64']) for e in group if e['kind']=='stderr_chunk')==stderr
 order_ok &= len(intent)==1 and ret[st['seq']]['observed_after_append_fsync_return']['ns']<=intent[0]['recorded_time']['ns'] and all(ret[intent[0]['seq']]['observed_after_append_fsync_return']['ns']<=e['data']['observation_time']['ns'] for e in spawn+[e for e in group if e['kind']=='spawn_failed'])
 for w in writes:
  d=w['data'];b=base64.b64decode(d['raw_base64']);write_ok &= len(b)==d['raw_bytes'] and sha(b)==d['raw_sha256'] and b==stdin[d['offset']:d['offset']+len(b)]
  for out in progress+failed:
   if out['data']['write_id']==d['write_id']:order_ok &= ret[w['seq']]['observed_after_append_fsync_return']['ns']<=out['data']['observation_time']['ns']
 for e in snaps:
  data=e['data'];cut=st['data']['deadline' if e['kind']=='decision' else 'horizon'];visible=[x for x in group if x['seq']<=data['prefix_seq'] and x['recorded_time']['ns']<=cut['ns']];s=data['snapshot']
  known_writes=sum(x['data']['accepted_bytes'] for x in visible if x['kind']=='write_progress');known_ack=[x['seq'] for x in visible if x['kind']=='child_ack']
  snap_ok &= data['cutoff_time']==cut and data['used_time']['ns']>=cut['ns'] and s['confirmed_write_return_bytes']==known_writes and s['child_ack_seqs']==known_ack and not s['write_return_is_read_evidence'] and s['physical_current_state'] is None and s['fresh_physical_observation']=='not_demonstrated'
 rows.append({'attempt_id':aid,'mode':pr['mode'],'pid':pr['pid'],'returncode':pr['returncode'],'creation_exception':pr['creation_exception'],'confirmed_accepted_bytes':sum(e['data']['accepted_bytes'] for e in progress),'write_failures':[e['data']['exception'] for e in failed],'write_intents':len(writes),'child_ack_bytes':sum(e['data']['raw_bytes'] for e in ack),'decision_count':sum(e['kind']=='decision' for e in group),'horizon_count':sum(e['kind']=='horizon' for e in group),'finalized':any(e['kind']=='attempt_finalized' for e in group),'journal_stop_injected':pr['journal_interruption_injected'],'stdout_bytes':len(stdout),'stderr_bytes':len(stderr),'raw_cleanup_flag':pr['cleanup_child_confirmed_reaped'],'no_child_flag_qualification':aid=='S02'})
check('all intended bytes streams and process result sizes preserved',bytes_ok and write_ok)
check('durable intention returns precede observed creation/write results',order_ok)
check('12 recorded snapshots preserve write/read and physical distinction',snap_ok and kinds['decision']==kinds['horizon']==6)
check('six finalizations and two intentional incomplete attempts',kinds['attempt_finalized']==6 and {r['attempt_id'] for r in rows if not r['finalized']}=={'S07','S08'})
by={r['attempt_id']:r for r in rows}
check('real missing-executable failure without invented child return',by['S02']['pid'] is None and by['S02']['returncode'] is None and by['S02']['creation_exception']['errno']==2)
check('real EPIPE after closed input and after 64-byte prefix',len(by['S03']['write_failures'])==len(by['S04']['write_failures'])==1 and by['S03']['write_failures'][0]['errno']==by['S04']['write_failures'][0]['errno']==32 and by['S04']['confirmed_accepted_bytes']==by['S04']['child_ack_bytes']==64)
check('successful write without read acknowledgement stays separate',by['S05']['confirmed_accepted_bytes']==281 and by['S05']['child_ack_bytes']==0)
cleanup=[e for e in es if e['attempt_id']=='S06' and e['kind']=='cleanup_intent']
check('SIGTERM-ignore case has ordered terminate then kill and observed -9', [e['data']['method'] for e in cleanup]==['terminate','kill'] and by['S06']['returncode']==-9)
recovery=json.loads((BASE/'recovery_original/RECUPERACAO.json').read_text());rec={r['attempt_id']:r for r in recovery['attempts']}
check('original recovery covers intact 84-event file without effects',recovery['source_sha256']==sha(raw) and recovery['verified_prefix_events']==84 and recovery['tail_bytes']==0 and recovery['producer_invocations']==recovery['write_retries']==recovery['pid_cleanup_actions']==0 and (BASE/'recovery_original/PREFIX_VERIFICADO.jsonl').read_bytes()==raw)
check('both injected journal stops remain ambiguous to recovery',all(rec[i]['write_pending_effect_unknown']==['W1'] and rec[i]['recorded_decision'] is None and rec[i]['recorded_horizon'] is None and not rec[i]['finalization_recorded'] and not rec[i]['absence_of_write_result_proves_no_bytes'] for i in ['S07','S08']))
observed={x['attempt_id']:x for x in truth if 'injection' in x}
check('controller separately shows no write versus 281-byte return',observed['S07']['actual_write_called'] is False and observed['S08']['actual_write_called'] is True and observed['S08']['actual_returned_bytes']==281)
traw=(BASE/'fixtures/LEDGER_TRUNCATED.jsonl').read_bytes();tr=json.loads((BASE/'recovery_truncated/RECUPERACAO.json').read_text());prefix=(BASE/'recovery_truncated/PREFIX_VERIFICADO.jsonl').read_bytes();tail=(BASE/'recovery_truncated/TAIL_PRESERVADO.bin').read_bytes()
check('producer truncation fixture preserved exactly without invented closure',prefix+tail==traw and sha(traw)==tr['source_sha256'] and len(tail)==tr['tail_bytes'] and len(prefix.splitlines())==tr['verified_prefix_events'] and tr['stop_reason']=='truncated_line')
result={'scope':'complete independent raw recount, one campaign; no new child effects','ledger_sha256':sha(raw),'run_id':runid,'event_count':len(es),'event_kinds':dict(kinds),'attempts':rows,'created_children':sum(r['pid'] is not None for r in rows),'finalized_attempts':sum(r['finalized'] for r in rows),'incomplete_attempts':sum(not r['finalized'] for r in rows),'controller_oracle_used_only_for_review_not_recovery':True,'checks':checks,'passed':sum(c['passed'] for c in checks),'total':len(checks),'all_passed':all(c['passed'] for c in checks),'qualification_S02':'cleanup_child_confirmed_reaped=true includes proc is None in driver. For S02 this means no live owned child, not an observed child reaped. Preserve original boolean and qualify seven created children.'}
(HERE/'RECONTAGEM_R034.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':result['passed'],'total':result['total'],'events':len(es),'attempts':len(rows),'created_children':result['created_children'],'finalized':result['finalized_attempts'],'incomplete':result['incomplete_attempts'],'failures':[c for c in checks if not c['passed']]},indent=2))
