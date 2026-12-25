#!/usr/bin/env bash
set -euo pipefail
mkdir -p screenshots
trap 'adb logcat -d -s BlockPhotoQA > screenshots/photo.log || true; cat screenshots/photo.log || true; adb exec-out screencap -p > screenshots/last-screen.png || true' EXIT
adb install -r AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell svc wifi disable
adb shell svc data disable
adb shell am start -n pe.agendaclara.app/.BlockPhotoProbe
mkdir -p screenshots
for i in $(seq 1 65); do
  adb logcat -d -s BlockPhotoQA > screenshots/photo.log
  if grep -q 'SUMMARY_OPEN' screenshots/photo.log; then break; fi
  if grep -q 'FAIL' screenshots/photo.log; then cat screenshots/photo.log; exit 1; fi
  sleep 2
done
grep -q 'PHOTO_PASS' screenshots/photo.log
grep -q 'SUMMARY_OPEN' screenshots/photo.log
sleep 2
adb exec-out screencap -p > screenshots/verificacion-final.png
adb shell uiautomator dump /sdcard/ocrsummary.xml
adb pull /sdcard/ocrsummary.xml screenshots/ocrsummary.xml
grep -q 'Verificación final de los cursos' screenshots/ocrsummary.xml
grep -q 'Nombre y agrupación correctos' screenshots/ocrsummary.xml

grep -q 'nombres detectados' screenshots/ocrsummary.xml
grep -q 'cursos posibles tras revisar' screenshots/ocrsummary.xml
python3 updates/qa_ocr_blocks/check_confirmation_ui.py
