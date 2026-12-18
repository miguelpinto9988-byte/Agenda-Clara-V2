#!/usr/bin/env bash
set -euo pipefail
mkdir -p ocr-results
adb install AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell am start -W -n pe.agendaclara.app/.ScheduleOcrProbeActivity
for i in $(seq 1 150); do
  if adb shell run-as pe.agendaclara.app test -s files/baseline.json; then break; fi
  sleep 3
done
adb logcat -d -s ScheduleOcrProbe:I '*:S' > ocr-results/reader.log
adb exec-out run-as pe.agendaclara.app cat files/baseline.json > ocr-results/baseline.json
python3 -c 'import json; a=json.load(open("ocr-results/baseline.json")); assert len(a)==7 and all("sessions" in row for row in a), a'
