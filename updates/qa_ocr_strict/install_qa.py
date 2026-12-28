from pathlib import Path
from shutil import copyfile
from xml.etree import ElementTree as ET
from PIL import Image,ImageDraw,ImageFont
root=Path("AgendaClara/app/src/debug")
p=root/"AndroidManifest.xml";ns="http://schemas.android.com/apk/res/android"
ET.register_namespace("android",ns);doc=ET.parse(p).getroot() if p.exists() else ET.Element("manifest")
app=doc.find("application")
if app is None:app=ET.SubElement(doc,"application")
ET.SubElement(app,"activity",{f"{{{ns}}}name":".StrictReviewProbe",f"{{{ns}}}exported":"true"})
p.parent.mkdir(parents=True,exist_ok=True);ET.ElementTree(doc).write(p,xml_declaration=True,encoding="utf-8")
target=root/"java/pe/agendaclara/app/StrictReviewProbe.java";target.parent.mkdir(parents=True,exist_ok=True)
copyfile(Path(__file__).parent/target.name,target)
# Production OCR entry point, with an unrelated line outside the actual table.
im=Image.open("/tmp/horario_ocr_regresion.png").convert("RGB");d=ImageDraw.Draw(im)
d.text((36,690),"Viernes 14:00 - 15:00 FALSO INTRUSO",font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",20),fill=(20,30,50))
asset=root/"assets/strict_synthetic.png";asset.parent.mkdir(parents=True,exist_ok=True);im.save(asset)
