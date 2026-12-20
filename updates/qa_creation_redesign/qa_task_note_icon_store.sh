#!/usr/bin/env bash
set -euo pipefail
test "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1
adb logcat -c
adb shell am start -W -n pe.agendaclara.app/.TaskNoteIconCatalogProbe
for i in $(seq 1 25); do
  adb logcat -d -s AgendaItemIconQA:I '*:S' > "$RUNNER_TEMP/task-note-icon.log"
  if grep -q TASK_NOTE_ICON_CATALOG_PASS "$RUNNER_TEMP/task-note-icon.log"; then cat "$RUNNER_TEMP/task-note-icon.log"; exit 0; fi
  if grep -q TASK_NOTE_ICON_CATALOG_FAIL "$RUNNER_TEMP/task-note-icon.log"; then cat "$RUNNER_TEMP/task-note-icon.log"; exit 1; fi
  sleep 2
done
cat "$RUNNER_TEMP/task-note-icon.log"
exit 1
