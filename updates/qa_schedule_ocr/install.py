from pathlib import Path
from shutil import copyfile
from xml.etree import ElementTree as ET

src = Path(__file__).resolve().parent
root = Path("AgendaClara/app/src/debug")
p = root/"AndroidManifest.xml"
ns = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ns)
doc = ET.parse(p).getroot() if p.exists() else ET.Element("manifest")
app = doc.find("application")
if app is None:
    app = ET.SubElement(doc, "application")
ET.SubElement(app, "activity", {f"{{{ns}}}name": ".ScheduleOcrProbeActivity", f"{{{ns}}}exported": "true"})
p.parent.mkdir(parents=True,exist_ok=True)
ET.ElementTree(doc).write(p, xml_declaration=True, encoding="utf-8")
java = root/"java/pe/agendaclara/app/ScheduleOcrProbeActivity.java"
java.parent.mkdir(parents=True,exist_ok=True)
copyfile(src/java.name, java)
assets = root/"assets/schedule_ocr"
assets.mkdir(parents=True,exist_ok=True)
for f in sorted((src/"fixtures").glob("*.jpg")):
    copyfile(f,assets/f.name)
assert len(list(assets.glob("*.jpg"))) == 7
