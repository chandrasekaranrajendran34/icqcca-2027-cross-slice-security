"""D7.2 additional negative and boundary integration tests."""

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

from src.validation.record_integrity import validate_cross_records
from src.validation.decision_claim_integrity import (
    validate_decision_claim_integrity,
)
from src.validation.split_integrity import validate_split_integrity


EPISODES = [
    {
        "episode_id": "EP-001",
        "group_id": "G1",
        "source_slice_id": "SLICE_A",
        "target_slice_id": "SLICE_B",
        "direction": "A_TO_B",
        "start_time_utc": "2026-12-31T10:00:00Z",
        "end_time_utc": "2026-12-31T10:10:00Z",
    },
    {
        "episode_id": "EP-002",
        "group_id": "G2",
        "source_slice_id": "SLICE_A",
        "target_slice_id": "SLICE_C",
        "direction": "A_TO_B",
        "start_time_utc": "2026-12-31T11:00:00Z",
        "end_time_utc": "2026-12-31T11:10:00Z",
    },
]

WINDOWS = [
    {
        "window_id": "WIN-001",
        "episode_id": "EP-001",
        "window_start_utc": "2026-12-31T10:00:00Z",
        "window_end_utc": "2026-12-31T10:05:00Z",
        "feature_availability_time_utc": "2026-12-31T10:05:10Z",
    },
    {
        "window_id": "WIN-002",
        "episode_id": "EP-002",
        "window_start_utc": "2026-12-31T11:00:00Z",
        "window_end_utc": "2026-12-31T11:05:00Z",
        "feature_availability_time_utc": "2026-12-31T11:05:10Z",
    },
]

DECISION = {
    "decision_id": "DEC-001",
    "episode_id": "EP-001",
    "window_id": "WIN-001",
    "decision_time_utc": "2026-12-31T10:06:00Z",
    "evidence_refs": ["EVID-001"],
}

CLAIM = {
    "claim_id": "CLAIM-001",
    "decision_id": "DEC-001",
    "episode_id": "EP-001",
    "evidence_refs": ["EVID-001"],
}

TELEMETRY = [{
    "observation_id": "OBS-001",
    "episode_id": "EP-001",
    "timestamp_utc": "2026-12-31T10:01:00Z",
}]

TRUTH = [{
    "truth_record_id": "TRUTH-001",
    "episode_id": "EP-001",
}]


def test_decision_rejects_window_from_another_episode():
    decision = dict(DECISION, window_id="WIN-002")
    valid, reason = validate_decision_claim_integrity(
        EPISODES, WINDOWS, [decision], [CLAIM], ["EVID-001"]
    )
    assert not valid
    assert reason == "Decision window belongs to another episode"


def test_claim_rejects_unknown_decision():
    claim = dict(CLAIM, decision_id="DEC-999")
    valid, reason = validate_decision_claim_integrity(
        EPISODES, WINDOWS, [DECISION], [claim], ["EVID-001"]
    )
    assert not valid
    assert reason == "Claim references unknown decision"


def test_claim_rejects_unknown_evidence():
    claim = dict(CLAIM, evidence_refs=["EVID-999"])
    valid, reason = validate_decision_claim_integrity(
        EPISODES, WINDOWS, [DECISION], [claim], ["EVID-001"]
    )
    assert not valid
    assert reason == "Unknown claim evidence reference"


def test_cross_record_validation_rejects_duplicate_observation_id():
    telemetry = TELEMETRY + [dict(TELEMETRY[0])]
    valid, reason = validate_cross_records(
        EPISODES[:1], telemetry, WINDOWS[:1], TRUTH
    )
    assert not valid
    assert reason == "Observation IDs missing or duplicated"


def test_cross_record_validation_rejects_invalid_feature_availability():
    windows = [dict(
        WINDOWS[0],
        feature_availability_time_utc="not-a-timestamp",
    )]
    valid, reason = validate_cross_records(
        EPISODES[:1], TELEMETRY, windows, TRUTH
    )
    assert not valid
    assert reason == "Invalid feature availability timestamp"


def test_cross_record_validation_rejects_missing_feature_availability_only_at_prediction_stage():
    window = dict(WINDOWS[0])
    del window["feature_availability_time_utc"]

    valid, reason = validate_cross_records(
        EPISODES[:1], TELEMETRY, [window], TRUTH
    )
    assert valid, reason

    from src.validation.decision_time_guard import (
        validate_feature_availability_at_decision,
    )

    valid, violations = validate_feature_availability_at_decision(
        window, DECISION
    )
    assert not valid
    assert "Invalid or missing feature availability timestamp" in violations


def test_independent_split_versions_allow_different_partitions():
    splits = [
        {
            "split_record_id": "SP-001",
            "episode_id": "EP-001",
            "group_id": "G1",
            "partition": "TRAIN",
            "split_version": "V1",
        },
        {
            "split_record_id": "SP-002",
            "episode_id": "EP-001",
            "group_id": "G1",
            "partition": "TEST",
            "split_version": "V2",
        },
    ]

    valid, reason = validate_split_integrity(EPISODES[:1], splits)
    assert valid, reason
