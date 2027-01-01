"""D7.2 JSON Schema-to-record integration tests."""

import os
import sys
import copy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

import pytest

from src.validation.schema_validator import (
    SCHEMA_FILES,
    load_schema,
    validate_record,
    validate_all_schema_definitions,
)


VALID_RECORDS = {
    "scenario_manifest.schema.json": {
        "episode_id": "EP-001",
        "scenario_family_id": "S2",
        "source_slice_id": "SLICE_A",
        "target_slice_id": "SLICE_B",
        "direction": "A_TO_B",
        "environment_id": "ENV-001",
        "group_id": "GROUP-001",
    },
    "episode_registry.schema.json": {
        "episode_id": "EP-001",
        "source_slice_id": "SLICE_A",
        "target_slice_id": "SLICE_B",
        "environment_id": "ENV-001",
        "group_id": "GROUP-001",
        "manifest_ref": "MANIFEST-001",
        "start_time_utc": "2026-12-31T10:00:00Z",
        "end_time_utc": "2026-12-31T10:10:00Z",
    },
    "telemetry_observation.schema.json": {
        "observation_id": "OBS-001",
        "episode_id": "EP-001",
        "timestamp_utc": "2026-12-31T10:01:00Z",
        "metric_name": "cpu_utilization",
        "metric_value": 65.0,
        "measurement_point": "SLICE_A",
    },
    "feature_window.schema.json": {
        "window_id": "WIN-001",
        "episode_id": "EP-001",
        "window_start_utc": "2026-12-31T10:00:00Z",
        "window_end_utc": "2026-12-31T10:05:00Z",
        "feature_set_version": "FV1",
        "feature_values": {"cpu_utilization": 65.0},
        "feature_availability_time_utc": "2026-12-31T10:05:10Z",
    },
    "ground_truth_label.schema.json": {
        "truth_record_id": "TRUTH-001",
        "episode_id": "EP-001",
        "task_name": "T1",
        "label_value": "BENIGN",
        "label_source_ref": "SOURCE-001",
    },
    "decision_evidence_record.schema.json": {
        "decision_id": "DEC-001",
        "episode_id": "EP-001",
        "decision_time_utc": "2026-12-31T10:06:00Z",
        "decision_type": "CLASSIFICATION",
        "decision_value": "BENIGN",
        "evidence_refs": ["EVID-001"],
    },
    "explanation_claim.schema.json": {
        "claim_id": "CLAIM-001",
        "decision_id": "DEC-001",
        "episode_id": "EP-001",
        "claim_type": "RESOURCE_CONTENTION",
        "claim_text": "Shared resource contention was observed.",
        "evidence_refs": ["EVID-001"],
    },
    "split_manifest.schema.json": {
        "split_record_id": "SP-001",
        "episode_id": "EP-001",
        "group_id": "GROUP-001",
        "partition": "TRAIN",
        "split_version": "V1",
    },
}


TIMESTAMP_FIELDS = {
    "episode_registry.schema.json": "start_time_utc",
    "telemetry_observation.schema.json": "timestamp_utc",
    "feature_window.schema.json": "window_start_utc",
    "ground_truth_label.schema.json": "created_at_utc",
    "decision_evidence_record.schema.json": "decision_time_utc",
}


def test_all_schema_definitions_are_valid():
    results = validate_all_schema_definitions()
    assert len(results) == len(SCHEMA_FILES)
    assert all(valid for _, valid, _ in results), results


@pytest.mark.parametrize(
    "schema_name",
    SCHEMA_FILES,
)
def test_valid_representative_record(schema_name):
    valid, errors = validate_record(
        copy.deepcopy(VALID_RECORDS[schema_name]),
        schema_name,
    )
    assert valid, errors


@pytest.mark.parametrize(
    "schema_name",
    SCHEMA_FILES,
)
def test_missing_required_field_is_rejected(schema_name):
    schema = load_schema(schema_name)
    record = copy.deepcopy(VALID_RECORDS[schema_name])
    required_field = schema["required"][0]
    del record[required_field]

    valid, errors = validate_record(record, schema_name)
    assert not valid
    assert errors


@pytest.mark.parametrize(
    "schema_name,field",
    list(TIMESTAMP_FIELDS.items()),
)
def test_invalid_timestamp_is_rejected(schema_name, field):
    record = copy.deepcopy(VALID_RECORDS[schema_name])
    record[field] = "not-a-valid-timestamp"

    valid, errors = validate_record(record, schema_name)
    assert not valid
    assert errors


@pytest.mark.parametrize(
    "schema_name,field",
    list(TIMESTAMP_FIELDS.items()),
)
def test_non_utc_timestamp_offset_is_rejected(schema_name, field):
    record = copy.deepcopy(VALID_RECORDS[schema_name])
    record[field] = "2026-12-31T10:00:00+05:30"

    valid, errors = validate_record(record, schema_name)
    assert not valid
    assert errors


@pytest.mark.parametrize(
    "task_name,label_value",
    [
        ("T1", "PRESENT"),
        ("T2", "MALICIOUS"),
        ("T3", "RESOLVED"),
        ("T4", "OBSERVED"),
        ("T5", "BENIGN"),
    ],
)
def test_ground_truth_rejects_task_label_mismatch(task_name, label_value):
    record = copy.deepcopy(
        VALID_RECORDS["ground_truth_label.schema.json"]
    )
    record["task_name"] = task_name
    record["label_value"] = label_value

    valid, errors = validate_record(
        record,
        "ground_truth_label.schema.json",
    )
    assert not valid
    assert errors


def test_nested_utc_like_metadata_is_not_treated_as_timestamp():
    record = copy.deepcopy(
        VALID_RECORDS["telemetry_observation.schema.json"]
    )
    record["metadata"] = {"external_utc": "vendor-specific-value"}

    valid, errors = validate_record(
        record, "telemetry_observation.schema.json"
    )
    assert valid, errors


@pytest.mark.parametrize(
    "schema_name",
    [
        "../requirements.txt",
        "unknown.schema.json",
        "",
        None,
        123,
    ],
)
def test_unregistered_schema_names_are_rejected(schema_name):
    with pytest.raises(ValueError, match="Unregistered schema name"):
        load_schema(schema_name)


@pytest.mark.parametrize(
    "schema_name,field",
    [
        ("episode_registry.schema.json", "start_time_utc"),
        ("episode_registry.schema.json", "end_time_utc"),
        ("telemetry_observation.schema.json", "timestamp_utc"),
        ("feature_window.schema.json", "window_start_utc"),
        ("feature_window.schema.json", "window_end_utc"),
        ("feature_window.schema.json", "feature_availability_time_utc"),
        ("ground_truth_label.schema.json", "created_at_utc"),
        ("decision_evidence_record.schema.json", "decision_time_utc"),
    ],
)
def test_all_registered_timestamp_fields_reject_non_utc_offsets(
    schema_name, field
):
    record = copy.deepcopy(VALID_RECORDS[schema_name])
    record[field] = "2026-12-31T10:00:00+05:30"

    valid, errors = validate_record(record, schema_name)
    assert not valid
    assert errors
