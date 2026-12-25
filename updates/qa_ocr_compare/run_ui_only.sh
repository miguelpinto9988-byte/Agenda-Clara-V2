#!/usr/bin/env bash
set -euo pipefail
adb install -r "$RUNNER_TEMP/agenda-candidate.apk"
adb shell svc wifi disable
adb shell svc data disable
adb shell am force-stop com.android.launcher3 || true
adb shell settings put global anr_show_background 0
mkdir -p ocr-comparison/synthetic
adb shell pm clear pe.agendaclara.app
adb logcat -c
adb shell am start -W -n pe.agendaclara.app/.BlockPhotoProbe --ez cancelTest true
for i in $(seq 1 90); do
  if adb logcat -d -s BlockPhotoQA | grep -q 'PROGRESS_VISIBLE'; then
    break
  fi
  if adb logcat -d -s BlockPhotoQA | grep -q 'FAIL'; then
    adb logcat -d -s BlockPhotoQA
    adb exec-out screencap -p > ocr-comparison/synthetic/00-diagnostic.png
    exit 1
  fi
  sleep 0.3
done
sleep 3
adb logcat -d -s BlockPhotoQA > ocr-comparison/synthetic/progress.log
cat ocr-comparison/synthetic/progress.log
grep -q 'CANCEL_UI_PASS' ocr-comparison/synthetic/progress.log
adb shell am force-stop pe.agendaclara.app
adb shell am start -W -n pe.agendaclara.app/.BlockPhotoProbe --ez checkCancel true
sleep 2
adb logcat -d -s BlockPhotoQA | grep -q 'CANCEL_PASS'
adb shell pm clear pe.agendaclara.app
adb shell am force-stop com.android.launcher3 || true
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
