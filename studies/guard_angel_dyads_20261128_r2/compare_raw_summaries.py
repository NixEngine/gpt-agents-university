#!/usr/bin/env python3
"""Compare two public raw CSV recordings with archived file-level summaries."""
import csv, json, hashlib, argparse
from pathlib import Path
import numpy as np
parser=argparse.ArgumentParser()
parser.add_argument("--raw-dir",type=Path,required=True)
parser.add_argument("--metrics-csv",type=Path,required=True)
parser.add_argument("--output",type=Path,default=Path("RAW_TO_ARCHIVED_COMPARISON.json"))
args=parser.parse_args()
table=list(csv.DictReader(args.metrics_csv.open()))
out=[]
for participant in ["01","02"]:
    p=args.raw_dir/f"Dyads_Recording01_Dyad01_P{participant}_Task01.csv"
    numeric=[]; headers=0; other=[]
    with p.open(encoding="utf-8-sig",newline="") as h:
        for lineno,row in enumerate(csv.reader(h),1):
            if row and row[0].strip()=="Time": headers+=1;continue
            if not row or all(not s.strip() for s in row):continue
            try: vals=[float(x) for x in row]
            except ValueError:other.append(lineno);continue
            if len(vals)!=5:other.append(lineno);continue
            numeric.append(vals)
    a=np.array(numeric)
    target=next(r for r in table if r["rec"]=="01" and r["dyad"]=="01" and r["participant"]==participant and r["task"]=="01")
    comp=[]
    for j,ch in enumerate(["A2","A1","C4","C3"],1):
        for stat,fun in [("mean",np.mean),("std",np.std),("median",np.median)]:
            actual=float(fun(a[:,j]));saved=float(target[f"{ch}_{stat}"])
            comp.append({"channel":ch,"statistic":stat,"raw_recalculated":actual,"archived":saved,"abs_difference":abs(actual-saved),"within_1e_8_absolute":bool(abs(actual-saved)<=1e-8)})
    dt=np.diff(a[:,0])
    out.append({"participant":participant,"source_member_name":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
        "numeric_rows":len(a),"header_rows":headers,"unparsed_row_numbers":other,
        "matches_archived_sample_count":len(a)==int(target["n_samples"]),
        "timestamp_nonpositive_steps":int((dt<=0).sum()),"timestamp_min_step_s":float(dt.min()),
        "timestamp_median_step_s":float(np.median(dt)),"timestamp_span_s":float(a[-1,0]-a[0,0]),
        "summary_comparisons":comp})
res={"scope":"Two raw public recordings; no filtering, phase estimation, dyad alignment or clinical inference.",
     "all_24_summaries_match_to_1e_8_absolute":all(x["within_1e_8_absolute"] for r in out for x in r["summary_comparisons"]),
     "recordings":out}
args.output.write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(res,ensure_ascii=False,indent=2))

