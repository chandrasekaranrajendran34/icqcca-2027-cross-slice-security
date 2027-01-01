"""Software-only tests for D5 T1-T5 label semantics."""

import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

from src.ground_truth.label_validator import validate_label_record

valid_cases = [
    {"task_name": "T1", "label_value": "BENIGN"},
    {"task_name": "T1", "label_value": "MALICIOUS"},
    {"task_name": "T1", "label_value": "UNKNOWN"},
    {"task_name": "T2", "label_value": "PRESENT"},
    {"task_name": "T2", "label_value": "ABSENT"},
    {"task_name": "T2", "label_value": "UNKNOWN"},
    {"task_name": "T3", "label_value": "OBSERVED"},
    {"task_name": "T3", "label_value": "NOT_OBSERVED"},
    {"task_name": "T3", "label_value": "INDETERMINATE"},
    {"task_name": "T4", "label_value": "RESOLVED"},
    {"task_name": "T4", "label_value": "ABSTAIN"},
    {"task_name": "T4", "label_value": "INDETERMINATE"},
    {"task_name": "T5", "label_value": "SUPPORTED"},
    {"task_name": "T5", "label_value": "CONTRADICTED"},
    {"task_name": "T5", "label_value": "UNVERIFIABLE"},
    {"task_name": "T5", "label_value": "INDETERMINATE"}
]

invalid_cases = [
    {"task_name": "T1", "label_value": "OBSERVED"},
    {"task_name": "T2", "label_value": "MALICIOUS"},
    {"task_name": "T3", "label_value": "PRESENT"},
    {"task_name": "T4", "label_value": "SUPPORTED"},
    {"task_name": "T5", "label_value": "BENIGN"},
    {"task_name": "T9", "label_value": "UNKNOWN"},
    {"task_name": "T1", "label_value": None},
    {"task_name": "T1", "label_value": "UNKNOWN_VALUE"},
    {}
]

import pytest


@pytest.mark.parametrize("record", valid_cases)
def test_valid_label_records(record):
    valid, reason = validate_label_record(record)
    assert valid, reason


@pytest.mark.parametrize("record", invalid_cases)
def test_invalid_label_records(record):
    valid, reason = validate_label_record(record)
    assert not valid, reason


@pytest.mark.parametrize("task", [["T1"], {"value": "T1"}])
def test_malformed_task_name_type_is_rejected(task):
    valid, reason = validate_label_record({
        "task_name": task,
        "label_value": "BENIGN"
    })
    assert not valid
    assert reason == "task_name must be a string"
