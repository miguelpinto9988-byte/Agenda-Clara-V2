#!/usr/bin/env bash
set -euo pipefail
adb install -r -g release-app/Agenda-Clara-3.15.13.apk
adb shell svc wifi disable
adb shell svc data disable
adb shell am start -W -n pe.agendaclara.app/.MainActivity
sleep 4
adb shell pidof pe.agendaclara.app
adb shell dumpsys package pe.agendaclara.app > /tmp/agenda-package-info.txt
grep -Fq 'versionName=3.15.13' /tmp/agenda-package-info.txt
for widget in TaskWidget StickyNotesWidget AcademicDayWidget AcademicWeekWidget PhotoWidget; do
  grep -Fq "$widget" /tmp/agenda-package-info.txt
done
echo 'APK oficial: instalada y abierta sin Wi-Fi ni datos en emulador Android 15.' >> release-app/verificacion.txt
python3 updates/release31513/check_ui.py | tee -a release-app/verificacion.txt
