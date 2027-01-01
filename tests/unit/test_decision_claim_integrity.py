import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

from src.validation.decision_claim_integrity import (
    validate_decision_claim_integrity,
)

episode = {"episode_id": "EP-001"}
window = {"window_id": "WIN-001", "episode_id": "EP-001"}

decision = {
    "decision_id": "DEC-001",
    "episode_id": "EP-001",
    "window_id": "WIN-001",
    "decision_time_utc": "2026-12-31T10:06:00Z",
    "evidence_refs": ["EVID-001"],
}

claim = {
    "claim_id": "CLAIM-001",
    "decision_id": "DEC-001",
    "episode_id": "EP-001",
    "evidence_refs": ["EVID-001"],
}

evidence_ids = ["EVID-001"]


def check(episodes=None, windows=None, decisions=None,
          claims=None, evidence=None):
    return validate_decision_claim_integrity(
        [episode] if episodes is None else episodes,
        [window] if windows is None else windows,
        [decision] if decisions is None else decisions,
        [claim] if claims is None else claims,
        evidence_ids if evidence is None else evidence,
    )[0]


tests = [
    ("valid decision and claim", lambda: check()),
    ("unknown decision episode", lambda: not check(
        decisions=[dict(decision, episode_id="EP-999")])),
    ("invalid decision timestamp", lambda: not check(
        decisions=[dict(decision, decision_time_utc="invalid")])),
    ("unknown decision window", lambda: not check(
        decisions=[dict(decision, window_id="WIN-999")])),
    ("window belongs to another episode", lambda: not check(
        episodes=[episode, {"episode_id": "EP-002"}],
        windows=[window, {"window_id": "WIN-002", "episode_id": "EP-002"}],
        decisions=[dict(decision, window_id="WIN-002")])),
    ("duplicate decision ID", lambda: not check(
        decisions=[decision, decision])),
    ("duplicate claim ID", lambda: not check(
        claims=[claim, claim])),
    ("unknown claim decision", lambda: not check(
        claims=[dict(claim, decision_id="DEC-999")])),
    ("claim episode mismatch", lambda: not check(
        episodes=[episode, {"episode_id": "EP-002"}],
        claims=[dict(claim, episode_id="EP-002")])),
    ("unknown decision evidence", lambda: not check(
        decisions=[dict(decision, evidence_refs=["EVID-999"])])),
    ("unknown claim evidence", lambda: not check(
        claims=[dict(claim, evidence_refs=["EVID-999"])])),
    ("invalid evidence reference type", lambda: not check(
        decisions=[dict(decision, evidence_refs=[123])])),
    ("decision evidence_refs not a list", lambda: not check(
        decisions=[dict(decision, evidence_refs="EVID-001")])),
    ("empty evidence lists accepted", lambda: check(
        decisions=[dict(decision, evidence_refs=[])],
        claims=[dict(claim, evidence_refs=[])])),
]

import pytest


@pytest.mark.parametrize("name,check_case", tests)
def test_decision_claim_integrity(name, check_case):
    assert check_case(), name


if __name__ == "__main__":
    passed = 0
    failed = 0

    for name, check_case in tests:
        try:
            if check_case():
                print("PASS:", name)
                passed += 1
            else:
                print("FAIL:", name)
                failed += 1
        except Exception as exc:
            print("ERROR:", name, str(exc))
            failed += 1

    print("TOTAL:", len(tests))
    print("PASSED:", passed)
    print("FAILED:", failed)
    print("D7.1 DECISION-CLAIM INTEGRITY TESTS:",
          "PASS" if failed == 0 else "FAIL")


@pytest.mark.parametrize("bad_value", [
    ["EP-001"],
    {"id": "EP-001"},
    None,
    ""
])
def test_malformed_decision_episode_references_are_rejected(bad_value):
    valid, reason = validate_decision_claim_integrity(
        [episode], [window],
        [dict(decision, episode_id=bad_value)],
        [claim], evidence_ids
    )
    assert not valid
    assert reason == "Invalid decision episode reference"


@pytest.mark.parametrize("bad_value", [
    ["WIN-001"],
    {"id": "WIN-001"},
    "",
])
def test_malformed_decision_window_references_are_rejected(bad_value):
    valid, reason = validate_decision_claim_integrity(
        [episode], [window],
        [dict(decision, window_id=bad_value)],
        [claim], evidence_ids
    )
    assert not valid
    assert reason == "Invalid decision window reference"


@pytest.mark.parametrize("bad_value", [
    ["DEC-001"],
    {"id": "DEC-001"},
    None,
    ""
])
def test_malformed_claim_decision_references_are_rejected(bad_value):
    valid, reason = validate_decision_claim_integrity(
        [episode], [window], [decision],
        [dict(claim, decision_id=bad_value)], evidence_ids
    )
    assert not valid
    assert reason == "Invalid claim decision reference"


@pytest.mark.parametrize("bad_value", [
    ["SLICE-A"],
    {"id": "SLICE-A"},
    123,
    "",
])
def test_invalid_decision_source_slice_rejected(bad_value):
    valid, reason = validate_decision_claim_integrity(
        [episode], [window],
        [dict(decision, source_slice_id=bad_value)],
        [claim], evidence_ids
    )
    assert not valid
    assert reason == "Invalid decision source slice reference"


@pytest.mark.parametrize("bad_value", [
    ["SLICE-B"],
    {"id": "SLICE-B"},
    123,
    "",
])
def test_invalid_decision_target_slice_rejected(bad_value):
    valid, reason = validate_decision_claim_integrity(
        [episode], [window],
        [dict(decision, target_slice_id=bad_value)],
        [claim], evidence_ids
    )
    assert not valid
    assert reason == "Invalid decision target slice reference"


def test_optional_decision_slice_identifiers_accepted():
    valid, reason = validate_decision_claim_integrity(
        [episode], [window],
        [dict(decision, source_slice_id=None, target_slice_id=None)],
        [claim], evidence_ids
    )
    assert valid, reason


def test_identical_decision_slice_identifiers_rejected():
    valid, reason = validate_decision_claim_integrity(
        [episode], [window],
        [dict(decision, source_slice_id="SLICE-A", target_slice_id="SLICE-A")],
        [claim], evidence_ids
    )
    assert not valid
    assert reason == "Decision source and target must differ"
