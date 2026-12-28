import subprocess,time,re,sys,xml.etree.ElementTree as ET
from pathlib import Path
out=Path("strict-qa/synthetic");out.mkdir(parents=True,exist_ok=True)
def adb(*args):return subprocess.check_output(["adb",*args],stderr=subprocess.STDOUT)
def dump():
 for attempt in range(4):
  adb("shell","uiautomator","dump","/sdcard/strict-review.xml")
  xml=adb("exec-out","cat","/sdcard/strict-review.xml")
  root=ET.fromstring(xml)
  # System launcher ANRs can cover the test application. Dismiss only
  # the emulator's unrelated Quickstep dialog, never an Agenda Clara ANR.
  quick=any("quickstep isn't responding" in n.get("text","").casefold() and n.get("package")=="android" for n in root.iter("node"))
  if not quick:return root
  label="wait" if attempt<2 else "close app"
  node=next((n for n in root.iter("node") if n.get("text","").casefold()==label),None)
  if node is None:return root
  x1,y1,x2,y2=map(int,re.findall(r"\d+",node.get("bounds","")))
  adb("shell","input","tap",str((x1+x2)//2),str((y1+y2)//2));time.sleep(2)
 return root
def match(root,s,desc=False,contains=False):
 for node in root.iter("node"):
  v=node.get("content-desc" if desc else "text","")
  v=v.casefold();s=s.casefold()
  if (s in v if contains else s==v) and node.get("visible-to-user","true")!="false":return node
def center(node):
 x1,y1,x2,y2=map(int,re.findall(r"\d+",node.get("bounds","")))
 return (x1+x2)//2,(y1+y2)//2
def tap(node):
 x,y=center(node);adb("shell","input","tap",str(x),str(y));time.sleep(.9)
def find(s,desc=False,contains=False,scroll=True):
 for i in range(12 if scroll else 5):
  root=dump();node=match(root,s,desc,contains)
  if node is not None:return node
  if scroll:adb("shell","input","swipe","450","1550","450","550","450");time.sleep(.7)
  else:time.sleep(.7)
 raise AssertionError("Missing "+s)
def screenshot(name): (out/name).write_bytes(adb("exec-out","screencap","-p"))
def failure(kind,value,trace):
 try:
  screenshot("failure.png")
  (out/"failure.xml").write_bytes(adb("exec-out","cat","/sdcard/strict-review.xml"))
 except Exception:pass
 sys.__excepthook__(kind,value,trace)
sys.excepthook=failure
find("Horario detectado",scroll=False);find("Confirmar horario",scroll=False)
find("Duplicado de día y hora",scroll=False)
screenshot("01-duplicado.png")
tap(find("Quitar",scroll=False))
assert match(dump(),"Duplicado de día y hora") is None
tap(find("Bloque quitado · Deshacer",scroll=False))
find("Duplicado de día y hora",scroll=False)
tap(find("Quitar",scroll=False))
find("Confirmar horario",scroll=False)
# Distinct dates remain; the first similarity is Tendencias.
tap(find("Sí, vincular"))
find("Confirmar horario",scroll=False)
# Reject Historia vs Historia de la educación without merging.
tap(find("No"))
find("Confirmar horario",scroll=False)
screenshot("02-revision.png")
# After No the cards remain separate. Explicit manual linking remains
# available even when an automatic pairing was rejected.
tap(find("Vincular con otro curso: Historia de la educación",desc=True))
tap(find("Elegir otro curso para Historia de la educación",desc=True,scroll=False))
tap(find("Historia",scroll=False))
tap(find("Vincular"))
find("Confirmar horario",scroll=False)
screenshot("02b-vinculo-manual.png")
tap(find("Confirmar horario",scroll=False))
find("Escribe el nombre del horario",scroll=False)
assert match(dump(),"Verificación final de los cursos") is None
# Wait until the IME accepts the complete name. The prior emulator
# screenshot showed only "Q", which correctly fails the 2-character rule.
def edit_field():
 return next(n for n in dump().iter("node") if n.get("class")=="android.widget.EditText")
tap(edit_field())
for attempt in range(5):
 field=edit_field()
 if len(field.get("text",""))>=2 and not field.get("text","").startswith("Ej."):
  break
 adb("shell","input","text","QA")
 time.sleep(2)
else:raise AssertionError("Could not enter a valid schedule name")
name=edit_field().get("text","")
assert 2<=len(name)<=90 and not name.startswith("Ej."),repr(name)
node=find("Crear horario y guardar",scroll=False)
screenshot("03-dialog.png")
tap(node)
# Do not force-stop before the actual save has completed.
for attempt in range(15):
 root=dump()
 if match(root,"Escribe el nombre del horario") is None:
  break
 time.sleep(1)
else:raise AssertionError("Save dialog remained open after valid name: "+name)
screenshot("04-guardado.png")
print("UI_PASS fixed confirmation, duplicate removal/undo, yes/no and manual binding; save dialog closed")
