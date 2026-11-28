import json
import stat
import tempfile
import unittest
from pathlib import Path

from tapo_p110_readonly import (
    build_kasa_command,
    normalize_measurement,
    write_capture,
)


class TapoP110ReadonlyTests(unittest.TestCase):
    def test_build_command_is_read_only_and_contains_no_credentials(self):
        command = build_kasa_command("192.0.2.61")
        self.assertEqual(
            command,
            ["kasa", "--host", "192.0.2.61", "--json", "state"],
        )
        joined = " ".join(command).lower()
        self.assertNotIn("password", joined)
        self.assertNotIn("username", joined)
        self.assertNotIn(" off", joined)
        self.assertNotIn(" on", joined)
        self.assertNotIn("toggle", joined)

    def test_normalizes_only_fields_with_explicit_units(self):
        payload = {
            "result": {
                "get_emeter_data": {
                    "power_mw": 141_916,
                    "voltage_mv": 127_700,
                    "current_ma": 590,
                },
                "get_energy_usage": {
                    "today_energy": 1_102,
                    "month_energy": 24_842,
                    "current_power": 141_916,
                },
                "device_info": {
                    "device_on": True,
                    "ip": "192.0.2.61",
                    "mac": "AA-BB-CC-DD-EE-FF",
                    "ssid": "PRIVATE-NET",
                    "device_id": "SECRET-ID",
                },
            }
        }
        sample = normalize_measurement(
            payload,
            timestamp="2026-11-28T21:30:00+00:00",
            alias="x9-power",
        )
        self.assertEqual(sample["power_w"], 141.916)
        self.assertEqual(sample["voltage_v"], 127.7)
        self.assertEqual(sample["current_a"], 0.59)
        self.assertEqual(sample["energy_today_kwh"], 1.102)
        self.assertEqual(sample["energy_month_kwh"], 24.842)
        self.assertTrue(sample["relay_on"])
        self.assertNotIn("ip", json.dumps(sample).lower())
        self.assertNotIn("mac", json.dumps(sample).lower())
        self.assertNotIn("ssid", json.dumps(sample).lower())
        self.assertNotIn("secret-id", json.dumps(sample).lower())
        self.assertEqual(sample["unparsed_current_power_raw"], 141_916)

    def test_missing_measurements_are_null_not_invented(self):
        sample = normalize_measurement(
            {"result": {"device_info": {"device_on": False}}},
            timestamp="2026-11-28T21:30:00+00:00",
            alias="x9-power",
        )
        self.assertFalse(sample["relay_on"])
        self.assertIsNone(sample["power_w"])
        self.assertIsNone(sample["voltage_v"])
        self.assertIsNone(sample["current_a"])
        self.assertIsNone(sample["energy_today_kwh"])
        self.assertIsNone(sample["energy_month_kwh"])

    def test_write_capture_rejects_path_like_aliases(self):
        payload = {"result": {"get_emeter_data": {"power_mw": 5_000}}}
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            with self.assertRaises(ValueError):
                write_capture(
                    payload,
                    alias="../escape",
                    captured_at="2026-11-28T21:30:00+00:00",
                    raw_dir=base / "private_raw",
                    public_dir=base / "public_samples",
                )
            self.assertFalse((base.parent / "escape").exists())

    def test_write_capture_preserves_raw_hash_and_private_permissions(self):
        payload = {"result": {"get_emeter_data": {"power_mw": 5_000}}}
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            result = write_capture(
                payload,
                alias="x9-power",
                captured_at="2026-11-28T21:30:00+00:00",
                raw_dir=base / "private_raw",
                public_dir=base / "public_samples",
            )
            raw_path = Path(result["raw_path"])
            public_path = Path(result["public_path"])
            self.assertTrue(raw_path.exists())
            self.assertTrue(public_path.exists())
            self.assertEqual(stat.S_IMODE(raw_path.stat().st_mode), 0o600)
            public = json.loads(public_path.read_text(encoding="utf-8"))
            self.assertEqual(public["raw_sha256"], result["raw_sha256"])
            self.assertEqual(public["power_w"], 5.0)
            self.assertNotIn("192.", public_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
