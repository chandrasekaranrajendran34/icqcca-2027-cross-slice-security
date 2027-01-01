"""D5-aligned semantic validation for independent T1-T5 labels."""

TASK_LABELS = {
    "T1": {"BENIGN", "MALICIOUS", "UNKNOWN"},
    "T2": {"PRESENT", "ABSENT", "UNKNOWN"},
    "T3": {"OBSERVED", "NOT_OBSERVED", "INDETERMINATE"},
    "T4": {"RESOLVED", "ABSTAIN", "INDETERMINATE"},
    "T5": {
        "SUPPORTED",
        "CONTRADICTED",
        "UNVERIFIABLE",
        "INDETERMINATE"
    }
}


def validate_label_record(record):
    """Return (valid, reason) for one task-specific truth record."""

    if not isinstance(record, dict):
        return False, "Record must be a JSON object"

    task = record.get("task_name")
    label = record.get("label_value")

    if not isinstance(task, str):
        return False, "task_name must be a string"

    if task not in TASK_LABELS:
        return False, "Unknown or missing task_name"

    if not isinstance(label, str):
        return False, "label_value must be a string"

    if label not in TASK_LABELS[task]:
        return False, "Label is not permitted for " + task

    return True, "Valid " + task + " label"


if __name__ == "__main__":
    print("D5 T1-T5 label validator loaded")
