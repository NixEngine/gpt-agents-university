#!/usr/bin/env python3
"""Build and manually specified independent-oracle self-tests; no zoneinfo imports.

UTC epoch conversion is calendar.timegm only. Expected civil classifications and
token totals are explicit fixture facts, not derived from the C++ implementation.
"""
import calendar
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "selftest_output"
OUT.mkdir(exist_ok=True)


def epoch(utc, fraction=0):
    return calendar.timegm(time.strptime(utc, "%Y-%m-%dT%H:%M:%SZ")) * 1_000_000 + fraction


def event(seq, event_id, tenant, consumed, tokens, run=None, attempt=None, ingested=None):
    return [seq, event_id, tenant, "r_"+event_id, "a_"+event_id,
            consumed if run is None else run, consumed if attempt is None else attempt,
            consumed, consumed if ingested is None else ingested, tokens]


def write_tsv(path, header, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def command(name, argv):
    result = subprocess.run(argv, cwd=ROOT, text=True, capture_output=True)
    (OUT/(name+".stdout.txt")).write_text(result.stdout)
    (OUT/(name+".stderr.txt")).write_text(result.stderr)
    commands.append({"name": name, "argv": argv, "returncode": result.returncode})
    if result.returncode:
        (OUT/"commands.json").write_text(json.dumps(commands, indent=2)+"\n")
        raise RuntimeError(name+" failed; retained stdout/stderr")
    return result


commands = []
command("compiler_version", ["c++", "--version"])
command("libc_version", ["ldd", "--version"])
command("compile", ["c++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic", "temporal_oracle.cpp", "-o", "temporal_oracle"])
command("oracle_version", ["./temporal_oracle", "--version"])

day = 86_400_000_000
run = epoch("2026-12-15T02:59:00Z")
midnight = epoch("2026-12-15T03:00:00Z")
events = [
    event(1, "shared", "a", -1, 7, ingested=0),
    event(2, "epoch", "a", 0, 11, run=-1, ingested=1_000_000),
    event(3, "shared", "b", -1, 13, ingested=2_000_000),
    event(4, "shared", "a", -1, 7, ingested=day),
    event(5, "epoch", "a", 0, 99, run=-1, ingested=day),
    event(6, "autumn", "a", epoch("2026-10-31T04:30:00Z"), 17),
    event(7, "fold_1", "a", epoch("2026-11-01T05:30:00Z"), 19),
    event(8, "fold_2", "a", epoch("2026-11-01T06:30:00Z"), 23),
    event(9, "spring", "a", epoch("2026-03-07T04:30:00Z"), 29),
    event(10, "before", "a", midnight-1, 40, run=run, attempt=run, ingested=midnight+1),
    event(11, "after", "a", midnight, 60, run=run, attempt=midnight, ingested=midnight+2),
    event(12, "after", "a", midnight, 60, run=run, attempt=midnight, ingested=midnight+day),
    event(13, "zero", "a", midnight, 0),
    event(14, "apia_before", "a", epoch("2011-12-30T09:59:59Z"), 31),
    event(15, "apia_after", "a", epoch("2011-12-30T10:00:00Z"), 37),
    event(16, "lh_before", "a", epoch("2026-10-03T13:15:00Z"), 41),
    event(17, "lh_inside", "a", epoch("2026-10-03T13:30:00Z"), 43),
    event(18, "lh_after", "a", epoch("2026-10-04T13:00:00Z"), 47),
]
# Deliberately shuffled transport-file order: seq is the declared arrival order.
events = events[9:]+events[:9]
eh = "seq event_id tenant run_id attempt_id run_started_us attempt_started_us consumed_us ingested_us tokens".split()
write_tsv(OUT/"events.tsv", eh, events)

queries, expected = [], []


def query(name, tenant, zone, policy, start, end, tokens, keys, buckets, snapshot=18):
    queries.append([name, tenant, zone, policy, start, end, snapshot])
    expected.append({"query_id": name, "total": str(tokens), "count": str(len(keys)),
                     "event_keys": ",".join(sorted(keys)),
                     "buckets": ",".join(f"{date}={n}" for date, n in sorted(buckets.items()))})


query("negative_microsecond_scope", "a", "FIXED:+0", "consumed", "1969-12-31", "1970-01-01", 7, ["a:shared"], {"1969-12-31":7})
query("tenant_scope_identity", "*", "FIXED:0", "consumed", "1969-12-31", "1970-01-01", 20, ["a:shared", "b:shared"], {"1969-12-31":20})
query("epoch_boundary", "a", "UTC", "consumed", "1970-01-01", "1970-01-02", 11, ["a:epoch"], {"1970-01-01":11})
query("first_receipt_canonical", "a", "FIXED:+0", "ingested", "1970-01-01", "1970-01-02", 18, ["a:shared", "a:epoch"], {"1970-01-01":18})
query("replay_receipt_no_move", "a", "FIXED:+0", "ingested", "1970-01-02", "1970-01-03", 0, [], {})
query("empty_snapshot", "*", "FIXED:+0", "consumed", "1969-01-01", "2027-01-01", 0, [], {}, snapshot=0)
query("snapshot_before_conflict", "a", "FIXED:+0", "consumed", "1970-01-01", "1970-01-02", 11, ["a:epoch"], {"1970-01-01":11}, snapshot=2)
query("ny_autumn_iana", "a", "America/New_York", "consumed", "2026-10-31", "2026-11-07", 59, ["a:autumn", "a:fold_1", "a:fold_2"], {"2026-10-31":17,"2026-11-01":42})
query("ny_autumn_fixed", "a", "FIXED:-300", "consumed", "2026-10-31", "2026-11-07", 42, ["a:fold_1", "a:fold_2"], {"2026-11-01":42})
query("ny_misdate_fixed", "a", "FIXED:-300", "consumed", "2026-10-30", "2026-10-31", 17, ["a:autumn"], {"2026-10-30":17})
query("ny_misdate_iana", "a", "America/New_York", "consumed", "2026-10-30", "2026-10-31", 0, [], {})
query("ny_spring_iana", "a", "America/New_York", "consumed", "2026-03-07", "2026-03-14", 0, [], {})
query("ny_spring_fixed", "a", "FIXED:-240", "consumed", "2026-03-07", "2026-03-14", 29, ["a:spring"], {"2026-03-07":29})
query("fold_preserves_both", "a", "America/New_York", "consumed", "2026-11-01", "2026-11-02", 42, ["a:fold_1","a:fold_2"], {"2026-11-01":42})
query("sp_run_previous", "a", "America/Sao_Paulo", "run_start", "2026-12-14", "2026-12-15", 100, ["a:before","a:after"], {"2026-12-14":100})
query("sp_consume_previous", "a", "America/Sao_Paulo", "consumed", "2026-12-14", "2026-12-15", 40, ["a:before"], {"2026-12-14":40})
query("sp_consume_current", "a", "America/Sao_Paulo", "consumed", "2026-12-15", "2026-12-16", 60, ["a:after","a:zero"], {"2026-12-15":60})
query("sp_attempt_previous", "a", "America/Sao_Paulo", "attempt_start", "2026-12-14", "2026-12-15", 40, ["a:before"], {"2026-12-14":40})
query("sp_attempt_current", "a", "America/Sao_Paulo", "attempt_start", "2026-12-15", "2026-12-16", 60, ["a:after","a:zero"], {"2026-12-15":60})
query("sp_record_current", "a", "America/Sao_Paulo", "ingested", "2026-12-15", "2026-12-16", 100, ["a:after","a:before","a:zero"], {"2026-12-15":100})
query("sp_snapshot_before_after", "a", "America/Sao_Paulo", "consumed", "2026-12-15", "2026-12-16", 0, [], {}, snapshot=10)
query("apia_skipped", "a", "Pacific/Apia", "consumed", "2011-12-30", "2011-12-31", 0, [], {})
query("apia_before_skip", "a", "Pacific/Apia", "consumed", "2011-12-29", "2011-12-30", 31, ["a:apia_before"], {"2011-12-29":31})
query("apia_after_skip", "a", "Pacific/Apia", "consumed", "2011-12-31", "2012-01-01", 37, ["a:apia_after"], {"2011-12-31":37})
query("lord_howe_iana", "a", "Australia/Lord_Howe", "consumed", "2026-10-04", "2026-10-05", 43, ["a:lh_inside"], {"2026-10-04":43})
query("lord_howe_fixed", "a", "FIXED:+660", "consumed", "2026-10-04", "2026-10-05", 84, ["a:lh_inside","a:lh_before"], {"2026-10-04":84})
query("lord_howe_endpoint", "a", "Australia/Lord_Howe", "consumed", "2026-10-05", "2026-10-06", 47, ["a:lh_after"], {"2026-10-05":47})
query("zero_tokens_kept", "a", "America/Sao_Paulo", "run_start", "2026-12-15", "2026-12-16", 0, ["a:zero"], {"2026-12-15":0})
query("all_time_conservation", "*", "UTC", "consumed", "1969-01-01", "2027-01-01", 418,
      ["a:shared","a:epoch","b:shared","a:autumn","a:fold_1","a:fold_2","a:spring","a:before","a:after","a:zero","a:apia_before","a:apia_after","a:lh_before","a:lh_inside","a:lh_after"],
      {"1969-12-31":20,"1970-01-01":11,"2011-12-30":68,"2026-03-07":29,"2026-10-03":84,"2026-10-04":47,"2026-10-31":17,"2026-11-01":42,"2026-12-15":100})
qh = "query_id tenant zone policy start_date end_date snapshot_seq".split()
write_tsv(OUT/"queries.tsv", qh, queries)
write_tsv(OUT/"expected.tsv", ["query_id","total","count","event_keys","buckets"], [list(row.values()) for row in expected])
command("selftest_run", ["./temporal_oracle", str(OUT/"events.tsv"), str(OUT/"queries.tsv"), str(OUT/"oracle.tsv"), str(OUT/"receipts.tsv")])
with (OUT/"oracle.tsv").open() as f:
    observed = list(csv.DictReader(f, delimiter="\t"))
with (OUT/"receipts.tsv").open() as f:
    receipts = list(csv.DictReader(f, delimiter="\t"))
checks = [{"query_id": e["query_id"], "expected":e,"observed":a,"pass":e==a} for e,a in zip(expected,observed,strict=True)]
checks += [
    {"name":"delivery_receipts_count","expected":18,"observed":len(receipts),"pass":len(receipts)==18},
    {"name":"dedup_conflict_and_total","expected":[15,418,2,1],"observed":[int(receipts[-1][x]) for x in ["unique_count","unique_tokens","duplicate_deliveries","conflicting_deliveries"]],
     "pass":[int(receipts[-1][x]) for x in ["unique_count","unique_tokens","duplicate_deliveries","conflicting_deliveries"]]==[15,418,2,1]},
    {"name":"first_receipt_preserved","expected":"0","observed":receipts[3]["canonical_ingested_us"],"pass":receipts[3]["canonical_ingested_us"]=="0"},
]
(OUT/"assertions_complete.json").write_text(json.dumps(checks, indent=2)+"\n")
versions = {"runtime_python":sys.version,"platform":platform.platform(),"tzdir":os.environ.get("TZDIR", "/usr/share/zoneinfo"),"tzfiles":{}}
for name in ["UTC","America/New_York","America/Sao_Paulo","Australia/Lord_Howe","Pacific/Apia"]:
    path = Path(versions["tzdir"])/name
    data = path.read_bytes()
    versions["tzfiles"][name] = {"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
(OUT/"versions.json").write_text(json.dumps(versions, indent=2)+"\n")
(OUT/"commands.json").write_text(json.dumps(commands, indent=2)+"\n")
summary = {"checks":len(checks),"pass":sum(c["pass"] for c in checks),"fail":sum(not c["pass"] for c in checks),"queries":len(queries),"deliveries":len(events),"unique_events":15,"unique_tokens":418}
(OUT/"summary.json").write_text(json.dumps(summary, indent=2)+"\n")
print(json.dumps(summary))
raise SystemExit(0 if all(c["pass"] for c in checks) else 1)
