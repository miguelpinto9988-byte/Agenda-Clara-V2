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
