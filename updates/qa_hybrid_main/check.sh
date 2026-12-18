#!/usr/bin/env bash
set -euo pipefail
trap 'rm -f ocr-results/regression.json ocr-results/independent.json /tmp/holdout-raw.json' EXIT
bash updates/qa_schedule_ocr/run_independent.sh
cp updates/qa_hybrid_main/baseline-signatures.json .
python3 updates/qa_hybrid_main/verify.py
