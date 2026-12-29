#!/usr/bin/env bash
set -euo pipefail

# The official reconstruction script already applies the home, task, and note
# compact patches in updates/apply_icons_whatsapp.sh. Do not apply them twice.
# Here, prepare a distinct review version for the visual capture workflow.

# Verify that the screen labels needed by the review are present in the source.
python3 updates/phase107/prepare_version.py
