import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

from src.validation.leakage_guard import validate_prediction_features

valid = {
    "episode_id": "EP-001",
    "feature_values": {
        "cpu_utilization": 72.5,
        "memory_pressure": 0.42
    }
}

invalid_cases = [
    {"feature_values": {"label_value": "MALICIOUS"}},
    {"feature_values": {"ground_truth_ref": "TRUTH-001"}},
    {"feature_values": {"scenario_family_id": "S5"}},
    {"feature_values": {"nested": {"attack_variant_id": "VAR-01"}}},
    {"feature_values": {"task_name": "T1"}},
    {"feature_values": {"intervention_ref": "INT-001"}}
]

import pytest


def test_legitimate_prediction_features_accepted():
    result, violations = validate_prediction_features(valid)
    assert result, violations


@pytest.mark.parametrize("record", invalid_cases)
def test_prohibited_prediction_features_rejected(record):
    result, violations = validate_prediction_features(record)
    assert not result, violations


@pytest.mark.parametrize("record", [
    None,
    [],
    "feature-record",
    123,
])
def test_invalid_prediction_record_types_rejected(record):
    valid_result, violations = validate_prediction_features(record)
    assert not valid_result
    assert violations == ["Feature record must be an object"]


def test_prohibited_field_nested_inside_list_rejected():
    record = {
        "feature_values": [
            {"cpu_utilization": 72.5},
            {"nested": [{"ground_truth_label": "MALICIOUS"}]},
        ]
    }

    valid_result, violations = validate_prediction_features(record)
    assert not valid_result
    assert violations


def test_legitimate_fields_inside_nested_lists_accepted():
    record = {
        "feature_values": [
            {"cpu_utilization": 72.5},
            {"memory_pressure": 0.42},
        ]
    }

    valid_result, violations = validate_prediction_features(record)
    assert valid_result, violations
