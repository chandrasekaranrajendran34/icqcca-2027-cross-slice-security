"""Software-only tests for episode and cross-record integrity."""

import os
import sys
import copy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

from src.validation.record_integrity import (
    validate_episode_collection,
    validate_cross_records,
)

episode = {
    "episode_id": "EP-001",
    "source_slice_id": "SLICE_A",
    "target_slice_id": "SLICE_B",
    "direction": "A_TO_B",
    "start_time_utc": "2026-12-31T10:00:00Z",
    "end_time_utc": "2026-12-31T10:10:00Z"
}

telemetry = [{
    "observation_id": "OBS-001",
    "episode_id": "EP-001",
    "timestamp_utc": "2026-12-31T10:01:00Z"
}]

windows = [{
    "window_id": "WIN-001",
    "episode_id": "EP-001",
    "window_start_utc": "2026-12-31T10:00:00Z",
    "window_end_utc": "2026-12-31T10:05:00Z",
    "feature_availability_time_utc": "2026-12-31T10:05:00Z"
}]

truth = [{
    "truth_record_id": "TRUTH-001",
    "episode_id": "EP-001"
}]

tests = [
    ("valid episode", lambda: validate_episode_collection([episode])[0]),
    ("valid cross-record references",
     lambda: validate_cross_records([episode], telemetry, windows, truth)[0]),
    ("duplicate episode ID",
     lambda: not validate_episode_collection([episode, episode])[0]),
    ("identical source and target",
     lambda: not validate_episode_collection([
         dict(episode, target_slice_id="SLICE_A")
     ])[0]),
    ("invalid direction",
     lambda: not validate_episode_collection([
         dict(episode, direction="A_TO_C")
     ])[0]),
    ("missing timezone",
     lambda: not validate_episode_collection([
         dict(episode, start_time_utc="2026-12-31T10:00:00")
     ])[0]),
    ("non-UTC timestamp",
     lambda: not validate_episode_collection([
         dict(episode, start_time_utc="2026-12-31T10:00:00+05:30")
     ])[0]),
    ("reversed timestamps",
     lambda: not validate_episode_collection([
         dict(episode, start_time_utc="2026-12-31T10:20:00Z")
     ])[0]),
    ("unknown telemetry episode",
     lambda: not validate_cross_records(
         [episode], [dict(telemetry[0], episode_id="EP-999")],
         windows, truth
     )[0]),
    ("duplicate observation ID",
     lambda: not validate_cross_records(
         [episode], telemetry + telemetry, windows, truth
     )[0]),
    ("unknown window episode",
     lambda: not validate_cross_records(
         [episode], telemetry,
         [dict(windows[0], episode_id="EP-999")], truth
     )[0]),
    ("unknown truth episode",
     lambda: not validate_cross_records(
         [episode], telemetry, windows,
         [dict(truth[0], episode_id="EP-999")]
     )[0]),
]

tests.extend([
    ("invalid telemetry timestamp",
     lambda: not validate_cross_records(
         [episode],
         [dict(telemetry[0], timestamp_utc="not-a-date")],
         windows, truth
     )[0]),

    ("missing telemetry timestamp",
     lambda: not validate_cross_records(
         [episode],
         [{k: v for k, v in telemetry[0].items()
           if k != "timestamp_utc"}],
         windows, truth
     )[0]),

    ("reversed feature-window timestamps",
     lambda: not validate_cross_records(
         [episode], telemetry,
         [dict(windows[0],
               window_start_utc="2026-12-31T10:06:00Z")],
         truth
     )[0]),

    ("invalid feature availability timestamp",
     lambda: not validate_cross_records(
         [episode], telemetry,
         [dict(windows[0],
               feature_availability_time_utc="invalid")],
         truth
     )[0]),
])

import pytest


@pytest.mark.parametrize("name,check", tests)
def test_record_integrity(name, check):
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
    print("D7.1 CROSS-RECORD TESTS:",
          "PASS" if failed == 0 else "FAIL")


@pytest.mark.parametrize("reference", [
    ["EP-001"],
    {"id": "EP-001"},
    None,
    ""
])
def test_malformed_episode_references_are_rejected(reference):
    from src.validation.record_integrity import validate_references

    valid, reason = validate_references(
        [{"episode_id": "EP-001"}],
        [{"episode_id": reference}],
        "episode_id"
    )
    assert not valid
    assert reason == "Invalid or missing episode reference"


@pytest.mark.parametrize("bad_record", [
    None,
    ["EP-001"],
    "EP-001",
])
def test_malformed_episode_records_are_rejected(bad_record):
    valid, reason = validate_episode_collection([bad_record])
    assert not valid
    assert reason == "Episode IDs missing or duplicated"


@pytest.mark.parametrize("bad_record", [
    None,
    ["OBS-001"],
    "OBS-001",
])
def test_malformed_telemetry_records_are_rejected(bad_record):
    valid, reason = validate_cross_records(
        [episode], [bad_record], windows, truth
    )
    assert not valid
    assert reason == "Observation IDs missing or duplicated"


@pytest.mark.parametrize(
    "field,bad_value",
    [
        ("source_slice_id", ["SLICE_A"]),
        ("source_slice_id", {"id": "SLICE_A"}),
        ("source_slice_id", 123),
        ("source_slice_id", ""),
        ("target_slice_id", ["SLICE_B"]),
        ("target_slice_id", {"id": "SLICE_B"}),
        ("target_slice_id", 123),
        ("target_slice_id", ""),
    ],
)
def test_malformed_slice_identifiers_are_rejected(field, bad_value):
    valid, reason = validate_episode_collection([
        dict(episode, **{field: bad_value})
    ])
    assert not valid
    assert reason == "Source or target slice missing or invalid"
