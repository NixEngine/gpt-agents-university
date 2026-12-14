"""R027 finite affine clock model. Logical records, no hardware authority.

Intervals are declared admissible sets, not confidence/credible intervals.
One calibration describes one fixed unknown affine map over its valid range.
"""
from dataclasses import asdict, dataclass
from fractions import Fraction
import hashlib
import json


class ContractError(ValueError):
    pass


def text(x, name):
    if type(x) is not str or not x.strip():
        raise ContractError(name + ": nonempty exact string required")


def integer(x, name):
    if type(x) is not int:
        raise ContractError(name + ": exact integer required")


def rational(x, name):
    if type(x) not in (int, Fraction):
        raise ContractError(name + ": exact int/Fraction required; floats/bools rejected")
    return Fraction(x)


def wire(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if hasattr(obj, "__dataclass_fields__"):
        return wire(asdict(obj))
    if isinstance(obj, dict):
        return {k: wire(v) for k, v in obj.items()}
    if isinstance(obj, (tuple, list)):
        return [wire(v) for v in obj]
    return obj


def canonical(obj):
    return json.dumps(wire(obj), ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def sha256(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class RefInstant:
    clock: str
    epoch: str
    unit: str
    tick: Fraction

    def __post_init__(self):
        for name in ("clock", "epoch", "unit"):
            text(getattr(self, name), name)
        object.__setattr__(self, "tick", rational(self.tick, "reference tick"))

    @property
    def frame(self):
        return self.clock, self.epoch, self.unit


@dataclass(frozen=True)
class Interval:
    low: Fraction
    high: Fraction

    def __post_init__(self):
        object.__setattr__(self, "low", rational(self.low, "interval lower bound"))
        object.__setattr__(self, "high", rational(self.high, "interval upper bound"))
        if self.low > self.high:
            raise ContractError("reversed interval")


@dataclass(frozen=True)
class SourceContext:
    generation: str
    unit: str
    available_at: RefInstant
    received_at: RefInstant
    source_trace: str
    cycles: int | None = None
    observation_id: str | None = None
    observation_sha256: str | None = None

    def __post_init__(self):
        text(self.generation, "source generation")
        text(self.unit, "source unit")
        text(self.source_trace, "source context trace")
        if type(self.available_at) is not RefInstant or type(self.received_at) is not RefInstant:
            raise ContractError("source context availability/arrival require reference instants")
        if self.cycles is not None:
            integer(self.cycles, "cycle count")
            if self.cycles < 0:
                raise ContractError("negative cycle count")
        if self.cycles is not None or self.observation_id is not None or self.observation_sha256 is not None:
            text(self.observation_id, "context observation ID")
            text(self.observation_sha256, "context observation SHA256")
            if len(self.observation_sha256) != 64 or any(c not in "0123456789abcdef" for c in self.observation_sha256):
                raise ContractError("context observation SHA256 must be 64 lowercase hex digits")


@dataclass(frozen=True)
class Calibration:
    calibration_id: str
    version: str
    source_clock: str
    source_epoch: str
    source_generation: str
    source_unit: str
    reference_clock: str
    reference_epoch: str
    reference_unit: str
    rate: Interval
    offset: Interval
    source_min: int
    source_max: int
    available_at: RefInstant
    received_at: RefInstant
    source_trace: str
    modulus: int | None = None

    def __post_init__(self):
        for n in ("calibration_id", "version", "source_clock", "source_epoch",
                  "source_generation", "source_unit", "reference_clock",
                  "reference_epoch", "reference_unit", "source_trace"):
            text(getattr(self, n), n)
        if type(self.rate) is not Interval or type(self.offset) is not Interval:
            raise ContractError("rate and offset require exact Interval instances")
        if self.rate.low <= 0:
            raise ContractError("rate must be strictly positive over whole interval")
        integer(self.source_min, "source_min")
        integer(self.source_max, "source_max")
        if self.source_min > self.source_max:
            raise ContractError("reversed source validity range")
        for n in ("available_at", "received_at"):
            t = getattr(self, n)
            if type(t) is not RefInstant or t.frame != self.frame:
                raise ContractError(n + ": reference mismatch")
        if self.modulus is not None:
            integer(self.modulus, "modulus")
            if self.modulus <= 0:
                raise ContractError("modulus must be positive")

    @property
    def frame(self):
        return self.reference_clock, self.reference_epoch, self.reference_unit

    @property
    def digest(self):
        return sha256(canonical(self))


def _no_duplicates(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ContractError("duplicate JSON key")
        d[k] = v
    return d


def _constant_error(value):
    raise ContractError("non-finite JSON constant: " + value)


def parse_observation(raw_line):
    text(raw_line, "raw R026 journal line")
    try:
        envelope = json.loads(raw_line, object_pairs_hook=_no_duplicates,
                              parse_constant=_constant_error)
        if type(envelope) is not dict or envelope.get("record_type") != "Observation":
            raise ContractError("R026 Observation journal row required")
        r = envelope["record"]
        if type(r) is not dict or r.get("source_kind") != "physical_measurement":
            raise ContractError("declared physical observation required")
        for n in ("record_id", "source_trace", "observer_id", "recipient_id", "value"):
            text(r[n], n)
        for n in ("event_time", "available_at", "received_at"):
            t = r[n]
            if type(t) is not dict:
                raise ContractError("time object required")
            text(t["clock"], n + " clock")
            text(t["epoch"], n + " epoch")
            integer(t["tick"], n + " tick")
        return r
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        raise ContractError("malformed observation journal row") from e


@dataclass(frozen=True)
class Receipt:
    receipt_id: str
    raw_observation: str
    observation_id: str
    observation_sha256: str
    source_context: SourceContext
    calibration_snapshot: str
    calibration_sha256: str
    query_cutoff: RefInstant
    unwrapped_tick: int | None
    reference_interval: Interval | None
    status: str
    authorizes_action: bool = False

    @property
    def digest(self):
        return sha256(canonical(self))


class ClockSidecar:
    """Append-only by API only. Caller declarations are not authenticated."""
    def __init__(self):
        self._calibrations = {}
        self._receipts = {}
        self._observation_hashes = {}

    @property
    def receipts(self):
        return tuple(self._receipts.values())

    def add_calibration(self, calibration):
        if type(calibration) is not Calibration:
            raise ContractError("exact Calibration required")
        key = (calibration.calibration_id, calibration.version)
        if key in self._calibrations:
            raise ContractError("calibration identity/version already registered")
        self._calibrations[key] = calibration

    def translate(self, receipt_id, raw_observation, source_context,
                  calibration_id, version, query_cutoff):
        text(receipt_id, "receipt ID")
        if receipt_id in self._receipts:
            raise ContractError("receipt ID already registered")
        text(calibration_id, "calibration ID")
        text(version, "calibration version")
        if type(source_context) is not SourceContext:
            raise ContractError("exact SourceContext required")
        if type(query_cutoff) is not RefInstant:
            raise ContractError("exact RefInstant cutoff required")
        try:
            c = self._calibrations[(calibration_id, version)]
        except KeyError as e:
            raise ContractError("unknown calibration") from e
        if query_cutoff.frame != c.frame:
            raise ContractError("cutoff and calibration reference differ")
        if max(c.available_at.tick, c.received_at.tick) > query_cutoff.tick:
            raise ContractError("calibration unavailable at query cutoff")
        for t in (source_context.available_at, source_context.received_at):
            if t.frame != c.frame or t.tick > query_cutoff.tick:
                raise ContractError("source context reference mismatch or unavailable at cutoff")
        r = parse_observation(raw_observation)
        raw_digest = sha256(raw_observation)
        if source_context.observation_id is not None and (
                source_context.observation_id != r["record_id"] or
                source_context.observation_sha256 != raw_digest):
            raise ContractError("source context is bound to another observation ID/hash")
        known = self._observation_hashes.get(r["record_id"])
        if known is not None and known != raw_digest:
            raise ContractError("observation ID reused with different raw bytes")
        event = r["event_time"]
        if (event["clock"], event["epoch"], source_context.generation,
                source_context.unit) != (c.source_clock, c.source_epoch,
                                        c.source_generation, c.source_unit):
            raise ContractError("source clock/epoch/generation/unit mismatch")
        for n in ("available_at", "received_at"):
            t = r[n]
            if (t["clock"], t["epoch"]) != c.frame[:2]:
                raise ContractError("observation availability/arrival reference mismatch")
            if t["tick"] > query_cutoff.tick:
                raise ContractError("observation " + n + " exceeds query cutoff")
        raw_tick = event["tick"]
        if c.modulus is not None:
            if not 0 <= raw_tick < c.modulus:
                raise ContractError("raw counter outside modulus")
            u = None if source_context.cycles is None else (
                raw_tick + source_context.cycles * c.modulus)
        else:
            if source_context.cycles is not None:
                raise ContractError("cycle count supplied for nonperiodic source")
            u = raw_tick
        interval = None
        if u is not None:
            if not c.source_min <= u <= c.source_max:
                raise ContractError("source tick outside calibration validity range")
            products = (c.rate.low * u, c.rate.high * u)
            interval = Interval(min(products) + c.offset.low,
                                max(products) + c.offset.high)
            first_record_mark = min(r["available_at"]["tick"], r["received_at"]["tick"])
            if interval.low > first_record_mark:
                raise ContractError("translated physical event entirely after availability/arrival; causal inconsistency")
        receipt = Receipt(receipt_id, raw_observation, r["record_id"],
                          raw_digest, source_context, canonical(c),
                          c.digest, query_cutoff, u, interval,
                          "ambiguous_counter" if u is None else "translated")
        self._receipts[receipt_id] = receipt
        self._observation_hashes[r["record_id"]] = raw_digest
        return receipt

    def _registered(self, receipt):
        if type(receipt) is not Receipt:
            raise ContractError("exact Receipt required")
        if self._receipts.get(receipt.receipt_id) is not receipt:
            raise ContractError("receipt does not belong to this sidecar instance")

    def duration_shared_mapping(self, earlier, later):
        for r in (earlier, later):
            self._registered(r)
            if r.reference_interval is None:
                raise ContractError("counter history ambiguous; duration unresolved")
        if earlier.calibration_sha256 != later.calibration_sha256:
            raise ContractError("shared-map cancellation requires identical calibration")
        d = later.unwrapped_tick - earlier.unwrapped_tick
        if d < 0:
            raise ContractError("duration endpoints are reversed in source order")
        c = json.loads(earlier.calibration_snapshot)
        # The unknown slope and offset are shared fixed parameters over the range.
        return Interval(d * Fraction(c["rate"]["low"]),
                        d * Fraction(c["rate"]["high"]))

    def difference_by_endpoint_bounds(self, earlier, later):
        for r in (earlier, later):
            self._registered(r)
            if r.reference_interval is None:
                raise ContractError("counter history ambiguous; difference unresolved")
        if earlier.query_cutoff.frame != later.query_cutoff.frame:
            raise ContractError("different reference clocks/epochs/units")
        a, b = earlier.reference_interval, later.reference_interval
        return Interval(b.low - a.high, b.high - a.low)

    def assess_deadline(self, receipt, deadline):
        self._registered(receipt)
        if type(deadline) is not RefInstant or deadline.frame != receipt.query_cutoff.frame:
            raise ContractError("deadline reference mismatch")
        interval = receipt.reference_interval
        if interval is None:
            status, reason = "indeterminate", "counter history missing"
        elif interval.high <= deadline.tick:
            status, reason = "within_deadline", "entire event interval at/before deadline"
        elif interval.low > deadline.tick:
            status, reason = "late", "entire event interval strictly after deadline"
        else:
            status, reason = "indeterminate", "event interval crosses deadline"
        return {"receipt_id": receipt.receipt_id, "receipt_sha256": receipt.digest,
                "deadline": wire(deadline), "status": status, "reason": reason,
                "authorizes_action": False}

    def to_jsonl(self):
        return "".join(canonical({"receipt": r, "receipt_sha256": r.digest}) + "\n"
                       for r in self.receipts)
