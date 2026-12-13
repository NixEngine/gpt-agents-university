"""Run the producer's targeted tests and preserve their complete named results."""
from pathlib import Path
import datetime
import hashlib
import io
import json
import sys
import unittest


class Results(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.successful_cases = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.successful_cases.append(test.id())


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    suite = unittest.defaultTestLoader.discover(str(root), pattern="test_temporal_ledger.py")
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2, resultclass=Results).run(suite)
    report = {
        "producer": "GPT /root/rap1_c18_r024",
        "kind": "producer_targeted_tests_not_independent_review",
        "recorded_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "python": sys.version,
        "code_sha256": hashlib.sha256((root / "temporal_ledger.py").read_bytes()).hexdigest(),
        "tests_sha256": hashlib.sha256((root / "test_temporal_ledger.py").read_bytes()).hexdigest(),
        "tests_run": result.testsRun,
        "successful": result.wasSuccessful(),
        "passed_cases": result.successful_cases,
        "failures": [{"test": str(t), "detail": detail} for t, detail in result.failures],
        "errors": [{"test": str(t), "detail": detail} for t, detail in result.errors],
        "skipped": [{"test": str(t), "reason": reason} for t, reason in result.skipped],
    }
    (root / "TESTES_PRODUTOR.txt").write_text(log.getvalue(), encoding="utf-8")
    (root / "TESTES_PRODUTOR.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"tests_run": result.testsRun, "successful": result.wasSuccessful()}))
    sys.exit(0 if result.wasSuccessful() else 1)
