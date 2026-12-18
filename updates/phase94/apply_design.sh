#!/usr/bin/env bash
# Apply the current product design after reconstructing the clean 3.15.10 source.
# No fixture data, preview activity, signing key, build, or publishing.
set -euo pipefail
root=${1:-AgendaClara}
python3 updates/phase92/apply_iconography_3d.py --root "$root"
python3 updates/phase93/apply_icons.py "$root"
python3 updates/phase93/verify_icons.py "$root"
python3 updates/qa_widget_style/apply.py "$root"
python3 updates/qa_widget_style/responsive.py "$root"
python3 updates/qa_widget_style/apply_course.py "$root"
