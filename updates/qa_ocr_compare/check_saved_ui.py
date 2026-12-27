import re,subprocess,time,xml.etree.ElementTree as ET
from pathlib import Path
out=Path("ocr-comparison/synthetic")
def adb(*args):return subprocess.check_output(["adb",*args],text=True,timeout=50)
def root():
    for _ in range(4):
        adb("shell","uiautomator","dump","/sdcard/groupqa.xml")
        tree=ET.fromstring(adb("shell","cat","/sdcard/groupqa.xml"))
        labels=[n.get("text","") for n in tree.iter("node")]
        if not any("Quickstep" in label and ("respond" in label or "responde" in label) for label in labels):
            return tree
        for n in tree.iter("node"):
            if n.get("text","") in ("Close app","Cerrar aplicación"):
                xy=pos(n)
                if xy:adb("shell","input","tap",str(xy[0]),str(xy[1]))
        adb("shell","am","force-stop","com.android.launcher3")
        time.sleep(.6)
    raise AssertionError("Emulator system launcher ANR blocked Agenda UI")
def pos(n):
    a=list(map(int,re.findall(r"\d+",n.get("bounds",""))))
    return ((a[0]+a[2])//2,(a[1]+a[3])//2) if len(a)==4 and a[0]<a[2] and a[1]<a[3] else None
def tapnode(n):
    x,y=pos(n);adb("shell","input","tap",str(x),str(y));time.sleep(.6)
def lookup(text,exact=False):
    for n in root().iter("node"):
        value=n.get("text","")
        if (value.casefold()==text.casefold() if exact else text.casefold() in value.casefold()) and pos(n) and n.get("enabled")=="true":return n
def desc(text):
    for n in root().iter("node"):
        if text in n.get("content-desc","") and pos(n):return n
def scroll(down=True):
    adb("shell","input","swipe","410","1550" if down else "720","410","720" if down else "1550","450");time.sleep(.35)
def top():
    for _ in range(8):scroll(False)
def tap(text,exact=False):
    for _ in range(18):
        n=lookup(text,exact)
        if n is not None:tapnode(n);return
        scroll()
    raise AssertionError("Missing "+text)
def shot(name):
    root() # dismiss only synthetic emulator launcher ANR before capture
    with (out/name).open("wb") as f:subprocess.check_call(["adb","exec-out","screencap","-p"],stdout=f)
def stays_in_window():
    assert lookup("Verificación final de los cursos") is not None,"Course review window disappeared"
    assert lookup("¿Son el mismo curso?") is None,"Secondary course dialog appeared"
def proposal(which,action):
    top()
    for _ in range(25):
        for n in root().iter("node"):
            label=n.get("content-desc","")
            if action in label and which.casefold() in label.casefold() and pos(n):
                tapnode(n);return
        scroll()
    print([(n.get("text",""),n.get("content-desc","")) for n in root().iter("node") if n.get("text") or n.get("content-desc")])
    raise AssertionError("No visible inline proposal for "+which)
def manual_link(source,target):
    top()
    for _ in range(25):
        n=next((x for x in root().iter("node") if x.get("content-desc","")=="Vincular con otro curso: "+source and pos(x)),None)
        if n is not None and n.get("content-desc","")=="Vincular con otro curso: "+source:
            tapnode(n)
            for _ in range(12):
                picker=desc("Elegir otro curso para "+source)
                if picker is not None:tapnode(picker);break
                scroll()
            else:raise AssertionError("Inline picker unavailable")
            shot("04-selector-inline.png")
            for _ in range(12):
                match=[x for x in root().iter("node") if x.get("text","").casefold()==target.casefold()
                       and x.get("class","").endswith("TextView") and pos(x)]
                if match:tapnode(match[0]);break
                time.sleep(.3)
            else:raise AssertionError("Target course missing from selector")
            tap("Confirmar vínculo");return
        scroll()
    raise AssertionError("Manual link button not found for "+source)
shot("01-revision-inline.png")
edit=desc("Editar nombre de Tendencias educativas")
assert edit is not None,"Pencil edit action not available"
tapnode(edit)
name=desc("Nombre de Tendencias educativas")
assert name is not None and name.get("focused")=="true","Pencil did not focus name"
shot("01b-edicion-nombre.png")
if "mInputShown=true" in adb("shell","dumpsys","input_method") or "mIsInputViewShown=true" in adb("shell","dumpsys","input_method"):
    adb("shell","input","keyevent","4")
    time.sleep(.5)
stays_in_window()
tap("Confirmar todos");stays_in_window()
assert "CONFIRMED_ALL" not in adb("logcat","-d","-s","BlockPhotoQA"),"Unresolved suggestions skipped"
top()
proposal("Tendencias","Sí, es el mismo curso");stays_in_window();shot("02-unido-inline.png")
proposal("Historia","No, son cursos distintos");stays_in_window();shot("03-separado-inline.png")
proposal("Investigación","No, son cursos distintos");stays_in_window()
manual_link("Historia","Tendencias educativas");stays_in_window();shot("05-vinculado-manual.png")
# Check compact review contains no per-course confirmation and blocks unresolved suggestions.
top()
for _ in range(6):
    assert not any("Nombre y agrupación correctos" in n.get("text","") for n in root().iter("node"))
    scroll()
tap("Confirmar todos")
assert lookup("¿Unir estos cursos?") is None,"Second merge dialog appeared"
shot("07-referencia-vista-previa-original.png")
tap("Continuar para guardar");shot("08-referencia-nombre-original.png");tap("Sí, usar ese nombre")
time.sleep(3);shot("06-horario-guardado.png")
assert "CONFIRMED_ALL" in adb("logcat","-d","-s","BlockPhotoQA"),"No explicit global confirmation"
print("PASS: same window for automatic yes/no, manual unrelated link, confirmation and save")
