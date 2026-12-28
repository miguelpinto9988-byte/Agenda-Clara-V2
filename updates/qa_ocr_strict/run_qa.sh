#!/usr/bin/env bash
set -euo pipefail
mkdir -p strict-qa/synthetic
trap 'rm -f "$RUNNER_TEMP/strict-raw.json"' EXIT
adb install -r AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell svc wifi disable
adb shell svc data disable
if [[ "${STRICT_UI_ONLY:-0}" != "1" ]]; then
adb shell am start -W -n pe.agendaclara.app/.ScheduleOcrProbeActivity
for i in $(seq 1 400); do
  if adb shell run-as pe.agendaclara.app test -s files/baseline.json; then break; fi
  sleep 3
done
adb exec-out run-as pe.agendaclara.app cat files/baseline.json > "$RUNNER_TEMP/strict-raw.json"
adb shell run-as pe.agendaclara.app rm -f files/baseline.json
# Aggregate counts only; no personal images, course labels or raw recognition logs in artifacts.
python3 - "$RUNNER_TEMP/strict-raw.json" <<'PY'
import sys,json
data=json.load(open(sys.argv[1]));assert len(data)==7
rows=[]
for r in data:
 assert 'error' not in r and r.get('both_models') is True
 count=len(r['sessions'])+sum(len(p['sessions']) for p in r.get('panels',[]))
 rows.append(dict(id=r['id'],sessions=count,planned=r['blocks_planned'],read=r['blocks_read'],requests=r['block_requests'],pending=r['blocks_pending'],elapsed_ms=r['elapsed_ms']))
assert all(x['planned']>0 and x['requests']==x['planned'] for x in rows)
json.dump(rows,open('strict-qa/aggregate.json','w'),indent=2)
print('ORIGINAL_FIXTURES_COMPLETED',sum(x['sessions'] for x in rows),sum(x['read'] for x in rows),'/',sum(x['planned'] for x in rows))
PY
python3 updates/qa_ocr_strict/compare_truth.py "$RUNNER_TEMP/strict-raw.json"
fi
adb shell pm clear pe.agendaclara.app
adb logcat -c
adb shell am start -W -n pe.agendaclara.app/.StrictReviewProbe
for i in $(seq 1 150); do
  if adb logcat -d -s StrictReviewQA | grep -q REVIEW_OPEN; then break; fi
  if adb logcat -d -s StrictReviewQA | grep -q FAIL; then adb logcat -d -s StrictReviewQA; exit 1; fi
  sleep 2
done
adb logcat -d -s StrictReviewQA > strict-qa/synthetic/probe.log
grep -q OCR_PASS strict-qa/synthetic/probe.log
grep -q REVIEW_OPEN strict-qa/synthetic/probe.log
python3 updates/qa_ocr_strict/ui_qa.py
adb shell am force-stop pe.agendaclara.app
adb shell am start -W -n pe.agendaclara.app/.StrictReviewProbe --ez checkSaved true
for i in $(seq 1 15); do
  if adb logcat -d -s StrictReviewQA | grep -q SAVE_PASS; then break; fi
  sleep 2
done
adb logcat -d -s StrictReviewQA | tee strict-qa/synthetic/probe.log | grep -q SAVE_PASS
