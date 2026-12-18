set -euo pipefail
export LC_ALL=C.UTF-8
pkg=pe.agendaclara.app
mkdir -p screenshots/widgets
adb install -g AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell input keyevent 82
for test in 0 1 2 3 4 5 6; do
  i=$test; size=300
  if [ "$test" -ge 5 ]; then i=$((test-3)); size=410; fi
  if [ "$i" -lt 2 ]; then size=220; elif [ "$i" -eq 4 ]; then size=170; fi
  names=(Tareas Notas-adhesivas Mi-dia-academico Horario-y-evaluaciones Foto)
  adb logcat -c
  adb shell am start -W -S -n "$pkg/.AgendaWidgetPreviewActivity" --ei preview "$i" --ei widget_height "$size"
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
  adb exec-out screencap -p > "screenshots/widgets/$((test+1))-${names[$i]}.png"
  logs=$(adb logcat -d -s AgendaWidgetCapture AndroidRuntime)
  echo "$logs"
  grep -q "BOUND $i id=" <<< "$logs" || { adb exec-out cat /sdcard/agenda-widget-check.xml > "screenshots/widgets/diagnostico.xml"; exit 1; }
  if [ "$i" -eq 2 ]; then
    adb shell uiautomator dump /sdcard/agenda-widget-check.xml >/dev/null
    expected="+3 clases"
    if [ "$size" -eq 410 ]; then expected="+1 clase"; fi
    tap=$(adb exec-out cat /sdcard/agenda-widget-check.xml | python3 -c '
import sys,re,xml.etree.ElementTree as E
nodes=list(E.fromstring(sys.stdin.read()).iter("node"))
matches=[n for n in nodes if n.get("text")==sys.argv[1]]
assert len(matches)==1,("missing visible overflow",sys.argv[1])
visible={n.get("text") for n in nodes}
assert "Didáctica de la literatura" in visible and "Taller de escritura" in visible
assert ("Lingüística aplicada" in visible)==(sys.argv[1]=="+1 clase"),visible
x,y,r,b=map(int,re.findall(r"\d+",matches[0].get("bounds")))
assert r>x and b>y
print((x+r)//2,(y+b)//2)
' "$expected")
    if [ "$size" -eq 300 ]; then
      adb shell input tap $tap
      sleep 2
      adb shell uiautomator dump /sdcard/agenda-widget-check.xml >/dev/null
      adb exec-out cat /sdcard/agenda-widget-check.xml | python3 -c '
import sys,xml.etree.ElementTree as E
labels={n.get("text") for n in E.fromstring(sys.stdin.read()).iter("node")}
assert {"Mi horario","Día","Cuadrícula","Didáctica de la literatura"}.issubset(labels),labels
'
    fi
  fi
  if [ "$i" -eq 3 ] && [ "$size" -eq 300 ]; then
    dump() {
      adb shell uiautomator dump /sdcard/agenda-course.xml >/dev/null
      adb exec-out cat /sdcard/agenda-course.xml
    }
    tap=$(dump | python3 updates/qa_widget_style/course_ui.py initial "Curso siguiente")
    adb shell input tap $tap
    sleep 1
    tap=$(dump | python3 updates/qa_widget_style/course_ui.py next "Curso anterior")
    adb exec-out screencap -p > screenshots/widgets/8-Curso-siguiente.png
    adb shell input tap $tap
    sleep 1
    tap=$(dump | python3 updates/qa_widget_style/course_ui.py initial "Curso anterior")
    adb shell input tap $tap
    sleep 1
    dump | python3 updates/qa_widget_style/course_ui.py prev
    adb exec-out screencap -p > screenshots/widgets/9-Curso-anterior.png
    tap=$(dump | python3 updates/qa_widget_style/course_ui.py prev "Curso siguiente")
    adb shell input tap $tap
    sleep 1
    tap=$(dump | python3 updates/qa_widget_style/course_ui.py initial "Ver todas las tareas")
    adb shell input tap $tap
    sleep 2
    dump | python3 updates/qa_widget_style/course_ui.py full
    adb exec-out screencap -p > screenshots/widgets/10-Todas-las-tareas.png
    adb shell input keyevent 4
    sleep 1
    adb shell input keyevent 4
    sleep 1
    tap=$(dump | python3 updates/qa_widget_style/course_ui.py initial "Ver todas las evaluaciones")
    adb shell input tap $tap
    sleep 2
    dump | python3 updates/qa_widget_style/course_ui.py exams
    adb exec-out screencap -p > screenshots/widgets/11-Todas-las-evaluaciones.png
    echo "PASS: widget opens on ongoing class, arrows show only today's courses and their own pending work"
  fi
done
