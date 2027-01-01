"""Standards-compliant JSON Schema validation utilities."""

import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from src.validation.record_integrity import parse_utc


SCHEMA_DIR = Path(__file__).resolve().parents[2] / "schemas"

SCHEMA_FILES = [
    "scenario_manifest.schema.json",
    "episode_registry.schema.json",
    "telemetry_observation.schema.json",
    "feature_window.schema.json",
    "ground_truth_label.schema.json",
    "decision_evidence_record.schema.json",
    "explanation_claim.schema.json",
    "split_manifest.schema.json",
]


UTC_TIMESTAMP_FIELDS = {
    "episode_registry.schema.json": (
        "start_time_utc",
        "end_time_utc",
    ),
    "telemetry_observation.schema.json": (
        "timestamp_utc",
    ),
    "feature_window.schema.json": (
        "window_start_utc",
        "window_end_utc",
        "feature_availability_time_utc",
    ),
    "ground_truth_label.schema.json": (
        "created_at_utc",
    ),
    "decision_evidence_record.schema.json": (
        "decision_time_utc",
    ),
}


def load_schema(schema_name):
    """Load and validate a registered Draft 2020-12 schema definition."""

    if not isinstance(schema_name, str) or schema_name not in SCHEMA_FILES:
        raise ValueError("Unregistered schema name: {!r}".format(schema_name))

    schema_path = SCHEMA_DIR / schema_name

    with schema_path.open("r", encoding="utf-8") as handle:
        schema = json.load(handle)

    Draft202012Validator.check_schema(schema)

    return schema


def validate_record(record, schema_name):
    """Validate one record against its named schema."""

    schema = load_schema(schema_name)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(record),
        key=lambda error: list(error.absolute_path)
    )

    if errors:
        return False, [
            "{}: {}".format(
                "/".join(str(part) for part in error.absolute_path),
                error.message
            )
            for error in errors
        ]

    utc_errors = []

    for field in UTC_TIMESTAMP_FIELDS.get(schema_name, ()):
        if field in record and parse_utc(record[field]) is None:
            utc_errors.append(
                "{}: timestamp must have an explicit UTC offset".format(field)
            )

    if utc_errors:
        return False, utc_errors

    return True, []


def validate_all_schema_definitions():
    """Check all registered schema definitions."""

    results = []

    for schema_name in SCHEMA_FILES:
        try:
            load_schema(schema_name)
            results.append((schema_name, True, "Valid Draft 2020-12 schema"))
        except Exception as exc:
            results.append((schema_name, False, str(exc)))

    return results


if __name__ == "__main__":
    results = validate_all_schema_definitions()

    passed = 0
    failed = 0

    for name, valid, message in results:
        if valid:
            print("PASS:", name, "-", message)
            passed += 1
        else:
            print("FAIL:", name, "-", message)
            failed += 1

    print("TOTAL SCHEMAS:", len(results))
    print("PASSED:", passed)
    print("FAILED:", failed)

    if failed:
        raise SystemExit(1)

    print("D7.1 JSON SCHEMA DEFINITION VALIDATION: PASS")
