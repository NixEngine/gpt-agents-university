"""R026: small logical append-only ledger. No actuator or authorization API.

Time ordering is local to a (clock, epoch) pair. Declared measurement provenance
is not authenticated by this abstract model. See REQUISITOS.md before using it.
"""
from dataclasses import asdict, dataclass
import json
import math


class ContractError(ValueError):
    pass


def _text(value, name):
    if type(value) is not str or not value.strip():
        raise ContractError(f"{name}: nonempty exact str required")


def _exact(value, cls, name):
    if type(value) is not cls:
        raise ContractError(f"{name}: exact {cls.__name__} required")


@dataclass(frozen=True)
class TimePoint:
    clock: str
    epoch: str
    tick: int

    def __post_init__(self):
        _text(self.clock, "clock")
        _text(self.epoch, "epoch")
        _exact(self.tick, int, "tick")


def _delta(a, b):
    _exact(a, TimePoint, "time a")
    _exact(b, TimePoint, "time b")
    if (a.clock, a.epoch) != (b.clock, b.epoch):
        raise ContractError("incomparable local clocks/epochs; translation required")
    return a.tick - b.tick


def _not_after(a, b, name):
    if _delta(a, b) > 0:
        raise ContractError(f"{name}: later than admissible time")


@dataclass(frozen=True)
class Reference:
    name: str
    version: str

    def __post_init__(self):
        _text(self.name, "reference name")
        _text(self.version, "reference version")


@dataclass(frozen=True)
class Model:
    name: str
    version: str
    available_at: TimePoint

    def __post_init__(self):
        _text(self.name, "model name")
        _text(self.version, "model version")
        _exact(self.available_at, TimePoint, "model availability")


@dataclass(frozen=True)
class ActionContext:
    mode: str
    reference: str
    statement: str

    def __post_init__(self):
        if type(self.mode) is not str or self.mode not in {"assumed", "observed", "none"}:
            raise ContractError("action mode must be assumed, observed, or none")
        _text(self.reference, "action reference")
        _text(self.statement, "action statement")


@dataclass(frozen=True)
class Observation:
    record_id: str
    source_trace: str
    observer_id: str
    recipient_id: str
    event_time: TimePoint
    available_at: TimePoint
    received_at: TimePoint
    reference: Reference
    value: str
    source_kind: str = "physical_measurement"


@dataclass(frozen=True)
class Estimate:
    record_id: str
    observer_id: str
    issued_at: TimePoint
    target_time: TimePoint
    evidence_cutoff: TimePoint
    reference: Reference
    model: Model
    action: ActionContext
    evidence_ids: tuple
    possibilities: tuple
    probabilities: tuple | None = None
    revision_of: str | None = None

    @property
    def temporal_class(self):
        d = _delta(self.target_time, self.issued_at)
        return "forecast" if d > 0 else "nowcast" if d == 0 else "retrodiction/smoothing"


@dataclass(frozen=True)
class Outcome:
    record_id: str
    observation_id: str
    version: str
    revision_of: str | None = None


@dataclass(frozen=True)
class QualifiedPolicy:
    record_id: str
    estimate_id: str
    policy_reference: str
    qualification: str
    proposed_action_reference: str
    recorded_at: TimePoint

    @property
    def authorizes_action(self):
        return False


@dataclass(frozen=True)
class Comparison:
    record_id: str
    estimate_id: str
    outcome_id: str
    outcome_version: str
    target_time: TimePoint
    reference: Reference
    model_name: str
    model_version: str
    compared_at: TimePoint
    outcome_value: str
    includes_outcome: bool
    assigned_probability: float | int | None
    status: str


def _symbols(values, name, allow_empty=False):
    _exact(values, tuple, name)
    if not values and not allow_empty:
        raise ContractError(f"{name}: empty tuple")
    for x in values:
        _text(x, name)
    if len(set(values)) != len(values):
        raise ContractError(f"{name}: duplicates")


def _distribution(possibilities, probabilities):
    if probabilities is None:
        return
    _exact(probabilities, tuple, "probabilities")
    keys, values = [], []
    for pair in probabilities:
        if type(pair) is not tuple or len(pair) != 2:
            raise ContractError("probability pair must be an exact 2-tuple")
        key, value = pair
        _text(key, "probability state")
        if type(value) not in (int, float):
            raise ContractError("probability must be int or float, not bool")
        if type(value) is float and not math.isfinite(value):
            raise ContractError("probability must be finite")
        if not 0 <= value <= 1:
            raise ContractError("probability outside [0, 1]")
        keys.append(key)
        values.append(value)
    if len(keys) != len(set(keys)) or set(keys) != set(possibilities):
        raise ContractError("probability domain must exactly match possibilities")
    if not math.isclose(math.fsum(values), 1.0, rel_tol=0.0, abs_tol=1e-12):
        raise ContractError("probabilities must sum to one")


class Ledger:
    def __init__(self):
        self._records = []
        self._by_id = {}

    @property
    def records(self):
        return tuple(self._records)

    def get(self, record_id):
        _text(record_id, "lookup ID")
        try:
            return self._by_id[record_id]
        except KeyError as exc:
            raise ContractError(f"unknown record: {record_id}") from exc

    def _typed(self, record_id, cls):
        item = self.get(record_id)
        _exact(item, cls, "referenced record")
        return item

    def _commit(self, record):
        self._records.append(record)
        self._by_id[record.record_id] = record
        return record

    def _new_id(self, record_id):
        _text(record_id, "record ID")
        if record_id in self._by_id:
            raise ContractError("record ID already exists; append a new revision")

    def append(self, record):
        if type(record) not in (Observation, Estimate, Outcome, QualifiedPolicy):
            raise ContractError("unsupported record type; comparisons use compare()")
        self._new_id(record.record_id)
        if type(record) is Observation:
            self._observation(record)
        elif type(record) is Estimate:
            self._estimate(record)
        elif type(record) is Outcome:
            self._outcome(record)
        else:
            self._policy(record)
        return self._commit(record)

    def append_observation(self, record):
        _exact(record, Observation, "physical observation")
        return self.append(record)

    def _observation(self, o):
        for name in ("source_trace", "observer_id", "recipient_id", "value"):
            _text(getattr(o, name), name)
        if type(o.source_kind) is not str or o.source_kind != "physical_measurement":
            raise ContractError("forecast/computed estimate is not a physical measurement")
        _exact(o.reference, Reference, "observation reference")
        _exact(o.event_time, TimePoint, "event time")
        _delta(o.available_at, o.received_at)
        for when in (o.available_at, o.received_at):
            if (o.event_time.clock, o.event_time.epoch) == (when.clock, when.epoch):
                _not_after(o.event_time, when, "physical event")

    def _evidence(self, observation_id, observer_id, cutoff):
        o = self._typed(observation_id, Observation)
        if o.recipient_id != observer_id:
            raise ContractError("evidence was not received by estimate observer")
        _not_after(o.available_at, cutoff, "evidence availability")
        _not_after(o.received_at, cutoff, "evidence arrival")
        return o

    def _estimate(self, e):
        _text(e.observer_id, "estimate observer")
        _exact(e.reference, Reference, "estimate reference")
        _exact(e.model, Model, "model")
        _exact(e.action, ActionContext, "action context")
        _not_after(e.evidence_cutoff, e.issued_at, "cutoff")
        _delta(e.target_time, e.issued_at)
        _not_after(e.model.available_at, e.evidence_cutoff, "model availability")
        _symbols(e.evidence_ids, "evidence IDs", allow_empty=True)
        _symbols(e.possibilities, "possibilities")
        _distribution(e.possibilities, e.probabilities)
        for observation_id in e.evidence_ids:
            self._evidence(observation_id, e.observer_id, e.evidence_cutoff)
        if e.action.mode == "observed" and e.action.reference not in e.evidence_ids:
            raise ContractError("observed action must point to admissible evidence")
        if e.revision_of is not None:
            old = self._typed(e.revision_of, Estimate)
            if (old.observer_id, old.target_time, old.reference) != (
                    e.observer_id, e.target_time, e.reference):
                raise ContractError("revision must preserve observer, target and reference")
            if _delta(e.issued_at, old.issued_at) <= 0:
                raise ContractError("revision emission must be strictly later")

    def _outcome_observation(self, outcome):
        return self._typed(outcome.observation_id, Observation)

    def _outcome(self, outcome):
        _text(outcome.version, "outcome version")
        o = self._outcome_observation(outcome)
        if outcome.revision_of is not None:
            old = self._typed(outcome.revision_of, Outcome)
            old_o = self._outcome_observation(old)
            if (old_o.event_time, old_o.reference) != (o.event_time, o.reference):
                raise ContractError("outcome revision must preserve target/reference")
            if outcome.version == old.version:
                raise ContractError("outcome revision needs a new version")
        for item in self._records:
            if type(item) is Outcome:
                previous = self._outcome_observation(item)
                if (previous.event_time, previous.reference, item.version) == (
                        o.event_time, o.reference, outcome.version):
                    raise ContractError("outcome version already exists for target/reference")

    def _policy(self, p):
        for name in ("policy_reference", "qualification", "proposed_action_reference"):
            _text(getattr(p, name), name)
        e = self._typed(p.estimate_id, Estimate)
        _not_after(e.issued_at, p.recorded_at, "policy before estimate")

    def compare(self, record_id, estimate_id, outcome_id, compared_at):
        self._new_id(record_id)
        e = self._typed(estimate_id, Estimate)
        outcome = self._typed(outcome_id, Outcome)
        o = self._outcome_observation(outcome)
        if e.target_time != o.event_time or e.reference != o.reference:
            raise ContractError("comparison requires exact target and reference/version")
        _not_after(e.issued_at, compared_at, "comparison before emission")
        self._evidence(o.record_id, e.observer_id, compared_at)
        included = o.value in e.possibilities
        probability = dict(e.probabilities).get(o.value) if e.probabilities is not None else None
        status = "within_declared_domain" if included else "outcome_outside_declared_domain"
        return self._commit(Comparison(
            record_id, estimate_id, outcome_id, outcome.version, e.target_time,
            e.reference, e.model.name, e.model.version, compared_at, o.value,
            included, probability, status))

    def to_jsonl(self):
        rows = []
        for index, record in enumerate(self._records, 1):
            payload = asdict(record)
            if type(record) is Estimate:
                payload["temporal_class"] = record.temporal_class
            elif type(record) is QualifiedPolicy:
                payload["authorizes_action"] = False
            rows.append(json.dumps({"sequence": index, "record_type": type(record).__name__,
                                    "record": payload}, ensure_ascii=False, allow_nan=False,
                                   sort_keys=True))
        return "\n".join(rows) + ("\n" if rows else "")
