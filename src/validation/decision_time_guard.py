"""Decision-time availability checks for prediction features."""

from src.validation.record_integrity import parse_utc


def validate_feature_availability_at_decision(feature_window, decision):
    """Reject features that were unavailable at the decision time."""

    if not isinstance(feature_window, dict):
        return False, ["Feature window must be an object"]

    if not isinstance(decision, dict):
        return False, ["Decision record must be an object"]

    decision_time = parse_utc(decision.get("decision_time_utc"))

    if decision_time is None:
        return False, ["Invalid or missing decision timestamp"]

    availability_time = parse_utc(
        feature_window.get("feature_availability_time_utc")
    )

    if availability_time is None:
        return False, ["Invalid or missing feature availability timestamp"]

    window_end = parse_utc(feature_window.get("window_end_utc"))

    if window_end is None:
        return False, ["Invalid or missing feature-window end timestamp"]

    violations = []

    if availability_time > decision_time:
        violations.append(
            "Feature became available after decision time"
        )

    if window_end > decision_time:
        violations.append(
            "Feature window ends after decision time"
        )

    if violations:
        return False, violations

    return True, []
