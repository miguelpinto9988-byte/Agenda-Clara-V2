import re,subprocess,time,xml.etree.ElementTree as ET
from pathlib import Path
def adb(*args):return subprocess.check_output(["adb",*args],text=True,timeout=40)
def nodes():
    adb("shell","uiautomator","dump","/sdcard/groupqa.xml")
    return list(ET.fromstring(adb("shell","cat","/sdcard/groupqa.xml")).iter("node"))
def find(label):
    for n in nodes():
        if label.casefold() in n.get("text","").casefold() and n.get("enabled")=="true":
            a=list(map(int,re.findall(r"\d+",n.get("bounds",""))))
            if len(a)==4 and a[0]<a[2] and a[1]<a[3]:return ((a[0]+a[2])//2,(a[1]+a[3])//2)
def tap(label):
    for _ in range(12):
        pos=find(label)
        if pos:
            adb("shell","input","tap",str(pos[0]),str(pos[1]));time.sleep(1);return
        adb("shell","input","swipe","410","1550","410","800","420");time.sleep(.6)
    raise AssertionError("No se encontró "+label)
def shot(name):
    with open(Path("screenshots")/name,"wb") as out:
        subprocess.check_call(["adb","exec-out","screencap","-p"],stdout=out)
tap("Revisar coincidencia")
assert find("Usar mismo nombre"),"Missing explicit merge confirmation"
shot("confirmar-coincidencia.png")
tap("Usar mismo nombre")
assert find("Nombre y agrupación correctos"),"Suggestion must return to explicit course review"
shot("coincidencia-propuesta.png")
# A final confirmation with unchecked course groups must not proceed.
tap("Confirmar todos")
assert "CONFIRMED_ALL" not in adb("logcat","-d","-s","BlockPhotoQA"),"Unchecked groups skipped"
assert find("Verificación final de los cursos"),"Review closed despite unchecked groups"
print("PASS: global suggestion requires explicit approval and final review cannot be skipped")
