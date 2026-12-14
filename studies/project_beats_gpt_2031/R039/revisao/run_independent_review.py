#!/usr/bin/env python3
"""Run frozen adapter CLI on one source and seven synthetic copies, offline.

These are review invocations only, not new producer/reader captures.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


def digest(data):return hashlib.sha256(data).hexdigest()


def put_json(path,data):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,ensure_ascii=False,indent=2,allow_nan=False)
        stream.write("\n")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--adapter-root",type=Path,required=True)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--fixtures",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    out=args.output
    out.mkdir(parents=True,exist_ok=False)
    vendor=out/"frozen_adapter"
    (vendor/"vendor").mkdir(parents=True)
    pinned=[]
    for relative in ("adapter.py","POLICY.json","SOURCE_MANIFEST.json","vendor/validator_r038.py"):
        original=args.adapter_root/relative
        target=vendor/relative
        shutil.copyfile(original,target)
        content=target.read_bytes()
        pinned.append({"path":relative,"bytes":len(content),"sha256":digest(content)})
    put_json(out/"PRECOMMIT_REVIEW_EXECUTION.json",{
        "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "files":pinned,"source_root":str(args.source),"test_fixture_root":str(args.fixtures),
        "planned_invocations":8,"new_capture_campaigns":0})
    jobs=[("BASELINE",args.source,vendor/"SOURCE_MANIFEST.json")]
    jobs += [("M%02d"%i,args.fixtures/("M%02d"%i)/"source",
              args.fixtures/("M%02d"%i)/"SOURCE_MANIFEST.json") for i in range(1,8)]
    results=[]
    for name,source,manifest in jobs:
        root=out/name
        root.mkdir()
        command=[sys.executable,str(vendor/"adapter.py"),"--source",str(source),
                 "--manifest",str(manifest),"--policy",str(vendor/"POLICY.json"),
                 "--output",str(root/"projection")]
        put_json(root/"COMMAND.json",{"argv":command,"started_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()})
        result=subprocess.run(command,capture_output=True,timeout=30)
        (root/"stdout.bin").write_bytes(result.stdout)
        (root/"stderr.bin").write_bytes(result.stderr)
        put_json(root/"EXIT.json",{"returncode":result.returncode,"finished_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"timeout":False})
        run_path=root/"projection/RUN_RESULT.json"
        run=json.loads(run_path.read_bytes()) if run_path.exists() else None
        row={"id":name,"returncode":result.returncode,"run_result_present":run is not None,
             "source_integrity":None if run is None else run["source_integrity"]["status"],
             "status":None if run is None else run["status"],"cases":[] if run is None else run["cases"]}
        results.append(row)
    for item in pinned:
        path=vendor/item["path"]
        if digest(path.read_bytes()) != item["sha256"]:
            raise RuntimeError("Frozen executable mutated during review")
    put_json(out/"EXECUTION_INDEX.json",{"cli_invocations":len(jobs),"new_capture_campaigns":0,
             "new_capture_children":0,"results":results})
    print(json.dumps({"cli_invocations":len(jobs),"outcomes":[{
        "id":r["id"],"returncode":r["returncode"],"integrity":r["source_integrity"],
        "cases":[{"case_id":c["case_id"],"status":c["capture_status"],"events":c["candidate_events"],
                  "issues":[x["code"] for x in c["issues"]]} for c in r["cases"]]} for r in results]},ensure_ascii=False))


if __name__=="__main__":main()
