#!/usr/bin/env python3
"""Audit supplied derivative tables; does not recompute EEG connectivity from raw signals."""
import csv, json, math, hashlib
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
ROOT=Path(__file__).resolve().parent
def rows(name):
    return list(csv.DictReader((ROOT/name).open(encoding="utf-8-sig")))
def counts(records, keys):
    c=Counter(tuple(r[k] for k in keys) for r in records)
    return [{"group":dict(zip(keys,k)),"n":v} for k,v in sorted(c.items())]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
f=rows("DACM_EEG_real_FileMetrics_128.csv")
p=rows("DACM_EEG_real_PairMetrics_Tasks03_04.csv")
c=rows("DACM_EEG_real_Coh60_Real_vs_Pseudo_short.csv")
e=rows("DACM_EEG_60Hz_wPLI_iCOH_ENVosc_60s.csv")
fkeys=[(r["rec"],r["dyad"],r["participant"],r["task"]) for r in f]
durerrors=[abs(float(r["n_samples"])/250-float(r["duration_s"])) for r in f]
groups=defaultdict(list)
for r in e: groups[(r["rec"],r["task"],r["variant"],r["pair_type"])].append(r)
summary=[]
for (rec,task,variant,pair_type),rr in sorted(groups.items()):
    summary.append({"rec":rec,"task":task,"variant":variant,"pair_type":pair_type,
        "n":len(rr),"wpli60_mean":mean(float(r["wpli60"]) for r in rr),
        "icoh60_mean":mean(float(r["icoh60"]) for r in rr)})
cohg=defaultdict(list)
for r in c: cohg[(r["pair_type"],r["modality"],r["task_name"])].append(r)
audit={
    "scope":"Structural audit and aggregate recalculation of derivative tables; raw EEG not accessed/reprocessed.",
    "file_metrics":{"rows":len(f),"unique_file_keys":len(set(fkeys)),
        "unique_recording_dyad":len(set((r["rec"],r["dyad"]) for r in f)),
        "unique_recording_dyad_participant":len(set((r["rec"],r["dyad"],r["participant"]) for r in f)),
        "groups":counts(f,["rec","task"]),"max_abs_duration_minus_n_over_250_s":max(durerrors),
        "total_sample_rows_across_recordings":sum(int(r["n_samples"]) for r in f),
        "numeric_nonfinite":[[i,k] for i,r in enumerate(f) for k,v in r.items()
            if k not in ("task_name","modality") and not math.isfinite(float(v))]},
    "task_pair_metrics":{"rows":len(p),"groups":counts(p,["rec","task"]),
        "missing_values_by_column":{k:sum(r[k]=='' for r in p) for k in p[0] if any(r[k]=='' for r in p)},
        "spike_enrichment_above_1e9":sum(float(r["spike_coinc_enrichment"])>1e9 for r in p if r["spike_coinc_enrichment"]!=''),
        "spike_p_min":min(float(r["spike_p"]) for r in p if r["spike_p"]!=''),
        "note":"Large enrichment values need original denominator/surrogate code; not effect evidence by themselves."},
    "coh60":{"rows":len(c),"identical_full_row_duplicates":len(c)-len(set(tuple(r.items()) for r in c)),
        "groups":[{"pair_type":k[0],"modality":k[1],"task":k[2],"n":len(v),
        "mean":mean(float(r["coh_60"]) for r in v)} for k,v in sorted(cohg.items())],
        "note":"Pseudo row identifiers do not retain both donor identities or a random seed."},
    "environment_control":{"rows":len(e),"group_means":summary,
        "all_wpli_in_0_1":all(0<=float(r["wpli60"])<=1 for r in e),
        "all_icoh_abs_le_1":all(abs(float(r["icoh60"]))<=1 for r in e)},
    "input_sha256":{x.name:sha(x) for x in [ROOT/n for n in ("DACM_EEG_real_FileMetrics_128.csv","DACM_EEG_real_PairMetrics_Tasks03_04.csv","DACM_EEG_real_Coh60_Real_vs_Pseudo_short.csv","DACM_EEG_60Hz_wPLI_iCOH_ENVosc_60s.csv")]}
}
(ROOT/"DYADS_TABLE_AUDIT.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
with (ROOT/"ENVOSC_RECALCULATED_MEANS.csv").open("w",newline="",encoding="utf-8") as h:
    w=csv.DictWriter(h,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
print(json.dumps(audit,ensure_ascii=False,indent=2))

