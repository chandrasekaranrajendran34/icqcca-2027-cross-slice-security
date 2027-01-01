"""Structural leakage checks for prediction-facing feature records."""

FORBIDDEN_FEATURE_FIELDS = {
    "ground_truth_ref",
    "truth_record_id",
    "label_value",
    "task_name",
    "scenario_family_id",
    "attack_variant_id",
    "intervention_id",
    "intervention_ref",
    "generator_command",
    "generator_seed",
    "ground_truth_label",
    "adjudication_rationale"
}


def find_forbidden_fields(value, path=""):
    """Return paths of prohibited fields found recursively."""
    violations = []

    if isinstance(value, dict):
        for key, child in value.items():
            current = path + "." + str(key) if path else str(key)

            if key in FORBIDDEN_FEATURE_FIELDS:
                violations.append(current)

            violations.extend(find_forbidden_fields(child, current))

    elif isinstance(value, list):
        for index, child in enumerate(value):
            violations.extend(
                find_forbidden_fields(child, path + "[" + str(index) + "]")
            )

    return violations


def validate_prediction_features(record):
    if not isinstance(record, dict):
        return False, ["Feature record must be an object"]

    violations = find_forbidden_fields(record)

    if violations:
        return False, violations

    return True, []


def validate_prediction_context(feature_record, feature_window, decision):
    """Apply structural and decision-time leakage checks together."""

    from src.validation.decision_time_guard import (
        validate_feature_availability_at_decision,
    )

    valid, violations = validate_prediction_features(feature_record)

    if not valid:
        return False, violations

    valid, violations = validate_feature_availability_at_decision(
        feature_window, decision
    )

    if not valid:
        return False, violations

    return True, []
