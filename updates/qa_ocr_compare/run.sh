#!/usr/bin/env bash
set -euo pipefail
mkdir -p ocr-comparison/synthetic
trap 'rm -f "$RUNNER_TEMP/agenda-baseline-raw.json" "$RUNNER_TEMP/agenda-candidate-raw.json"' EXIT
adb shell svc wifi disable
adb shell svc data disable
run_fixture(){
  local tag="$1"
  adb uninstall pe.agendaclara.app >/dev/null 2>&1 || true
  adb install "$RUNNER_TEMP/agenda-$tag.apk"
  adb shell am start -W -n pe.agendaclara.app/.ScheduleOcrProbeActivity
  for i in $(seq 1 360); do
    if adb shell run-as pe.agendaclara.app test -s files/baseline.json; then break; fi
    sleep 3
  done
  adb exec-out run-as pe.agendaclara.app cat files/baseline.json > "$RUNNER_TEMP/agenda-$tag-raw.json"
  # No screenshots/logcat/raw OCR from personal photos are uploaded or printed.
  adb shell run-as pe.agendaclara.app rm -f files/baseline.json
  python3 - "$RUNNER_TEMP/agenda-$tag-raw.json" <<'PY'
import json,sys
rows=json.load(open(sys.argv[1]))
assert len(rows)==7 and all('sessions' in r and r.get('both_models') is True and 'error' not in r for r in rows), 'Photo regression incomplete'
print('Seven original fixtures completed with both models (aggregate only)')
PY
}
run_fixture baseline
run_fixture candidate
python3 updates/qa_ocr_compare/compare.py "$RUNNER_TEMP/agenda-baseline-raw.json" "$RUNNER_TEMP/agenda-candidate-raw.json"

python3 - <<'PY'
import json
s=json.load(open("ocr-comparison/summary.json"))["aggregates"]["Total"]
assert s["baseline_retained_exact_course_day_start_end_room"]==207
assert s["candidate_added_exact_tuple"]==0 and s["baseline_missing_exact_tuple"]==0
assert s["candidate_blocks_planned"]==s["candidate_blocks_read"]==s["candidate_block_requests"]==143
assert s["candidate_selected_not_selected_baseline"]==0
print("PASS: all 207 exact tuples retained and 143 independent crop requests completed")
PY
adb shell am force-stop com.android.launcher3 || true
adb shell settings put global anr_show_background 0
python3 updates/qa_home_two_actions/qa_android.py
bash updates/qa_ocr_compare/run_ui_only.sh
