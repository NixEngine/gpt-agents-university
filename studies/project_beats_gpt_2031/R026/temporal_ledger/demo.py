"""Synthetic, complete example: these are not physical measurements or forecasts."""
from pathlib import Path
import json

from temporal_ledger import (ActionContext, Estimate, Ledger, Model, Observation,
                             Outcome, QualifiedPolicy, Reference, TimePoint)


def build_demo():
    ledger = Ledger()
    ref = Reference("synthetic-lamp-state", "1")
    a = lambda tick: TimePoint("observer-A-clock", "A-boot-42", tick)
    b = lambda tick: TimePoint("observer-B-clock", "B-origin-minus-500", tick)
    action = ActionContext("assumed", "synthetic-hold-switch-v1",
                           "Scenario assumes an unchanged switch; no action is executed.")
    model_a = Model("synthetic-discrete-model", "1", a(90))
    ledger.append_observation(Observation(
        "obs-A-1", "synthetic/source/A/1", "sensor-A", "observer-A",
        a(100), a(101), a(104), ref, "off"))
    ledger.append_observation(Observation(
        "obs-foreign-event", "synthetic/source/B/1", "sensor-B", "observer-A",
        b(-50), a(102), a(105), ref, "off"))
    ledger.append(Estimate(
        "forecast-A-original", "observer-A", a(110), a(120), a(108), ref,
        model_a, action, ("obs-A-1", "obs-foreign-event"), ("off", "on"),
        (("off", .7), ("on", .3))))
    ledger.append(Estimate(
        "nowcast-A-possibilities-only", "observer-A", a(110), a(110), a(108), ref,
        model_a, action, ("obs-A-1",), ("off", "on"), None))
    ledger.append_observation(Observation(
        "obs-B-1", "synthetic/source/B/2", "sensor-B", "observer-B",
        b(10), b(11), b(12), ref, "on"))
    ledger.append(Estimate(
        "forecast-B-own-epoch", "observer-B", b(15), b(20), b(13), ref,
        Model("synthetic-discrete-model-B", "3", b(0)), action, ("obs-B-1",),
        ("off", "on"), None))
    ledger.append(QualifiedPolicy(
        "qualified-policy-only", "forecast-A-original", "synthetic-policy-v1",
        "Unverified scenario, journal annotation only; no control authority.",
        "synthetic-hold-switch-v1", a(110)))
    ledger.append_observation(Observation(
        "obs-outcome-v1", "synthetic/result/1", "sensor-A", "observer-A",
        a(120), a(121), a(122), ref, "on"))
    ledger.append(Outcome("outcome-v1", "obs-outcome-v1", "1"))
    ledger.compare("comparison-v1", "forecast-A-original", "outcome-v1", a(123))
    ledger.append(Estimate(
        "revision-A-retrodiction", "observer-A", a(124), a(120), a(123), ref,
        model_a, action, ("obs-A-1", "obs-outcome-v1"), ("off", "on"),
        (("off", .05), ("on", .95)), revision_of="forecast-A-original"))
    ledger.append_observation(Observation(
        "obs-outcome-v2", "synthetic/result/corrected", "sensor-A", "observer-A",
        a(120), a(125), a(125), ref, "off"))
    ledger.append(Outcome("outcome-v2", "obs-outcome-v2", "2", "outcome-v1"))
    ledger.compare("comparison-v2", "forecast-A-original", "outcome-v2", a(126))
    return ledger


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    journal = build_demo()
    (root / "JOURNAL_DEMO.jsonl").write_text(journal.to_jsonl(), encoding="utf-8")
    summary = {
        "synthetic": True,
        "physical_measurements_performed": False,
        "record_count": len(journal.records),
        "original_forecast_still_issued_at": journal.get("forecast-A-original").issued_at.tick,
        "original_evidence_unchanged": journal.get("forecast-A-original").evidence_ids,
        "revision_temporal_class": journal.get("revision-A-retrodiction").temporal_class,
        "comparison_v1_probability": journal.get("comparison-v1").assigned_probability,
        "comparison_v2_probability": journal.get("comparison-v2").assigned_probability,
        "policy_authorizes_action": journal.get("qualified-policy-only").authorizes_action,
    }
    (root / "DEMO_RESULTADO.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
