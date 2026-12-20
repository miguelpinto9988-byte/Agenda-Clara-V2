set -euo pipefail
success_marker="${1:-SYLLABUS_INSETS_PASS}"
adb logcat -c
adb shell am start -W -n pe.agendaclara.app/.SyllabusInsetsProbe
for i in $(seq 1 25); do
  adb logcat -d -s AgendaInsetsQA:I '*:S' > "$RUNNER_TEMP/agenda-insets.log"
  if grep -q "$success_marker" "$RUNNER_TEMP/agenda-insets.log"; then cat "$RUNNER_TEMP/agenda-insets.log"; exit 0; fi
  if grep -q SYLLABUS_INSETS_FAIL "$RUNNER_TEMP/agenda-insets.log"; then cat "$RUNNER_TEMP/agenda-insets.log"; exit 1; fi
  sleep 2
done
cat "$RUNNER_TEMP/agenda-insets.log"
adb logcat -d -s AndroidRuntime:E '*:S' | tail -90
exit 1
