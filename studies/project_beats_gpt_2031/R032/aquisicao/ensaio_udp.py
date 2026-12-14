"""One finite real localhost UDP run carrying explicitly synthetic payloads."""
import base64, hashlib, json, platform, select, socket, sys, time
from pathlib import Path
from ledger import Clock, Ledger, canonical, replay, snapshot

BASE=Path(__file__).resolve().parent
run_name=sys.argv[1] if len(sys.argv)>1 else 'run_001'
if not run_name.startswith('run_') or not run_name.replace('_','').isalnum():raise SystemExit('Use a fresh simple run_* name')
RUN=BASE/run_name;RUN.mkdir(exist_ok=False)
clock=Clock();ledger=Ledger(RUN/'ledger.jsonl',clock)
plan=[('A01',0,.030,'send'),('A02',0,.050,'send'),('A03',1,.060,'send'),('A04',1,.080,'send'),('A05',0,.230,'send'),('A06',1,.280,'send'),('A07',0,.015,'suppress'),('A08',1,.015,'suppress'),('A09',None,.040,'duplicate'),('A10',1,.020,'cancel'),('A11',0,.025,'error'),('A12',None,.070,'review')]
config={'configuration_id':'R032-udp-loopback-v1','version':1,'deadline_policy':'inclusive_scalar','deadline_delay_ns':150_000_000,'horizon_delay_ns':450_000_000,'physical_payload':False,'transport':'real UDP127.0.0.1; userspace recvfrom timestamps','clock_id':clock.clock_id,'epoch_id':clock.epoch_id,'clock_info':vars(time.get_clock_info('monotonic')),'utc_documentary_anchor_ns':time.time_ns(),'monotonic_documentary_anchor':clock.now(),'python':sys.version,'platform':platform.system(),'program_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'artificial_controls':[{'attempt_id':a,'initial_synthetic_state':s,'planned_delay_s':d,'mode':m} for a,s,d,m in plan],'not_a_population_sample':True}
config['ledger_source_sha256']=hashlib.sha256((BASE/'ledger.py').read_bytes()).hexdigest()
(RUN/'CONFIG.json').write_text(json.dumps(config,indent=2)+'\n');ledger.append('config',None,config)
recv=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);recv.bind(('127.0.0.1',0));recv.setblocking(False)
sender=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sender.bind(('127.0.0.1',0))
(RUN/'SOCKETS.json').write_text(json.dumps({'producer':sender.getsockname(),'consumer':recv.getsockname(),'same_process_single_monotonic_domain':True},indent=2)+'\n')
actions=[];attempts={};payloads={}
for aid,state,delay,mode in plan:
    request=clock.now();deadline=clock.at(request['ns']+150_000_000);horizon=clock.at(request['ns']+450_000_000)
    reference={'value':state,'origin':'predeclared_synthetic_experiment_design','confidence':'declared_synthetic_not_physical','reference_time':request,'valid_from':request,'valid_to':horizon,'missing_reason':'withheld_reference_for_control' if state is None else None}
    attempts[aid]={'request':request,'deadline':deadline,'horizon':horizon}
    ledger.append('started',aid,{'configuration_id':config['configuration_id'],'request_time':request,'deadline':deadline,'horizon':horizon,'state_reference':reference})
    generated=clock.now();packet={'attempt_id':aid,'packet_id':aid+'-P1','generation_time_claim':generated,'payload_kind':'synthetic_example','value':42,'physical_measurement':False}
    raw=canonical(packet);payloads[aid]=raw
    ledger.append('generated',aid,{'generation_time':generated,'packet_id':packet['packet_id'],'raw_base64':base64.b64encode(raw).decode(),'payload_sha256':hashlib.sha256(raw).hexdigest()})
    when=request['ns']+int(delay*1e9)
    actions.append((when,aid,'send' if mode in ('send','duplicate','review') else mode))
    if mode=='duplicate':actions.append((request['ns']+100_000_000,aid,'send'))
    if mode=='review':actions.append((request['ns']+320_000_000,aid,'review'))
    actions.extend([(deadline['ns'],aid,'deadline'),(horizon['ns'],aid,'horizon')])
actions.sort();receipt_count=0
while actions:
    now=time.monotonic_ns()
    if actions[0][0]<=now:
        planned,aid,action=actions.pop(0);a=attempts[aid]
        if action=='send':
            pid=aid+'-P1';begin=clock.now()
            ledger.append('send_intent',aid,{'packet_id':pid,'send_begin':begin,'planned_dispatch_ns':planned,'artificial_delay':True})
            count=sender.sendto(payloads[aid],recv.getsockname());end=clock.now()
            ledger.append('sent',aid,{'packet_id':pid,'send_end':end,'bytes':count})
        elif action in ('suppress','cancel','error'):
            kind={'suppress':'send_suppressed','cancel':'cancelled','error':'producer_error'}[action]
            ledger.append(kind,aid,{'reason':'predeclared_artificial_'+action,'real_network_loss_claimed':False})
        elif action=='review':
            nowstamp=clock.now();ref={'value':1,'origin':'post_deadline_synthetic_reference_disclosure','confidence':'declared_synthetic_not_physical','reference_time':a['request'],'valid_from':a['request'],'valid_to':a['horizon'],'missing_reason':None}
            ledger.append('review_state',aid,{'state_reference':ref,'reason':'controlled_later_disclosure; does not alter earlier decision'})
        elif action in ('deadline','horizon'):
            cutoff=a['deadline'] if action=='deadline' else a['horizon'];prefix=len(ledger.events)-1;snap=snapshot(ledger.events,aid,cutoff,prefix)
            ledger.append('decision' if action=='deadline' else 'horizon',aid,{'prefix_seq':prefix,'cutoff_time':cutoff,'used_time':clock.now(),'snapshot':snap,'action':'consume_admitted_packet' if snap['on_time_receipt_seqs'] else 'record_no_timely_packet','policy':'only observations known by cutoff'})
    else:
        select.select([recv],[],[],min(.005,(actions[0][0]-now)/1e9))
    while True:
        try:raw,peer=recv.recvfrom(65535)
        except BlockingIOError:break
        received=clock.now();packet=json.loads(raw);receipt_count+=1
        ledger.append('received',packet['attempt_id'],{'packet_id':packet['packet_id'],'receipt_time':received,'raw_base64':base64.b64encode(raw).decode(),'payload_sha256':hashlib.sha256(raw).hexdigest(),'producer_address':list(peer),'observation':'after_userspace_recvfrom','generation_time_claim_is_payload_metadata':True})
sender.close();recv.close();ledger.close()
events=replay(RUN/'ledger.jsonl')
for filename,kinds in [('ENVIO.jsonl',{'send_intent','sent'}),('RECEBIMENTO.jsonl',{'received'}),('SNAPSHOTS.jsonl',{'decision','horizon'}),('GERACAO.jsonl',{'generated'})]:
    (RUN/filename).write_bytes(b''.join(canonical(e)+b'\n' for e in events if e['kind'] in kinds))
decisions=[e for e in events if e['kind']=='decision'];final=[e for e in events if e['kind']=='horizon']
denominators={str(s):{'N':0,'K_timely':0} for s in [0,1,None]}
for e in decisions:
    snap=e['data']['snapshot'];key=str(snap['state_at_request_known_by_cutoff']);denominators[key]['N']+=1;denominators[key]['K_timely']+=bool(snap['on_time_receipt_seqs'])
summary={'attempts_started':len(plan),'decisions':len(decisions),'horizons':len(final),'udp_datagrams_read':receipt_count,'unique_attempts_with_receipt':sum(e['data']['snapshot']['unique_packets_received']>0 for e in final),'duplicates':sum(len(e['data']['snapshot']['duplicate_receipt_seqs']) for e in final),'late_unique_packets':sum(len(e['data']['snapshot']['late_receipt_seqs']) for e in final),'no_delivery_by_horizon':sum(e['data']['snapshot']['no_delivery_observed_by_cutoff'] for e in final),'denominators_state_known_by_deadline':denominators,'hash_chain_head':events[-1]['hash'],'event_count':len(events),'clock_id':clock.clock_id,'epoch_id':clock.epoch_id,'physical_measurements':False,'population_parameters_estimated':False,'integrity_not_authenticity':True}
(RUN/'RESUMO.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
