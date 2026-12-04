#!/usr/bin/env python3
"""Read-only Tapo P110 telemetry capture for the GAU Physics Lab.

The network path uses the ``python-kasa`` CLI and only invokes ``state``.
Credentials are read by python-kasa from KASA_USERNAME/KASA_PASSWORD and are
never written to command-line arguments or output files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping

ALIAS_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


def validate_alias(alias: str) -> str:
    """Accept only a short filename-safe public alias."""
    if not ALIAS_RE.fullmatch(alias):
        raise ValueError("alias must match [A-Za-z0-9][A-Za-z0-9._-]{0,63}")
    return alias


def build_kasa_command(host: str) -> list[str]:
    """Return the only network command this probe is allowed to execute."""
    if not host or any(ch.isspace() for ch in host):
        raise ValueError("host must be a non-empty hostname or IP without whitespace")
    return ["kasa", "--host", host, "--json", "state"]


def _walk_items(value: Any) -> Iterable[tuple[str, Any]]:
    if isinstance(value, Mapping):
        for key, child in value.items():
            yield str(key), child
            yield from _walk_items(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_items(child)


def _first(payload: Mapping[str, Any], *keys: str) -> Any:
    wanted = {key.casefold() for key in keys}
    for key, value in _walk_items(payload):
        if key.casefold() in wanted and not isinstance(value, (dict, list)):
            return value
    return None


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().casefold()
        if normalized in {"true", "on", "1"}:
            return True
        if normalized in {"false", "off", "0"}:
            return False
    return None


def normalize_measurement(
    payload: Mapping[str, Any], *, timestamp: str, alias: str
) -> dict[str, Any]:
    """Create a public, unit-explicit telemetry record without LAN identifiers.

    Only keys whose unit is encoded in the key name are converted. A raw
    ``current_power`` field is preserved separately because firmware/library
    variants may expose it in different units.
    """
    power_mw = _number(_first(payload, "power_mw"))
    voltage_mv = _number(_first(payload, "voltage_mv"))
    current_ma = _number(_first(payload, "current_ma"))
    today_wh = _number(_first(payload, "today_energy"))
    month_wh = _number(_first(payload, "month_energy"))
    relay_on = _bool(_first(payload, "device_on", "is_on", "relay_on"))
    current_power_raw = _number(_first(payload, "current_power"))

    return {
        "schema_version": "1.0.0",
        "measurement_kind": "physical_telemetry",
        "source": "tapo-p110/python-kasa-readonly",
        "captured_at": timestamp,
        "alias": alias,
        "relay_on": relay_on,
        "power_w": None if power_mw is None else power_mw / 1_000.0,
        "voltage_v": None if voltage_mv is None else voltage_mv / 1_000.0,
        "current_a": None if current_ma is None else current_ma / 1_000.0,
        "energy_today_kwh": None if today_wh is None else today_wh / 1_000.0,
        "energy_month_kwh": None if month_wh is None else month_wh / 1_000.0,
        "unparsed_current_power_raw": current_power_raw,
        "limitations": [
            "Low-cadence smart-plug telemetry; not waveform or power-quality data.",
            "Accuracy and update cadence require device-specific characterization.",
            "No relay command is implemented by this probe.",
        ],
    }


def _canonical_json_bytes(payload: Mapping[str, Any]) -> bytes:
    return (
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def _safe_stamp(timestamp: str) -> str:
    return (
        timestamp.replace(":", "")
        .replace("+", "p")
        .replace("-", "")
        .replace(".", "")
    )


def write_capture(
    payload: Mapping[str, Any],
    *,
    alias: str,
    captured_at: str,
    raw_dir: Path,
    public_dir: Path,
) -> dict[str, str]:
    """Write immutable raw JSON and a redacted public telemetry record."""
    alias = validate_alias(alias)
    raw_dir.mkdir(parents=True, exist_ok=True)
    public_dir.mkdir(parents=True, exist_ok=True)
    stamp = _safe_stamp(captured_at)

    raw_bytes = _canonical_json_bytes(payload)
    raw_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    raw_path = raw_dir / f"{stamp}_{alias}_raw.json"
    raw_path.write_bytes(raw_bytes)
    os.chmod(raw_path, 0o600)

    public = normalize_measurement(payload, timestamp=captured_at, alias=alias)
    public["raw_sha256"] = raw_sha256
    public_path = public_dir / f"{stamp}_{alias}_telemetry.json"
    public_path.write_text(
        json.dumps(public, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    return {
        "raw_path": str(raw_path),
        "public_path": str(public_path),
        "raw_sha256": raw_sha256,
    }


def query_kasa_state(host: str, *, timeout_s: int = 20) -> Mapping[str, Any]:
    """Query a device using the read-only python-kasa CLI state command."""
    if shutil.which("kasa") is None:
        raise RuntimeError("python-kasa CLI 'kasa' was not found in PATH")
    if not os.getenv("KASA_USERNAME") or not os.getenv("KASA_PASSWORD"):
        raise RuntimeError("KASA_USERNAME and KASA_PASSWORD must be set")

    completed = subprocess.run(
        build_kasa_command(host),
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout_s,
        env=os.environ.copy(),
    )
    if completed.returncode != 0:
        stderr = completed.stderr.strip() or "no stderr"
        raise RuntimeError(f"kasa state failed with rc={completed.returncode}: {stderr}")
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("kasa did not return strict JSON") from exc
    if not isinstance(payload, Mapping):
        raise RuntimeError("kasa JSON root must be an object")
    return payload


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, help="Read JSON fixture instead of LAN")
    parser.add_argument("--host", default=os.getenv("TAPO_HOST"))
    parser.add_argument("--alias", default=os.getenv("TAPO_ALIAS", "x9-power"))
    parser.add_argument("--output-root", type=Path, default=Path("./tapo-captures"))
    parser.add_argument("--timeout", type=int, default=20)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    captured_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if args.fixture:
        payload = json.loads(args.fixture.read_text(encoding="utf-8"))
    else:
        if not args.host:
            raise SystemExit("--host or TAPO_HOST is required")
        payload = query_kasa_state(args.host, timeout_s=args.timeout)

    result = write_capture(
        payload,
        alias=args.alias,
        captured_at=captured_at,
        raw_dir=args.output_root / "private_raw",
        public_dir=args.output_root / "public_samples",
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
