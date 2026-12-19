import subprocess,time,xml.etree.ElementTree as ET
app="pe.agendaclara.app"
def adb(*a):return subprocess.check_output(("adb",*a),text=True)
assert adb("shell","getprop","ro.kernel.qemu").strip()=="1"
adb("install","-r","AgendaClara/app/build/outputs/apk/debug/app-debug.apk")
adb("shell","svc","wifi","disable")
adb("shell","svc","data","disable")
for state,need,missing in (
 ("code",("Introduce el código en WhatsApp","ABCD-1234","Abrir WhatsApp"),("El código caducó",)),
 ("expired",("El código caducó","Solicitar otro código"),("ABCD-1234","Abrir WhatsApp")),
 ("resume",("Reanudar conexión",),("Vincular de nuevo",)),
 ("relink",("Vincular de nuevo",),("Reanudar conexión",))
):
 adb("shell","am","force-stop",app)
 adb("shell","am","start","-W","-n",app+"/.WhatsAppLinkUiProbe","--es","scenario",state)
 text=""
 for _ in range(8):
  try:
   adb("shell","uiautomator","dump","/sdcard/agenda-wa-qa.xml")
   r=ET.fromstring(adb("exec-out","cat","/sdcard/agenda-wa-qa.xml"))
   text=" ".join(n.get("text","")+" "+n.get("content-desc","") for n in r.iter("node")).casefold()
   if all(s.casefold() in text for s in need) and all(s.casefold() not in text for s in missing):break
  except (subprocess.CalledProcessError,ET.ParseError):pass
  time.sleep(.5)
 else:raise AssertionError(state+" last visible text="+text)
 print("WHATSAPP_LINK_UI_PASS "+state)

# The simulated linked-but-offline app lets the user change the period without starting a real session.
import re
def nodes_now():
    adb("shell","uiautomator","dump","/sdcard/agenda-wa-qa.xml")
    return list(ET.fromstring(adb("exec-out","cat","/sdcard/agenda-wa-qa.xml")).iter("node"))
def find(nodes,label):
    return next((n for n in nodes if n.get("text","").casefold()==label.casefold()),None)
def tap(n):
    x,y,x2,y2=map(int,re.findall(r"\d+",n.get("bounds","")))
    adb("shell","input","tap",str((x+x2)//2),str((y+y2)//2))
adb("shell","am","force-stop",app)
adb("shell","am","start","-W","-n",app+"/.WhatsAppLinkUiProbe","--es","scenario","resume")
for attempt in range(8):
    roots=nodes_now()
    n=find(roots,"Periodo de revisión: 30 días")
    if n is not None:break
    time.sleep(.40)
else:raise AssertionError("No se mostró Periodo de revisión: 30 días")
tap(n)
roots=nodes_now()
wanted=["1 día","5 días","7 días","30 días","Personalizado"]
assert all(find(roots,k) is not None for k in wanted),"No aparecen las cinco opciones de periodo"
tap(find(roots,"5 días"))
for attempt in range(8):
    roots=nodes_now()
    if find(roots,"Periodo de revisión: 5 días") is not None:break
    time.sleep(.40)
else:raise AssertionError("No se guardó periodo de 5 días")
print("WHATSAPP_PERIOD_UI_PASS presets_and_save")

# Let a fake visible code expire on the same screen without relaunching the Activity.
adb("shell","am","force-stop",app)
adb("shell","am","start","-W","-n",app+"/.WhatsAppLinkUiProbe","--es","scenario","short_code")
initial=nodes_now()
assert find(initial,"ABCD-1234") is not None and find(initial,"Abrir WhatsApp") is not None, "El código simulado no llegó a verse"
end=time.monotonic()+33
while time.monotonic()<end:
    current=nodes_now()
    if find(current,"El código caducó") is not None:
        assert find(current,"ABCD-1234") is None and find(current,"Abrir WhatsApp") is None
        break
    time.sleep(.7)
else: raise AssertionError("La pantalla no quitó el código caducado")
print("WHATSAPP_CYCLE2_ANDROID_EXPIRY_PASS")
