#!/usr/bin/env python3
"""R010 real, bounded localhost UDP transport; no online physical-plant simulation."""
import argparse
import base64
import collections
import heapq
import json
import multiprocessing as mp
from pathlib import Path
import platform
import resource
import select
import socket
import time
import uuid
from politica import CFG, NS, NAMES, Policy, context_at, contract_reasons, message, phase

HERE = Path(__file__).resolve().parent


class Log:
    def __init__(self, path):
        self.handle = path.open("x",encoding="utf-8")
        self.number = 0
    def put(self,event,**values):
        self.number += 1
        self.handle.write(json.dumps({"event":event,"record":self.number,**values},
                                    separators=(",",":"),allow_nan=False)+"\n")
    def close(self): self.handle.close()


def setup_child(own, sockets):
    for other in sockets:
        if other is not own: other.close()
    resource.setrlimit(resource.RLIMIT_CPU,(5,6))
    own.setblocking(False)


def emitter(sock, sockets, proxy_addr, epoch, session, output):
    setup_child(sock,sockets)
    log, cpu = Log(output/"emitter.jsonl"),time.process_time()
    try:
        for seq in range(CFG["duration_s"]*CFG["send_hz"]):
            due = epoch + seq*NS//CFG["send_hz"]
            wait = (due-time.monotonic_ns())/NS
            if wait > 0: time.sleep(wait)
            issued = time.monotonic_ns()
            m = message(seq,issued,session,epoch,sock.getsockname()[1])
            if seq == 715: m["clock_domain"] = "unrelated_clock_domain"
            raw = json.dumps(m,separators=(",",":")).encode()
            sock.sendto(raw,proxy_addr)
            log.put("sent",mono_ns=issued,due_ns=due,phase=phase(issued-epoch),
                    message=m,raw_base64=base64.b64encode(raw).decode())
            while True:
                try: data,_ = sock.recvfrom(65535)
                except BlockingIOError: break
                log.put("ack_received",mono_ns=time.monotonic_ns(),ack=json.loads(data),
                        raw_base64=base64.b64encode(data).decode())
        end = epoch + round((CFG["duration_s"]+CFG["drain_s"])*NS)
        while time.monotonic_ns() < end:
            ready,_,_ = select.select([sock],[],[],.005)
            if ready:
                data,_ = sock.recvfrom(65535)
                log.put("ack_received",mono_ns=time.monotonic_ns(),ack=json.loads(data),
                        raw_base64=base64.b64encode(data).decode())
        log.put("finished",cpu_time_s=time.process_time()-cpu)
    finally:
        log.close(); sock.close()


def proxy(sock,sockets,receiver_addr,epoch,output):
    setup_child(sock,sockets)
    log,cpu,pending,serial = Log(output/"proxy.jsonl"),time.process_time(),[],0
    deadline = epoch + round((CFG["duration_s"]+CFG["drain_s"])*NS)
    try:
        while time.monotonic_ns() < deadline:
            ready,_,_ = select.select([sock],[],[],.001)
            if ready:
                raw,_ = sock.recvfrom(65535)
                arrived = time.monotonic_ns(); m=json.loads(raw)
                which, seq = phase(m["issued_mono_ns"]-epoch),m["sequence"]
                log.put("ingress",mono_ns=arrived,sequence=seq,phase=which,
                        raw_base64=base64.b64encode(raw).decode())
                if which == "outage":
                    log.put("drop_injected",mono_ns=arrived,sequence=seq,reason="outage_at_emission")
                    continue
                delay = CFG["delay_ns"] if which=="delay_180ms" else (CFG["reorder_delay_ns"] if which=="reorder_duplicate" and seq%3==0 else 0)
                serial+=1
                heapq.heappush(pending,(arrived+delay,serial,raw,seq,delay,False))
                if which=="reorder_duplicate" and seq%5==0:
                    serial+=1
                    heapq.heappush(pending,(arrived+delay+CFG["duplicate_delay_ns"],serial,raw,seq,delay+CFG["duplicate_delay_ns"],True))
            now = time.monotonic_ns()
            while pending and pending[0][0] <= now:
                due,_,raw,seq,delay,duplicate = heapq.heappop(pending)
                sock.sendto(raw,receiver_addr)
                log.put("forwarded",mono_ns=time.monotonic_ns(),due_ns=due,sequence=seq,
                        injected_delay_ns=delay,duplicate=duplicate)
        log.put("finished",cpu_time_s=time.process_time()-cpu,pending_not_forwarded=len(pending))
    finally:
        log.close();sock.close()


def receiver(sock,sockets,epoch,session,output):
    setup_child(sock,sockets)
    log,cpu = Log(output/"receiver.jsonl"),time.process_time()
    policies = {n:Policy(n,session,epoch) for n in NAMES}
    deadline = epoch + round((CFG["duration_s"]+CFG["drain_s"])*NS)
    try:
        while time.monotonic_ns()<deadline:
            ready,_,_ = select.select([sock],[],[],.001)
            if not ready: continue
            while True:
                try: raw,_ = sock.recvfrom(65535)
                except BlockingIOError: break
                arrived = time.monotonic_ns(); m=json.loads(raw)
                decisions={name:p.admit(m,arrived) for name,p in policies.items()}
                log.put("received_and_evaluated",mono_ns=arrived,elapsed_ns=arrived-epoch,
                        phase=phase(arrived-epoch),message=m,raw_base64=base64.b64encode(raw).decode(),
                        observed_age_ns=arrived-m["issued_mono_ns"],conditions=context_at(arrived,epoch),
                        semantic_violations=contract_reasons(m,arrived,session,epoch),decisions=decisions,
                        physical_confirmation=False,plant_executed_online=False,model_inference_executed=False)
                ack={"sequence":m["sequence"],"received_mono_ns":arrived,
                     "decisions":{n:{"accepted":d["accepted"],"reasons":d["reasons"]} for n,d in decisions.items()},
                     "ack_means":"application_receipt_and_admission_only", "physical_confirmation":False}
                sock.sendto(json.dumps(ack,separators=(",",":")).encode(),("127.0.0.1",m["ack_port"]))
        log.put("finished",cpu_time_s=time.process_time()-cpu)
    finally:
        log.close();sock.close()


def read_jsonl(path): return [json.loads(line) for line in path.read_text().splitlines()]


def transport_summary(output):
    rx=[r for r in read_jsonl(output/"receiver.jsonl") if r["event"]=="received_and_evaluated"]
    sent=[r for r in read_jsonl(output/"emitter.jsonl") if r["event"]=="sent"]
    acks=[r for r in read_jsonl(output/"emitter.jsonl") if r["event"]=="ack_received"]
    proxy_rows=read_jsonl(output/"proxy.jsonl")
    forwarded=[r for r in proxy_rows if r["event"]=="forwarded"]
    summary={"transport":"real UDP between three own localhost processes", "only_one_real_udp_execution":True,
             "plant_executed_online":False,"X9_measured":False,"physical_Ethernet_measured":False,
             "model_inference_executed":False,"faults_are_synthetic":True,
             "sent":len(sent),"received_including_duplicates":len(rx),
             "deliberate_drops":sum(r["event"]=="drop_injected" for r in proxy_rows),
             "duplicate_forwards":sum(r["duplicate"] for r in forwarded),"policies":{},
             "forwarded_receipts_reconciled":collections.Counter(r["sequence"] for r in forwarded)==collections.Counter(r["message"]["sequence"] for r in rx),
             "receipts_acks_reconciled":collections.Counter((r["message"]["sequence"],r["mono_ns"]) for r in rx)==collections.Counter((r["ack"]["sequence"],r["ack"]["received_mono_ns"]) for r in acks)}
    for n in NAMES:
        accepted=[r for r in rx if r["decisions"][n]["accepted"]]
        summary["policies"][n]={"admitted_messages":len(accepted),"rejected_messages":len(rx)-len(accepted),
            "admitted_with_semantic_violation":sum(bool(r["semantic_violations"]) for r in accepted),
            "rejection_reasons":dict(collections.Counter(reason for r in rx for reason in r["decisions"][n]["reasons"]))}
    (output/"resumo_transporte.json").write_text(json.dumps(summary,indent=2)+"\n")
    return summary


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=HERE/"execucao_01")
    args=parser.parse_args(); output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    sockets,children=[],[]
    try:
        for _ in range(3):
            sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sock.bind(("127.0.0.1",0));sockets.append(sock)
        rx,pr,tx=sockets
        session=uuid.uuid4().hex; epoch=time.monotonic_ns()+round(CFG["startup_s"]*NS)
        config={"experiment":CFG,"session":session,"epoch_ns":epoch,
                "python":platform.python_version(),"platform":platform.platform(),
                "clock":vars(time.get_clock_info("monotonic")),"machine":"executor_not_X9",
                "policy_names":list(NAMES),"socket_addresses":[s.getsockname() for s in sockets]}
        (output/"configuracao.json").write_text(json.dumps(config,indent=2)+"\n")
        context=mp.get_context("fork")
        children=[context.Process(name="r010_receiver",target=receiver,args=(rx,sockets,epoch,session,output)),
                  context.Process(name="r010_proxy",target=proxy,args=(pr,sockets,rx.getsockname(),epoch,output)),
                  context.Process(name="r010_emitter",target=emitter,args=(tx,sockets,pr.getsockname(),epoch,session,output))]
        for child in children: child.start()
        for sock in sockets: sock.close()
        wall_deadline=time.monotonic()+CFG["duration_s"]+4
        for child in children: child.join(max(0,wall_deadline-time.monotonic()))
        if any(c.is_alive() or c.exitcode!=0 for c in children):
            raise RuntimeError({c.name:c.exitcode for c in children})
        processes={"children":[{"name":c.name,"exitcode":c.exitcode,"alive_after_join":c.is_alive()} for c in children],
                   "all_own_processes_closed":True,"cpu_limit_per_child_s":[5,6]}
        (output/"processos.json").write_text(json.dumps(processes,indent=2)+"\n")
        print(json.dumps(transport_summary(output),indent=2))
    finally:
        for sock in sockets: sock.close()
        for child in children:
            if child.is_alive():
                child.terminate();child.join(1)
                if child.is_alive():child.kill();child.join(1)


if __name__=="__main__": main()
