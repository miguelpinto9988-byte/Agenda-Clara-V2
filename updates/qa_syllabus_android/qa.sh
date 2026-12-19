set -euo pipefail
adb install AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell svc wifi disable
adb shell svc data disable
adb logcat -c
adb shell am start -W -n pe.agendaclara.app/.SyllabusEngineMatrix
for i in $(seq 1 110); do
  adb logcat -d -s AgendaSyllabusQA:I '*:S' > "$RUNNER_TEMP/syllabus-matrix.log"
  if grep -q SYLLABUS_MATRIX_PASS "$RUNNER_TEMP/syllabus-matrix.log"; then cat "$RUNNER_TEMP/syllabus-matrix.log"; exit 0; fi
  if grep -q SYLLABUS_MATRIX_FAILED "$RUNNER_TEMP/syllabus-matrix.log"; then cat "$RUNNER_TEMP/syllabus-matrix.log"; exit 1; fi
  sleep 2
done
cat "$RUNNER_TEMP/syllabus-matrix.log"; adb logcat -d -s AndroidRuntime:E '*:S' | tail -100
exit 1
