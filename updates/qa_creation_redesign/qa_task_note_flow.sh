#!/usr/bin/env bash
# Android debug/emulator only; no microphone permissions, data clearing or saves.
set -euo pipefail
app=pe.agendaclara.app
test "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1
snap="$(mktemp)"
trap 'rm -f "$snap"' EXIT

dump() {
    adb shell uiautomator dump /sdcard/task-note-flow.xml >/dev/null 2>&1 || return 1
    adb exec-out cat /sdcard/task-note-flow.xml > "$snap"
}
node() {
    python3 - "$snap" "$1" <<'PY'
import re, sys, xml.etree.ElementTree as E
try:
    nodes=list(E.parse(sys.argv[1]).getroot().iter("node"))
except (FileNotFoundError,E.ParseError):
    sys.exit(1)
query=sys.argv[2]
if query.startswith("!"):
    word=query[1:]
    sys.exit(int(any(word.casefold() in (n.get("text","")+" "+n.get("content-desc","")).casefold() for n in nodes)))
def labels(n):
    return tuple(n.get(k,"").casefold() for k in ("text","content-desc","hint"))
if query in ("@title","@focused-title","@note","@focused-note","@search","@focused-search"):
    label = "buscar íconos" if query.endswith("search") else ("título de la nota" if query.endswith("note") else "nombre de la tarea")
    fields = [n for n in nodes if n.get("class") == "android.widget.EditText"]
    found = [n for n in fields if label in labels(n)]
    if not found and query.endswith(("title","note")) and fields:
        found = fields[:1]
    if query.startswith("@focused-"):
        found = [n for n in found if n.get("focused") == "true"]
else:
    found=[n for n in nodes if query.casefold() in labels(n)]
found.sort(key=lambda n:(
    n.get("content-desc","").casefold()!=query.casefold(),
    n.get("class","")=="android.widget.EditText" and not query.casefold().startswith("buscar"),
    n.get("clickable")!="true"))
if not found:
    sys.exit(1)
a,b,c,d=map(int,re.findall(r"\d+",found[0].get("bounds","")))
assert c>a and d>b
print((a+c)//2,(b+d)//2)
PY
}
wait_node() {
    local xy
    for i in $(seq 1 11); do
        if dump; then
            if xy="$(node "$1")"; then printf '%s' "$xy"; return; fi
            if node "Quickstep isn't responding" >/dev/null 2>&1 &&
                xy="$(node "Close app")"; then
                adb shell input tap $xy
                adb shell am start -n "$app/.MainActivity" -a tasks >/dev/null
            fi
        fi
        sleep 0.8
    done
    echo "No aparece: $1" >&2; tail -c 16000 "$snap" >&2; return 1
}
tap() {
    local xy
    xy="$(wait_node "$1")"
    # Only two numeric coordinates are emitted by the XML selector.
    adb shell input tap $xy
}

adb shell am force-stop "$app"
adb shell am start -W -n "$app/.MainActivity" -a tasks
wait_node "Mis tareas" >/dev/null
tap "Crear una tarea o nota"
wait_node "Nueva tarea" >/dev/null
wait_node "Nueva nota" >/dev/null
node "!Tarea rápida"
tap "Nueva tarea"
wait_node "Dictar por voz" >/dev/null
wait_node "Nombre de la tarea" >/dev/null
tap "@title"
wait_node "@focused-title" >/dev/null
adb shell input text 'Entregar%sinforme%sde%sQuimica'
# Move focus out of the title without dismissing the task dialog. Android may
# scroll the form to the focused field, hiding the selector above that field.
wait_node "Entregar informe de Quimica" >/dev/null
if adb shell dumpsys input_method | grep -E 'mInputShown=true|mIsInputViewShown=true' >/dev/null; then
    adb shell input keyevent KEYCODE_BACK
    sleep 0.6
fi
dump
if ! node "Elegir icono (opcional)" >/dev/null; then
    read -r w h < <(adb shell wm size | tr -d '\r' | tail -1 | sed -E 's/.* ([0-9]+)x([0-9]+)/\1 \2/')
    for i in 1 2 3; do
        adb shell input swipe "$((w/2))" "$((h*40/100))" "$((w/2))" "$((h*73/100))" 350
        if dump && node "Elegir icono (opcional)" >/dev/null; then break; fi
    done
fi
tap "Elegir icono (opcional)"
wait_node "Sugerido: Química" >/dev/null
mkdir -p "$RUNNER_TEMP/task-picker-screens"
adb exec-out screencap -p > "$RUNNER_TEMP/task-picker-screens/01-selector.png"
tap "@search"
wait_node "@focused-search" >/dev/null
adb shell input text quimica
wait_node "Química" >/dev/null
wait_node "Experimento" >/dev/null
tap "Experimento"
wait_node "Usar Experimento" >/dev/null
adb exec-out screencap -p > "$RUNNER_TEMP/task-picker-screens/02-busqueda.png"
tap "Usar Experimento"
wait_node "Cambiar icono" >/dev/null
echo "TASK_PICKER_ALIAS_AND_SELECTION_PASS"
tap "Cambiar icono"
tap "Categoría de íconos"
tap "Estudio y aprendizaje"
tap "@search"
wait_node "@focused-search" >/dev/null
adb shell input text 'Lectura%sactiva'
tap "Lectura activa"
tap "Usar Lectura activa"
wait_node "Cambiar icono" >/dev/null
echo "TASK_PICKER_GENERAL_ICON_PASS"
tap "Volver"
tap "Crear una tarea o nota"
tap "Nueva nota"
wait_node "Dictar por voz" >/dev/null
wait_node "Título de la nota" >/dev/null
tap "@note"
wait_node "@focused-note" >/dev/null
adb shell input text 'Borrador%spara%sLiteratura'
wait_node "Borrador para Literatura" >/dev/null
if adb shell dumpsys input_method | grep -E 'mInputShown=true|mIsInputViewShown=true' >/dev/null; then
    adb shell input keyevent KEYCODE_BACK
    sleep 0.6
fi
tap "Elegir icono (opcional)"
wait_node "Sugerido: Borrador" >/dev/null
adb exec-out screencap -p > "$RUNNER_TEMP/task-picker-screens/03-notas-selector.png"
tap "@search"
wait_node "@focused-search" >/dev/null
adb shell input text Literatura
tap "Literatura"
wait_node "Usar Literatura" >/dev/null
adb exec-out screencap -p > "$RUNNER_TEMP/task-picker-screens/04-notas-busqueda.png"
tap "Usar Literatura"
wait_node "Cambiar icono" >/dev/null
echo "NOTE_PICKER_SUBJECT_ICON_PASS"
node "!Avisarme antes"
node "!Recordatorio"
tap "Cancelar"
wait_node "Mis tareas" >/dev/null
echo "TASK_NOTE_CREATION_MENU_PASS"
