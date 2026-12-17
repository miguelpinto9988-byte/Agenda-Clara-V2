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

# Visual inventory only. Empty emulator data; do not save tasks, link accounts, or grant permissions.
import json
audit = []
dims = list(map(int,re.findall(r"\d+",adb("shell","wm","size").decode())))
W,H=dims[-2:]
def labels(nodes):
    return [n.get(k,"") for n in nodes for k in ("text","content-desc") if n.get(k)]
def swipe():
    adb("shell","input","swipe",str(int(W*.46)),str(int(H*.70)),str(int(W*.46)),str(int(H*.38)),"440")
    time.sleep(.45)
def take(name):
    pic=adb("exec-out","screencap","-p")
    assert pic.startswith(b"\x89PNG\r\n\x1a\n")
    (OUT/(name+".png")).write_bytes(pic)
    print("CAPTURA",name,flush=True)
def top(tab):
    adb("shell","am","force-stop",PKG)
    adb("shell","am","start","-W","-n",f"{PKG}/.MainActivity")
    tap_labels(tab+", abrir pestaña",tab+", pestaña actual")
def click(term, scans=0):
    for i in range(scans+1):
        ns=ui()
        n=find_node(ns,(term,),True)
        if n is not None:
            if n.get("clickable")!="true":
                lineage=next((p for p in reversed(ns[:ns.index(n)]) if n in list(p.iter("node")) and p.get("clickable")=="true"),None)
                n=lineage if lineage is not None else n
            tap_node(n)
            return
        if i<scans: swipe()
    raise RuntimeError("No se encontró "+term)
def verify(mark):
    ns=ui()
    if find_node(ns,(mark,),True) is None:
        raise RuntimeError("No se abrió "+mark+"; controles: "+" / ".join(labels(ns))[:420])
    return ns
def capture_pages(prefix, mark, count):
    ns=verify(mark)
    take(prefix+"-01")
    sig=labels(ns)
    total=1
    for i in range(2,count+1):
        swipe()
        ns=ui()
        after=labels(ns)
        if after==sig: break
        sig=after
        take(prefix+f"-{i:02d}")
        total+=1
    return total
def task():
    top("Tareas")
    click("Crear una tarea o nota")
    click("Nueva tarea")
    verify("Nueva tarea")
def note():
    top("Más")
    click("Crear nota adhesiva",2)
    verify("Crear nota")
def horario():
    top("Estudio")
    click("Abrir mi horario de clases")
def advanced():
    task()
    click("Más opciones · notas",5)
def more(term):
    top("Más")
    click(term,5)
def route(prefix, start, actions, mark, maxpages=3):
    try:
        start()
        for term, n in actions:
            click(term,n)
        cnt=capture_pages(prefix,mark,maxpages)
        audit.append(dict(recorrido=prefix,capturas=cnt))
    except (RuntimeError,AssertionError,subprocess.SubprocessError) as e:
        audit.append(dict(recorrido=prefix,pendiente=str(e)))
        print("PENDIENTE",prefix,e,flush=True)
    finally:
        (OUT/"indice-cobertura.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2))


def clase():
    horario()
    click("Agregar cursos manualmente")
    click("Agregar una clase manualmente",4)
def plan():
    top("Calendario")
    click("Plan de estudio")



def preferences():
    more("Ajustes y privacidad")
def seed_task():
    task()
    click("Nombre de la tarea")
    adb("shell","input","text","Tarea%sde%sejemplo")
    adb("shell","input","keyevent","KEYCODE_BACK")
    click("Guardar")
    time.sleep(1)
def detail():
    top("Tareas")
    for _ in range(6):
        n=find_node(ui(),("Tarea de ejemplo",))
        if n is not None:
            tap_node(n)
            verify("Detalle de tarea")
            return
        swipe()
    raise RuntimeError("Tarea ficticia no encontrada")
def subtasks():
    detail()
    click("Gestionar subtareas",4)
def registrar_subtarea():
    subtasks()
    click("Nueva subtarea")
    click("Nombre de subtarea")
    adb("shell","input","text","Primer%spaso")
    adb("shell","input","keyevent","KEYCODE_BACK")
    click("Añadir")
def task_seeded():
    try:seed_task()
    except (RuntimeError,AssertionError,subprocess.SubprocessError) as e:print("SEMILLA",e)
task_seeded()
route("90-Tareas-con-ejemplo",lambda:top("Tareas"),[],"Mis tareas",5)
route("91-Detalle-tarea",detail,[],"Detalle de tarea",5)
try:registrar_subtarea()
except (RuntimeError,AssertionError,subprocess.SubprocessError) as e:print("SEMILLA SUBTAREA",e)
route("92-Subtareas",subtasks,[],"Subtareas ·",5)
route("93-Nueva-subtarea",subtasks,[("Nueva subtarea",2)],"Nombre de subtarea",2)
route("94-Editar-tarea",detail,[("Editar tarea",4)],"Editar tarea",5)
route("95-Copia-cifrada",preferences,[("Exportar copia cifrada",8)],"Crear copia cifrada",3)
route("96-Restaurar-copia-cifrada",preferences,[("Restaurar copia cifrada",8)],"Restaurar copia cifrada",3)
route("97-Limpieza",preferences,[("Borrar mensajes y propuestas antiguos",8)],"Limpieza de datos",2)
def voz():
    adb("shell","am","force-stop",PKG)
    adb("shell","pm","revoke",PKG,"android.permission.RECORD_AUDIO")
    top("Tareas")
    click("Crear una tarea o nota")
    click("Tarea rápida")
    try:click("Don't allow",1)
    except RuntimeError:
        try:click("No permitir",0)
        except RuntimeError:pass
route("98-Tarea-rapida-sin-permiso",voz,[],"Cuéntame tu tarea",3)
