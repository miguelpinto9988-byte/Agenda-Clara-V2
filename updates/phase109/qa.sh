set -euo pipefail
adb install AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell svc wifi disable
adb shell svc data disable
adb logcat -c
adb shell am start -W -n pe.agendaclara.app/.MoonVoiceProbe
for i in $(seq 1 80); do
  adb logcat -d -s AgendaMoonQA:I '*:S' > "$RUNNER_TEMP/moon-qa.log"
  if grep -q VOICE_SWITCH_PASS "$RUNNER_TEMP/moon-qa.log"; then cat "$RUNNER_TEMP/moon-qa.log"; exit 0; fi
  if grep -q VOICE_SWITCH_FAILED "$RUNNER_TEMP/moon-qa.log"; then cat "$RUNNER_TEMP/moon-qa.log"; exit 1; fi
  sleep 2
done
cat "$RUNNER_TEMP/moon-qa.log"; adb logcat -d -s AndroidRuntime:E '*:S' | tail -100
exit 1
