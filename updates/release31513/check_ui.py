#!/usr/bin/env python3
"""Verify actual official Android UI, offline. Never use or alter user data."""
from pathlib import Path
import os, re, subprocess, time, xml.etree.ElementTree as ET
out=Path(os.environ["RUNNER_TEMP"])/"agenda-release-ui"
out.mkdir(exist_ok=True)
pkg="pe.agendaclara.app"
def adb(*args):
    return subprocess.check_output(("adb",*args),timeout=45)
def snapshot():
    for _ in range(5):
        try:
            adb("shell","uiautomator","dump","/sdcard/agenda-release.xml")
            xml=adb("exec-out","cat","/sdcard/agenda-release.xml")
            (out/"ultima-ventana.xml").write_bytes(xml)
            return list(ET.fromstring(xml).iter("node"))
        except (ET.ParseError,subprocess.SubprocessError):
            time.sleep(.8)
    raise AssertionError("UI unavailable")
def labels(nodes):
    return " ".join(n.get("text","")+" "+n.get("content-desc","") for n in nodes)
def find(nodes, word):
    w=word.casefold()
    for n in nodes:
        for k in ("text","content-desc","hint"):
            txt=n.get(k,"").casefold()
            if txt==w or txt.startswith(w+".") or txt.startswith(w+" ·") or txt.startswith(w+","):
                return n
    return None
def tap(n):
    x,y,r,b=map(int,re.findall(r"\d+",n.get("bounds","")))
    adb("shell","input","tap",str((x+r)//2),str((y+b)//2))
def wait(required):
    for _ in range(10):
        nodes=snapshot()
        if all(x.casefold() in labels(nodes).casefold() for x in required): return nodes
        time.sleep(.65)
    raise AssertionError(f"Missing {required}; actual {labels(nodes)}")
def capture(name):
    image=adb("exec-out","screencap","-p")
    assert image.startswith(bytes.fromhex("89504e470d0a1a0a"))
    (out/name).write_bytes(image)
w,h=list(map(int,re.findall(r"\d+",adb("shell","wm","size").decode())))[-2:]
def scroll_find(word, rounds=9):
    for _ in range(rounds):
        nodes=snapshot()
        n=find(nodes,word)
        if n is not None: return n
        adb("shell","input","swipe",str(w//2),str(int(h*.71)),str(w//2),str(int(h*.35)),"400")
    capture("selector-no-encontrado.png")
    raise AssertionError("Not found: "+word+"; actual "+labels(nodes))
def open_home():
    adb("shell","am","force-stop",pkg)
    adb("shell","am","start","-W","-n",pkg+"/.MainActivity")
    nodes=wait(["Inicio"])
    n=find(nodes,"Inicio, abrir pestaña")
    if n is not None: tap(n)
    return wait(["Inicio"])
def open_more():
    nodes=open_home()
    n=find(nodes,"Más, abrir pestaña")
    if n is None: n=find(nodes,"Más")
    assert n is not None,labels(nodes)
    tap(n)
    return wait(["Más opciones","Organización"])
try:
    open_home()
    n=scroll_find("Nueva tarea")
    tap(n)
    wait(["Nombre de la tarea","Dictar por voz","Notas (opcional)"])
    capture("01-nueva-tarea.png")
    tap(scroll_find("Más opciones"))
    wait(["Repetición del aviso","Duración del evento","Calendario del teléfono"])
    capture("02-tarea-opciones.png")
    open_home()
    tap(scroll_find("Nueva nota"))
    wait(["Título de la nota","Dictar por voz","Contenido (opcional)"])
    capture("03-nueva-nota.png")
    tap(scroll_find("Apariencia de la nota"))
    wait(["Personalizar nota","Color de la nota","Vista previa"])
    capture("04-nota-apariencia.png")
    open_more()
    tap(scroll_find("Hábitos"))
    wait(["Hábitos","Hoy"])
    capture("05-habitos.png")
    open_more()
    tap(scroll_find("Listados"))
    wait(["Listados","Nuevo listado"])
    capture("06-listados.png")
    tap(scroll_find("Nuevo listado"))
    wait(["Nuevo listado","Nombre del listado","Guardar listado"])
    capture("07-nuevo-listado.png")
    print("PASS_UI: editores, Hábitos y Listados")
except BaseException:
    try: capture("error.png")
    except Exception: pass
    raise
