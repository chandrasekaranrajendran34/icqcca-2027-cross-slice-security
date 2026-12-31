#!/bin/sh
set -eu

PROJECT_ROOT="/data/Personal/PhD/icqcca-2027-cross-slice-security"

cd "$PROJECT_ROOT"

echo "Creating ICQCCA 2027 D7 project structure..."

# Project directories
directories="
configs
docs
docs/D3_threat_model_reference
docs/D4_methodology_reference
docs/D5_dataset_contract_reference
docs/D6_qualification_reference
docs/D7_playbook_and_decision_log
schemas
src
src/adapters
src/scenarios
src/telemetry
src/features
src/ground_truth
src/detection
src/impact
src/attribution
src/evidence
src/verification
src/reporting
fixtures
fixtures/illustrative_only
tests
tests/unit
tests/integration
tests/replay
tests/schema
tests/leakage
outputs
outputs/test_reports
outputs/demo_reports
manifests
"

# Create directories and tracking files
for directory in $directories
do
    mkdir -p "$directory"

    if [ ! -f "$directory/.gitignore" ]; then
        cat > "$directory/.gitignore" <<'EOF'
# Directory tracking placeholder.
# Add directory-specific ignore rules here when required.
# This file ensures Git tracks this directory while it is empty.
EOF
    fi

    echo "[OK] $directory"
done

# Root-level project control files
for file in requirements.txt CHANGELOG.md DECISION_LOG.md
do
    if [ ! -f "$file" ]; then
        touch "$file"
        echo "[CREATED] $file"
    else
        echo "[PRESERVED] $file"
    fi
done

echo ""
echo "Project structure creation completed."
echo "Existing README.md and Git history were preserved."
