import re,subprocess,time,xml.etree.ElementTree as ET
def adb(*args):return subprocess.check_output(["adb",*args],text=True,timeout=30)
for _ in range(12):
    adb("shell","uiautomator","dump","/sdcard/cancelqa.xml")
    root=ET.fromstring(adb("shell","cat","/sdcard/cancelqa.xml"))
    visible=[n.get("text","") for n in root.iter("node")]
    if any("Recuadros revisados:" in t for t in visible):
        for n in root.iter("node"):
            if "Cancelar lectura" in n.get("text",""):
                a=list(map(int,re.findall(r"\d+",n.get("bounds",""))))
                if len(a)==4 and a[0]<a[2] and a[1]<a[3]:
                    with open("ocr-comparison/synthetic/00-progreso.png","wb") as out:
                        subprocess.check_call(["adb","exec-out","screencap","-p"],stdout=out)
                    adb("shell","input","tap",str((a[0]+a[2])//2),str((a[1]+a[3])//2))
                    time.sleep(2)
                    print("PASS: progress counts visible and cancel action pressed")
                    raise SystemExit(0)
    time.sleep(.5)
raise AssertionError("Progress/cancel control unavailable")
