"""Integrated structural and decision-time leakage tests."""

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

from src.validation.leakage_guard import validate_prediction_context

features = {
    "feature_values": {
        "cpu_utilization": 65.0,
        "memory_utilization": 72.0
    }
}

window = {
    "window_id": "WIN-001",
    "window_end_utc": "2026-12-31T10:05:00Z",
    "feature_availability_time_utc": "2026-12-31T10:05:10Z"
}

decision = {
    "decision_id": "DEC-001",
    "decision_time_utc": "2026-12-31T10:06:00Z"
}


tests = [
    ("valid prediction context", lambda: validate_prediction_context(
        features, window, decision)[0]),

    ("structural leakage rejected", lambda: not validate_prediction_context(
        {"feature_values": {"label_value": "MALICIOUS"}},
        window, decision)[0]),

    ("future availability rejected", lambda: not validate_prediction_context(
        features,
        dict(window,
             feature_availability_time_utc="2026-12-31T10:07:00Z"),
        decision)[0]),

    ("future window rejected", lambda: not validate_prediction_context(
        features,
        dict(window, window_end_utc="2026-12-31T10:07:00Z"),
        decision)[0]),

    ("invalid decision timestamp rejected",
     lambda: not validate_prediction_context(
         features, window,
         dict(decision, decision_time_utc="invalid"))[0]),
]

import pytest


@pytest.mark.parametrize("name,check", tests)
def test_prediction_context(name, check):
    assert check(), name


if __name__ == "__main__":
    passed = 0
    failed = 0

    for name, check in tests:
        try:
            if check():
                print("PASS:", name)
                passed += 1
            else:
                print("FAIL:", name)
                failed += 1
        except Exception as exc:
            print("ERROR:", name, str(exc))
            failed += 1

    print("TOTAL:", len(tests))
    print("PASSED:", passed)
    print("FAILED:", failed)
    print("D7.1 INTEGRATED PREDICTION CONTEXT TESTS:",
          "PASS" if failed == 0 else "FAIL")
