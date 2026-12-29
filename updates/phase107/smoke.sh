#!/usr/bin/env bash
set -euo pipefail
adb install -r -g AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell svc wifi disable
adb shell svc data disable
adb shell am start -W -n pe.agendaclara.app/.MainActivity
sleep 4
adb shell pidof pe.agendaclara.app
python3 updates/phase107/capture_usability.py
