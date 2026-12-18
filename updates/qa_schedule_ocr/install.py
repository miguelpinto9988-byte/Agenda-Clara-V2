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

# Debug-only fixture injection: actual ScheduleActivity pipeline and review,
# without relying on a specific DocumentsUI provider in CI.
activity=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/ScheduleActivity.java")
original=activity.read_text()
anchor='''            // No empty profile/category is created before OCR and course review.
            profileId="";
            show(1);
            return;'''
assert original.count(anchor)==1
activity.write_text(original.replace(anchor,'''            // No empty profile/category is created before OCR and course review.
            profileId="";
            show(1);
            String qaFixture=getIntent().getStringExtra("qa_cache_fixture");
            if(qaFixture!=null && qaFixture.matches("qa-ocr-fixture-[1-7][.]jpg")){
                java.io.File sample=new java.io.File(getCacheDir(),qaFixture);
                if(sample.isFile())recognize(android.net.Uri.fromFile(sample));
            }
            return;'''))