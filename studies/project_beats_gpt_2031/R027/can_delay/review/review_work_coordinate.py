#!/usr/bin/env python3
"""Independent audit by FIFO workload labels; does not import producer."""
from fractions import Fraction as F
from pathlib import Path
import csv, hashlib, json

ROOT=Path(__file__).resolve().parent
PRODUCER=ROOT.parent
U=F(7117,10000)
LIMIT=F(801,500)
PAUSES={'no_pause':F(0),'reported_bus_off':F(176,125),'pause_2ms':F(2)}

def completion(work,pause):
    # Work label z has arrived at z/U. After one pause, serving z requires
    # P+z in the same time units. It cannot finish before either time.
    # Label zero is already complete at the initially empty origin.
    return F(0) if work==0 else max(work/U,pause+work)

def pending_by_phase(time,pause):
    if time<=pause:
        return U*time
    clearance=pause/(1-U)
    if time<clearance:
        return U*pause-(1-U)*(time-pause)
    return F(0)

def rational(x):
    return str(x)

def main():
    rows=list(csv.DictReader((PRODUCER/'fluid_trace_complete.csv').open()))
    summaries=json.loads((PRODUCER/'RESULTS.json').read_text())
    receipts=[];checks=[]
    counts={name:0 for name in PAUSES}
    times={name:set() for name in PAUSES}
    for i,row in enumerate(rows):
        name=row['case'];P=PAUSES[name];t=F(row['time_ms'])
        counts[name]+=1;times[name].add(t)
        work=U*t
        pending=pending_by_phase(t,P)
        exit_time=completion(work,P)
        delay=exit_time-t
        expected={'pause_ms':P,'arrival_work_ms':work,'departed_work_ms':work-pending,'backlog_work_ms':pending,'virtual_delay_ms':delay,'deadline_ms':LIMIT}
        errors=[k for k,v in expected.items() if F(row[k])!=v]
        late=delay>LIMIT
        if (row['late_strict']=='True')!=late:
            errors.append('late_strict')
        receipts.append({'row':i,'case':name,'arrival_time_ms':rational(t),'work_label_service_ms':rational(work),'completion_ms':rational(exit_time),'delay_ms':rational(delay),'backlog_service_ms':rational(pending),'passed':not errors,'errors':errors})
    checks.append({'name':'all_2412_rows_reconstructed_by_work_label_and_busy_period','passed':len(rows)==2412 and all(r['passed'] for r in receipts),'rows_by_case':counts})
    summarychecks=[]
    for case in summaries['cases']:
        name=case['case'];P=PAUSES[name]
        cutoff=max(F(0),(P-LIMIT)/(1-U))
        numeric={'pause_ms':P,'arrival_load':U,'max_backlog_work_ms':U*P,'virtual_delay_supremum_ms':P,'backlog_clears_at_ms':P/(1-U)}
        ok=all(F(case[k]['rational'])==v for k,v in numeric.items())
        ok &= case['within_declared_deadline']==(P<=LIMIT)
        interval=case['late_arrival_interval']
        if cutoff>0:
            ok &= F(interval['lower_ms'])==0 and F(interval['upper_ms'])==cutoff and interval['lower_inclusive'] is False and interval['upper_inclusive'] is False
        else:
            ok &= interval is None
        summarychecks.append({'case':name,'passed':bool(ok)})
    checks.append({'name':'all_three_summary_values_and_open_intervals','passed':all(x['passed'] for x in summarychecks),'cases':summarychecks})
    boundarychecks=[]
    for name,P in PAUSES.items():
        cutoff=max(F(0),(P-LIMIT)/(1-U))
        required={F(0),P,P/(1-U),F(1,1000000),cutoff}
        if cutoff>0:
            required|={cutoff-F(1,1000000),cutoff+F(1,1000000)}
        ok=required.issubset(times[name])
        ok &= completion(F(0),P)==0
        if cutoff>0:
            ok &= completion(U*cutoff,P)-cutoff==LIMIT
            ok &= completion(U*(cutoff-F(1,1000000)),P)-(cutoff-F(1,1000000))>LIMIT
            ok &= completion(U*(cutoff+F(1,1000000)),P)-(cutoff+F(1,1000000))<LIMIT
        boundarychecks.append({'case':name,'passed':bool(ok),'required_times':sorted(map(str,required))})
    checks.append({'name':'exact_origin_pause_clearance_and_deadline_boundaries_retained','passed':all(x['passed'] for x in boundarychecks),'cases':boundarychecks})
    checks.append({'name':'producer_check_and_row_accounting_consistent','passed':summaries['trace_rows']==len(rows) and summaries['checks_passed']==summaries['checks_total']==16 and len(summaries['checks'])==16 and all(c['passed'] for c in summaries['checks'])})
    with (ROOT/'row_receipts.jsonl').open('w') as f:
        for receipt in receipts:
            f.write(json.dumps(receipt,ensure_ascii=False)+'\n')
    inputs={n:hashlib.sha256((PRODUCER/n).read_bytes()).hexdigest() for n in ('reproduce_fluid_delay.py','fluid_trace_complete.csv','RESULTS.json')}
    result={'kind':'independent_audit_without_producer_import','date_local':'2026-12-13','timezone':'America/Sao_Paulo','inputs_sha256':inputs,'checks':checks,'checks_passed':sum(x['passed'] for x in checks),'checks_total':len(checks),'numerical_findings':[],'editorial_finding':'Maximum versus non-attained supremum wording; original sentence preserved separately; code correct.','proof':'For work z>0 completion=max(z/U,P+z). With z=Ut this gives delay=max(0,P-(1-U)t). At z=0 completion=0. For P>0 the right limit and supremum are P, not attained; strict late interval is 0<t<(P-D)/(1-U) if P>D.','physical_model_validated':False}
    (ROOT/'AUDIT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'checks_passed':result['checks_passed'],'checks_total':len(checks),'rows':len(receipts),'counts':counts,'inputs_sha256':inputs},ensure_ascii=False,indent=2))
    if not all(x['passed'] for x in checks):
        raise SystemExit(1)

if __name__=='__main__':
    main()
