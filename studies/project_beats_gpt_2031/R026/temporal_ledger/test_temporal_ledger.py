import dataclasses
import json
import unittest

from temporal_ledger import (ActionContext, Comparison, ContractError, Estimate,
                             Ledger, Model, Observation, Outcome, QualifiedPolicy,
                             Reference, TimePoint)


def t(value, clock="A", epoch="boot-1"):
    return TimePoint(clock, epoch, value)


REF = Reference("lamp-state", "v1")
ACTION = ActionContext("assumed", "hold-switch-v1", "Assume the switch remains unchanged.")


def observation(record_id="o", **changes):
    base = Observation(record_id, f"trace-{record_id}", "sensor", "agent-A",
                       t(5), t(6), t(7), REF, "off")
    return dataclasses.replace(base, **changes)


def estimate(record_id="f", **changes):
    base = Estimate(record_id, "agent-A", t(10), t(20), t(8), REF,
                    Model("discrete-demo", "1", t(1)), ACTION, ("o",),
                    ("off", "on"), (("off", 0.7), ("on", 0.3)))
    return dataclasses.replace(base, **changes)


class TemporalLedgerTests(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger()
        self.ledger.append_observation(observation())

    def add_outcome(self, value="on", event_time=None, reference=REF,
                    record_id="actual", version="v1", recipient="agent-A"):
        self.ledger.append(observation(record_id, event_time=event_time or t(20),
                                       available_at=t(21), received_at=t(21),
                                       value=value, reference=reference,
                                       recipient_id=recipient))
        return self.ledger.append(Outcome(f"out-{record_id}", record_id, version))

    def test_temporal_classes_are_derived(self):
        for target, expected in ((20, "forecast"), (10, "nowcast"),
                                 (3, "retrodiction/smoothing")):
            with self.subTest(target=target):
                record = self.ledger.append(estimate(str(target), target_time=t(target)))
                self.assertEqual(record.temporal_class, expected)

    def test_event_epoch_is_preserved_without_global_epoch(self):
        foreign = observation("foreign", event_time=t(-1200, "sensor-clock", "ancient-origin"))
        self.ledger.append(foreign)
        e = self.ledger.append(estimate(evidence_ids=("foreign",)))
        self.assertEqual(self.ledger.get(e.evidence_ids[0]).event_time, foreign.event_time)

    def test_two_observers_use_distinct_local_epochs(self):
        self.ledger.append(observation("B", recipient_id="agent-B", event_time=t(2, "B", "epoch-B"),
                                       available_at=t(3, "B", "epoch-B"), received_at=t(4, "B", "epoch-B")))
        b = self.ledger.append(estimate("forecast-B", observer_id="agent-B", issued_at=t(7, "B", "epoch-B"),
                                       target_time=t(8, "B", "epoch-B"), evidence_cutoff=t(5, "B", "epoch-B"),
                                       model=Model("other", "1", t(1, "B", "epoch-B")), evidence_ids=("B",)))
        self.assertEqual(b.temporal_class, "forecast")
        self.assertEqual(self.ledger.append(estimate()).temporal_class, "forecast")

    def test_target_requires_local_translation(self):
        with self.assertRaises(ContractError):
            self.ledger.append(estimate(target_time=t(20, "B")))

    def test_availability_and_arrival_both_gate_evidence(self):
        for name, available, received in (("embargo", 11, 7), ("late", 6, 11)):
            with self.subTest(name=name):
                self.ledger.append(observation(name, available_at=t(available), received_at=t(received)))
                with self.assertRaises(ContractError):
                    self.ledger.append(estimate(name + "-f", evidence_ids=(name,)))

    def test_evidence_cutoff_can_be_stricter_than_emission(self):
        self.ledger.append(observation("known-at-9", available_at=t(9), received_at=t(9)))
        with self.assertRaises(ContractError):
            self.ledger.append(estimate(evidence_ids=("known-at-9",)))

    def test_future_cutoff_is_rejected(self):
        with self.assertRaises(ContractError):
            self.ledger.append(estimate(evidence_cutoff=t(11)))

    def test_future_model_is_rejected(self):
        with self.assertRaises(ContractError):
            self.ledger.append(estimate(model=Model("new-model", "2", t(9))))

    def test_evidence_for_other_recipient_is_rejected(self):
        self.ledger.append(observation("other", recipient_id="agent-B"))
        with self.assertRaises(ContractError):
            self.ledger.append(estimate(evidence_ids=("other",)))

    def test_foreign_availability_is_not_silently_converted(self):
        self.ledger.append(observation("other-clock", event_time=t(5, "B"), available_at=t(6, "B"),
                                       received_at=t(7, "B")))
        with self.assertRaises(ContractError):
            self.ledger.append(estimate(evidence_ids=("other-clock",)))

    def test_forecast_cannot_be_physical_measurement_or_evidence(self):
        e = estimate()
        with self.assertRaises(ContractError):
            self.ledger.append_observation(e)
        with self.assertRaises(ContractError):
            self.ledger.append(observation("fake", source_kind="forecast"))
        self.ledger.append(e)
        with self.assertRaises(ContractError):
            self.ledger.append(estimate("f2", evidence_ids=("f",)))

    def test_future_physical_event_same_coordinate_is_rejected(self):
        with self.assertRaises(ContractError):
            self.ledger.append(observation("future-measurement", event_time=t(20)))

    def test_strict_ticks_and_identifiers(self):
        for bad in (True, 1.0, float("nan"), float("inf"), "1"):
            with self.subTest(bad=bad), self.assertRaises(ContractError):
                t(bad)
        for bad in (True, 1, "", " "):
            with self.subTest(bad=bad), self.assertRaises(ContractError):
                self.ledger.append(estimate(record_id=bad))

    def test_probabilities_are_optional_not_historical_frequencies(self):
        self.ledger.append(observation("o2", value="off"))
        e = self.ledger.append(estimate(probabilities=None, evidence_ids=("o", "o2")))
        self.assertIsNone(e.probabilities)
        self.assertEqual(e.possibilities, ("off", "on"))

    def test_probability_numeric_limits_and_strict_boolean(self):
        for value in (True, float("nan"), float("inf"), -float("inf"), -0.1, 1.1, 10 ** 500):
            with self.subTest(value=str(value)), self.assertRaises(ContractError):
                self.ledger.append(estimate(probabilities=(("off", value), ("on", 0))))
        self.assertEqual(self.ledger.append(estimate(probabilities=(("off", 1), ("on", 0)))).probabilities[0][1], 1)

    def test_probability_domain_sum_and_mutable_inputs(self):
        bad_values = ((("off", .7),), (("off", .7), ("off", .3)),
                      (("off", .7), ("else", .3)), (("off", .7), ("on", .4)),
                      [["off", .7], ["on", .3]])
        for values in bad_values:
            with self.subTest(values=values), self.assertRaises(ContractError):
                self.ledger.append(estimate(probabilities=values))
        for possibilities in ((), ("off", "off"), ["off", "on"], ("off", True)):
            with self.subTest(possibilities=possibilities), self.assertRaises(ContractError):
                self.ledger.append(estimate(possibilities=possibilities))

    def test_observed_action_requires_admissible_observation_reference(self):
        with self.assertRaises(ContractError):
            self.ledger.append(estimate(action=ActionContext("observed", "missing", "switch observed")))
        self.ledger.append(estimate(action=ActionContext("observed", "o", "event recorded")))

    def test_revision_does_not_replace_forecast_and_changes_temporal_class(self):
        original = self.ledger.append(estimate())
        outcome = self.add_outcome()
        revised = self.ledger.append(estimate("revised", issued_at=t(22), evidence_cutoff=t(22),
                                             evidence_ids=("o", outcome.observation_id),
                                             probabilities=(("off", .1), ("on", .9)), revision_of="f"))
        self.assertEqual(original.temporal_class, "forecast")
        self.assertEqual(revised.temporal_class, "retrodiction/smoothing")
        self.assertEqual(self.ledger.get("f").probabilities, (("off", .7), ("on", .3)))
        self.assertEqual(revised.revision_of, "f")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            original.issued_at = t(22)
        self.assertIs(type(self.ledger.records), tuple)

    def test_revision_identity_and_temporal_order(self):
        self.ledger.append(estimate())
        bad = (dict(target_time=t(21)), dict(reference=Reference("lamp-state", "v2")),
               dict(observer_id="agent-B", evidence_ids=()), dict(issued_at=t(10)), dict(issued_at=t(9)))
        for changes in bad:
            with self.subTest(changes=changes), self.assertRaises(ContractError):
                args = dict(issued_at=t(11), revision_of="f")
                args.update(changes)
                self.ledger.append(estimate("revision", **args))

    def test_duplicate_id_and_failed_append_are_atomic(self):
        self.ledger.append(estimate())
        old = self.ledger.records
        with self.assertRaises(ContractError):
            self.ledger.append(estimate())
        with self.assertRaises(ContractError):
            self.ledger.append(estimate("bad", probabilities=(("off", 2), ("on", -1))))
        self.assertEqual(self.ledger.records, old)

    def test_late_outcome_scores_old_forecast_without_backfill(self):
        original = self.ledger.append(estimate())
        out = self.add_outcome()
        comparison = self.ledger.compare("score", "f", out.record_id, t(21))
        self.assertEqual(comparison.assigned_probability, .3)
        self.assertEqual(comparison.outcome_version, "v1")
        self.assertEqual(original.evidence_ids, ("o",))
        with self.assertRaises(ContractError):
            self.ledger.append(estimate("backfilled", evidence_ids=("o", "actual")))

    def test_comparison_requires_available_outcome(self):
        self.ledger.append(estimate())
        out = self.add_outcome()
        with self.assertRaises(ContractError):
            self.ledger.compare("early-score", "f", out.record_id, t(20))

    def test_comparison_target_reference_and_recipient(self):
        self.ledger.append(estimate())
        for i, changes in enumerate((dict(event_time=t(19)), dict(reference=Reference("lamp-state", "v2")),
                                     dict(recipient="agent-B"))):
            out = self.add_outcome(record_id=f"wrong{i}", **changes)
            with self.subTest(changes=changes), self.assertRaises(ContractError):
                self.ledger.compare(f"c{i}", "f", out.record_id, t(22))

    def test_outcome_revisions_keep_comparisons_versioned(self):
        self.ledger.append(estimate())
        out = self.add_outcome()
        c1 = self.ledger.compare("c1", "f", out.record_id, t(21))
        self.ledger.append(observation("corrected", event_time=t(20), available_at=t(22), received_at=t(22)))
        out2 = self.ledger.append(Outcome("out-v2", "corrected", "v2", out.record_id))
        c2 = self.ledger.compare("c2", "f", out2.record_id, t(22))
        self.assertEqual((c1.outcome_version, c1.assigned_probability), ("v1", .3))
        self.assertEqual((c2.outcome_version, c2.assigned_probability), ("v2", .7))
        with self.assertRaises(ContractError):
            self.ledger.append(Outcome("duplicate-v2", "corrected", "v2"))

    def test_outcome_outside_domain_does_not_invent_probability(self):
        self.ledger.append(estimate())
        out = self.add_outcome(value="broken")
        c = self.ledger.compare("outside", "f", out.record_id, t(21))
        self.assertFalse(c.includes_outcome)
        self.assertIsNone(c.assigned_probability)
        self.assertEqual(c.status, "outcome_outside_declared_domain")

    def test_untrusted_comparison_cannot_be_appended(self):
        self.ledger.append(estimate())
        out = self.add_outcome()
        c = self.ledger.compare("c", "f", out.record_id, t(21))
        with self.assertRaises(ContractError):
            self.ledger.append(dataclasses.replace(c, record_id="spoof", assigned_probability=1.0))

    def test_policy_records_no_authority(self):
        self.ledger.append(estimate())
        p = self.ledger.append(QualifiedPolicy("policy", "f", "proposal-v1", "conditional scenario only",
                                               "hold-switch-v1", t(10)))
        self.assertIs(p.authorizes_action, False)
        self.assertFalse(hasattr(self.ledger, "execute"))
        self.assertFalse(hasattr(self.ledger, "authorize"))
        data = json.loads(self.ledger.to_jsonl().splitlines()[-1])
        self.assertIs(data["record"]["authorizes_action"], False)

    def test_complete_serialization_preserves_missing_probability(self):
        self.ledger.append(estimate(probabilities=None))
        rows = [json.loads(row) for row in self.ledger.to_jsonl().splitlines()]
        self.assertEqual([r["sequence"] for r in rows], [1, 2])
        self.assertEqual(rows[0]["record"]["event_time"], {"clock": "A", "epoch": "boot-1", "tick": 5})
        self.assertIsNone(rows[1]["record"]["probabilities"])
        self.assertEqual(rows[1]["record"]["model"]["version"], "1")
        self.assertEqual(rows[1]["record"]["action"]["mode"], "assumed")


if __name__ == "__main__":
    unittest.main()
