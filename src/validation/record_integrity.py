"""Cross-record integrity checks for the ICQCCA D5 data contract."""

from datetime import datetime, timezone


def parse_utc(value):
    """Parse an ISO-8601 timestamp and require an explicit UTC offset."""
    if not isinstance(value, str):
        return None

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None

    if parsed.tzinfo is None:
        return None

    if parsed.utcoffset().total_seconds() != 0:
        return None

    return parsed.astimezone(timezone.utc)


def unique_ids(records, field):
    """Return whether the specified identifier is present and unique."""
    if not isinstance(records, (list, tuple)):
        return False

    if any(not isinstance(record, dict) for record in records):
        return False

    values = [record.get(field) for record in records]

    if any(not isinstance(value, str) or not value for value in values):
        return False

    return len(values) == len(set(values))


def validate_slice_direction(record):
    source = record.get("source_slice_id")
    target = record.get("target_slice_id")
    direction = record.get("direction")

    if (
        not isinstance(source, str) or not source
        or not isinstance(target, str) or not target
    ):
        return False, "Source or target slice missing or invalid"

    if source == target:
        return False, "Source and target slices must be distinct"

    if direction == "UNKNOWN":
        return True, "Direction explicitly unknown"

    if direction == "A_TO_B":
        return True, "A_TO_B direction recorded"

    if direction == "B_TO_A":
        return True, "B_TO_A direction recorded"

    return False, "Invalid direction value"


def validate_episode_time(record):
    start = parse_utc(record.get("start_time_utc"))
    end = parse_utc(record.get("end_time_utc"))

    if start is None or end is None:
        return False, "Invalid or non-UTC timestamp"

    if start >= end:
        return False, "Episode start must precede episode end"

    return True, "Episode timestamps valid"


def validate_references(episodes, records, reference_field):
    if not unique_ids(episodes, "episode_id"):
        return False, "Episode IDs missing or duplicated"

    episode_ids = {item.get("episode_id") for item in episodes}

    for record in records:
        reference = record.get(reference_field)
        if not isinstance(reference, str) or not reference:
            return False, "Invalid or missing episode reference"

        if reference not in episode_ids:
            return False, "Unknown episode reference"

    return True, "Episode references valid"


def validate_episode_collection(episodes):
    if not unique_ids(episodes, "episode_id"):
        return False, "Episode IDs missing or duplicated"

    for episode in episodes:
        valid, reason = validate_slice_direction(episode)
        if not valid:
            return False, reason

        valid, reason = validate_episode_time(episode)
        if not valid:
            return False, reason

    return True, "Episode collection valid"


def validate_cross_records(episodes, telemetry, windows, truth):
    valid, reason = validate_episode_collection(episodes)
    if not valid:
        return False, reason

    if not unique_ids(telemetry, "observation_id"):
        return False, "Observation IDs missing or duplicated"

    if not unique_ids(windows, "window_id"):
        return False, "Window IDs missing or duplicated"

    if not unique_ids(truth, "truth_record_id"):
        return False, "Truth record IDs missing or duplicated"

    for records in (telemetry, windows, truth):
        valid, reason = validate_references(
            episodes, records, "episode_id"
        )
        if not valid:
            return False, reason

    for item in telemetry:
        if parse_utc(item.get("timestamp_utc")) is None:
            return False, "Invalid telemetry timestamp"

    for item in windows:
        start = parse_utc(item.get("window_start_utc"))
        end = parse_utc(item.get("window_end_utc"))

        if start is None or end is None:
            return False, "Invalid feature-window timestamp"

        if start >= end:
            return False, "Feature-window start must precede end"

        available = item.get("feature_availability_time_utc")
        if available is not None and parse_utc(available) is None:
            return False, "Invalid feature availability timestamp"

    return True, "Cross-record integrity valid"
