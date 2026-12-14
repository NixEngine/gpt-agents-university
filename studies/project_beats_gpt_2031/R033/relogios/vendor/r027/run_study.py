"""Finite synthetic study and focused producer checks; standard library only."""
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import csv
import hashlib
import importlib.util
import json
import sys
from clock_contract import (Calibration, ClockSidecar, ContractError, Interval,
                            RefInstant, SourceContext, canonical, sha256, wire)

HERE = Path(__file__).resolve().parent
R026 = HERE / "vendor" / "r026"
spec = importlib.util.spec_from_file_location("r026_frozen_ledger", R026 / "temporal_ledger.py")
ledger_module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = ledger_module
spec.loader.exec_module(ledger_module)
L = ledger_module.Ledger()
Q = lambda t: RefInstant("reference", "ref-0", "ms", t)
C = SourceContext("generation-1", "tick", Q(0), Q(0), "synthetic context trace")
S = ClockSidecar()
checks, attempts, summaries, raw_lines = [], [], [], []


def check(name, condition, details=None):
    checks.append({"name": name, "passed": bool(condition), "details": wire(details)})
    if not condition:
        raise AssertionError(name)


def reject(name, operation):
    before = len(S.receipts)
    try:
        operation()
    except ContractError as e:
        attempts.append({"case": name, "status": "rejected", "error": str(e),
                         "receipts_before": before, "receipts_after": len(S.receipts)})
        return len(S.receipts) == before
    attempts.append({"case": name, "status": "unexpectedly_accepted"})
    return False


def obs(name, tick, available=90, received=91, clock="counter", epoch="boot-0"):
    r = ledger_module.Observation(name, "synthetic-source/" + name, "synthetic-sensor",
        "synthetic-recipient", ledger_module.TimePoint(clock, epoch, tick),
        ledger_module.TimePoint("reference", "ref-0", available),
        ledger_module.TimePoint("reference", "ref-0", received),
        ledger_module.Reference("illustrative-state", "1"), "A")
    L.append_observation(r)
    line = L.to_jsonl().splitlines(keepends=True)[-1]
    raw_lines.append(line)
    return line


def calibration(**changes):
    base = Calibration("clock-map", "1", "counter", "boot-0", "generation-1", "tick",
        "reference", "ref-0", "ms", Interval(F(99,100), F(101,100)),
        Interval(-5,5), -100, 1000, Q(0), Q(0),
        "synthetic declared affine parameters; not measured")
    return replace(base, **changes)


def bound_context(raw, cycles):
    row=json.loads(raw)["record"]
    return replace(C,cycles=cycles,observation_id=row["record_id"],observation_sha256=sha256(raw),
                   available_at=Q(row["available_at"]["tick"]),received_at=Q(row["received_at"]["tick"]))


def translated(name, raw, context=C, version="1", cal_id="clock-map", cutoff=None):
    receipt = S.translate(name, raw, context, cal_id, version, cutoff or Q(100))
    attempts.append({"case": name, "status": receipt.status, "receipt_sha256": receipt.digest})
    return receipt


def main():
    c1 = calibration()
    S.add_calibration(c1)
    raw20, raw30 = obs("synthetic-20",20), obs("synthetic-30",30)
    r20, r30 = translated("r20",raw20), translated("r30",raw30)
    shared = S.duration_shared_mapping(r20,r30)
    bounds = S.difference_by_endpoint_bounds(r20,r30)
    check("shared_parameters_cancel_offset", shared == Interval(F(99,10),F(101,10)), shared)
    check("endpoint_subtraction_keeps_uncertainty", bounds == Interval(F(-1,2),F(41,2)), bounds)
    for deadline, expected in ((36,"within_deadline"),(24,"late"),(30,"indeterminate")):
        a = S.assess_deadline(r30,Q(deadline))
        summaries.append({"case": "deadline_"+str(deadline), **a})
        check("deadline_"+str(deadline), a["status"] == expected, a)
    independent = calibration(calibration_id="independent-map")
    S.add_calibration(independent)
    r30_ind = translated("r30_independent",raw30,cal_id="independent-map")
    check("independent_maps_do_not_cancel", S.difference_by_endpoint_bounds(r20,r30_ind)==bounds and
          reject("cancel_between_versions_or_maps",lambda:S.duration_shared_mapping(r20,r30_ind)))

    periodic = calibration(calibration_id="periodic", rate=Interval(2,2), offset=Interval(0,0),modulus=16)
    S.add_calibration(periodic)
    phase3 = obs("phase-3",3)
    ambiguous = translated("phase_without_cycles",phase3,cal_id="periodic")
    p0 = translated("phase_cycle_0",phase3,bound_context(phase3,0),cal_id="periodic")
    phase3_again = obs("phase-3-return",3)
    p1 = translated("phase_cycle_1",phase3_again,bound_context(phase3_again,1),cal_id="periodic")
    phase_duration = S.duration_shared_mapping(p0,p1)
    check("same_phase_distinct_history", phase_duration==Interval(32,32) and p0.reference_interval==Interval(6,6)
          and p1.reference_interval==Interval(38,38), phase_duration)
    check("missing_history_stays_ambiguous", ambiguous.reference_interval is None and
          S.assess_deadline(ambiguous,Q(100))["status"]=="indeterminate" and
          reject("duration_with_missing_cycles",lambda:S.duration_shared_mapping(ambiguous,p1)))
    check("cycles_bound_to_exact_observation",reject("cycles_context_reused_on_other_event",
          lambda:translated("wrong_cycle_binding",phase3_again,bound_context(phase3,0),cal_id="periodic")) and
          reject("cycles_without_binding",lambda:replace(C,cycles=0)) and
          reject("partial_binding",lambda:replace(C,observation_id="phase-3")))

    affine = calibration(calibration_id="affine",rate=Interval(2,2),offset=Interval(10,10))
    S.add_calibration(affine)
    ar = translated("affine_3",phase3,cal_id="affine")
    check("non_unit_affine_conversion",ar.reference_interval==Interval(16,16),ar.reference_interval)
    old_hash, old_json = r30.digest, canonical(r30)
    c2 = calibration(version="2",offset=Interval(0,0),available_at=Q(105),received_at=Q(106))
    S.add_calibration(c2)
    ok = reject("future_calibration_at_cutoff_100",lambda:translated("future_c2",raw30,version="2"))
    ok &= reject("available_but_not_received_calibration",lambda:translated("c2_not_arrived",raw30,version="2",cutoff=Q(105)))
    r30v2 = translated("r30_retranslated_v2",raw30,version="2",cutoff=Q(110))
    check("revision_preserves_original_receipt",ok and r30.digest==old_hash and canonical(r30)==old_json
          and r30v2.calibration_sha256!=r30.calibration_sha256 and r30v2.raw_observation==r30.raw_observation)

    identity_cases = [
      ("same_epoch_label_new_generation", lambda:translated("bad_gen",raw30,replace(C,generation="generation-2"))),
      ("source_unit_mismatch",lambda:translated("bad_unit",raw30,replace(C,unit="seconds"))),
      ("source_clock_mismatch",lambda:translated("bad_clock",obs("clock-other",30,clock="other"))),
      ("source_epoch_mismatch",lambda:translated("bad_epoch",obs("epoch-other",30,epoch="boot-1"))),
      ("cycle_history_arrives_after_cutoff",lambda:translated("future_cycles",phase3,replace(bound_context(phase3,0),received_at=Q(101)),cal_id="periodic")),
      ("generation_context_available_after_cutoff",lambda:translated("future_context",raw30,replace(C,available_at=Q(101)))),
      ("context_reference_mismatch",lambda:translated("wrong_context_ref",raw30,replace(C,received_at=RefInstant("other","ref-0","ms",0)))),
      ("cutoff_reference_mismatch",lambda:translated("bad_ref",raw30,cutoff=RefInstant("other","ref-0","ms",100))),
      ("deadline_unit_mismatch",lambda:S.assess_deadline(r30,RefInstant("reference","ref-0","s",100))),
      ("counter_outside_modulus",lambda:translated("bad_phase",raw30,bound_context(raw30,0),cal_id="periodic")),
      ("cycles_on_linear_counter",lambda:translated("bad_cycles",raw30,bound_context(raw30,0))),
      ("validity_range",lambda:translated("outside_range",obs("outside",1001))),
      ("reversed_duration",lambda:S.duration_shared_mapping(r30,r20)),
      ("arrival_after_cutoff",lambda:translated("late_arrival",obs("arrived-late",30,received=101))),
      ("availability_after_cutoff",lambda:translated("late_available",obs("available-late",30,available=101))),
      ("duplicate_receipt",lambda:translated("r30",raw30)),
      ("observation_ID_different_raw_bytes",lambda:translated("mutated_raw",raw30.replace('"value": "A"','"value": "B"'))),
      ("duplicate_calibration",lambda:S.add_calibration(c1)),
      ("foreign_instance_receipt",lambda:ClockSidecar().assess_deadline(r30,Q(100))),
    ]
    check("identity_history_cutoff_and_registry_rejections",all(reject(name,call) for name,call in identity_cases))
    numeric_calls = [("boolean_rate",lambda:Interval(True,1)),("float_rate",lambda:Interval(0.1,1)),
      ("nan",lambda:Interval(float("nan"),1)),("infinity",lambda:RefInstant("r","e","ms",float("inf"))),
      ("nonpositive_rate",lambda:calibration(rate=Interval(0,1))),
      ("negative_rate",lambda:calibration(rate=Interval(-2,-1))),
      ("boolean_modulus",lambda:calibration(modulus=True)),
      ("boolean_cycle",lambda:replace(C,cycles=True)),
      ("negative_cycle",lambda:replace(C,cycles=-1)),
      ("reversed_interval",lambda:Interval(2,1))]
    check("numeric_contract_rejections",all(reject(name,call) for name,call in numeric_calls))
    malformed = raw30.replace('"tick": 30','"tick": true',1)
    check("journal_and_kind_rejections",reject("boolean_observation_tick",lambda:translated("bad_json_tick",malformed)) and
          reject("non_observation",lambda:translated("bad_kind",raw30.replace('"Observation"','"Estimate"'))) and
          reject("duplicate_json_key",lambda:translated("dup_json",raw30.replace('"sequence": 2','"sequence": 2, "sequence": 3'))))
    # Admissible sets at negative, zero and positive coordinates: compare every corner.
    corners_ok = True
    for i, tick in enumerate((-50,0,100)):
        row = obs("corner-"+str(i),tick,available=120,received=121)
        r = translated("corner-"+str(i),row,cutoff=Q(130))
        values = [a*tick+b for a in (F(99,100),F(101,100)) for b in (-5,5)]
        corners_ok &= r.reference_interval==Interval(min(values),max(values))
    check("negative_zero_positive_affine_corners",corners_ok)
    future_event=obs("causal-future-event",100)
    partial_event=obs("causal-crossing-event",90)
    partial=translated("causal_crossing_retained",partial_event)
    check("causal_impossibility_rejected_partial_envelope_retained",
          reject("event_wholly_after_availability",lambda:translated("causal_wholly_future",future_event)) and
          partial.reference_interval==Interval(F(841,10),F(959,10)),partial.reference_interval)
    check("raw_bytes_preserved_and_no_authority",r20.raw_observation==raw20 and
          r20.observation_sha256==sha256(raw20) and all(not r.authorizes_action for r in S.receipts))

    # Read a frozen R026 row verbatim; invented calibration is explicitly separate.
    original_rows=(R026/"JOURNAL_DEMO.jsonl").read_text().splitlines(keepends=True)
    original=next(s for s in original_rows if '"record_id": "obs-foreign-event"' in s)
    q=lambda t:RefInstant("observer-A-clock","A-boot-42","R026-A-tick",t)
    bridge=Calibration("R026-bridge","1","observer-B-clock","B-origin-minus-500",
        "declared-B-generation-0","R026-B-tick","observer-A-clock","A-boot-42","R026-A-tick",
        Interval(2,2),Interval(199,201),-100,100,q(90),q(91),
        "synthetic R027 bridge; not inferred from or measured in R026")
    S.add_calibration(bridge)
    bridged=S.translate("original_R026_foreign_event",original,
        SourceContext("declared-B-generation-0","R026-B-tick",q(90),q(91),"synthetic declared generation binding"),"R026-bridge","1",q(108))
    attempts.append({"case":"original_R026_foreign_event","status":bridged.status,"receipt_sha256":bridged.digest})
    bridge_assessment=S.assess_deadline(bridged,q(100))
    check("actual_frozen_R026_journal_ingress",bridged.reference_interval==Interval(99,101) and
          bridge_assessment["status"]=="indeterminate" and bridged.raw_observation==original,bridge_assessment)
    summaries.extend([
      {"case":"shared_mapping_duration","interval":wire(shared),"unit":"ms"},
      {"case":"independent_endpoint_bounds","interval":wire(bounds),"unit":"ms"},
      {"case":"periodic_return_duration","interval":wire(phase_duration),"unit":"ms"},
      {"case":"R026_bridge_deadline_100",**bridge_assessment},
    ])
    (HERE/"RAW_SYNTHETIC_R026_JOURNAL.jsonl").write_text("".join(raw_lines))
    (HERE/"R026_SOURCE_ROW.jsonl").write_text(original)
    (HERE/"RECEIPTS.jsonl").write_text(S.to_jsonl())
    (HERE/"ATTEMPTS.jsonl").write_text("".join(canonical(x)+"\n" for x in attempts))
    (HERE/"STUDY_RESULTS.json").write_text(json.dumps(wire(summaries),ensure_ascii=False,indent=2)+"\n")
    with (HERE/"RECEIPTS.csv").open("w",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=["receipt_id","observation_id","status","source_tick","cycles",
             "low","high","reference_unit","calibration_sha256","observation_sha256","receipt_sha256"])
        w.writeheader()
        for r in S.receipts:
            w.writerow({"receipt_id":r.receipt_id,"observation_id":r.observation_id,"status":r.status,
                "source_tick":r.unwrapped_tick,"cycles":r.source_context.cycles,
                "low":str(r.reference_interval.low) if r.reference_interval else "",
                "high":str(r.reference_interval.high) if r.reference_interval else "",
                "reference_unit":r.query_cutoff.unit,"calibration_sha256":r.calibration_sha256,
                "observation_sha256":r.observation_sha256,"receipt_sha256":r.digest})
    result={"producer_groups_passed":sum(x["passed"] for x in checks),"producer_groups_total":len(checks),
        "receipts":len(S.receipts),"rejected_attempts":sum(x["status"]=="rejected" for x in attempts),
        "all_attempts":len(attempts),"checks":checks,
        "source_ledger_sha256":hashlib.sha256((R026/"temporal_ledger.py").read_bytes()).hexdigest(),
        "source_journal_sha256":hashlib.sha256((R026/"JOURNAL_DEMO.jsonl").read_bytes()).hexdigest(),
        "source_row_sha256":sha256(original),"physical_measurements":0,"new_hardware_authority":False}
    (HERE/"PRODUCER_CHECKS.json").write_text(json.dumps(wire(result),ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="checks"},indent=2))


if __name__=="__main__":
    main()
