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
adb shell pm clear pe.agendaclara.app
adb logcat -c
adb shell am start -W -n pe.agendaclara.app/.BlockPhotoProbe --ez cancelTest true
python3 updates/qa_ocr_compare/check_progress_cancel.py
adb shell am force-stop pe.agendaclara.app
adb shell am start -W -n pe.agendaclara.app/.BlockPhotoProbe --ez checkCancel true
sleep 2
adb logcat -d -s BlockPhotoQA | grep -q 'CANCEL_PASS'
adb shell pm clear pe.agendaclara.app
adb logcat -c
adb shell am start -W -n pe.agendaclara.app/.BlockPhotoProbe
for i in $(seq 1 80); do
  if adb logcat -d -s BlockPhotoQA | grep -q 'SUMMARY_OPEN'; then break; fi
  if adb logcat -d -s BlockPhotoQA | grep -q 'FAIL'; then adb logcat -d -s BlockPhotoQA; exit 1; fi
  sleep 2
done
adb logcat -d -s BlockPhotoQA | grep -q 'SUMMARY_OPEN'
python3 updates/qa_ocr_compare/check_saved_ui.py
adb shell am force-stop pe.agendaclara.app
adb shell am start -W -n pe.agendaclara.app/.BlockPhotoProbe --ez verifySaved true
for i in $(seq 1 25); do
  if adb logcat -d -s BlockPhotoQA | grep -q 'REOPEN_PASS'; then break; fi
  if adb logcat -d -s BlockPhotoQA | grep -q 'FAIL'; then adb logcat -d -s BlockPhotoQA; exit 1; fi
  sleep 2
done
adb logcat -d -s BlockPhotoQA | tee ocr-comparison/synthetic/verification.log | grep -q 'REOPEN_PASS'
