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
full_routes=[]
capture_plan=True
def route(prefix, start, actions, mark, maxpages=3):
    if capture_plan:
        full_routes.append((prefix,start,actions,mark,maxpages))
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




def settings():
    more("Ajustes y privacidad")

def calendar_month():
    top("Calendario")
    verify("Calendario")
    if item(ui(),"Calendario, pestaña seleccionada") is None:
        tap_labels("Calendario, abrir")
    assert item(ui(),"Calendario, pestaña seleccionada") is not None

if "--revisar-mi-mes" in __import__("sys").argv:
    before=adb("shell","settings","get","system","font_scale").decode().strip()
    adb("shell","wm","size","720x1600"); adb("shell","wm","density","360")
    try:
        time.sleep(2)
        W,H=list(map(int,re.findall(r"\d+",adb("shell","wm","size").decode())))[-2:]
        route("Compacto-34-Calendario",calendar_month,[],"Mi mes",3)
    finally:
        adb("shell","wm","size","reset"); adb("shell","wm","density","reset")
    adb("shell","settings","put","system","font_scale","1.15")
    try:
        time.sleep(2)
        W,H=list(map(int,re.findall(r"\d+",adb("shell","wm","size").decode())))[-2:]
        route("Letra-grande-34-Calendario",calendar_month,[],"Mi mes",3)
    finally:
        if before and before!="null":
            adb("shell","settings","put","system","font_scale",before)
        else:
            adb("shell","settings","delete","system","font_scale")
    assert len(audit)==2 and all(x.get("capturas") for x in audit), audit
    raise SystemExit(0)

route("20-Inicio-abajo",lambda:top("Inicio"),[],"Inicio, pestaña actual",5)
route("21-Mas-abajo",lambda:top("Más"),[],"Más opciones",5)
route("22-Acciones-rapidas",lambda:top("Tareas"),[("Crear una tarea o nota",0)],"Nueva nota",1)
route("23-Editor-tarea",task,[],"Nombre de la tarea",5)
route("24-Elegir-fecha",task,[("Elegir fecha",2)],"Seleccionar fecha",3)
route("25-Elegir-hora",task,[("Elegir hora límite",2)],"Seleccionar hora",3)
route("26-Nota-abajo",note,[],"Nueva nota adhesiva",5)
route("27-Categorias",lambda:more("Gestionar categorías"),[],"Gestión de categorías",2)
route("28-Iconos-de-categorias",lambda:more("Gestionar categorías"),[("Crear categoría",1)],"Elige un símbolo",5)
route("29-Horario-foto",horario,[("Subir imagen del horario",0)],"Selecciona o toma una foto",5)
route("30-Ajustes-y-copias",settings,[],"Accesibilidad y lectura",7)
route("31-Proteger-copia",settings,[("Exportar copia cifrada",7)],"Crear copia cifrada",2)
route("32-Revisar-propuestas",lambda:more("Propuestas y notificaciones"),[],"Propuestas por revisar",3)
route("33-Pegar-texto",lambda:more("Propuestas y notificaciones"),[("Pegar texto",2)],"Buscar actividades",1)
route("34-Calendario",calendar_month,[],"Mi mes",5)

def seed_task():
    task()
    for n in ui():
        if n.get("class")=="android.widget.EditText" and "Nombre de la tarea" in (
                 n.get("text","")+" "+n.get("content-desc","")):
            tap_node(n);break
    else: raise RuntimeError("Campo Android de título no encontrado")
    adb("shell","input","text","Tarea%siconos%sQA")
    verify("Tarea iconos QA")
    ns=ui()
    if find_node(ns,("Guardar",),True) is None:
        if b"mInputShown=true" in adb("shell","dumpsys","input_method"):
            adb("shell","input","keyevent","KEYCODE_BACK")
        verify("Nueva tarea")
    click("Guardar",2)
    time.sleep(1)
def details():
    top("Tareas")
    for _ in range(5):
        node=find_node(ui(),("Tarea iconos QA",))
        if node is not None:
            tap_node(node)
            verify("Detalle de tarea")
            return
        swipe()
    raise RuntimeError("No se localizó la tarea ficticia")
def subtask():
    details()
    click("Gestionar subtareas",3)

try:
    seed_task()
except (RuntimeError,AssertionError,subprocess.SubprocessError) as e:
    print("No se pudo preparar la tarea ficticia:",e)
route("35-Detalle-tarea",details,[],"Detalle de tarea",4)
route("36-Nueva-subtarea",subtask,[("Nueva subtarea",2)],"Nombre de subtarea",2)

def keyboard_mode():
    task()
    click("Elegir hora límite", 3)
    tap_labels("Teclado")
    if find_node(ui(),("Min",)) is None:
        raise RuntimeError("El modo Teclado no mostró la etiqueta Min")

route("37-Hora-con-teclado",keyboard_mode,[],"Seleccionar hora",1)
route("39-Plan-de-estudio",plan,[],"Plan de estudio",4)
route("45-Repeticion",task,[("Repetición",5)],"Repetición del aviso",3)
route("46-Horario",horario,[],"horario",4)
for tab in ("Inicio","Tareas","Estudio","Calendario","Más"):
    route("38-Pestaña-"+tab,lambda name=tab:top(name),[],tab+", pestaña actual",1)
capture_plan=False

def replay_all(name):
    global W,H
    W,H=list(map(int,re.findall(r"\d+",adb("shell","wm","size").decode())))[-2:]
    first=len(audit)
    for prefix,start,actions,mark,maxpages in full_routes:
        extra=[(term, max(scans,4)) for term,scans in actions]
        route(name+"-"+prefix,start,extra,mark,min(2,maxpages))
    return [x["recorrido"] for x in audit[first:] if not x.get("capturas")]

# A healthy build alone does not mean a screenshot route succeeded.
missing=[a["recorrido"] for a in audit if not a.get("capturas")]
adb("shell","wm","size","720x1600")
adb("shell","wm","density","360")
try:
    time.sleep(2)
    missing+=replay_all("Compacto")
finally:
    adb("shell","wm","size","reset")
    adb("shell","wm","density","reset")
font=adb("shell","settings","get","system","font_scale").decode().strip()
adb("shell","settings","put","system","font_scale","1.15")
try:
    time.sleep(2)
    missing+=replay_all("Letra-grande")
finally:
    if font and font!="null":
        adb("shell","settings","put","system","font_scale",font)
    else:
        adb("shell","settings","delete","system","font_scale")
assert not missing, "Recorridos sin verificar: " + ", ".join(missing)
print("PASS: tres recorridos completos del inventario: estándar, compacto y texto ampliado")
