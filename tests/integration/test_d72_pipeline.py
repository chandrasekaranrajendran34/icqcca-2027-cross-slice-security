"""D7.2 integrated validation pipeline tests."""

import os
import sys
import copy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

from src.validation.record_integrity import validate_cross_records
from src.validation.decision_claim_integrity import (
    validate_decision_claim_integrity,
)
from src.validation.leakage_guard import validate_prediction_context
from src.validation.split_integrity import validate_split_integrity


EPISODES = [{
    "episode_id": "EP-001",
    "group_id": "GROUP-001",
    "source_slice_id": "SLICE_A",
    "target_slice_id": "SLICE_B",
    "direction": "A_TO_B",
    "start_time_utc": "2026-12-31T10:00:00Z",
    "end_time_utc": "2026-12-31T10:10:00Z",
}]

TELEMETRY = [{
    "observation_id": "OBS-001",
    "episode_id": "EP-001",
    "timestamp_utc": "2026-12-31T10:01:00Z",
}]

WINDOWS = [{
    "window_id": "WIN-001",
    "episode_id": "EP-001",
    "window_start_utc": "2026-12-31T10:00:00Z",
    "window_end_utc": "2026-12-31T10:05:00Z",
    "feature_availability_time_utc": "2026-12-31T10:05:10Z",
}]

TRUTH = [{
    "truth_record_id": "TRUTH-001",
    "episode_id": "EP-001",
}]

DECISIONS = [{
    "decision_id": "DEC-001",
    "episode_id": "EP-001",
    "window_id": "WIN-001",
    "decision_time_utc": "2026-12-31T10:06:00Z",
    "source_slice_id": "SLICE_A",
    "target_slice_id": "SLICE_B",
    "evidence_refs": ["EVID-001"],
}]

CLAIMS = [{
    "claim_id": "CLAIM-001",
    "decision_id": "DEC-001",
    "episode_id": "EP-001",
    "evidence_refs": ["EVID-001"],
}]

EVIDENCE_IDS = ["EVID-001"]

FEATURES = {
    "feature_values": {
        "cpu_utilization": 65.0,
        "memory_utilization": 72.0,
    }
}

SPLITS = [{
    "split_record_id": "SP-001",
    "episode_id": "EP-001",
    "group_id": "GROUP-001",
    "partition": "TRAIN",
    "split_version": "V1",
}]


def validate_pipeline(episodes=None, telemetry=None, windows=None,
                      truth=None, decisions=None, claims=None,
                      evidence_ids=None, features=None, splits=None):
    episodes = copy.deepcopy(EPISODES if episodes is None else episodes)
    telemetry = copy.deepcopy(TELEMETRY if telemetry is None else telemetry)
    windows = copy.deepcopy(WINDOWS if windows is None else windows)
    truth = copy.deepcopy(TRUTH if truth is None else truth)
    decisions = copy.deepcopy(DECISIONS if decisions is None else decisions)
    claims = copy.deepcopy(CLAIMS if claims is None else claims)
    evidence_ids = list(EVIDENCE_IDS if evidence_ids is None else evidence_ids)
    features = copy.deepcopy(FEATURES if features is None else features)
    splits = copy.deepcopy(SPLITS if splits is None else splits)

    valid, reason = validate_cross_records(
        episodes, telemetry, windows, truth
    )
    if not valid:
        return False, "Cross-record: " + reason

    valid, reason = validate_decision_claim_integrity(
        episodes, windows, decisions, claims, evidence_ids
    )
    if not valid:
        return False, "Decision-claim: " + reason

    valid, violations = validate_prediction_context(
        features, windows[0], decisions[0]
    )
    if not valid:
        return False, "Prediction-context: " + str(violations)

    valid, reason = validate_split_integrity(episodes, splits)
    if not valid:
        return False, "Split: " + reason

    return True, "D7.2 integrated pipeline valid"


def test_complete_valid_record_pipeline():
    valid, reason = validate_pipeline()
    assert valid, reason


def test_pipeline_rejects_unknown_telemetry_episode():
    telemetry = [dict(TELEMETRY[0], episode_id="EP-999")]
    valid, reason = validate_pipeline(telemetry=telemetry)
    assert not valid
    assert reason.startswith("Cross-record:")


def test_pipeline_rejects_unknown_decision_evidence():
    decisions = [dict(DECISIONS[0], evidence_refs=["EVID-999"])]
    valid, reason = validate_pipeline(decisions=decisions)
    assert not valid
    assert reason.startswith("Decision-claim:")


def test_pipeline_rejects_future_feature_availability():
    windows = [dict(
        WINDOWS[0],
        feature_availability_time_utc="2026-12-31T10:07:00Z",
    )]
    valid, reason = validate_pipeline(windows=windows)
    assert not valid
    assert reason.startswith("Prediction-context:")


def test_pipeline_rejects_ground_truth_feature_leakage():
    features = {
        "feature_values": {
            "cpu_utilization": 65.0,
            "ground_truth_label": "MALICIOUS",
        }
    }
    valid, reason = validate_pipeline(features=features)
    assert not valid
    assert reason.startswith("Prediction-context:")


def test_pipeline_rejects_group_split_contamination():
    episodes = copy.deepcopy(EPISODES)
    episodes.append(dict(
        EPISODES[0],
        episode_id="EP-002",
    ))

    splits = copy.deepcopy(SPLITS)
    splits.append({
        "split_record_id": "SP-002",
        "episode_id": "EP-002",
        "group_id": "GROUP-001",
        "partition": "TEST",
        "split_version": "V1",
    })

    valid, reason = validate_pipeline(
        episodes=episodes,
        splits=splits,
    )
    assert not valid
    assert reason.startswith("Split:")
