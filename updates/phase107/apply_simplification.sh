#!/usr/bin/env bash
set -euo pipefail

# Reuse the approved, function-preserving compact editors already held in QA.
python3 updates/qa_home_two_actions/apply.py
python3 updates/qa_task_editor_compact/apply.py
python3 updates/qa_note_editor_compact/apply.py

# Verify that the screen labels needed by the review are present in the source.
python3 updates/phase107/prepare_version.py
