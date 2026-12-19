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
