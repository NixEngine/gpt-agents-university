#!/usr/bin/env python3
"""Finite localhost UDP experiment plus explicitly simulated joint twins.

Only three own processes and dynamically allocated 127.0.0.1 ports are used.
No hardware, NIC configuration, interface enumeration or model inference.
"""
from pathlib import Path
import argparse, collections, heapq, json, math, multiprocessing as mp
import platform, select, socket, statistics, time, uuid

HERE=Path(__file__).resolve().parent
CFG={"duration_s":16.0,"send_hz":50,"plant_step_s":0.005,"ttl_ms":100,
     "fallback_after_ms":150,"delay_phase_ms":180,"reorder_delay_ms":65,
     "duplicate_delay_ms":12,"startup_s":0.4,"drain_s":0.5,
     "plant":{"inertia_kg_m2":0.08,"viscous_Nm_s_rad":0.12,"spring_Nm_rad":0.8,
              "kp_Nm_rad":6.0,"kd_Nm_s_rad":0.8,"torque_limit_Nm":2.0,
              "emergency_torque_limit_Nm":0.4},
     "phases":[[0,2,"nominal"],[2,4,"delay_180ms"],[4,6,"reorder_duplicate"],
               [6,8,"outage"],[8,9.5,"body_generation_change"],
               [9.5,11,"authority_revoked"],[11,13,"emergency_no_exploration"],
               [13,16,"explicit_reauthorization_recovery"]]}

def phase(t):
    for a,b,name in CFG['phases']:
        if a<=t<b:return name
    return 'drain'

def desired(t):
    if t<2:return 0.35
    if t<4:return -0.35
    if t<6:return 0.55
    if t<8:return 0.0
    if t<9.5:return -0.45
    if t<13:return 0.0
    return 0.25

def receiver_conditions(t):
    return {"body_generation":int(t>=8),"authority_generation":int(t>=11),
            "authority_allowed":not(9.5<=t<11),"emergency":11<=t<13}

class Log:
    def __init__(self,path):self.f=open(path,'w',encoding='utf-8');self.n=0
    def put(self,kind,**data):
        self.n+=1
        self.f.write(json.dumps({"event":kind,"record":self.n,**data},ensure_ascii=False,separators=(',',':'))+'\n')
    def close(self):self.f.close()

def until(t):
    d=t-time.monotonic_ns()
    if d>0:time.sleep(d/1e9)

def emitter(sock,proxy_addr,start,session,out):
    cpu=time.process_time();sock.setblocking(False);log=Log(out/'emitter.jsonl')
    count=int(CFG['duration_s']*CFG['send_hz']);acks=0
    try:
        for seq in range(count):
            due=start+round(seq/CFG['send_hz']*1e9);until(due)
            now=time.monotonic_ns();t=(now-start)/1e9
            emergency=11<=t<13
            generation=0 if t<8.75 else 1
            m={"schema_version":1,"session":session,"issuer":"brain_stub",
               "receiver":"joint_stub","clock_domain":session,"sequence":seq,
               "issued_mono_ns":now,"expires_mono_ns":now+int(CFG['ttl_ms']*1e6),
               "body_generation":generation,"authority_generation":int(t>=11),
               "kind":"exploration" if emergency else "coordination",
               "target_rad":0.6 if emergency else desired(t),"ack_port":sock.getsockname()[1]}
            if seq==715:m['clock_domain']='unrelated_clock_domain'
            b=json.dumps(m,separators=(',',':')).encode();sock.sendto(b,proxy_addr)
            log.put('sent',mono_ns=now,t_s=t,phase=phase(t),bytes=len(b),message=m)
            while True:
                try:data,_=sock.recvfrom(65535)
                except BlockingIOError:break
                a=json.loads(data);acks+=1
                log.put('ack_received',mono_ns=time.monotonic_ns(),ack=a)
        end=start+int((CFG['duration_s']+CFG['drain_s'])*1e9)
        while time.monotonic_ns()<end:
            ready,_,_=select.select([sock],[],[],0.01)
            if ready:
                data,_=sock.recvfrom(65535);acks+=1
                log.put('ack_received',mono_ns=time.monotonic_ns(),ack=json.loads(data))
        log.put('finished',sent=count,ack_received=acks,cpu_time_s=time.process_time()-cpu)
    finally:log.close();sock.close()

def proxy(sock,receiver_addr,start,out):
    cpu=time.process_time();sock.setblocking(False);log=Log(out/'proxy.jsonl');pending=[];serial=0
    end=start+int((CFG['duration_s']+CFG['drain_s'])*1e9)
    try:
        while time.monotonic_ns()<end or pending:
            now=time.monotonic_ns()
            ready,_,_=select.select([sock],[],[],0.001)
            if ready:
                raw,_=sock.recvfrom(65535);rx=time.monotonic_ns();m=json.loads(raw)
                t=(m['issued_mono_ns']-start)/1e9;seq=m['sequence'];p=phase(t)
                log.put('ingress',sequence=seq,mono_ns=rx,phase=p,bytes=len(raw))
                if p=='outage':log.put('drop_injected',sequence=seq,mono_ns=rx,reason='outage_at_emission');continue
                delay=CFG['delay_phase_ms'] if p=='delay_180ms' else (CFG['reorder_delay_ms'] if p=='reorder_duplicate' and seq%3==0 else 0)
                serial+=1;heapq.heappush(pending,(rx+int(delay*1e6),serial,raw,seq,delay,False))
                if p=='reorder_duplicate' and seq%5==0:
                    serial+=1;heapq.heappush(pending,(rx+int((delay+CFG['duplicate_delay_ms'])*1e6),serial,raw,seq,delay+CFG['duplicate_delay_ms'],True))
            now=time.monotonic_ns()
            while pending and pending[0][0]<=now:
                due,_,raw,seq,delay,duplicate=heapq.heappop(pending)
                sock.sendto(raw,receiver_addr);sent=time.monotonic_ns()
                log.put('forwarded',sequence=seq,mono_ns=sent,due_mono_ns=due,
                        injected_delay_ms=delay,duplicate=duplicate,proxy_schedule_lateness_ms=(sent-due)/1e6)
        log.put('finished',cpu_time_s=time.process_time()-cpu)
    finally:log.close();sock.close()

def step_joint(state,target,dt,t,mode):
    c=CFG['plant'];J=c['inertia_kg_m2'];b=c['viscous_Nm_s_rad'];k=c['spring_Nm_rad']
    limit=c['emergency_torque_limit_Nm'] if mode=='emergency_fallback' else c['torque_limit_Nm']
    torque=0.0 if mode=='authority_passive' else max(-limit,min(limit,c['kp_Nm_rad']*(target-state[0])-c['kd_Nm_s_rad']*state[1]))
    gust=0.35 if 6.4<=t<7.2 else 0.0
    def d(x):return (x[1],(torque+gust-b*x[1]-k*x[0])/J)
    a=d(state);b1=d([state[i]+dt*a[i]/2 for i in range(2)])
    c1=d([state[i]+dt*b1[i]/2 for i in range(2)]);d1=d([state[i]+dt*c1[i] for i in range(2)])
    new=[state[i]+dt*(a[i]+2*b1[i]+2*c1[i]+d1[i])/6 for i in range(2)]
    work=torque*(new[0]-state[0])
    return new,torque,work,gust

def receiver(sock,start,session,out):
    cpu=time.process_time();sock.setblocking(False);log=Log(out/'receiver.jsonl');traj=Log(out/'plant_simulated.jsonl')
    policies={name:{'last_seq':-1,'target':0.0,'last_arrival_ns':None,'state':[0.0,0.0],'applied_seq':None} for name in ['sequence_only_hold','gated_local_fallback']}
    end=start+int((CFG['duration_s']+CFG['drain_s'])*1e9);tick=0;dt=CFG['plant_step_s'];last_mode=None
    try:
        while time.monotonic_ns()<end:
            now=time.monotonic_ns();t=max(0,(now-start)/1e9)
            ready,_,_=select.select([sock],[],[],0.001)
            if ready:
                while True:
                    try:raw,_=sock.recvfrom(65535)
                    except BlockingIOError:break
                    rx=time.monotonic_ns();t=(rx-start)/1e9;m=json.loads(raw);cond=receiver_conditions(t)
                    reasons=[]
                    if m['session']!=session or m['clock_domain']!=session:reasons.append('clock_or_session_mismatch')
                    if rx>m['expires_mono_ns']:reasons.append('expired')
                    if m['body_generation']!=cond['body_generation']:reasons.append('body_generation_mismatch')
                    if not cond['authority_allowed'] or m['authority_generation']!=cond['authority_generation']:reasons.append('authority_revoked_or_generation_mismatch')
                    if cond['emergency'] and m['kind']=='exploration':reasons.append('exploration_forbidden_in_emergency')
                    decisions={}
                    for name,p in policies.items():
                        reject=list(reasons) if name=='gated_local_fallback' else []
                        if m['sequence']<=p['last_seq']:reject.append('non_increasing_sequence')
                        accepted=not reject
                        if accepted:p.update(last_seq=m['sequence'],target=m['target_rad'],last_arrival_ns=rx,applied_seq=m['sequence'])
                        decisions[name]={'accepted':accepted,'reasons':reject,'last_seq':p['last_seq']}
                    record={'mono_ns':rx,'t_s':t,'phase':phase(t),'message':m,'conditions':cond,
                            'observed_age_ms':(rx-m['issued_mono_ns'])/1e6,'semantic_violations':reasons,'decisions':decisions,
                            'physical_confirmation':False,'effect_domain':'numerical_plant_only'}
                    log.put('received_and_evaluated',**record)
                    sock.sendto(json.dumps({'sequence':m['sequence'],'received_mono_ns':rx,'decisions':decisions,'ack_means':'application_receipt_and_admission_only','physical_confirmation':False}).encode(),('127.0.0.1',m['ack_port']))
            now=time.monotonic_ns()
            while tick*dt<CFG['duration_s'] and start+round(tick*dt*1e9)<=now:
                ts=tick*dt;tick_ns=start+round(ts*1e9);cond=receiver_conditions(ts)
                if last_mode!=cond:
                    log.put('receiver_control_state',t_s=ts,conditions=cond,source='predeclared_local_test_schedule',
                            reauthorization_explicit=ts>=11 and (last_mode is None or not last_mode['authority_allowed']))
                    last_mode=dict(cond)
                for name,p in policies.items():
                    mode='remote_reference_hold';target=p['target']
                    if name=='gated_local_fallback':
                        if not cond['authority_allowed']:mode='authority_passive';target=0.0
                        elif cond['emergency']:mode='emergency_fallback';target=0.0
                        elif p['last_arrival_ns'] is None or tick_ns-p['last_arrival_ns']>CFG['fallback_after_ms']*1e6:mode='local_fallback';target=0.0
                    before=p['state'];after,tau,work,gust=step_joint(before,target,dt,ts,mode);p['state']=after
                    traj.put('simulated_step',tick=tick,t_s=ts,phase=phase(ts),policy=name,mode=mode,
                             q_rad=after[0],qd_rad_s=after[1],setpoint_rad=target,desired_rad=desired(ts),
                             torque_Nm=tau,work_J=work,external_torque_Nm=gust,applied_sequence=p['applied_seq'],
                             wall_schedule_lateness_ms=max(0,(now-tick_ns)/1e6),
                             plant_is_simulated=True,physical_confirmation=False,model_inference_executed=False)
                tick+=1
        log.put('finished',ticks=tick,cpu_time_s=time.process_time()-cpu)
    finally:log.close();traj.close();sock.close()

def quantiles(xs):
    if not xs:return None
    v=sorted(xs)
    return {'count':len(v),'min':v[0],'median':statistics.median(v),'p95':v[min(len(v)-1,math.ceil(.95*len(v))-1)],'max':v[-1]}

def summarize(out):
    load=lambda f:[json.loads(s) for s in (out/f).read_text().splitlines()]
    emitter_log=load('emitter.jsonl');proxy_log=load('proxy.jsonl');rx=load('receiver.jsonl');plant=load('plant_simulated.jsonl')
    packets=[r for r in rx if r['event']=='received_and_evaluated']
    s={'transport':'real UDP over loopback in this executor','plant':'simulated RK4 torsional joint, prescribed goal and disturbance',
       'injected_faults_are_synthetic':True,'ethernet_hardware_measured':False,'X9_measured':False,'model_inference_executed':False,
       'sent':sum(x['event']=='sent' for x in emitter_log),'received_including_duplicates':len(packets),
       'injected_drops':sum(x['event']=='drop_injected' for x in proxy_log),
       'duplicates_forwarded':sum(x['event']=='forwarded' and x['duplicate'] for x in proxy_log),
       'observed_application_age_ms':{},'policies':{},'by_phase':{},'cpu_time_s':{}}
    for ph in [x[2] for x in CFG['phases']]:
        s['observed_application_age_ms'][ph]=quantiles([r['observed_age_ms'] for r in packets if r['phase']==ph])
    for name in ['sequence_only_hold','gated_local_fallback']:
        accepted=[r for r in packets if r['decisions'][name]['accepted']]
        pp=[p for p in plant if p['policy']==name]
        s['policies'][name]={'accepted':len(accepted),'rejected':len(packets)-len(accepted),
          'accepted_semantic_violation_packets':sum(bool(r['semantic_violations']) for r in accepted),
          'accepted_expired_packets':sum('expired' in r['semantic_violations'] for r in accepted),
          'accepted_wrong_body_generation':sum('body_generation_mismatch' in r['semantic_violations'] for r in accepted),
          'accepted_revoked_authority':sum('authority_revoked_or_generation_mismatch' in r['semantic_violations'] for r in accepted),
          'accepted_emergency_exploration':sum('exploration_forbidden_in_emergency' in r['semantic_violations'] for r in accepted),
          'rejection_reasons':dict(collections.Counter(a for r in packets for a in r['decisions'][name]['reasons'])),
          'simulated_tracking_rmse_rad':math.sqrt(statistics.mean((r['q_rad']-r['desired_rad'])**2 for r in pp)),
          'simulated_positive_mechanical_work_J':sum(max(0,r['work_J']) for r in pp),
          'simulated_negative_mechanical_work_J':sum(min(0,r['work_J']) for r in pp),
          'simulated_max_abs_angle_rad':max(abs(r['q_rad']) for r in pp),
          'simulated_modes_s':{k:v*CFG['plant_step_s'] for k,v in collections.Counter(r['mode'] for r in pp).items()}}
        for ph in [x[2] for x in CFG['phases']]:
            rows=[r for r in pp if r['phase']==ph]
            s['by_phase'].setdefault(ph,{})[name]={'rmse_rad':math.sqrt(statistics.mean((r['q_rad']-r['desired_rad'])**2 for r in rows)),
              'positive_work_J':sum(max(0,r['work_J']) for r in rows),'max_abs_angle_rad':max(abs(r['q_rad']) for r in rows)}
    for name,events in [('emitter',emitter_log),('proxy',proxy_log),('receiver',rx)]:s['cpu_time_s'][name]=[x['cpu_time_s'] for x in events if x['event']=='finished'][-1]
    s['limitations']=['One run only; no hard-real-time or packet-loss bound inferred.',
      'Clock domain is one host monotonic clock; cross-host synchronization not exercised.',
      'Synthetic fault envelopes and torsional dynamics are not a walking humanoid.',
      'Positive mechanical work is not electrical power or agent inference energy.',
      'Authority schedule is a test fixture, not the deployed Zero_Core implementation.',
      'Fallback target zero is predefined locally, not inferred or learned.',
      'ACK indicates receipt/admission only; all plant feedback is simulated.']
    (out/'resumo_rede.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
    return s

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='execucao_01');args=ap.parse_args();out=HERE/args.output;out.mkdir(parents=True,exist_ok=True)
    if any(out.glob('*.jsonl')):raise RuntimeError('Refuse to overwrite raw logs; select a new output directory')
    session=uuid.uuid4().hex;start=time.monotonic_ns()+int(CFG['startup_s']*1e9)
    socks=[]
    try:
        for _ in range(3):
            s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.bind(('127.0.0.1',0));socks.append(s)
        rx,pr,tx=socks;ctx=mp.get_context('fork')
        children=[ctx.Process(name='r009_receiver',target=receiver,args=(rx,start,session,out)),
                  ctx.Process(name='r009_proxy',target=proxy,args=(pr,rx.getsockname(),start,out)),
                  ctx.Process(name='r009_emitter',target=emitter,args=(tx,pr.getsockname(),start,session,out))]
        (out/'configuracao.json').write_text(json.dumps({'experiment':CFG,'session':session,'start_mono_ns':start,'python':platform.python_version(),'platform':platform.system(),'clock':vars(time.get_clock_info('monotonic')),'host_identity':'executor_not_X9','only_localhost_used':True},indent=2)+'\n')
        for c in children:c.start()
        for s in socks:s.close()
        for c in children:c.join(23)
        alive=[c for c in children if c.is_alive()]
        if alive:
            for c in alive:c.terminate();c.join(2)
            raise RuntimeError('Own child exceeded finite experiment timeout')
        if any(c.exitcode!=0 for c in children):raise RuntimeError({c.name:c.exitcode for c in children})
        summary=summarize(out)
        (out/'processos.json').write_text(json.dumps({'children':[{'name':c.name,'exitcode':c.exitcode,'alive_after_join':c.is_alive()} for c in children],'all_own_processes_closed':True},indent=2)+'\n')
        print(json.dumps({'output':str(out),'sent':summary['sent'],'received':summary['received_including_duplicates'],'policies':summary['policies']},indent=2))
    finally:
        for s in socks:
            try:s.close()
            except OSError:pass

if __name__=='__main__':main()
