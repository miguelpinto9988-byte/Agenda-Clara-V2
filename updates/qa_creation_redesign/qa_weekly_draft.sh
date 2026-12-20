set -euo pipefail
log="$RUNNER_TEMP/agenda-week-draft.log"
for i in $(seq 1 40); do
  adb logcat -d -s AgendaInsetsQA:I '*:S' > "$log"
  if grep -q WEEK_DRAFT_FAIL "$log"; then cat "$log"; exit 1; fi
  if grep -q WEEK_DRAFT_OPEN_0930 "$log"; then break; fi
  sleep 0.5
done
grep -q WEEK_DRAFT_OPEN_0930 "$log" || { cat "$log"; exit 1; }
for attempt in $(seq 1 6); do
  if adb shell uiautomator dump /sdcard/agenda-draft-qa.xml >/dev/null && adb exec-out cat /sdcard/agenda-draft-qa.xml > "$RUNNER_TEMP/agenda-draft-qa.xml" && python3 - "$RUNNER_TEMP/agenda-draft-qa.xml" <<'PY'
import sys
import xml.etree.ElementTree as ET
tree=ET.parse(sys.argv[1])
visible={(v.get("text") or "").casefold() for v in tree.iter("node")}
expected={v.casefold() for v in ("Agregar clase","Lunes","Desde 09:30","Hasta 10:30","Añadir clase")}
if not expected.issubset(visible):
    raise SystemExit("Borrador semanal no muestra los campos esperados: "+repr(expected-visible))
PY
  then ready=1; break; fi
  sleep 0.35
done
if [ "${ready:-0}" != 1 ]; then cat "$RUNNER_TEMP/agenda-draft-qa.xml"; exit 1; fi
adb shell input keyevent KEYCODE_BACK
for i in $(seq 1 40); do
  adb logcat -d -s AgendaInsetsQA:I '*:S' > "$log"
  if grep -q WEEK_DRAFT_FAIL "$log"; then cat "$log"; exit 1; fi
  if grep -q WEEK_DRAFT_RETURN_PASS "$log"; then cat "$log"; exit 0; fi
  sleep 0.5
done
cat "$log"
exit 1
