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


from xml.sax.saxutils import escape
def set_preferences(name,data):
    entries="".join("<string name=\""+escape(k)+"\">"+escape(v)+"</string>"
                    for k,v in data.items())
    content="<?xml version=\"1.0\" encoding=\"utf-8\" standalone=\"yes\" ?><map>"+\
        entries+"</map>"
    mkdir=subprocess.run(["adb","shell","run-as",PKG,
                          "mkdir","-p","shared_prefs"],
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=30)
    if mkdir.returncode:
        raise AssertionError("Creating test preferences: "+mkdir.stderr)
    # adb shell concatenates argv. Quote the entire sh -c program explicitly
    # or Android sh interprets 'mkdir' as a command missing its arguments.
    program="'cat > shared_prefs/"+name+".xml'"
    proc=subprocess.run(["adb","shell","run-as",PKG,"sh","-c",program],
        input=content,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        timeout=30)
    if proc.returncode:raise AssertionError("Seeding academic profiles: "+proc.stderr)

def seed_two_profiles():
    profiles=[
        {"id":"syllabus-qa-day","name":"Educación 2026","category":"Educación 2026",
         "courses":["Tendencias educativas"],"legacy":False},
        {"id":"syllabus-qa-night","name":"Noche 2026","category":"Noche 2026",
         "courses":["Tendencias educativas"],"legacy":False},
    ]
    set_preferences("agenda_clara_academic_schedules_v1",
                    {"profiles":json.dumps(profiles,ensure_ascii=False),
                     "selected":"syllabus-qa-day"})
    categories=[
        {"name":"Educación 2026","color":-11206158,"icon":"other"},
        {"name":"Noche 2026","color":-11206158,"icon":"other"},
    ]
    set_preferences("settings",{"user_categories_v2":json.dumps(categories,ensure_ascii=False)})


adb("shell","am","force-stop",PKG)
seed_two_profiles()
def title_state(mark):
    for _ in range(8):
        n=ui()
        if find_node(n,(mark,),True) is not None: return
        time.sleep(1)
    verify(mark)
def manual():
    plan()
    click("Agregar examen o entrega manualmente",5)
    title_state("Elegir curso y horario")
    verify("Tendencias educativas · Noche 2026")
def editor():
    manual()
    click("Tendencias educativas · Educación 2026")
    title_state("Nombre del examen o producto final")
route("80-Elegir-curso-con-horarios",manual,[],"Elegir curso y horario",2)
route("81-Editor-examen-manual",editor,[],"Nombre del examen o producto final",5)
route("82-Fecha-examen-manual",editor,[("Definir fecha exacta",3)],"Cancelar",1)
route("83-Desplegable-aviso-examen",editor,[("10 días y 12 horas antes",4)],"7 días antes",1)

def abrir_pdf():
    subprocess.run(["python3","updates/phase78/generate_syllabus_pdf.py"],check=True)
    adb("shell","mkdir","-p","/sdcard/Download")
    adb("push","/tmp/silabo_tendencias_2026.pdf","/sdcard/Download/")
    plan()
    click("Subir sílabo",5)
    for _ in range(12):
        n=ui()
        if find_node(n,("silabo_tendencias",),True) is not None:
            click("silabo_tendencias")
            break
        ctrl=find_node(n,("Downloads","Descargas","Show roots","Open navigation drawer","Browse","Examinar"),True)
        if ctrl is not None: tap_node(ctrl)
        time.sleep(1.2)
    else: raise RuntimeError("No se encontró el PDF de prueba")
    title_state("¿A qué curso corresponde este sílabo?")
    verify("Tendencias educativas · Noche 2026")
    take("84-Silabo-elegir-curso-01")
    click("Tendencias educativas · Educación 2026")
    title_state("Eventos detectados: 4")
def silabo():
    abrir_pdf()
    capture_pages("85-Silabo-revisar", "Eventos detectados: 4", 8)
    click("Confirmar e incorporar al curso",12)
    title_state("Confirmar 4 evaluaciones")
    # Deliberately do not click Guardar; capture the confirmation preview only.
route("86-Silabo-confirmacion",silabo,[],"Confirmar 4 evaluaciones",2)
