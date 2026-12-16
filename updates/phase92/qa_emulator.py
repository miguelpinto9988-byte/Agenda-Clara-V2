#!/usr/bin/env python3
"""Verify the actual selected tab and capture each destination on Android."""
from pathlib import Path
import re
import subprocess
import time
from xml.etree import ElementTree as ET

PKG = "pe.agendaclara.app"
OUT = Path("screenshots/iconografia")
OUT.mkdir(parents=True,exist_ok=True)
def adb(*args):
    return subprocess.check_output(["adb", *args], timeout=35)
def ui():
    for _ in range(4):
        try:
            adb("shell","rm","-f","/sdcard/agenda-phase92.xml")
            adb("shell","uiautomator","dump","/sdcard/agenda-phase92.xml")
            return list(ET.fromstring(adb("exec-out","cat","/sdcard/agenda-phase92.xml")).iter("node"))
        except (subprocess.SubprocessError, ET.ParseError):
            time.sleep(1)
    raise RuntimeError("Android UI hierarchy was unavailable")
def item(nodes, exact):
    return next((n for n in nodes if n.get("content-desc") == exact), None)

adb("install","-g","AgendaClara/app/build/outputs/apk/debug/app-debug.apk")
adb("shell","am","start","-W","-n",f"{PKG}/.MainActivity")
deadline = time.monotonic() + 32
nodes = []
while time.monotonic() < deadline:
    nodes = ui()
    if any(item(nodes, "Inicio, " + state) is not None for state in ("pestaña actual", "abrir pestaña")):
        break
    time.sleep(1)
else:
    (OUT / "diagnostico-inicio.png").write_bytes(adb("exec-out","screencap","-p"))
    (OUT / "diagnostico-android.log").write_bytes(adb("logcat","-d","-s","AndroidRuntime","ActivityTaskManager"))
    raise AssertionError("No apareció el Panel en Android; se guardó la captura")
for idx, label in enumerate(("Inicio","Tareas","Estudio","Calendario","Más")):
    selected = f"{label}, pestaña actual"
    if item(nodes, selected) is None:
        target = item(nodes, f"{label}, abrir pestaña")
        assert target is not None, label
        x1,y1,x2,y2 = map(int,re.findall(r"\d+",target.get("bounds","")))
        adb("shell","input","tap",str((x1+x2)//2),str((y1+y2)//2))
        time.sleep(.9)
        nodes = ui()
    assert item(nodes, selected) is not None and adb("shell","pidof",PKG).strip(), label
    screenshot = adb("exec-out","screencap","-p")
    assert screenshot.startswith(b"\x89PNG\r\n\x1a\n")
    (OUT / f"{idx:02d}-{label}.png").write_bytes(screenshot)
    print(f"PASS Android: {label}")
def more_has_whatsapp(nodes):
    return any("WhatsApp y grupos" in (n.get("content-desc","")+" "+n.get("text","")) for n in nodes)
if not more_has_whatsapp(nodes):
    size = list(map(int, re.findall(r"\d+", adb("shell","wm","size").decode())))
    w,h = size[-2:]
    for _ in range(3):
        adb("shell","input","swipe",str(w//2),str(int(h*.64)),str(w//2),str(int(h*.36)),"360")
        nodes = ui()
        if more_has_whatsapp(nodes):
            break
assert more_has_whatsapp(nodes), "Missing WhatsApp row in Más"
(OUT / "05-Mas-WhatsApp.png").write_bytes(adb("exec-out","screencap","-p"))
adb("shell","input","keyevent","KEYCODE_HOME")
adb("shell","am","start","-W","-n",f"{PKG}/.MainActivity")
assert adb("shell","pidof",PKG).strip()
print("PASS Android: returns from background")


# Screenshot audit of the windows that still mix icon families. No task or note is saved.
def find_node(nodes, names, partial=False):
    for name in names:
        for n in nodes:
            labels = (n.get("content-desc", "").strip(), n.get("text", "").strip())
            if any((name.casefold() in x.casefold()) if partial else (name.casefold() == x.casefold()) for x in labels):
                bounds = re.findall(r"\d+", n.get("bounds", ""))
                if len(bounds) == 4 and bounds[:2] != bounds[2:]:
                    return n
    return None

def tap_node(n):
    x1,y1,x2,y2 = map(int,re.findall(r"\d+",n.get("bounds","")))
    adb("shell","input","tap",str((x1+x2)//2),str((y1+y2)//2))
    time.sleep(.7)

def tap_labels(*labels, partial=False):
    n = find_node(ui(), labels, partial)
    if n is None:
        raise RuntimeError("No se encontró: " + " / ".join(labels))
    tap_node(n)

def capture(name, *required):
    if not find_node(ui(), required, True):
        raise RuntimeError("La ventana no está abierta: " + name)
    pic = adb("exec-out","screencap","-p")
    assert pic.startswith(b"\x89PNG\r\n\x1a\n")
    (OUT / (name + ".png")).write_bytes(pic)
    print("CAPTURA Android:", name)

def fresh_tasks():
    adb("shell","am","force-stop",PKG)
    adb("shell","am","start","-W","-n",f"{PKG}/.MainActivity")
    time.sleep(1.5)
    ns = ui()
    target = find_node(ns, ("Tareas, abrir pestaña",))
    if target is not None:
        tap_node(target)
    tap_labels("Crear una tarea o nota", "＋ Nueva", "+ Nueva")

def screenshot_flow(label, task):
    try:
        task()
    except (RuntimeError, AssertionError, subprocess.SubprocessError) as e:
        print(f"CAPTURA pendiente: {label}: {e}")

def task_windows():
    fresh_tasks()
    capture("10-Menu-crear","Tarea rápida","Nueva nota")
    tap_labels("Nueva tarea")
    capture("11-Nueva-tarea","Fecha y hora de entrega","Nombre de la tarea")
    tap_labels("Elegir fecha")
    capture("12-Selector-fecha","Elegir fecha","Fecha seleccionada")
    adb("shell","input","keyevent","KEYCODE_BACK")
    tap_labels("Elegir hora límite","Hora límite",partial=True)
    capture("13-Selector-hora","Elegir hora","Hora seleccionada","Hora límite")

def note_windows():
    fresh_tasks()
    tap_labels("Nueva nota")
    capture("14-Nueva-nota","Crear nota","Nota adhesiva")
    for _ in range(2):
        n = find_node(ui(), ("Elegir fecha de la nota adhesiva",))
        if n is not None:
            tap_node(n)
            capture("15-Fecha-nota","Elegir fecha","Fecha seleccionada")
            return
        dims = list(map(int,re.findall(r"\d+",adb("shell","wm","size").decode())))
        w,h = dims[-2:]
        adb("shell","input","swipe",str(w//2),str(int(h*.68)),str(w//2),str(int(h*.39)),"320")
    raise RuntimeError("No se encontró la fecha de la nota")

def schedule_windows():
    adb("shell","am","force-stop",PKG)
    adb("shell","am","start","-W","-n",f"{PKG}/.MainActivity")
    time.sleep(1.5)
    tap_labels("Estudio, abrir pestaña")
    tap_labels("Horario de clases","Mi horario",partial=True)
    ns = ui()
    target = find_node(ns,("Crear horario","Nuevo horario","Agregar horario"),True)
    if target is not None:
        tap_node(target)
        capture("16-Crear-horario","Cómo crearás tu horario","Crear con foto","Manual")
    else:
        capture("16-Horario-de-clases","Horario de clases","Horario académico","Mis horarios")

screenshot_flow("menú, tarea y selectores", task_windows)
screenshot_flow("nota y su fecha", note_windows)
screenshot_flow("horario", schedule_windows)
