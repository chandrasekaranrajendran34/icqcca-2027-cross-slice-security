# D7.1 — Data Dictionary and Schema Inventory

Project: ICQCCA 2027 — Cross-Slice Security
Research: Explainable AI-Driven Detection of Cross-Slice Security Violations in 5G Network Slicing
Status: Initial implementation and software validation

## 1. Purpose

This document records the initial machine-readable data contracts
implemented from the approved D5 dataset design.

These schemas support software development and fixture validation.
They do not authorise official research-data generation, model training,
testbed modification or D8 experiments.

## 2. Schema inventory

| Schema | Primary identifier | Purpose |
|---|---|---|
| scenario_manifest.schema.json | episode_id | Scenario and intervention provenance |
| episode_registry.schema.json | episode_id | Controlled episode registry |
| telemetry_observation.schema.json | observation_id | Timestamped raw measurements |
| feature_window.schema.json | window_id | Time-aligned feature windows |
| ground_truth_label.schema.json | truth_record_id | Independent T1–T5 truth records |
| decision_evidence_record.schema.json | decision_id | Decision and supporting evidence |
| explanation_claim.schema.json | claim_id | Typed explanation claims |
| split_manifest.schema.json | split_record_id | Episode/group partition assignments |

## 3. Ground-truth vocabulary

T1 — Maliciousness:
BENIGN, MALICIOUS, UNKNOWN.

T2 — Resource interaction:
PRESENT, ABSENT, UNKNOWN.

T3 — Target impact:
OBSERVED, NOT_OBSERVED, INDETERMINATE.

T4 — Attribution:
RESOLVED, ABSTAIN, INDETERMINATE.

T5 — Explanation claim:
SUPPORTED, CONTRADICTED, UNVERIFIABLE, INDETERMINATE.

Each label belongs to its own task. Labels must not be treated as
interchangeable or inferred from detector predictions.

## 4. Temporal conventions

Timestamps use ISO-8601 with an explicit UTC offset.
The current integrity implementation requires UTC timestamps.
Episode and feature-window start times must precede end times.

No final sampling cadence, window duration or operational threshold
is established by this initial implementation.

## 5. Referential integrity

Telemetry observations, feature windows and truth records reference
an existing episode_id.

Identifiers are checked for uniqueness within the collections
covered by the current validator.

Source and target slice identifiers must be distinct.

## 6. Prediction-feature separation

Prediction-facing feature records must not contain explicit
ground-truth, scenario-family, attack-variant or intervention fields.

The current leakage guard checks prohibited field names recursively.
It does not establish complete semantic or statistical leakage freedom.

## 7. Validation evidence

Initial software-only tests on Matsya:

- T1–T5 semantic validation: 25 passed.
- Cross-record integrity: 16 passed.
- Structural leakage protection: 7 passed.
- Total: 48 passed, 0 failed.

These results are software validation evidence, not network-performance
or scientific-model evaluation evidence.

## 8. Outstanding qualification items

- Full JSON Schema validation with a standards-compliant validator.
- Complete required-field and type validation for all eight schemas.
- Direction-to-slice identity mapping.
- Evidence-reference integrity.
- Split-group isolation checks.
- Feature availability and decision-time leakage checks.
- Environment-specific telemetry qualification.

## 9. Approval boundary

D7.1 implementation and fixture validation do not authorise
official dataset generation, model training or D8 experiments.
Those activities require separate explicit approval.
