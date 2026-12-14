"""Finite verification of the preserved campaign and final read-only recoveries."""
import base64,csv,hashlib,json
from pathlib import Path
from lifecycle import replay,compatible
B=Path(__file__).resolve().parent;R=B/'run_001';events=replay(R/'ledger.jsonl');checks=[];rows=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
returns=[json.loads(x) for x in (R/'APPEND_RETURNS.jsonl').read_text().splitlines()]
check('append_return_receipts_match_all_events',len(returns)==len(events) and all(r['seq']==e['seq'] and r['event_hash']==e['hash'] and compatible(r['observed_after_append_fsync_return'],e['recorded_time']) and r['observed_after_append_fsync_return']['ns']>=e['recorded_time']['ns'] for r,e in zip(returns,events)))
check('eight_confirmed_starts',sum(e['kind']=='started' for e in events)==8)
check('six_recorded_finalizations',sum(e['kind']=='attempt_finalized' for e in events)==6)
check('twelve_deadline_horizon_snapshots',sum(e['kind'] in {'decision','horizon'} for e in events)==12)
controller=[json.loads(x) for x in (R/'CONTROLLER_ORACLE.jsonl').read_text().splitlines()]
for start in [e for e in events if e['kind']=='started']:
    aid=start['attempt_id'];es=[e for e in events if e['attempt_id']==aid];work=R/'processes'/aid;result=json.loads((work/'PROCESS_RESULT.json').read_text());intended=(work/'stdin_intended.bin').read_bytes()
    progress=sum(e['data']['accepted_bytes'] for e in es if e['kind']=='write_progress');failed=[e['data']['exception'] for e in es if e['kind']=='write_failed'];acks=[e for e in es if e['kind']=='child_ack'];methods=[e['data']['method'] for e in es if e['kind']=='cleanup_intent']
    for stream in ['stdout','stderr']:
        raw=(work/(stream+'.bin')).read_bytes();recorded=b''.join(base64.b64decode(e['data']['raw_base64']) for e in es if e['kind']==stream+'_chunk')
        check(aid+'_'+stream+'_recorded_bytes_match_captured',recorded==raw)
    if acks:check(aid+'_prefix_ack_matches_exact_intended_bytes',base64.b64decode(acks[0]['data']['raw_base64'])==intended[:64])
    creation_failed=any(e['kind']=='spawn_failed' for e in es);child_created=result['pid'] is not None;child_reaped=child_created and result['returncode'] is not None
    rows.append({'attempt_id':aid,'mode':result['mode'],'child_handle_obtained':child_created,'owned_child_reaped':child_reaped,'creation_failure':creation_failed,'write_return_confirmed_bytes':progress,'child_prefix_ack_bytes':sum(e['data']['raw_bytes'] for e in acks),'write_exception_types':','.join(x['type'] for x in failed),'write_exception_errno':','.join(str(x['errno']) for x in failed),'cleanup_methods':','.join(methods),'returncode':result['returncode'] if result['returncode'] is not None else '', 'journal_deliberately_incomplete':result['journal_interruption_injected'],'physical_current_state':'unknown'})
check('seven_owned_children_reaped',sum(r['child_handle_obtained'] for r in rows)==sum(r['owned_child_reaped'] for r in rows)==7)
check('missing_executable_real_exception',json.loads((R/'processes/S02/PROCESS_RESULT.json').read_text())['creation_exception']['type']=='FileNotFoundError')
check('brokenpipe_two_directed_cases',all('BrokenPipeError' in next(r for r in rows if r['attempt_id']==aid)['write_exception_types'] for aid in ['S03','S04']))
check('two_call_prefix_progress_is_64',next(r for r in rows if r['attempt_id']=='S04')['write_return_confirmed_bytes']==64)
check('write_success_does_not_create_ack',next(r for r in rows if r['attempt_id']=='S05')['write_return_confirmed_bytes']>0 and next(r for r in rows if r['attempt_id']=='S05')['child_prefix_ack_bytes']==0)
check('ignored_term_escalates_to_kill',next(r for r in rows if r['attempt_id']=='S06')['cleanup_methods']=='terminate,kill' and next(r for r in rows if r['attempt_id']=='S06')['returncode']==-9)
for name in ['original','truncated','started_only']:
    d=B/('recovery_'+name+'_v2');r=json.loads((d/'RECUPERACAO.json').read_text());source=R/'ledger.jsonl' if name=='original' else B/'fixtures'/('LEDGER_TRUNCATED.jsonl' if name=='truncated' else 'PREFIX_STARTED_ONLY.jsonl')
    check(name+'_source_immutable_and_all_bytes_preserved',hashlib.sha256(source.read_bytes()).hexdigest()==r['source_sha256'] and (d/'PREFIX_VERIFICADO.jsonl').read_bytes()+(d/'TAIL_PRESERVADO.bin').read_bytes()==source.read_bytes())
    check(name+'_no_effect_or_clock_comparison',r['producer_invocations']==r['write_retries']==r['pid_cleanup_actions']==0 and not r['new_clock_compared_to_original'])
    check(name+'_denominator_not_closed_by_eof',r['total_denominator_beyond_prefix_unknown'] and r['confirmed_starts_are_lower_bound_only'] and not r['campaign_closure_recorded'])
full=json.loads((B/'recovery_original_v2/RECUPERACAO.json').read_text())
check('both_interrupted_writes_unknown',all(next(a for a in full['attempts'] if a['attempt_id']==aid)['write_pending_effect_unknown']==['W1'] for aid in ['S07','S08']))
check('controller_proves_distinct_fixture_sides',any(x['attempt_id']=='S07' and x.get('actual_write_called') is False for x in controller) and any(x['attempt_id']=='S08' and x.get('actual_returned_bytes',0)>0 for x in controller))
with (B/'RESULTADOS_CENARIOS.csv').open('w',newline='') as f:w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
out={'checks':checks,'passed':sum(c['passed'] for c in checks),'total':len(checks),'campaign_repeated':False,'recovery_effects_repeated':0}
(B/'VERIFICACAO.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='checks'}))
if not all(c['passed'] for c in checks):raise SystemExit('Verification failure preserved')
