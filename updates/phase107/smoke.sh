#!/usr/bin/env bash
set -euo pipefail
ADB=${ADB:-adb}
PACKAGE=${AGENDA_REVIEW_PACKAGE:-pe.agendaclara.app.review}
APK=${AGENDA_REVIEW_APK:-AgendaClara/app/build/outputs/apk/debug/app-debug.apk}
"$ADB" install -r -g "$APK"
"$ADB" shell am start -W -n "$PACKAGE/.MainActivity"
sleep 4
"$ADB" shell pidof "$PACKAGE"
python3 updates/phase107/capture_usability.py
