set -euo pipefail
export LC_ALL=C.UTF-8
pkg=pe.agendaclara.app
mkdir -p screenshots/widgets
adb install -g AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell input keyevent 82
for i in 0 1 2 3 4; do
  names=(Tareas Notas-adhesivas Mi-dia-academico Horario-y-evaluaciones Foto)
  adb logcat -c
  adb shell am start -W -S -n "$pkg/.AgendaWidgetPreviewActivity" --ei preview "$i"
  for attempt in $(seq 1 15); do
    if adb logcat -d -s AgendaWidgetCapture | grep -q "BOUND $i id="; then break; fi
    adb shell uiautomator dump /sdcard/agenda-widget-check.xml >/dev/null || continue
    choice=$(adb exec-out cat /sdcard/agenda-widget-check.xml | python3 -c '
import sys,re,xml.etree.ElementTree as E
try: nodes=list(E.fromstring(sys.stdin.read()).iter("node"))
except E.ParseError: nodes=[]
quickstep=any(n.get("resource-id")=="android:id/alertTitle" and n.get("text")=="Quickstep isn\x27t responding" for n in nodes)
for n in nodes:
    pkg=n.get("package","")
    if pkg not in ("com.android.settings","com.android.launcher3","com.google.android.apps.nexuslauncher","android"): continue
    label=n.get("text","").strip().casefold()
    if quickstep and n.get("resource-id")!="android:id/aerr_close": continue
    if not quickstep and label not in ("create","allow","add widget","add","crear","permitir","agregar widget","añadir widget","agregar","añadir"): continue
    b=list(map(int,re.findall(r"\d+",n.get("bounds",""))))
    if len(b)==4 and b[2]>b[0] and b[3]>b[1]:
        print((b[0]+b[2])//2,(b[1]+b[3])//2)
        break
')
    if [ -n "$choice" ]; then adb shell input tap $choice; fi
    sleep 1
  done
  sleep 2
  adb exec-out screencap -p > "screenshots/widgets/$((i+1))-${names[$i]}.png"
  logs=$(adb logcat -d -s AgendaWidgetCapture AndroidRuntime)
  echo "$logs"
  grep -q "BOUND $i id=" <<< "$logs" || { adb exec-out cat /sdcard/agenda-widget-check.xml > "screenshots/widgets/diagnostico.xml"; exit 1; }
done
