"""Finite independent semantic probes and complete raw recount. Does not send UDP."""
from pathlib import Path
from collections import Counter
import base64, copy, hashlib, importlib.util, json

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'aquisicao'
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def stamp(t):return {'ns':t,'clock_id':'review-clock','epoch_id':'review-epoch'}
def add(h,kind,t,data,aid='A'):
    e={'seq':len(h),'kind':kind,'attempt_id':aid,'recorded_time':stamp(t),'data':data,'prev_hash':h[-1]['hash'] if h else '0'*64}
    e['hash']=sha(canon(e));h.append(e);return e
def reference(value=0,to=200):return {'value':value,'origin':'synthetic_review_fixture','confidence':'declared_fixture','reference_time':stamp(10),'valid_from':stamp(10),'valid_to':stamp(to),'missing_reason':'fixture_unknown' if value is None else None}
def fixture(value=0,to=200):
    h=[];add(h,'config',0,{'configuration_id':'fixture','deadline_policy':'inclusive_scalar'},None)
    add(h,'started',10,{'configuration_id':'fixture','request_time':stamp(10),'deadline':stamp(100),'horizon':stamp(200),'state_reference':reference(value,to)})
    raw=canon({'attempt_id':'A','packet_id':'A-P1','generation_time_claim':stamp(20),'synthetic':True})
    add(h,'generated',20,{'packet_id':'A-P1','generation_time':stamp(20),'raw_base64':base64.b64encode(raw).decode(),'payload_sha256':sha(raw)})
    return h
def receive(h,receipt,known):
    data={k:v for k,v in h[2]['data'].items() if k!='generation_time'}
    data['receipt_time']=stamp(receipt);add(h,'received',known,data)
def rehash(h):
    for i,e in enumerate(h):
        e['seq']=i;e['prev_hash']=h[i-1]['hash'] if i else '0'*64
        e['hash']=sha(canon({k:v for k,v in e.items() if k!='hash'}))
def module(path):
    spec=importlib.util.spec_from_file_location('review_target_'+path.stem,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def run_probes(path):
    m=module(path);results=[]
    def check(name,expected,fn):
        try:actual=fn();ok=actual==expected;error=None
        except Exception as e:actual=None;ok=False;error=type(e).__name__+': '+str(e)
        results.append({'name':name,'expected':expected,'actual':actual,'passed':ok,'unexpected_error':error})
    def rejected(h):
        try:
            for i,e in enumerate(h):m.validate(e,h[:i])
        except (ValueError,KeyError,TypeError):return True
        return False
    prior=json.loads((HERE/'EXPECTATIVAS_PREVIAS.json').read_text())
    for p in prior['probes']:
        a,b=map(stamp,p['receipt_interval_ns']);d0,d1=p['deadline_interval_ns'];d=stamp((d0+d1)//2)
        if d0!=d1:d.update(lower_ns=d0,upper_ns=d1)
        for key in ['clock_id','epoch_id']:
            if 'receipt_'+key in p:a[key]=b[key]=p['receipt_'+key]
        expected={'certainly_on_time':'on_time','certainly_late':'late','indeterminate':'indeterminate_interval','incomparable':'indeterminate_clock_or_epoch'}[p['expected']]
        if d0!=d1:expected='indeterminate_clock_or_epoch'
        check(p['id']+' interval qualification',expected,lambda a=a,b=b,d=d:m.classify_interval(a,b,d))
    empty=stamp(100);empty['clock_id']=''
    check('P13 empty clock is unqualified','indeterminate_clock_or_epoch',lambda:m.classify_interval(empty,empty,empty))
    h=fixture();receive(h,90,110)
    check('H01 receipt known after cutoff excluded',True,lambda:m.snapshot(h,'A',stamp(100),len(h)-1)['no_delivery_observed_by_cutoff'])
    h=fixture();receive(h,100,100)
    check('H02 exact inclusive deadline admitted',1,lambda:len(m.snapshot(h,'A',stamp(100),len(h)-1)['on_time_receipt_seqs']))
    h=fixture();receive(h,50,50);receive(h,110,110)
    check('H03 duplicate preserved without another packet',(1,1,1),lambda:(m.snapshot(h,'A',stamp(200),len(h)-1)['unique_packets_received'],len(m.snapshot(h,'A',stamp(200),len(h)-1)['duplicate_receipt_seqs']),len(m.snapshot(h,'A',stamp(200),len(h)-1)['on_time_receipt_seqs'])))
    h=fixture(to=9);h[1]['data']['state_reference'].update(valid_from=stamp(0),reference_time=stamp(5));rehash(h)
    check('H04 reference outside validity is unknown',None,lambda:m.snapshot(h,'A',stamp(100),len(h)-1)['state_at_request_known_by_cutoff'])
    h=fixture(None);add(h,'review_state',120,{'state_reference':reference(1)})
    check('H05 later state disclosure does not rewrite deadline',(None,1),lambda:(m.snapshot(h,'A',stamp(100),len(h)-1)['state_at_request_known_by_cutoff'],m.snapshot(h,'A',stamp(200),len(h)-1)['state_at_request_known_by_cutoff']))
    h=fixture();add(h,'cancelled',40,{'reason':'fixture'});receive(h,50,50)
    check('H06 cancelled and received events both preserved',(1,1),lambda:(len(m.snapshot(h,'A',stamp(200),len(h)-1)['cancel_seqs']),m.snapshot(h,'A',stamp(200),len(h)-1)['unique_packets_received']))
    h=fixture();add(h,'producer_error',40,{'reason':'fixture'});receive(h,110,110)
    check('H07 error and late reception both preserved',(1,1),lambda:(len(m.snapshot(h,'A',stamp(200),len(h)-1)['error_seqs']),len(m.snapshot(h,'A',stamp(200),len(h)-1)['late_receipt_seqs'])))
    h=fixture()
    check('H08 finite absence remains absence',(True,'absent_by_deadline'),lambda:(m.snapshot(h,'A',stamp(200),len(h)-1)['no_delivery_observed_by_cutoff'],m.snapshot(h,'A',stamp(200),len(h)-1)['deadline_outcome']))
    for kind,cut,use in [('decision',200,200),('horizon',100,200),('decision',100,90)]:
        h=fixture();prefix=len(h)-1;snap=m.snapshot(h,'A',stamp(cut),prefix)
        add(h,kind,210,{'prefix_seq':prefix,'cutoff_time':stamp(cut),'used_time':stamp(use),'snapshot':snap})
        check('V policy boundary '+kind+' cut='+str(cut)+' use='+str(use),True,lambda h=h:rejected(h))
    h=fixture();h[1]['data']['state_reference']['reference_time']=stamp(300);rehash(h)
    check('V future reference rejected',True,lambda:rejected(h))
    h=fixture();h[1]['data']['state_reference']['value']=0.0;rehash(h)
    check('V floating binary state rejected',True,lambda:rejected(h))
    h=fixture();h[2]['data']['generation_time']=stamp(9)
    raw=canon({'attempt_id':'A','packet_id':'A-P1','generation_time_claim':stamp(9),'synthetic':True})
    h[2]['data'].update(raw_base64=base64.b64encode(raw).decode(),payload_sha256=sha(raw));rehash(h)
    check('V controlled generation before request rejected',True,lambda:rejected(h))
    h=fixture();h[1]['data']['deadline']=stamp(99)
    check('V altered envelope hash rejected',True,lambda:rejected(h))
    h=fixture();add(h,'started',30,copy.deepcopy(h[1]['data']))
    check('V duplicate started rejected',True,lambda:rejected(h))
    h=fixture();h.pop(1);rehash(h)
    check('V packet before started rejected',True,lambda:rejected(h))
    return {'target':str(path.relative_to(HERE.parent)),'target_sha256':sha(path.read_bytes()),'probes':results,'passed':sum(r['passed'] for r in results),'total':len(results),'all_passed':all(r['passed'] for r in results)}

def own_snapshot(events,aid,cut,prefix):
    visible=[e for e in events if e['seq']<=prefix and e['attempt_id']==aid and e['recorded_time']['ns']<=cut]
    start=next(e for e in visible if e['kind']=='started');request=start['data']['request_time']['ns'];deadline=start['data']['deadline']['ns']
    ref_event=max((e for e in visible if e['kind'] in ['started','review_state']),key=lambda e:e['seq'])
    ref=ref_event['data']['state_reference'];valid=ref['valid_from']['ns']<=request<=ref['valid_to']['ns']
    recs=[e for e in visible if e['kind']=='received' and e['data']['receipt_time']['ns']<=cut]
    first={};dups=[]
    for e in recs:
        pid=e['data']['packet_id']
        if pid in first:dups.append(e['seq'])
        else:first[pid]=e
    timely=[e['seq'] for e in first.values() if e['data']['receipt_time']['ns']<=deadline]
    late=[e['seq'] for e in first.values() if e['data']['receipt_time']['ns']>deadline]
    cancels=[e['seq'] for e in visible if e['kind']=='cancelled'];errors=[e['seq'] for e in visible if e['kind']=='producer_error']
    outcome='received_by_deadline' if timely else 'cancelled' if cancels else 'producer_error' if errors else 'absent_by_deadline' if cut>=deadline else 'pending'
    return {'state_at_request_known_by_cutoff':ref['value'] if valid else None,'state_reference_seq':ref_event['seq'],'state_valid_at_request':valid,'deadline_outcome':outcome,'on_time_receipt_seqs':timely,'late_receipt_seqs':late,'duplicate_receipt_seqs':dups,'cancel_seqs':cancels,'error_seqs':errors,'unique_packets_received':len(first),'no_delivery_observed_by_cutoff':not recs,'known_event_seqs':[e['seq'] for e in visible]}

def recount():
    run=BASE/'run_001';raw=(run/'ledger.jsonl').read_bytes();events=[json.loads(l) for l in raw.splitlines()];summary=json.loads((run/'RESUMO.json').read_text());checks=[]
    def check(name,value):checks.append({'name':name,'passed':bool(value)})
    starts={e['attempt_id']:e for e in events if e['kind']=='started'};kinds=Counter(e['kind'] for e in events)
    check('all 12 starts are unique',len(starts)==kinds['started']==12)
    check('all envelopes chain and sequence intact',all(e['seq']==i and e['prev_hash']==(events[i-1]['hash'] if i else '0'*64) and e['hash']==sha(canon({k:v for k,v in e.items() if k!='hash'})) for i,e in enumerate(events)))
    check('recorded monotonic order and one epoch',all(e['recorded_time']['ns']>=events[i-1]['recorded_time']['ns'] for i,e in enumerate(events) if i) and len({(e['recorded_time']['clock_id'],e['recorded_time']['epoch_id']) for e in events})==1)
    check('attempt registered before generation and transport events',all(e['seq']>starts[e['attempt_id']]['seq'] for e in events if e['kind'] in ['generated','send_intent','sent','received']))
    check('declared scalar deadlines and followup match starts',all(e['data']['deadline']['ns']-e['data']['request_time']['ns']==150000000 and e['data']['horizon']['ns']-e['data']['request_time']['ns']==450000000 for e in starts.values()))
    gens={e['data']['packet_id']:e for e in events if e['kind']=='generated'}
    recs=[e for e in events if e['kind']=='received']
    check('all original and received payload bytes preserved',all(sha(base64.b64decode(e['data']['raw_base64']))==e['data']['payload_sha256'] for e in events if e['kind'] in ['generated','received']) and all(e['data']['raw_base64']==gens[e['data']['packet_id']]['data']['raw_base64'] for e in recs))
    decisions=[e for e in events if e['kind']=='decision'];horizons=[e for e in events if e['kind']=='horizon']
    check('one immutable decision and horizon per attempt',len(decisions)==len(horizons)==12 and len({e['attempt_id'] for e in decisions})==len({e['attempt_id'] for e in horizons})==12)
    disagreements=[];snapshots={}
    for e in decisions+horizons:
        d=e['data'];o=own_snapshot(events,e['attempt_id'],d['cutoff_time']['ns'],d['prefix_seq']);snapshots[e['seq']]=o
        for k,v in o.items():
            if d['snapshot'][k]!=v:disagreements.append({'seq':e['seq'],'field':k,'expected':v,'actual':d['snapshot'][k]})
    check('all 24 frozen snapshots agree with independent raw oracle',not disagreements)
    check('actual use at or after policy boundary',all(e['data']['used_time']['ns']>=e['data']['cutoff_time']['ns'] and e['data']['cutoff_time']==starts[e['attempt_id']]['data']['deadline' if e['kind']=='decision' else 'horizon'] for e in decisions+horizons))
    denom={str(k):{'N':0,'K_timely':0} for k in [0,1,None]}
    for e in decisions:
        s=snapshots[e['seq']];d=denom[str(s['state_at_request_known_by_cutoff'])];d['N']+=1;d['K_timely']+=bool(s['on_time_receipt_seqs'])
    derived={'attempts_started':len(starts),'decisions':len(decisions),'horizons':len(horizons),'udp_datagrams_read':len(recs),'unique_attempts_with_receipt':sum(snapshots[e['seq']]['unique_packets_received']>0 for e in horizons),'duplicates':sum(len(snapshots[e['seq']]['duplicate_receipt_seqs']) for e in horizons),'late_unique_packets':sum(len(snapshots[e['seq']]['late_receipt_seqs']) for e in horizons),'no_delivery_by_horizon':sum(snapshots[e['seq']]['no_delivery_observed_by_cutoff'] for e in horizons),'denominators_state_known_by_deadline':denom,'event_count':len(events),'hash_chain_head':events[-1]['hash']}
    check('summary matches complete raw recount',all(summary[k]==v for k,v in derived.items()))
    check('cancel error and suppression kept distinct',kinds['cancelled']==1 and kinds['producer_error']==1 and kinds['send_suppressed']==2)
    de=next(e for e in decisions if e['attempt_id']=='A12');hz=next(e for e in horizons if e['attempt_id']=='A12')
    check('A12 unknown at decision and disclosed only in later review',snapshots[de['seq']]['state_at_request_known_by_cutoff'] is None and snapshots[hz['seq']]['state_at_request_known_by_cutoff']==1)
    return {'scope':'same finite run_001, raw reread only; no UDP rerun','ledger_sha256':sha(raw),'event_kinds':dict(kinds),'recount':derived,'checks':checks,'snapshot_disagreements':disagreements,'groups_passed':sum(r['passed'] for r in checks),'groups_total':len(checks),'all_passed':all(r['passed'] for r in checks)}

if __name__=='__main__':
    initial=run_probes(BASE/'historico/ledger_v1_ensaio.py');final=run_probes(BASE/'ledger.py');raw=recount()
    for name,value in [('PROBES_V1_INDEPENDENTES.json',initial),('PROBES_FINAIS_INDEPENDENTES.json',final),('RECONTAGEM_BRUTA_INDEPENDENTE.json',raw)]:
        (HERE/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'initial':[initial['passed'],initial['total']],'final':[final['passed'],final['total']],'raw':[raw['groups_passed'],raw['groups_total']],'final_failures':[r for r in final['probes'] if not r['passed']],'raw_failures':[r for r in raw['checks'] if not r['passed']],'recount':raw['recount']},ensure_ascii=False,indent=2))
