#!/usr/bin/env python3
"""Judge saved adapter outputs against independent raw-byte reconstruction.

This script never imports adapter.py, its helpers or its validator.
"""
import argparse
import collections
import datetime
import hashlib
import json
from pathlib import Path


def digest(data):return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",", ":"),allow_nan=False).encode()


def read_json(path):return json.loads(path.read_bytes())


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--review-root",type=Path,required=True)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--run",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():raise SystemExit("Refusing to overwrite")
    expected=read_json(args.review_root/"PRE_REGISTRO_REVISAO_R039.json")["expected"]
    baseline=args.run/"BASELINE/projection"
    tests=[]
    refs_checked=0
    source_blobs={p.relative_to(args.source).as_posix():p.read_bytes()
                  for p in args.source.rglob("*") if p.is_file()}

    def check(name,condition,detail=None):
        tests.append({"name":name,"matched":bool(condition),"detail":detail})

    def verify_ref(ref):
        nonlocal refs_checked
        refs_checked += 1
        if type(ref) is not dict or ref.get("source_path") not in source_blobs:return False
        raw=source_blobs[ref["source_path"]]
        if digest(raw)!=ref.get("source_sha256"):return False
        start,count=ref.get("byte_offset"),ref.get("byte_length")
        if type(start) is not int or type(count) is not int or not 0<=start<=start+count<=len(raw):return False
        part=raw[start:start+count]
        if "record_sha256" in ref and digest(part)!=ref["record_sha256"]:return False
        if "line" in ref:
            lines=raw.splitlines(keepends=True)
            number=ref["line"]
            if type(number) is not int or not 1<=number<=len(lines):return False
            if start!=sum(map(len,lines[:number-1])) or part!=lines[number-1]:return False
        if ref.get("raw_seq") is not None:
            parsed=json.loads(part)
            if type(ref["raw_seq"]) is not int or parsed.get("seq")!=ref["raw_seq"]:return False
        return True

    inventory=[{"path":path,"bytes":len(data),"sha256":digest(data)}
               for path,data in sorted(source_blobs.items())]
    source_inventory=read_json(args.review_root/"SOURCE_INVENTORY_INDEPENDENT.json")
    check("original_source_not_changed",inventory==source_inventory["files"])
    check("adapter_inventory_complete",read_json(baseline/"INVENTORY.json")["files"]==inventory)
    record_total=0
    projected_total=0
    for cid,wanted in expected.items():
        root=baseline/cid
        result=read_json(root/"RESULT.json")
        candidate=result["candidate_contract"]
        events=candidate["events"]
        projected_total += len(events)
        val=result["validation"]
        final=val["final"]
        obs=[json.loads(line) for line in source_blobs[cid+"/observer.jsonl"].splitlines()]
        config=json.loads(source_blobs["CONFIG.json"])
        payload=source_blobs[cid+"/intended.bin"]
        check(cid+"_event_sequence",[e["kind"] for e in events]==wanted["event_kinds"])
        check(cid+"_envelope_source_bytes",candidate["payload_hex"]==payload.hex() and
              candidate["payload_sha256"]==digest(payload) and candidate["attempt_id"]==config["run_id"]+":"+cid and
              candidate["max_write_calls"]==8 and candidate["max_retries"]==(1 if cid=="C01" else 0))
        check(cid+"_accepted_prefix_judgment",val["accepted"] is True and val["accepted_events"]==len(events) and
              final["accepted_prefix_bytes"]==wanted["cursor"] and
              all(final[k]==wanted[k] for k in ("calls","retries_consumed","direct_ack_count_unique","direct_ack_coverage_bytes","terminal_write")))
        check(cid+"_absence_preserved",final["physical_consumed_bytes"] is None and
              result["physical_consumed_bytes"] is None and final["child_exit"] is None and
              final["inferred_coverage_bytes"]==final["retrospective_coverage_bytes"]==0 and
              result["cleanup_evidence"]["emitted_as_child_exit"] is False)
        check(cid+"_completion_independent",result["capture_completeness"]["script_steps_completed_reported"] is wanted["script_completed"] and
              result["capture_completeness"]["whole_capture_certified_by_contract"] is False and
              result["capture_completeness"]["status"]==("completed_capture_projection" if wanted["script_completed"] else "interrupted_capture_projection"))
        check(cid+"_event_ref_count",len(result["provenance"])==len(events))
        read_cursor=0
        observed_ack_by_read={e["data"]["message"]["read_id"]:e for e in obs
                              if e["kind"]=="ack_observed" and e["data"]["message"]["kind"]=="ACK"}
        for i,event in enumerate(events):
            p=result["provenance"][i]
            check(cid+"_provenance_"+str(i),p["candidate_index"]==i and
                  p["candidate_kind"]==event["kind"] and p["candidate_event_sha256"]==digest(canonical(event)) and
                  p["rule_version"]=="R039.capture-map.v1" and len(p["source_refs"])>0 and
                  all(verify_ref(r) for r in p["source_refs"]))
            source_events=[json.loads(source_blobs[r["source_path"]][r["byte_offset"]:r["byte_offset"]+r["byte_length"]])
                           for r in p["source_refs"] if r.get("raw_seq") is not None and r["source_path"]==cid+"/observer.jsonl"]
            if event["kind"]=="write":
                intents=[e for e in source_events if e["kind"]=="write_intent"]
                outcomes=[e for e in source_events if e["kind"]=="write_result"]
                ok=len(intents)==len(outcomes)==1
                if ok:
                    raw=outcomes[0]["data"]
                    wid=event["call_id"]
                    offered=source_blobs[cid+"/writes/"+wid+".requested.bin"]
                    accepted=source_blobs[cid+"/writes/"+wid+".accepted.bin"]
                    ok=(event["call_id"]==raw["write_id"] and all(event[k]==raw[k] for k in ("offset","requested","status","returned","errno")) and
                        event["offered_hex"]==offered.hex() and event["accepted_hex"]==accepted.hex())
                    if raw["status"]!="progress":ok=ok and event["returned"] is None and event["accepted_hex"]==""
            elif event["kind"]=="read_command":
                intents=[e for e in source_events if e["kind"]=="command_intent"]
                outcomes=[e for e in source_events if e["kind"]=="command_result"]
                ok=len(intents)==len(outcomes)==1
                if ok:
                    command=intents[0]["data"]["command"]
                    ok=(event["read_id"]==command["id"] and command["op"]=="READ" and
                       event["count"]==command["bytes"] and event["start"]==read_cursor and event["ack_expected"] is True)
                    read_cursor += command["bytes"]
            elif event["kind"]=="ack":
                msg=observed_ack_by_read[event["read_id"]]["data"]["message"]
                ok=(all(event[k]==msg[k] for k in ("read_id","start","count","sha256","data_hex")) and
                   event["attempt_id"]==candidate["attempt_id"] and event["ack_id"]=="ack:"+event["read_id"] and
                   "ack_id" in p["derivations"])
            elif event["kind"]=="retry_permit":
                raw=[e["data"] for e in source_events if e["kind"]=="retry_permission"]
                ok=(len(raw)==1 and event["after_call"]==raw[0]["after_call"] and
                   event["basis_ack_id"]=="ack:"+raw[0]["basis_read_id"])
            else:ok=False
            check(cid+"_exact_mapping_"+str(i),ok)
        accounting=result["raw_event_accounting"]
        actual_refs=[]
        for suffix in ("observer.jsonl","child.jsonl","stdout.bin","sent_commands.bin","received_commands.bin"):
            path=cid+"/"+suffix
            offset=0
            for line in source_blobs[path].splitlines(keepends=True):
                actual_refs.append((path,offset,len(line)))
                offset+=len(line)
        declared_refs=[(r["source_ref"]["source_path"],r["source_ref"]["byte_offset"],r["source_ref"]["byte_length"]) for r in accounting]
        record_total += len(actual_refs)
        check(cid+"_raw_accounting_complete",collections.Counter(actual_refs)==collections.Counter(declared_refs) and
              all(verify_ref(r["source_ref"]) and isinstance(r["reason"],str) and len(r["reason"])>0 for r in accounting))
        check(cid+"_raw_accounting_indices",all(type(i) is int and 0<=i<len(events) for row in accounting for i in row["candidate_indices"]))
        check(cid+"_envelope_refs",all(verify_ref(r) for r in result["envelope_provenance"]["source_refs"]))
    c03=read_json(baseline/"C03/RESULT.json")
    check("C03_failure_not_erased",c03["capture_completeness"]["failure_reported"]["type"]=="InjectedJournalFailure" and
          c03["cleanup_evidence"]["returncode"]==-15 and c03["candidate_contract"]["events"]==[] and
          c03["validation"]["accepted"] is True and c03["capture_completeness"]["status"]!="completed_capture_projection")
    checks_by_mutation={
        "M02":("C04","started_outcome_unknown",0),
        "M03":("C01","missing_observed_retry_permission",4),
        "M04":("C04","observer_snapshot_mismatch",2),
        "M05":("C04","incomplete_control_record",0),
        "M06":("C04","accepted_binary_mismatch",0),
        "M07":("C04","orphan_write_result",0)}
    mutation_outcomes=[]
    m01=read_json(args.run/"M01/projection/RUN_RESULT.json")
    m01_ok=m01["source_integrity"]["status"]=="mismatch" and m01["cases"]==[] and read_json(args.run/"M01/EXIT.json")["returncode"]==2
    check("M01_pin_detects_changed_bytes",m01_ok)
    mutation_outcomes.append({"id":"M01","matched":m01_ok,"code":"source_hash_mismatch","candidate_events":None})
    for mid,(cid,code,count) in checks_by_mutation.items():
        root=args.run/mid/"projection"
        result=read_json(root/cid/"RESULT.json")
        status=result["capture_completeness"]
        events=result["candidate_contract"]["events"]
        ok=(status["status"]=="unsupported_or_incomplete" and code in [x["code"] for x in status["issues"]] and len(events)==count and
           result["physical_consumed_bytes"] is None and read_json(args.run/mid/"EXIT.json")["returncode"]==2)
        if mid=="M03":ok=ok and all(e["kind"]!="retry_permit" for e in events)
        if mid in ("M04","M05"):ok=ok and all(e["kind"]!="ack" for e in events)
        if mid in ("M02","M06","M07"):ok=ok and all(e["kind"]!="write" for e in events)
        check(mid+"_no_fabrication",ok)
        mutation_outcomes.append({"id":mid,"matched":ok,"code":code,"candidate_events":len(events),"supported_prefix_accepted":result["validation"]["accepted"]})
    result={"schema":"GPT2031.R039.independent-judgment.v1",
            "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "checks":tests,"matched":sum(t["matched"] for t in tests),"total":len(tests),
            "source_reference_occurrences_checked":refs_checked,"raw_records_accounted":record_total,
            "candidate_events_checked":projected_total,"mutation_outcomes":mutation_outcomes,
            "verdict":"accepted_with_explicit_scope" if all(t["matched"] for t in tests) else "findings_require_resolution",
            "new_capture_campaigns":0,"method":"Independent byte reconstruction and saved-output judgment; no adapter helper imported.",
            "limits":["One original local campaign only.","Seven directed synthetic mutations, not exhaustive input fuzzing.","Content equality to supplied pin does not authenticate origin.","Cleanup sidecar retained as separate reported evidence; no physical consumed-byte certificate."]}
    with args.output.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write("\n")
    print(json.dumps({k:result[k] for k in ("matched","total","source_reference_occurrences_checked","raw_records_accounted","candidate_events_checked","verdict")},ensure_ascii=False))
    return 0 if result["matched"]==result["total"] else 1


if __name__=="__main__":raise SystemExit(main())
