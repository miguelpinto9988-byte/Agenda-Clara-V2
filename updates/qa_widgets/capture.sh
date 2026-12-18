set -euo pipefail
export LC_ALL=C.UTF-8
pkg=pe.agendaclara.app
mkdir -p screenshots/widgets
adb install -g AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell cmd appwidget grantbind --package "$pkg" --user 0
adb shell input keyevent 82
for i in 0 1 2 3 4; do
  names=(Tareas Notas-adhesivas Mi-dia-academico Horario-y-evaluaciones Foto)
  adb logcat -c
  adb shell am start -W -S -n "$pkg/.AgendaWidgetPreviewActivity" --ei preview "$i"
  sleep 3
  logs=$(adb logcat -d -s AgendaWidgetCapture AndroidRuntime)
  echo "$logs"
  grep -q "BOUND $i id=" <<< "$logs"
  adb exec-out screencap -p > "screenshots/widgets/$((i+1))-${names[$i]}.png"
done
