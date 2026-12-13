#!/usr/bin/env python3
"""Audit all UDP records and replay the numerical plant causally at arrival times."""
from pathlib import Path
import collections, json, math, statistics
import ensaio_udp as net

ROOT=Path(__file__).resolve().parent;OUT=ROOT/'execucao_01'
def read(name):return [json.loads(s) for s in (OUT/name).read_text().splitlines()]
rx=read('receiver.jsonl');packets=[r for r in rx if r['event']=='received_and_evaluated']
cfg=json.loads((OUT/'configuracao.json').read_text());start=cfg['start_mono_ns'];session=cfg['session']
events=[r for r in packets if r['t_s']<net.CFG['duration_s']]
events.sort(key=lambda r:r['mono_ns'])
policies={name:{'last_seq':-1,'target':0.0,'last_arrival':None,'generation':None,'state':[0.0,0.0]} for name in ['sequence_only_hold','gated_local_fallback']}
boundaries=[8.0,9.5,11.0,13.0,16.0];ei=0;t=0.0;dt=net.CFG['plant_step_s'];rows=[];substeps=0
work_acc={p:0.0 for p in policies};positive_acc={p:0.0 for p in policies};negative_acc={p:0.0 for p in policies}
mode_times={p:collections.Counter() for p in policies}
next_sample=dt
while t<net.CFG['duration_s']-1e-12:
    while ei<len(events) and events[ei]['t_s']<=t+1e-12:
        r=events[ei];m=r['message']
        for name,p in policies.items():
            if r['decisions'][name]['accepted']:
                p.update(last_seq=m['sequence'],target=m['target_rad'],last_arrival=r['t_s'],generation=m['body_generation'])
        ei+=1
    ends=[next_sample,net.CFG['duration_s']]
    if ei<len(events):ends.append(events[ei]['t_s'])
    ends.extend(b for b in boundaries if b>t+1e-12)
    gated=policies['gated_local_fallback']
    if gated['last_arrival'] is not None:
        expiry=gated['last_arrival']+net.CFG['fallback_after_ms']/1000
        if expiry>t+1e-12:ends.append(expiry)
    te=min(x for x in ends if x>t+1e-12);h=te-t;cond=net.receiver_conditions(t+1e-10)
    for name,p in policies.items():
        mode='remote_reference_hold';target=p['target']
        if name=='gated_local_fallback':
            if not cond['authority_allowed']:mode='authority_passive';target=0.0
            elif cond['emergency']:mode='emergency_fallback';target=0.0
            elif p['last_arrival'] is None or p['generation']!=cond['body_generation'] or t-p['last_arrival']>=net.CFG['fallback_after_ms']/1000-1e-10:mode='local_fallback';target=0.0
        p['state'],tau,work,gust=net.step_joint(p['state'],target,h,t,mode)
        p.update(mode=mode,setpoint=target,torque=tau)
        work_acc[name]+=work;positive_acc[name]+=max(0,work);negative_acc[name]+=min(0,work);mode_times[name][mode]+=h
    t=te;substeps+=1
    if abs(t-next_sample)<1e-10:
        for name,p in policies.items():
            rows.append({'t_s':t,'sample_interval_s':dt,'phase':net.phase(t-dt/2),'policy':name,
              'q_rad':p['state'][0],'qd_rad_s':p['state'][1],'setpoint_rad':p['setpoint'],'desired_rad':net.desired(t-dt/2),
              'mode':p['mode'],'torque_Nm':p['torque'],'interval_work_J':work_acc[name],
              'interval_positive_work_J':positive_acc[name],'interval_negative_work_J':negative_acc[name],
              'latest_applied_seq':p['last_seq'],'plant_is_simulated':True,'physical_confirmation':False})
            work_acc[name]=positive_acc[name]=negative_acc[name]=0.0
        next_sample=round(next_sample+dt,12)
with (OUT/'plant_causal_replay.jsonl').open('w') as f:
    for r in rows:f.write(json.dumps(r,separators=(',',':'))+'\n')
summary={'status':'authoritative_numerical_replay_of_recorded_packet_arrivals','network_run_repeated':False,
  'causal_rule':'Accepted commands applied only at their recorded arrival time; integration splits at arrivals, fallback deadlines and authority/mode boundaries.',
  'online_plant_simulated_jsonl':'Preserved diagnostic output; its wall-clock catch-up can advance a command by up to the catch-up interval. Use this causal replay for plant metrics.',
  'steps_recorded':len(rows),'integration_substeps':substeps,'policies':{},'by_phase':{}}
for name in policies:
    rr=[r for r in rows if r['policy']==name]
    summary['policies'][name]={'tracking_rmse_rad':math.sqrt(statistics.mean((r['q_rad']-r['desired_rad'])**2 for r in rr)),
      'positive_mechanical_work_J':sum(r['interval_positive_work_J'] for r in rr),
      'negative_mechanical_work_J':sum(r['interval_negative_work_J'] for r in rr),
      'maximum_abs_angle_rad':max(abs(r['q_rad']) for r in rr),'mode_duration_s':dict(mode_times[name])}
    for ph in [x[2] for x in net.CFG['phases']]:
        pp=[r for r in rr if r['phase']==ph]
        summary['by_phase'].setdefault(ph,{})[name]={'tracking_rmse_rad':math.sqrt(statistics.mean((r['q_rad']-r['desired_rad'])**2 for r in pp)),
          'positive_mechanical_work_J':sum(r['interval_positive_work_J'] for r in pp),
          'max_abs_angle_rad':max(abs(r['q_rad']) for r in pp)}
(OUT/'resumo_replay_causal.json').write_text(json.dumps(summary,indent=2)+'\n')

emitter=read('emitter.jsonl');proxy=read('proxy.jsonl');sent=[r for r in emitter if r['event']=='sent'];acks=[r for r in emitter if r['event']=='ack_received'];forwarded=[r for r in proxy if r['event']=='forwarded'];drops=[r for r in proxy if r['event']=='drop_injected']
checks=[]
def check(name,ok,detail=None):checks.append({'name':name,'passed':bool(ok),'detail':detail})
check('800 unique emitted sequence values',sorted(r['message']['sequence'] for r in sent)==list(range(800)))
check('every forwarded datagram accounted at receiver',collections.Counter(r['sequence'] for r in forwarded)==collections.Counter(r['message']['sequence'] for r in packets))
check('each receipt accounted by an application ack',collections.Counter(r['ack']['sequence'] for r in acks)==collections.Counter(r['message']['sequence'] for r in packets))
check('100 deliberate drop events',len(drops)==100)
check('20 deliberate duplicate forwards',sum(r['duplicate'] for r in forwarded)==20)
accepted=[r for r in packets if r['decisions']['gated_local_fallback']['accepted']]
check('no accepted packet exceeds explicit arrival deadline',all(r['mono_ns']<=r['message']['expires_mono_ns'] for r in accepted))
check('no accepted packet has wrong body generation',all(r['message']['body_generation']==int(r['t_s']>=8) for r in accepted))
check('no accepted packet during revoked authority interval',all(not(9.5<=r['t_s']<11) for r in accepted))
check('no accepted exploration during emergency interval',all(not(11<=r['t_s']<13 and r['message']['kind']=='exploration') for r in accepted))
check('no accepted clock-domain mismatch',all(r['message']['clock_domain']==session for r in accepted))
check('accepted sequences strictly increase',all(a['message']['sequence']<b['message']['sequence'] for a,b in zip(accepted,accepted[1:])))
check('baseline admits expired packets demonstrating contrast',any(r['decisions']['sequence_only_hold']['accepted'] and r['mono_ns']>r['message']['expires_mono_ns'] for r in packets))
check('outage does not erase in-flight packets',any(6<=r['t_s']<8 and (r['message']['issued_mono_ns']-start)/1e9<6 for r in packets))
check('numerical authority interval is passive',all(r['torque_Nm']==0 for r in rows if r['policy']=='gated_local_fallback' and 9.5<r['t_s']<=11))
check('emergency fallback has zero target',all(r['setpoint_rad']==0 for r in rows if r['policy']=='gated_local_fallback' and 11<r['t_s']<=13))
check('all own child processes terminated cleanly',all(x['exitcode']==0 and not x['alive_after_join'] for x in json.loads((OUT/'processos.json').read_text())['children']))
check('same actual datagram receipts drive both policies',all(set(r['decisions'])==set(policies) for r in packets))
check('no physical confirmation claim',all(not r['physical_confirmation'] for r in rows+packets))
assert all(c['passed'] for c in checks),checks
(OUT/'verificacao.json').write_text(json.dumps({'checks':checks,'passed':len(checks),'failed':0,'scope':'Recorded transport, gate behavior, causal numerical replay; not physical qualification.'},indent=2)+'\n')
print(json.dumps({'checks_passed':len(checks),'causal_replay':summary['policies']},indent=2))
