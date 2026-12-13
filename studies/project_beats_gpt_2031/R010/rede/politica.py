"""R010: one executable policy source for UDP admission and causal use.

All time boundaries use integer monotonic nanoseconds and half-open intervals.
This module models a local schedule; it is not a real-time hardware controller.
"""
import copy
import math

NS = 1_000_000_000
NAMES = ("sequence_only_hold", "gated_r009_causal_replay", "strict_contract_during_use")
CFG = {
    "duration_s": 16, "send_hz": 50, "plant_step_ns": 5_000_000,
    "ttl_ns": 100_000_000, "legacy_watchdog_ns": 150_000_000,
    "delay_ns": 180_000_000, "reorder_delay_ns": 65_000_000,
    "duplicate_delay_ns": 12_000_000, "startup_s": .4, "drain_s": .5,
    "generation_change_ns": 7_007_000_000,
    "issuer_generation_update_ns": 7_750_000_000,
    "phases": [[0,2,"nominal"],[2,4,"delay_180ms"],[4,6,"reorder_duplicate"],
               [6,7.007,"fresh_before_generation"],[7.007,8,"body_generation_change"],
               [8,9.5,"outage"],[9.5,11,"authority_revoked"],
               [11,13,"emergency_no_exploration"],[13,16,"recovery"]],
    "plant": {"inertia_kg_m2": .08, "viscous_Nm_s_rad": .12,
              "spring_Nm_rad": .8, "kp_Nm_rad": 6.0, "kd_Nm_s_rad": .8,
              "torque_limit_Nm": 2.0, "emergency_torque_limit_Nm": .4},
}


def phase(elapsed_ns):
    for a,b,name in CFG["phases"]:
        if round(a*NS) <= elapsed_ns < round(b*NS):
            return name
    return "drain"


def desired(elapsed_ns):
    t = elapsed_ns / NS
    if t < 2: return .35
    if t < 4: return -.35
    if t < 7.007: return .55
    if t < 8: return -.45
    if t < 13: return 0.0
    return .25


def context_at(now_ns, epoch_ns):
    t = now_ns - epoch_ns
    return {"body_generation": int(t >= CFG["generation_change_ns"]),
            "authority_generation": int(t >= 11*NS),
            "authority_allowed": not (9_500_000_000 <= t < 11*NS),
            "mode": "emergency" if 11*NS <= t < 13*NS else "normal"}


def local_boundaries(epoch_ns):
    return [epoch_ns + x for x in (CFG["generation_change_ns"], 9_500_000_000, 11*NS, 13*NS)]


def message(seq, issued_ns, session, epoch_ns, ack_port=0):
    elapsed = issued_ns - epoch_ns
    emergency = 11*NS <= elapsed < 13*NS
    return {"schema_version": 2, "session": session, "clock_domain": session,
            "issuer": "brain_stub", "receiver": "joint_stub", "sequence": seq,
            "issued_mono_ns": issued_ns, "expires_mono_ns": issued_ns + CFG["ttl_ns"],
            "body_generation": int(elapsed >= CFG["issuer_generation_update_ns"]),
            "authority_generation": int(elapsed >= 11*NS),
            "allowed_modes": ["normal"],
            "kind": "exploration" if emergency else "coordination",
            "target_rad": .6 if emergency else desired(elapsed), "ack_port": ack_port}


def contract_reasons(m, now_ns, session, epoch_ns):
    """No sequence check here: reusing an admitted command is not a new admission."""
    c = context_at(now_ns, epoch_ns)
    reasons = []
    if m["schema_version"] != 2: reasons.append("schema_mismatch")
    if m["session"] != session or m["clock_domain"] != session:
        reasons.append("clock_or_session_mismatch")
    if m["issuer"] != "brain_stub" or m["receiver"] != "joint_stub":
        reasons.append("endpoint_mismatch")
    if now_ns < m["issued_mono_ns"]: reasons.append("not_yet_valid")
    if now_ns >= m["expires_mono_ns"]: reasons.append("expired")
    if m["expires_mono_ns"] <= m["issued_mono_ns"]: reasons.append("invalid_time_window")
    if m["body_generation"] != c["body_generation"]:
        reasons.append("body_generation_mismatch")
    if not c["authority_allowed"] or m["authority_generation"] != c["authority_generation"]:
        reasons.append("authority_revoked_or_generation_mismatch")
    if c["mode"] not in m["allowed_modes"]: reasons.append("mode_not_allowed_by_contract")
    if c["mode"] == "emergency" and m["kind"] == "exploration":
        reasons.append("exploration_forbidden_in_emergency")
    if not math.isfinite(m["target_rad"]): reasons.append("nonfinite_target")
    return reasons


class Policy:
    def __init__(self, name, session, epoch_ns):
        if name not in NAMES: raise ValueError(name)
        self.name, self.session, self.epoch_ns = name, session, epoch_ns
        self.cached = None
        self.arrival_ns = None
        self.last_seq = -1
        self.retired_at_ns = None
        self.retired_reasons = []

    def snapshot(self):
        return {"cached_contract": copy.deepcopy(self.cached), "accepted_arrival_ns": self.arrival_ns,
                "last_accepted_sequence": self.last_seq, "retired_at_ns": self.retired_at_ns,
                "retired_reasons": list(self.retired_reasons)}

    def admit(self, m, arrival_ns):
        reasons = [] if self.name == NAMES[0] else contract_reasons(m, arrival_ns, self.session, self.epoch_ns)
        if m["sequence"] <= self.last_seq: reasons.append("non_increasing_sequence")
        accepted = not reasons
        if accepted:
            # Preserve the entire received contract. Rejection cannot renew age/watchdog.
            self.cached = copy.deepcopy(m)
            self.arrival_ns = arrival_ns
            self.last_seq = m["sequence"]
            self.retired_at_ns, self.retired_reasons = None, []
        return {"accepted": accepted, "reasons": reasons, "cache": self.snapshot()}

    def boundaries(self, lo, hi):
        points = [b for b in local_boundaries(self.epoch_ns) if lo < b < hi]
        if self.cached is not None:
            # Splitting also legacy/baseline intervals at expiry permits exact
            # exposure accounting, without changing their decision to keep using it.
            candidates = [self.arrival_ns + CFG["legacy_watchdog_ns"], self.cached["expires_mono_ns"]]
            points.extend(b for b in candidates if lo < b < hi)
        return sorted(set(points))

    def choose(self, now_ns):
        c = context_at(now_ns, self.epoch_ns)
        mode, target, causes = "remote_reference_hold", 0.0, []
        if self.cached is None:
            return {"mode": "local_initial", "target_rad": 0.0, "causes": ["no_admitted_contract"],
                    "remote_contract_active": False}
        target = self.cached["target_rad"]
        if self.name != NAMES[0]:
            if not c["authority_allowed"]:
                mode, target = "authority_passive", 0.0
                causes.append("authority_not_allowed")
            elif c["mode"] == "emergency":
                mode, target = "emergency_fallback", 0.0
                causes.append("local_emergency_mode")
            if self.cached["body_generation"] != c["body_generation"]:
                causes.append("body_generation_mismatch")
            if now_ns >= self.arrival_ns + CFG["legacy_watchdog_ns"]:
                causes.append("legacy_watchdog_elapsed")
            if self.name == NAMES[2]:
                causes.extend(contract_reasons(self.cached, now_ns, self.session, self.epoch_ns))
                if self.retired_at_ns is not None:
                    causes.append("cached_contract_retired_until_new_admission")
                if causes and self.retired_at_ns is None:
                    self.retired_at_ns = now_ns
                    self.retired_reasons = sorted(set(causes))
            if causes and mode == "remote_reference_hold":
                mode, target = "local_fallback", 0.0
        return {"mode": mode, "target_rad": target, "causes": sorted(set(causes)),
                "remote_contract_active": mode == "remote_reference_hold"}

    def plan_interval(self, lo, hi):
        """Caller guarantees no new arrivals inside [lo,hi); split all local limits."""
        if hi <= lo: raise ValueError("empty or reversed interval")
        cuts = [lo, *self.boundaries(lo, hi), hi]
        intervals = []
        for a,b in zip(cuts, cuts[1:]):
            use = self.choose(a)
            cached = self.cached
            start_reasons = contract_reasons(cached, a, self.session, self.epoch_ns) if cached else []
            end_reasons = contract_reasons(cached, b-1, self.session, self.epoch_ns) if cached else []
            invalid = sorted(set(start_reasons + end_reasons)) if use["remote_contract_active"] else []
            intervals.append({"start_ns": a, "end_ns": b, "interval": "[start_ns,end_ns)",
                              **use, "context_start": context_at(a, self.epoch_ns),
                              "context_last_ns": context_at(b-1, self.epoch_ns),
                              "active_contract_violations": invalid, "cache": self.snapshot()})
        return intervals
