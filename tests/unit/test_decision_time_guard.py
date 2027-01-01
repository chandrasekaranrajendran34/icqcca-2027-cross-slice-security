"""Software-only tests for decision-time feature availability."""

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

from src.validation.decision_time_guard import (
    validate_feature_availability_at_decision,
)

window = {
    "window_id": "WIN-001",
    "window_end_utc": "2026-12-31T10:05:00Z",
    "feature_availability_time_utc": "2026-12-31T10:05:10Z",
}

decision = {
    "decision_id": "DEC-001",
    "decision_time_utc": "2026-12-31T10:06:00Z",
}


def check(feature_window=None, decision_record=None):
    return validate_feature_availability_at_decision(
        window if feature_window is None else feature_window,
        decision if decision_record is None else decision_record
    )[0]


tests = [
    ("valid feature availability", lambda: check()),

    ("availability after decision", lambda: not check(
        feature_window=dict(
            window,
            feature_availability_time_utc="2026-12-31T10:07:00Z"
        )
    )),

    ("window ends after decision", lambda: not check(
        feature_window=dict(
            window,
            window_end_utc="2026-12-31T10:07:00Z"
        )
    )),

    ("availability exactly at decision", lambda: check(
        feature_window=dict(
            window,
            feature_availability_time_utc="2026-12-31T10:06:00Z"
        )
    )),

    ("window ends exactly at decision", lambda: check(
        feature_window=dict(
            window,
            window_end_utc="2026-12-31T10:06:00Z"
        )
    )),

    ("missing decision timestamp", lambda: not check(
        decision_record={"decision_id": "DEC-001"}
    )),

    ("invalid decision timestamp", lambda: not check(
        decision_record=dict(
            decision,
            decision_time_utc="invalid"
        )
    )),

    ("missing availability timestamp", lambda: not check(
        feature_window={
            "window_end_utc": "2026-12-31T10:05:00Z"
        }
    )),

    ("invalid availability timestamp", lambda: not check(
        feature_window=dict(
            window,
            feature_availability_time_utc="invalid"
        )
    )),

    ("missing window end", lambda: not check(
        feature_window={
            "feature_availability_time_utc": "2026-12-31T10:05:00Z"
        }
    )),

    ("invalid window end", lambda: not check(
        feature_window=dict(
            window,
            window_end_utc="invalid"
        )
    )),
]

import pytest


@pytest.mark.parametrize("name,check_case", tests)
def test_decision_time_guard(name, check_case):
    assert check_case(), name


if __name__ == "__main__":
    passed = 0
    failed = 0

    for name, check_case in tests:
        try:
            if check_case():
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
    print("D7.1 DECISION-TIME TESTS:",
          "PASS" if failed == 0 else "FAIL")


@pytest.mark.parametrize("timestamp", [
    "2026-12-31T10:06:00+05:30",
    "2026-12-31T10:06:00-05:00",
])
def test_non_utc_decision_timestamp_rejected(timestamp):
    valid, errors = validate_feature_availability_at_decision(
        window,
        dict(decision, decision_time_utc=timestamp)
    )
    assert not valid


@pytest.mark.parametrize("field", [
    "feature_availability_time_utc",
    "window_end_utc",
])
def test_non_utc_feature_window_timestamp_rejected(field):
    valid, errors = validate_feature_availability_at_decision(
        dict(window, **{field: "2026-12-31T10:05:00+05:30"}),
        decision
    )
    assert not valid


@pytest.mark.parametrize("timestamp", [
    123,
    [],
    {},
])
def test_malformed_decision_timestamp_types_rejected(timestamp):
    valid, errors = validate_feature_availability_at_decision(
        window,
        dict(decision, decision_time_utc=timestamp)
    )
    assert not valid
