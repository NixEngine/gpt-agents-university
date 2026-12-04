#!/usr/bin/env python3
"""Explicit retrieval-policy reference model, not a neural-memory experiment.

Python standard library only. State is deliberately inspectable. The program
does not load an LLM, inspect weights, contact a service, or model a human brain.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from collections import OrderedDict
from pathlib import Path


STUDY_ID = "GAU-MEMORY-ACCESS-20261128-R1"
VERSION = "0.1.0"
RECORDS = {
    "route_A": {"task": "square_area", "representation": "side_squared", "answer": 36},
    "route_B": {"task": "square_area", "representation": "two_triangles", "answer": 36},
    "other": {"task": "other_task", "representation": "unrelated_fixture", "answer": 17},
}


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(value: object) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


class Workspace:
    """Immutable-by-default records plus a bounded, recency-ordered index.

    Records are inspectable storage, not LLM parameters. A spontaneous query
    searches only the active index. A cue is an exact record identifier and may
    load a preserved record. Full reintroduction can write a record. All three
    operations are separate, and each event records the two state digests.
    """

    def __init__(self, capacity: int = 1):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.records = copy.deepcopy(RECORDS)
        self.active: OrderedDict[str, None] = OrderedDict()
        self.events: list[dict] = []

    def state(self) -> dict:
        return {"capacity": self.capacity, "active": list(self.active)}

    def _activate(self, key: str) -> None:
        self.active.pop(key, None)
        self.active[key] = None
        while len(self.active) > self.capacity:
            self.active.popitem(last=False)

    def _event(self, action: str, before: tuple[str, str], **data: object) -> None:
        self.events.append({
            "sequence": len(self.events) + 1,
            "action": action,
            "store_before": before[0],
            "store_after": digest(self.records),
            "workspace_before": before[1],
            "workspace_after": digest(self.state()),
            **data,
        })

    def _before(self) -> tuple[str, str]:
        return digest(self.records), digest(self.state())

    def recall(self, key: str) -> bool:
        before = self._before()
        found = key in self.records
        if found:
            self._activate(key)
        self._event("recall_preserved", before, key=key, found=found)
        return found

    def consult_external(self, key: str, payload: dict) -> None:
        before = self._before()
        if key not in self.records or payload != self.records[key]:
            raise ValueError("external-equal arm requires an identical preserved record")
        self._activate(key)
        self._event("consult_external_equal", before, key=key, external_payload_sha256=digest(payload))

    def query(self, task: str) -> dict | None:
        # Query is deliberately observational; it does not update priority.
        before = self._before()
        match = next((k for k in reversed(self.active) if self.records[k]["task"] == task), None)
        result = None if match is None else {"key": match, **copy.deepcopy(self.records[match])}
        self._event("query_active", before, task=task, result=result)
        return result

    def delete(self, key: str) -> None:
        before = self._before()
        self.records.pop(key, None)
        self.active.pop(key, None)
        self._event("delete_record_control", before, key=key)

    def reintroduce(self, key: str, payload: dict) -> None:
        before = self._before()
        self.records[key] = copy.deepcopy(payload)
        self._activate(key)
        self._event("reintroduce_full_content", before, key=key, supplied_payload_sha256=digest(payload))

    def reset_workspace(self) -> None:
        before = self._before()
        self.active.clear()
        self._event("reset_workspace_control", before)

    def snapshot(self) -> dict:
        return {"records": copy.deepcopy(self.records), "state": self.state(), "events": copy.deepcopy(self.events)}

    @classmethod
    def restore(cls, snapshot: dict) -> "Workspace":
        w = cls(snapshot["state"]["capacity"])
        w.records = copy.deepcopy(snapshot["records"])
        w.active = OrderedDict((key, None) for key in snapshot["state"]["active"])
        if any(key not in w.records for key in w.active):
            raise ValueError("active index references an absent record")
        w.events = copy.deepcopy(snapshot["events"])
        return w


def run_suite() -> dict:
    cases: list[dict] = []

    def record(name: str, observations: dict, checks: dict[str, bool], workspaces: list[Workspace]) -> None:
        cases.append({"case_id": name, "observations": observations, "checks": checks,
                      "traces": [w.events for w in workspaces]})

    w = Workspace(2)
    before = digest(w.records)
    w.recall("route_A")
    a = w.query("square_area")
    for _ in range(4):
        w.consult_external("route_B", RECORDS["route_B"])
    b = w.query("square_area")
    w.recall("route_A")
    restored_a = w.query("square_area")
    record("trajectory_changes_selected_representation", {"initial": a, "after_external": b, "after_cue": restored_a}, {
        "same_store": digest(w.records) == before,
        "selection_changed": a["key"] == "route_A" and b["key"] == "route_B",
        "answer_preserved": a["answer"] == b["answer"] == 36,
        "old_route_accessible_with_cue": restored_a["key"] == "route_A",
    }, [w])

    base = Workspace(1)
    before = digest(base.records)
    base.recall("route_A")
    base.consult_external("other", RECORDS["other"])
    snapshot = json.loads(canonical(base.snapshot()))
    no_cue = Workspace.restore(snapshot)
    wrong = Workspace.restore(snapshot)
    valid = Workspace.restore(snapshot)
    missing = no_cue.query("square_area")
    wrong_found = wrong.recall("absent_identifier")
    wrong_result = wrong.query("square_area")
    valid_found = valid.recall("route_A")
    valid_result = valid.query("square_area")
    record("branched_cue_probe_after_displacement", {"no_cue": missing, "wrong_cue": wrong_result, "identifier_cue": valid_result}, {
        "record_preserved_in_all_branches": all(digest(x.records) == before for x in [no_cue, wrong, valid]),
        "unavailable_without_cue": missing is None,
        "irrelevant_cue_does_not_recover": not wrong_found and wrong_result is None,
        "identifier_only_cue_recovers": valid_found and valid_result["key"] == "route_A",
        "sibling_queries_do_not_mutate_parent": base.snapshot() == snapshot,
    }, [no_cue, wrong, valid])

    w = Workspace()
    before = digest(w.records)
    w.delete("route_A")
    found = w.recall("route_A")
    result = w.query("square_area")
    record("deletion_control", {"cue_found": found, "result": result}, {
        "store_changed": before != digest(w.records),
        "cue_cannot_restore_deleted_record": not found and result is None,
    }, [w])

    w = Workspace()
    w.delete("route_A")
    deleted_hash = digest(w.records)
    w.reintroduce("route_A", RECORDS["route_A"])
    result = w.query("square_area")
    record("full_reintroduction_after_deletion", {"result": result}, {
        "new_content_written": digest(w.records) != deleted_hash,
        "success_after_reintroduction": result["answer"] == 36,
        "reintroduction_explicit_in_trace": any(e["action"] == "reintroduce_full_content" for e in w.events),
    }, [w])

    internal = Workspace(2)
    external = Workspace(2)
    for w in [internal, external]:
        w.recall("route_A")
    internal.recall("route_B")
    external.consult_external("route_B", RECORDS["route_B"])
    i, e = internal.query("square_area"), external.query("square_area")
    record("equal_exposure_source_label_control", {"internal": i, "external": e}, {
        "same_store": internal.records == external.records,
        "same_workspace": internal.state() == external.state(),
        "same_output": i == e,
    }, [internal, external])

    base = Workspace(2)
    base.recall("route_A")
    base.recall("route_B")
    continuous = Workspace.restore(base.snapshot())
    reset = Workspace.restore(base.snapshot())
    reset.reset_workspace()
    c, r = continuous.query("square_area"), reset.query("square_area")
    record("reset_is_a_different_intervention", {"continuous": c, "reset": r}, {
        "same_store": continuous.records == reset.records,
        "continuous_route_retained": c["key"] == "route_B",
        "reset_removes_active_route": r is None,
    }, [continuous, reset])

    w = Workspace(2)
    w.recall("route_A")
    w.recall("route_B")
    saved = canonical(w.snapshot())
    reopened = Workspace.restore(json.loads(saved))
    record("explicit_state_roundtrip", {"snapshot_sha256": hashlib.sha256(saved).hexdigest()}, {
        "state_identical": w.snapshot() == reopened.snapshot(),
        "next_observation_identical": w.query("square_area") == reopened.query("square_area"),
    }, [w, reopened])

    checks = [passed for case in cases for passed in case["checks"].values()]
    return {"study_id": STUDY_ID, "version": VERSION,
            "evidence_class": "executed_explicit_policy_reference_model",
            "llm_inference_executed": False, "neural_parameters_inspected": False,
            "human_memory_tested": False, "hardware_retention_tested": False,
            "policy": {"spontaneous_scope": "active_index_only", "priority": "most_recent_access",
                       "cue": "exact_identifier_loads_preserved_record", "query_mutates_priority": False,
                       "source_label_affects_priority": False},
            "case_count": len(cases), "check_count": len(checks),
            "passed": sum(checks), "failed": len(checks) - sum(checks), "cases": cases}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results.json"))
    args = parser.parse_args()
    result = run_suite()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ["study_id", "case_count", "check_count", "passed", "failed", "llm_inference_executed"]}))
    return 0 if result["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
