from __future__ import annotations

import math
from decimal import Decimal, ROUND_HALF_EVEN
from fractions import Fraction
from typing import Mapping, Sequence

Exact = int | Fraction


def _fraction(value: Exact) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(value)


def affine_response(reference: Exact, gain: Exact, offset: Exact) -> Fraction:
    return _fraction(gain) * _fraction(reference) + _fraction(offset)


def distinct_level_rank(reference_values: Sequence[Exact]) -> int:
    unique = {_fraction(value) for value in reference_values}
    if not unique:
        return 0
    return 1 if len(unique) == 1 else 2


def fit_affine_exact(
    reference_values: Sequence[Exact],
    displayed_values: Sequence[Exact],
) -> dict[str, Fraction]:
    if len(reference_values) != len(displayed_values) or not reference_values:
        raise ValueError("vectors must be nonempty and equal length")
    if distinct_level_rank(reference_values) < 2:
        raise ValueError("gain and offset require two distinct reference levels")
    x = [_fraction(value) for value in reference_values]
    y = [_fraction(value) for value in displayed_values]
    n = Fraction(len(x))
    x_mean = sum(x, start=Fraction(0)) / n
    y_mean = sum(y, start=Fraction(0)) / n
    s_xx = sum((value - x_mean) ** 2 for value in x)
    s_xy = sum(
        (xv - x_mean) * (yv - y_mean)
        for xv, yv in zip(x, y, strict=True)
    )
    if s_xx == 0:
        raise ValueError("gain is unidentifiable")
    gain = s_xy / s_xx
    offset = y_mean - gain * x_mean
    residuals = [
        yv - (gain * xv + offset)
        for xv, yv in zip(x, y, strict=True)
    ]
    sse = sum((value * value for value in residuals), start=Fraction(0))
    return {
        "gain": gain,
        "offset": offset,
        "sse": sse,
        "x_mean": x_mean,
        "y_mean": y_mean,
    }


def inverse_affine(displayed: Exact, gain: Exact, offset: Exact) -> Fraction:
    gain_f = _fraction(gain)
    if gain_f == 0:
        raise ZeroDivisionError("zero gain cannot be inverted")
    return (_fraction(displayed) - _fraction(offset)) / gain_f


def max_nonlinearity(
    reference_values: Sequence[Exact],
    displayed_values: Sequence[Exact],
    *,
    gain: Exact,
    offset: Exact,
) -> dict[str, Fraction]:
    if len(reference_values) != len(displayed_values) or not reference_values:
        raise ValueError("vectors must be nonempty and equal length")
    gain_f = _fraction(gain)
    offset_f = _fraction(offset)
    rows = []
    for reference, displayed in zip(reference_values, displayed_values, strict=True):
        ref = _fraction(reference)
        error = _fraction(displayed) - (gain_f * ref + offset_f)
        rows.append((abs(error), ref, error))
    max_abs, at_reference, signed_error = max(rows, key=lambda row: (row[0], row[1]))
    return {
        "max_abs_error": max_abs,
        "at_reference": at_reference,
        "signed_error": signed_error,
    }


def hysteresis_profile(
    ascending: Mapping[Exact, Exact],
    descending: Mapping[Exact, Exact],
) -> dict[str, Fraction | dict[str, str]]:
    asc = {_fraction(k): _fraction(v) for k, v in ascending.items()}
    desc = {_fraction(k): _fraction(v) for k, v in descending.items()}
    shared = sorted(set(asc).intersection(desc))
    if not shared:
        raise ValueError("curves share no level")
    widths = {level: desc[level] - asc[level] for level in shared}
    at_reference = max(shared, key=lambda level: (abs(widths[level]), level))
    return {
        "max_abs_width": abs(widths[at_reference]),
        "at_reference": at_reference,
        "signed_width": widths[at_reference],
        "widths": {str(level): str(widths[level]) for level in shared},
    }


def quantize_half_even(value: Exact, resolution: Exact) -> Fraction:
    value_f = _fraction(value)
    resolution_f = _fraction(resolution)
    if resolution_f <= 0:
        raise ValueError("resolution must be positive")
    decimal_value = Decimal(value_f.numerator) / Decimal(value_f.denominator)
    decimal_resolution = Decimal(resolution_f.numerator) / Decimal(resolution_f.denominator)
    units = (decimal_value / decimal_resolution).quantize(
        Decimal("1"), rounding=ROUND_HALF_EVEN
    )
    return Fraction(units * decimal_resolution)


def deming_regression(
    x_values: Sequence[float],
    y_values: Sequence[float],
    variance_ratio: float,
) -> dict[str, float]:
    if len(x_values) != len(y_values) or len(x_values) < 2:
        raise ValueError("vectors must have equal length >= 2")
    if not math.isfinite(variance_ratio) or variance_ratio <= 0:
        raise ValueError("variance_ratio must be positive")
    if any(not math.isfinite(value) for value in x_values + y_values):
        raise ValueError("values must be finite")
    n = len(x_values)
    x_mean = math.fsum(x_values) / n
    y_mean = math.fsum(y_values) / n
    s_xx = math.fsum((value - x_mean) ** 2 for value in x_values) / n
    s_yy = math.fsum((value - y_mean) ** 2 for value in y_values) / n
    s_xy = math.fsum(
        (xv - x_mean) * (yv - y_mean)
        for xv, yv in zip(x_values, y_values, strict=True)
    ) / n
    if s_xy == 0:
        raise ValueError("zero covariance leaves slope undefined")
    delta = s_yy - variance_ratio * s_xx
    gain = (
        delta
        + math.sqrt(delta * delta + 4 * variance_ratio * s_xy * s_xy)
    ) / (2 * s_xy)
    return {
        "gain": gain,
        "offset": y_mean - gain * x_mean,
        "variance_ratio": variance_ratio,
        "x_mean": x_mean,
        "y_mean": y_mean,
    }
