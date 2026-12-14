#!/usr/bin/env python3
"""Read-only independent reconstruction of R038 bytes and controller cuts.

Does not import the capture generator, adapter or validator; does not create a
pipe or a child process. All results are a recount of preserved data.
"""
from pathlib import Path
import argparse
import hashlib
import json
import datetime


def digest(value):
    return hashlib.sha256(value).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode() + b"\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("Refusing to overwrite an existing result")
    results = []

    def check(name, ok, detail=None):
        results.append({"name": name, "matched": bool(ok), "detail": detail})

    source = args.source
    config = json.loads((source / "CONFIG.json").read_bytes())
    run_id = config["run_id"]
    totals = {"observer_events": 0, "child_events": 0,
              "write_calls": 0, "data_ack_observations": 0,
              "bytes_in_consumed_files": 0, "children_reaped_recorded": 0,
              "script_completed_recorded": 0}
    cases = {}
    for cid in ("C01", "C02", "C03", "C04"):
        root = source / cid
        logs = {}
        references = {}
        for file_name, component in (("observer.jsonl", "controller"),
                                     ("child.jsonl", "child")):
            raw = (root / file_name).read_bytes()
            lines = raw.splitlines(keepends=True)
            events = [json.loads(line) for line in lines]
            logs[component] = events
            check(cid+"_"+component+"_framing", all(line.endswith(b"\n") for line in lines))
            check(cid+"_"+component+"_sequence_identity",
                  all(type(x["seq"]) is int and x["seq"] == i and
                      x["run_id"] == run_id and x["case_id"] == cid and
                      x["component"] == component and
                      x["schema"] == "R038.pipe-capture.v1"
                      for i, x in enumerate(events)))
            check(cid+"_"+component+"_clock_order",
                  all(type(x["monotonic_ns"]) is int for x in events) and
                  all(a["monotonic_ns"] < b["monotonic_ns"]
                      for a, b in zip(events, events[1:])))
            offset = 0
            refs = []
            for line, event in zip(lines, events):
                refs.append({"source_path": cid+"/"+file_name,
                             "source_sha256": digest(raw), "raw_seq": event["seq"],
                             "line": event["seq"]+1, "byte_offset": offset,
                             "byte_length": len(line), "event_kind": event["kind"],
                             "record_sha256": digest(line)})
                offset += len(line)
            references[component] = refs
        obs, child = logs["controller"], logs["child"]
        payload = (root / "intended.bin").read_bytes()
        blocks = [payload[i:i+256] for i in range(0,len(payload),256)]
        check(cid+"_positional_payload_blocks", 256 <= len(payload) <= 131072 and
              len(payload)%256 == 0 and len(set(blocks)) == len(blocks) and
              all(b[:8] == i.to_bytes(8,"big") for i,b in enumerate(blocks)))
        intents = {x["data"]["write_id"]: x for x in obs if x["kind"] == "write_intent"}
        writes = [x for x in obs if x["kind"] == "write_result"]
        cursor = 0
        for event in writes:
            data = event["data"]
            intent = intents[data["write_id"]]
            offered = (root / "writes" / (data["write_id"]+".requested.bin")).read_bytes()
            accepted = (root / "writes" / (data["write_id"]+".accepted.bin")).read_bytes()
            good = (intent["seq"] < event["seq"] and data["offset"] == cursor and
                    intent["data"]["offset"] == data["offset"] and
                    intent["data"]["requested"] == data["requested"] and
                    len(offered) == data["requested"] and
                    offered == payload[cursor:cursor+data["requested"]] and
                    digest(offered) == intent["data"]["sha256"])
            if data["status"] == "progress":
                good = (good and type(data["returned"]) is int and
                        0 < data["returned"] <= data["requested"] and
                        data["errno"] is None and accepted == offered[:data["returned"]])
                cursor += data["returned"]
            else:
                good = (good and data["status"] in ("would_block","terminal") and
                        data["returned"] is None and len(accepted) == 0 and
                        data["errno"] == (11 if data["status"] == "would_block" else 32))
            check(cid+"_write_"+data["write_id"], good,
                  {"intent_seq": intent["seq"], "result_seq": event["seq"],
                   "cursor_after": cursor, "returned": data["returned"]})
        check(cid+"_write_pairing_complete", len(intents) == len(writes))
        commands = [x["data"]["command"] for x in obs if x["kind"] == "command_intent"]
        received = [x["data"]["command"] for x in child if x["kind"] == "command_received"]
        check(cid+"_sent_received_command_bytes",
              (root/"sent_commands.bin").read_bytes() == b"".join(map(canonical,commands)) and
              (root/"received_commands.bin").read_bytes() == b"".join(map(canonical,received)) and
              commands == received)
        observed = [x["data"]["message"] for x in obs if x["kind"] == "ack_observed"]
        check(cid+"_controller_cut_stdout_equality",
              (root/"stdout.bin").read_bytes() == b"".join(map(canonical,observed)))
        read_results = [x for x in child if x["kind"] == "read_result"]
        read_chunks = [(root/"reads"/("%03d.bin"%i)).read_bytes()
                       for i in range(1,len(read_results)+1)]
        read_good = all(type(event["data"]["returned"]) is int and
                        event["data"]["returned"] == event["data"]["saved"] == len(chunk) and
                        event["data"]["sha256"] == digest(chunk)
                        for event,chunk in zip(read_results,read_chunks))
        consumed = (root/"consumed.bin").read_bytes()
        check(cid+"_saved_reads_and_consumed", read_good and consumed == b"".join(read_chunks))
        coverage = set()
        for msg in observed:
            if msg["kind"] != "ACK":
                continue
            data = bytes.fromhex(msg["data_hex"])
            start, count = msg["start"], msg["count"]
            command = [x for x in commands if x["id"] == msg["read_id"]]
            check(cid+"_ack_"+msg["read_id"], len(command)==1 and
                  command[0]["op"] == "READ" and command[0]["bytes"] == count and
                  msg["run_id"] == run_id and msg["case_id"] == cid and
                  len(data) == count and digest(data) == msg["sha256"] and
                  start+count <= cursor and data == payload[start:start+count])
            coverage.update(range(start,start+count))
        snap = json.loads((root/"CONTROLLER_SNAPSHOT.json").read_bytes())
        sidecar = json.loads((root/"cleanup_sidecar.json").read_bytes())
        check(cid+"_snapshot_and_independent_counts", snap["accepted_bytes"] == cursor and
              snap["intended_bytes"] == len(payload) and snap["writes"] == [x["data"] for x in writes] and
              snap["acks_observed_before_cleanup"] == observed)
        check(cid+"_cleanup_separate_channel", sidecar["independent_of_main_journal"] is True and
              sidecar["child_reaped"] is True and type(sidecar["returncode"]) is int and
              sidecar["returncode"] == snap["child_returncode"] and
              "protocol" not in sidecar and snap["physical_external_state"] is None)
        cases[cid] = {"payload_sha256":digest(payload),"payload_bytes":len(payload),
                      "completed_write_calls":len(writes),"accepted_prefix_bytes":cursor,
                      "direct_ack_coverage_bytes":len(coverage),"raw_event_refs":references,
                      "script_steps_completed":snap["script_steps_completed"],
                      "failure":snap["failure"],"child_returncode_separate":sidecar["returncode"],
                      "physical_external_state":None}
        totals["observer_events"] += len(obs)
        totals["child_events"] += len(child)
        totals["write_calls"] += len(writes)
        totals["data_ack_observations"] += sum(m["kind"] == "ACK" for m in observed)
        totals["bytes_in_consumed_files"] += len(consumed)
        totals["children_reaped_recorded"] += sidecar["child_reaped"] is True
        totals["script_completed_recorded"] += snap["script_steps_completed"] is True
    result = {"schema":"GPT2031.R039.independent-source-recount.v1",
              "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "source_root":str(source),"checks":results,"cases":cases,"totals":totals,
              "matched":sum(x["matched"] for x in results),"total":len(results),
              "new_capture_campaigns":0,
              "limitation":"Checks recount one preserved campaign; no authentication or hardware re-execution."}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as f:
        json.dump(result,f,ensure_ascii=False,indent=2);f.write("\n")
    print(json.dumps({"matched":result["matched"],"total":result["total"],"totals":totals}))
    return 0 if all(x["matched"] for x in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
