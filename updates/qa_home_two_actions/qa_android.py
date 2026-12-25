#!/usr/bin/env python3
from pathlib import Path
import re, subprocess, time, os, xml.etree.ElementTree as ET
out=Path(os.environ["RUNNER_TEMP"])/"agenda-home"
out.mkdir(exist_ok=True)
pkg="pe.agendaclara.app"
def adb(*args):
    return subprocess.check_output(("adb",*args),timeout=35)
def snapshot():
    for _ in range(5):
        try:
            adb("shell","uiautomator","dump","/sdcard/agenda-home.xml")
            return list(ET.fromstring(adb("exec-out","cat","/sdcard/agenda-home.xml")).iter("node"))
        except (ET.ParseError,subprocess.SubprocessError):
            time.sleep(.8)
    raise AssertionError("UI unavailable")
def labels(nodes):
    return " ".join(n.get("text","")+" "+n.get("content-desc","") for n in nodes)
def find(nodes, word):
    for n in nodes:
        if any(word.casefold()==n.get(k,"").casefold() or
               n.get(k,"").casefold().startswith(word.casefold()+".") for k in ("text","content-desc","hint")):
            return n
def tap(n):
    x,y,r,b=map(int,re.findall(r"\d+",n.get("bounds","")))
    adb("shell","input","tap",str((x+r)//2),str((y+b)//2))
def wait(required):
    for _ in range(8):
        nodes=snapshot()
        if all(x.casefold() in labels(nodes).casefold() for x in required): return nodes
        time.sleep(.7)
    raise AssertionError(f"Missing {required}; actual {labels(nodes)}")
def capture(name):
    image=adb("exec-out","screencap","-p")
    assert image.startswith(bytes.fromhex("89504e470d0a1a0a"))
    (out/name).write_bytes(image)
adb("install","-g","AgendaClara/app/build/outputs/apk/debug/app-debug.apk")
adb("shell","svc","wifi","disable"); adb("shell","svc","data","disable")
def open_home():
    adb("shell","am","force-stop",pkg)
    adb("shell","am","start","-W","-n",pkg+"/.MainActivity")
    nodes=wait(["Inicio"])
    n=find(nodes,"Inicio, abrir pestaña")
    if n: tap(n)
    w,h=list(map(int,re.findall(r"\d+",adb("shell","wm","size").decode())))[-2:]
    for _ in range(8):
        nodes=snapshot()
        if find(nodes,"Nueva tarea") is not None and find(nodes,"Nueva nota") is not None:
            assert "Tarea rápida".casefold() not in labels(nodes).casefold()
            return nodes
        adb("shell","input","swipe",str(w//2),str(int(h*.72)),str(w//2),str(int(h*.37)),"450")
    raise AssertionError("Both quick actions not visible: "+labels(nodes))
nodes=open_home()
capture("inicio-acciones-rapidas.png")
tap(find(nodes,"Nueva tarea"))
wait(["Nombre de la tarea","Dictar por voz"])
capture("inicio-nueva-tarea.png")
nodes=open_home()
tap(find(nodes,"Nueva nota"))
wait(["Título de la nota","Dictar por voz"])
capture("inicio-nueva-nota.png")
print("PASS_ANDROID: exactly two quick actions visible and open both original editors with dictation; no saves.")
