import re,subprocess,time,xml.etree.ElementTree as ET
from pathlib import Path
out=Path("ocr-comparison/synthetic")
def adb(*args):return subprocess.check_output(["adb",*args],text=True,timeout=50)
def root():
    adb("shell","uiautomator","dump","/sdcard/groupqa.xml")
    return ET.fromstring(adb("shell","cat","/sdcard/groupqa.xml"))
def pos(n):
    a=list(map(int,re.findall(r"\d+",n.get("bounds",""))))
    return ((a[0]+a[2])//2,(a[1]+a[3])//2) if len(a)==4 and a[0]<a[2] and a[1]<a[3] else None
def tapnode(n):
    x,y=pos(n);adb("shell","input","tap",str(x),str(y));time.sleep(.75)
def lookup(text):
    for n in root().iter("node"):
        if text.casefold() in n.get("text","").casefold() and pos(n) and n.get("enabled")=="true":return n
def scroll(down=True):
    adb("shell","input","swipe","410","1520" if down else "720","410","720" if down else "1520","450");time.sleep(.4)
def tap(text):
    for _ in range(18):
        n=lookup(text)
        if n is not None:tapnode(n);return
        scroll()
    raise AssertionError("Missing "+text)
def shot(name):
    with (out/name).open("wb") as f:subprocess.check_call(["adb","exec-out","screencap","-p"],stdout=f)
def proposal(which):
    for _ in range(18):
        tree=root()
        for node in tree.iter("node"):
            kids=list(node)
            if any(which.casefold() in k.get("text","").casefold() and " / " in k.get("text","") for k in kids):
                for k in kids:
                    if "Revisar coincidencia" in k.get("text","") and pos(k):
                        tapnode(k);return
        scroll()
    raise AssertionError("No visible global proposal for "+which)
shot("01-review.png")
proposal("Tendencias");tap("Usar mismo nombre");shot("02-merge-proposed.png")
# Search from beginning, then decline a different global match.
for _ in range(8):scroll(False)
proposal("Historia");tap("Mantener separados");shot("03-kept-separate.png")
for _ in range(8):scroll(False)
# Mark each unconfirmed card, incl. unselected courses, without changing chosen flags.
for _ in range(26):
    checks=[n for n in root().iter("node") if n.get("class","").endswith("CheckBox")
            and "Nombre y agrupación correctos" in n.get("text","") and n.get("checked")=="false" and pos(n)]
    if checks:
        tapnode(checks[0]);continue
    scroll()
    # positive button stays in the dialog. We will assert the next screen opens.
tap("Confirmar todos")
assert lookup("Sí, unir explícitamente") is not None,"Final merge approval missing or unchecked fields remain"
shot("04-final-merge.png");tap("Sí, unir explícitamente")
tap("Continuar para guardar");tap("Sí, usar ese nombre")
time.sleep(3);shot("05-saved.png")
assert "CONFIRMED_ALL" in adb("logcat","-d","-s","BlockPhotoQA"),"No explicit final confirmation"
