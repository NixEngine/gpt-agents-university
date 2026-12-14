"""R027: exact finite reconstruction of the public Prumo R25 CAN erratum.

Normalized service is 1 work-ms / ms after one pause; arrivals U=0.7117.
No CAN frames, arbitration, propagation, scheduler or hardware are simulated.
"""
from fractions import Fraction as F
from pathlib import Path
import csv, json, hashlib

ROOT = Path(__file__).resolve().parent
U, DEADLINE = F(7117, 10000), F(801, 500)
PAUSES = {"no_pause": F(0), "reported_bus_off": F(176, 125), "pause_2ms": F(2)}

def arrival(t):
    return U*t

def departure(t, pause):
    return min(arrival(t), max(F(0), t-pause))

def virtual_delay(t, pause):
    # At t=0, A=D=0 so the definition's infimum is zero. For an
    # infinitesimal arrival just after zero, the right limit is pause.
    return F(0) if t == 0 else max(F(0), pause-(1-U)*t)

def pack(x):
    return {"rational": str(x), "decimal": float(x)}

def main():
    rows, checks, summaries = [], [], []
    def check(name, ok, detail):
        checks.append({"name": name, "passed": bool(ok), "detail": detail})
    for name, pause in PAUSES.items():
        clear = pause/(1-U)
        cutoff = max(F(0), (pause-DEADLINE)/(1-U))
        times = {F(k,100) for k in range(801)} | {F(1,1000000), pause, clear, cutoff}
        if cutoff > 0:
            times |= {cutoff-F(1,1000000),cutoff+F(1,1000000)}
        for t in sorted(times):
            a, d, w = arrival(t), departure(t,pause), virtual_delay(t,pause)
            rows.append({"case":name,"pause_ms":str(pause),"time_ms":str(t),
                         "time_ms_decimal":float(t),"arrival_work_ms":str(a),
                         "departed_work_ms":str(d),"backlog_work_ms":str(a-d),
                         "virtual_delay_ms":str(w),"virtual_delay_ms_decimal":float(w),
                         "deadline_ms":str(DEADLINE),"late_strict":w>DEADLINE})
        # Definition-level cross-check: the computed time reaches the same
        # cumulative workload and every sufficiently earlier time does not.
        relevant=[r for r in rows if r['case']==name]
        inverse_ok=True
        for row in relevant:
            t=F(row['time_ms']);w=F(row['virtual_delay_ms'])
            inverse_ok &= departure(t+w,pause)>=arrival(t)
            if w>0:
                eps=min(w/2,F(1,10**9))
                inverse_ok &= departure(t+w-eps,pause)<arrival(t)
        check(name+": inverse cumulative definition",inverse_ok,"Every exported time, including exact boundaries")
        check(name+": max backlog",max(F(r['backlog_work_ms']) for r in relevant)==U*pause,"Grid includes the analytic maximum at pause end")
        check(name+": clears exactly",arrival(clear)==departure(clear,pause),"Exact rational clearing boundary")
        check(name+": arrival window",all((F(r['time_ms'])>0 and F(r['time_ms'])<cutoff)==r['late_strict'] for r in relevant),"Deadline inclusive; late means strictly greater")
        summaries.append({"case":name,"pause_ms":pack(pause),"arrival_load":pack(U),
                          "max_backlog_work_ms":pack(U*pause),"virtual_delay_supremum_ms":pack(pause),
                          "backlog_clears_at_ms":pack(clear),"late_arrival_interval":
                          {"lower_ms":"0","lower_inclusive":False,"upper_ms":str(cutoff),"upper_inclusive":False} if cutoff>0 else None,
                          "within_declared_deadline":pause<=DEADLINE})
    check("erratum backlog value",U*F(2)==F(7117,5000),"1.4234 work-ms")
    check("erratum strict late window",(F(2)-DEADLINE)/(1-U)==F(3980,2883),"0 < t < 3980/2883 ms")
    check("backlog max is not delay supremum",U*F(2)<DEADLINE<F(2),"Backlog/service would pass, actual delay supremum fails")
    check("empty-origin convention",virtual_delay(F(0),F(2))==0 and virtual_delay(F(1,10**9),F(2))>DEADLINE,"Zero cumulative input at origin; right limit is 2 ms")
    with (ROOT/'fluid_trace_complete.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    result={"model":"continuous fluid FIFO, one service pause, initially empty",
            "origin_convention":"d(0)=0 by zero cumulative workload; right-hand limit and supremum equal pause",
            "units":"time in ms; workload in service-ms normalized to unit service rate",
            "deadline_inclusive":True,"trace_rows":len(rows),"cases":summaries,
            "checks":checks,"checks_passed":sum(x['passed'] for x in checks),"checks_total":len(checks),
            "physical_measurements":False,"packet_model":False,"protection_path_validated":False}
    (ROOT/'RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    files=[p for p in ROOT.iterdir() if p.is_file() and p.name!='MANIFEST.json']
    (ROOT/'MANIFEST.json').write_text(json.dumps({"files":[{"name":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"bytes":p.stat().st_size} for p in sorted(files)]},indent=2)+'\n')
    print(json.dumps({"rows":len(rows),"checks_passed":result['checks_passed'],"checks_total":len(checks),"cases":summaries},ensure_ascii=False))
    if not all(c['passed'] for c in checks):raise SystemExit(1)

if __name__=='__main__':main()
