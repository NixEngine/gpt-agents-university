#!/usr/bin/env python3
"""Materialize seven explicitly synthetic input copies; never execute capture."""
import argparse
import copy
import datetime
import hashlib
import json
from pathlib import Path
import shutil


def digest(data):
    return hashlib.sha256(data).hexdigest()


def put_json(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


def mutate_journal(path, selector, cutoff=False):
    records = [json.loads(line) for line in path.read_bytes().splitlines()]
    if cutoff:
        index = next(i for i, record in enumerate(records) if selector(record))
        records = records[:index+1]
    else:
        records = [record for record in records if not selector(record)]
    for i, record in enumerate(records):
        record["seq"] = i
    path.write_bytes(b"".join(json.dumps(x, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode()+b"\n"
                     for x in records))


def flip(path):
    data = bytearray(path.read_bytes())
    data[100] ^= 1
    path.write_bytes(data)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args=parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    base_manifest=json.loads(args.manifest.read_bytes())
    base_manifest_hash=digest(args.manifest.read_bytes())
    cases=[
        ("M01", "C04", "C04/intended.bin", "byte100 xor1 without updating pin",
         lambda r:flip(r/"C04/intended.bin")),
        ("M02", "C04", "C04/observer.jsonl", "cut after write_intent; other channels retained",
         lambda r:mutate_journal(r/"C04/observer.jsonl", lambda e:e["kind"]=="write_intent", True)),
        ("M03", "C01", "C01/observer.jsonl", "remove retry_permission; renumber surviving seq",
         lambda r:mutate_journal(r/"C01/observer.jsonl", lambda e:e["kind"]=="retry_permission")),
        ("M04", "C04", "C04/observer.jsonl", "remove controller data ACK observation; keep child/stdout",
         lambda r:mutate_journal(r/"C04/observer.jsonl", lambda e:e["kind"]=="ack_observed" and e["data"]["message"]["kind"]=="ACK")),
        ("M05", "C04", "C04/stdout.bin", "remove final newline from stdout ACK",
         lambda r:(r/"C04/stdout.bin").write_bytes((r/"C04/stdout.bin").read_bytes()[:-1])),
        ("M06", "C04", "C04/writes/C04-W01.accepted.bin", "byte100 xor1; new synthetic pin",
         lambda r:flip(r/"C04/writes/C04-W01.accepted.bin")),
        ("M07", "C04", "C04/observer.jsonl", "remove write_intent; renumber surviving seq",
         lambda r:mutate_journal(r/"C04/observer.jsonl", lambda e:e["kind"]=="write_intent"))
    ]
    index=[]
    for fixture_id, target_case, changed_path, description, mutate in cases:
        root=args.output/fixture_id
        raw=root/"source"
        shutil.copytree(args.source,raw)
        before=(raw/changed_path).read_bytes()
        mutate(raw)
        after=(raw/changed_path).read_bytes()
        manifest=copy.deepcopy(base_manifest)
        if fixture_id!="M01":
            manifest["origin"]="synthetic_mutation_for_R039_independent_review"
            manifest["derived_fixture"]=True
            manifest["source_commit"]=None
            manifest["source_path"]="synthetic/"+fixture_id
            manifest["derived_from_manifest_sha256"]=base_manifest_hash
            manifest["fixture_id"]=fixture_id
            entries=[]
            for path in sorted(raw.rglob("*")):
                if path.is_file():
                    content=path.read_bytes()
                    entries.append({"path":path.relative_to(raw).as_posix(),
                                    "bytes":len(content),"sha256":digest(content)})
            manifest["files"]=entries
            manifest["file_count"]=len(entries)
            manifest["total_bytes"]=sum(x["bytes"] for x in entries)
        put_json(root/"SOURCE_MANIFEST.json",manifest)
        metadata={"fixture_id":fixture_id,"target_case":target_case,
                  "description":description,"changed_path":changed_path,
                  "before_bytes":len(before),"before_sha256":digest(before),
                  "after_bytes":len(after),"after_sha256":digest(after),
                  "original_manifest_sha256":base_manifest_hash,
                  "derived_manifest":fixture_id!="M01",
                  "synthetic_not_a_new_capture":True}
        put_json(root/"MUTATION.json",metadata)
        index.append(metadata)
    put_json(args.output/"FIXTURE_INDEX.json",{
        "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "schema":"GPT2031.R039.independent-fixtures.v1","fixtures":index,
        "new_capture_campaigns":0})
    print(json.dumps({"fixtures":len(index),"output":str(args.output)}))


if __name__=="__main__":main()
