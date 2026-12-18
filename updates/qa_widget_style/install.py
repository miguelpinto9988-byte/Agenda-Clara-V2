from pathlib import Path
import xml.etree.ElementTree as ET
here = Path(__file__).parent
root = Path("AgendaClara/app/src/debug")
java = root/"java/pe/agendaclara/app/AgendaWidgetPreviewActivity.java"
java.parent.mkdir(parents=True, exist_ok=True)
java.write_bytes((here/java.name).read_bytes())
p = root/"AndroidManifest.xml"
ns = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ns)
doc = ET.parse(p).getroot() if p.exists() else ET.Element("manifest")
app = doc.find("application")
if app is None:
    app = ET.SubElement(doc, "application")
ET.SubElement(app, "activity", {f"{{{ns}}}name":".AgendaWidgetPreviewActivity",f"{{{ns}}}exported":"true"})
ET.ElementTree(doc).write(p, encoding="utf-8", xml_declaration=True)
