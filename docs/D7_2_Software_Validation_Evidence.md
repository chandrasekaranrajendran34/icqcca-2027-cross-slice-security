# D7.2 — Software Validation Evidence Report

Project: ICQCCA 2027 — Cross-Slice Security

Research: Explainable AI-Driven Detection of Cross-Slice Security Violations in 5G Network Slicing

Status: Software-level regression validation passed

## 1. Purpose and scope

This report records the software validation evidence for the D7.2 implementation.

Validation was performed on the Matsya development environment using Python 3.9.17 and pytest 8.4.2.

The validation covers schema definitions, record-level semantic checks, cross-record integrity, prediction-time constraints, structural leakage checks, split integrity and integration of these checks using controlled test fixtures.

This report does not establish scientific-model performance, real 5G network behaviour, operational security detection capability or HPC/testbed qualification.

## 2. Implementation inventory

### 2.1 JSON schemas

Eight JSON Schema Draft 2020-12 definitions are included:

1. scenario_manifest.schema.json
2. episode_registry.schema.json
3. telemetry_observation.schema.json
4. feature_window.schema.json
5. ground_truth_label.schema.json
6. decision_evidence_record.schema.json
7. explanation_claim.schema.json
8. split_manifest.schema.json

### 2.2 Validation modules

The implementation includes:

- src/ground_truth/label_validator.py
- src/validation/record_integrity.py
- src/validation/decision_claim_integrity.py
- src/validation/decision_time_guard.py
- src/validation/leakage_guard.py
- src/validation/schema_validator.py
- src/validation/split_integrity.py

## 3. Test coverage and results

The consolidated regression suite contains ten test modules.

| Validation area | Tests passed |
|---|---:|
| D7.1 unit-test baseline | 48 |
| Additional D7.1/D7.2 unit tests | 102 |
| D7.2 pipeline integration | 6 |
| D7.2 negative and boundary integration | 7 |
| D7.2 schema integration | 46 |
| Total | 209 |

The 48-test D7.1 baseline is retained as historical evidence. The consolidated suite contains 150 unit tests: the historical 48-test D7.1 baseline and 102 additional D7.1/D7.2 unit tests.

### 3.1 Consolidated execution

Command:

    .venv/bin/python -m pytest -v

Observed result:

    209 passed in 2.13s

### 3.2 Dependency consistency

Direct dependencies declared in requirements.txt:

    jsonschema==4.23.0
    pytest==8.4.2

Dependency check command:

    .venv/bin/python -m pip check

Observed result:

    No broken requirements found.

The original project virtual environment passed the dependency consistency check and all 209 regression tests.

A separate fresh virtual environment was created at /tmp/icqcca-d72-repro-venv. Dependencies were installed using requirements.txt, followed by a successful dependency consistency check and full regression run.

Fresh-environment commands:

    /tmp/icqcca-d72-repro-venv/bin/python -m pip install -r requirements.txt
    /tmp/icqcca-d72-repro-venv/bin/python -m pip check
    /tmp/icqcca-d72-repro-venv/bin/python -m pytest -q

Observed results:

    No broken requirements found.
    209 passed in 2.00s

Both environments therefore reproduced the complete 209-test regression result.

## 4. Validation capabilities demonstrated

The current tests demonstrate that the implementation can:

- Validate all eight schema definitions using a Draft 2020-12 validator.
- Accept representative valid records for each schema.
- Reject records missing required fields.
- Reject tested invalid timestamps and non-UTC offsets.
- Enforce task-specific T1–T5 label vocabularies.
- Check selected identifier uniqueness and cross-record references.
- Reject selected invalid episode, decision, claim and evidence references.
- Check feature-window and feature-availability timestamps against decision time.
- Detect configured prohibited prediction-feature field names recursively.
- Check split assignments and prevent group contamination within a split version.
- Exercise valid, negative and boundary cases through integrated fixture pipelines.

These are software-level properties demonstrated by the implemented checks and their tests. They do not prove that all possible invalid records or leakage mechanisms are detected.

## 5. Known limitations and outstanding work

The following items remain open or require broader qualification:

1. Direction-to-slice identity mapping is not fully validated because the required mapping contract is not yet established.
2. Structural leakage detection is based on configured field names; semantic and statistical leakage freedom is not established.
3. Recorded feature timestamps do not independently prove that features were operationally available at the stated time.
4. Complete evidence-reference coverage and all possible cross-record relationships require further review.
5. Full field-level semantic, unit and temporal consistency across every possible record combination is not established by the current tests.
6. No environment-specific telemetry qualification has been performed as part of this software-only validation.
7. No real network or HPC testbed experiment is represented by these fixture tests.

## 6. Research and approval boundary

The current evidence is limited to software implementation and controlled fixture validation on Matsya.

It does not demonstrate:

- Detection accuracy, precision, recall or F1-score.
- Real cross-slice interference detection.
- Validated causal attribution of target impact.
- Operational explanation faithfulness on real network observations.
- Real 5G/6G or HPC performance.
- Testbed qualification or deployment readiness.

Official D8 dataset generation, model training and research experiments remain outside this validation activity and require separate explicit approval.

## 7. Overall assessment

The consolidated software regression suite passed all 209 tests in both the original and fresh virtual environments. Dependency consistency checks also passed in both environments.

D7.2 therefore has positive software-level regression evidence within the tested Matsya environment.

This result supports continued implementation review and preparation. It must not be interpreted as completion of scientific evaluation, real-network qualification or approval to commence D8 activities.
