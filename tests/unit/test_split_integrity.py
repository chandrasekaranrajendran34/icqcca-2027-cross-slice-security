"""Software-only tests for split-group isolation."""

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT)

from src.validation.split_integrity import validate_split_integrity


episodes = [
    {"episode_id": "EP-001", "group_id": "G1"},
    {"episode_id": "EP-002", "group_id": "G1"},
    {"episode_id": "EP-003", "group_id": "G2"},
    {"episode_id": "EP-004", "group_id": "G2"},
]

splits = [
    {"split_record_id": "SP-001", "episode_id": "EP-001",
     "group_id": "G1", "partition": "TRAIN", "split_version": "V1"},
    {"split_record_id": "SP-002", "episode_id": "EP-002",
     "group_id": "G1", "partition": "TRAIN", "split_version": "V1"},
    {"split_record_id": "SP-003", "episode_id": "EP-003",
     "group_id": "G2", "partition": "TEST", "split_version": "V1"},
    {"split_record_id": "SP-004", "episode_id": "EP-004",
     "group_id": "G2", "partition": "TEST", "split_version": "V1"},
]


def check(records=None, episode_records=None):
    return validate_split_integrity(
        episodes if episode_records is None else episode_records,
        splits if records is None else records
    )[0]


tests = [
    ("valid group isolation", lambda: check()),

    ("group split across TRAIN and TEST", lambda: not check(
        records=splits[:1] + [
            dict(splits[1], partition="TEST")
        ] + splits[2:]
    )),

    ("group split across TRAIN and VALIDATION", lambda: not check(
        records=splits[:1] + [
            dict(splits[1], partition="VALIDATION")
        ] + splits[2:]
    )),

    ("unknown episode", lambda: not check(
        records=[dict(splits[0], episode_id="EP-999")]
    )),

    ("group ID mismatch", lambda: not check(
        records=[dict(splits[0], group_id="G999")]
    )),

    ("duplicate episode assignment", lambda: not check(
        records=splits + [dict(splits[0], split_record_id="SP-005")]
    )),

    ("duplicate split record ID", lambda: not check(
        records=splits + [dict(splits[0])]
    )),

    ("invalid partition", lambda: not check(
        records=[dict(splits[0], partition="TESTING")]
    )),

    ("missing split version", lambda: not check(
        records=[dict(splits[0], split_version="")]
    )),

    ("independent split versions accepted", lambda: check(
        records=splits + [
            dict(splits[0], split_record_id="SP-005",
                 partition="TEST", split_version="V2"),
            dict(splits[1], split_record_id="SP-006",
                 partition="TEST", split_version="V2"),
        ]
    )),
]

import pytest


@pytest.mark.parametrize("name,check_case", tests)
def test_split_integrity(name, check_case):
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
    print("D7.1 SPLIT INTEGRITY TESTS:",
          "PASS" if failed == 0 else "FAIL")


@pytest.mark.parametrize("bad_value", [
    ["EP-001"],
    {"id": "EP-001"},
    None,
    ""
])
def test_malformed_split_episode_references_are_rejected(bad_value):
    valid, reason = validate_split_integrity(
        episodes,
        [dict(splits[0], episode_id=bad_value)]
    )
    assert not valid
    assert reason == "Invalid split episode reference"


@pytest.mark.parametrize("bad_value", [
    ["TRAIN"],
    {"value": "TRAIN"},
    None,
    ""
])
def test_malformed_split_partitions_are_rejected(bad_value):
    valid, reason = validate_split_integrity(
        episodes,
        [dict(splits[0], partition=bad_value)]
    )
    assert not valid
    assert reason == "Invalid split partition"
