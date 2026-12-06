#!/usr/bin/env bash
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p /logs/verifier

python3 "${SCRIPT_DIR}/evaluate.py" \
  --predictions /workspace/output/predictions.json \
  --ground-truth "${SCRIPT_DIR}/ground_truth.json" \
  --reward-out /logs/verifier/reward.txt \
  --metrics-out /logs/verifier/metrics.json
