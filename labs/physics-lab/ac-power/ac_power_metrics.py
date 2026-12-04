from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

@dataclass(frozen=True)
class Harmonic:
    order: int
    rms: float
    phase_deg: float = 0.0

def _rms(samples: Sequence[float]) -> float:
    if not samples:
        raise ValueError("samples must not be empty")
    return math.sqrt(sum(value * value for value in samples) / len(samples))

def synthesize_ac(
    *,
    voltage_rms: float,
    current_harmonics: Sequence[Harmonic],
    cycles: int = 12,
    samples_per_cycle: int = 4096,
) -> tuple[list[float], list[float]]:
    if voltage_rms <= 0:
        raise ValueError("voltage_rms must be positive")
    if cycles < 1 or samples_per_cycle < 32:
        raise ValueError("insufficient sampling")
    if not current_harmonics:
        raise ValueError("at least one current harmonic is required")
    if any(h.order < 1 or h.rms < 0 for h in current_harmonics):
        raise ValueError("harmonic order and RMS must be nonnegative")

    count = cycles * samples_per_cycle
    voltage: list[float] = []
    current: list[float] = []
    for index in range(count):
        theta = 2.0 * math.pi * index / samples_per_cycle
        voltage.append(math.sqrt(2.0) * voltage_rms * math.sin(theta))
        current.append(
            sum(
                math.sqrt(2.0)
                * harmonic.rms
                * math.sin(harmonic.order * theta + math.radians(harmonic.phase_deg))
                for harmonic in current_harmonics
            )
        )
    return voltage, current

def analyze_ac_waveform(
    voltage: Sequence[float],
    current: Sequence[float],
    *,
    current_harmonics: Sequence[Harmonic],
) -> dict[str, float | list[int]]:
    if len(voltage) != len(current) or not voltage:
        raise ValueError("voltage and current must have equal nonzero lengths")

    voltage_rms = _rms(voltage)
    current_rms = _rms(current)
    active_power = sum(v * i for v, i in zip(voltage, current, strict=True)) / len(voltage)
    apparent_power = voltage_rms * current_rms
    total_pf = active_power / apparent_power if apparent_power else math.nan
    nonactive = math.sqrt(max(0.0, apparent_power * apparent_power - active_power * active_power))

    fundamental = next((h for h in current_harmonics if h.order == 1), None)
    if fundamental is None or fundamental.rms == 0:
        displacement_pf = math.nan
        distortion_factor = 0.0
        thd = math.inf
        q1 = math.nan
        i1_rms = 0.0
    else:
        i1_rms = fundamental.rms
        displacement_pf = math.cos(math.radians(fundamental.phase_deg))
        distortion_factor = i1_rms / current_rms
        harmonic_rms_sq = sum(h.rms * h.rms for h in current_harmonics if h.order != 1)
        thd = math.sqrt(harmonic_rms_sq) / i1_rms
        q1 = voltage_rms * i1_rms * math.sin(math.radians(-fundamental.phase_deg))

    crest = max(abs(value) for value in current) / current_rms

    return {
        "voltage_rms_v": voltage_rms,
        "current_rms_a": current_rms,
        "fundamental_current_rms_a": i1_rms,
        "active_power_w": active_power,
        "apparent_power_va": apparent_power,
        "nonactive_power_va": nonactive,
        "fundamental_reactive_power_var": q1,
        "total_power_factor": total_pf,
        "displacement_power_factor": displacement_pf,
        "distortion_factor": distortion_factor,
        "current_thd": thd,
        "current_crest_factor": crest,
        "harmonic_orders": sorted(h.order for h in current_harmonics),
    }
