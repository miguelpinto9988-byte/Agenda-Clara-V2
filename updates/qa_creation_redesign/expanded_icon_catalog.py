"""Run from repo root AFTER apply_course_icons.py; optional --test and --require-assets."""
from pathlib import Path
import argparse
import json
import re
import struct
import subprocess
import tempfile

args = argparse.ArgumentParser()
args.add_argument("--test", action="store_true")
args.add_argument("--require-assets", action="store_true")
flags = args.parse_args()

here = Path(__file__).resolve().parent
main = Path("AgendaClara/app/src/main")
java = main / "java/pe/agendaclara/app"
policy = java / "CourseIconPolicy.java"
appearance = java / "CourseIconAppearance.java"

entries = json.loads((here / "icon_catalog_160.json").read_text(encoding="utf-8"))
extra_manifest = here / "icon_catalog_extension.json"
if extra_manifest.exists():
    entries += json.loads(extra_manifest.read_text(encoding="utf-8"))

base = policy.read_text(encoding="utf-8")
legacy = set(re.findall(r'"([a-z0-9_]+)"', base.split("String[] OPTIONS={")[1].split("};")[0]))
keys = [item["key"] for item in entries]
assert len(legacy) == 40, legacy
assert 160 <= len(keys) <= 260, "Catalog capacity is 200–300 icons"
assert len(keys) == len(set(keys)) and not set(keys) & legacy
for entry in entries:
    key = entry["key"]
    assert re.fullmatch(r"[a-z][a-z0-9_]{0,70}", key), key
    assert entry["file"] == f"ic_agenda_{key}.png", entry
    assert all(entry[attr].strip() for attr in ("title", "category", "motif", "color")), entry

catalog = (
    "package pe.agendaclara.app;\n\n"
    "// Generated from the checked-in Agenda Clara catalog; do not renumber keys.\n"
    "final class AgendaIconCatalogData {\n"
    "    static final String[][] ENTRIES={\n"
    + "".join("        {" + ", ".join(json.dumps(item[k], ensure_ascii=False)
                  for k in ("key", "title", "category")) + "},\n" for item in entries)
    + "    };\n"
    "    private static final java.util.Map<String,String> LABELS=new java.util.HashMap<>();\n"
    "    static {for(String[] row:ENTRIES)LABELS.put(row[0],row[1]);}\n"
    "    private AgendaIconCatalogData(){}\n"
    "    static boolean has(String key){return LABELS.containsKey(key);}\n"
    "    static String label(String key){return LABELS.get(key);}\n"
    "}\n"
)

def replace(src, old, new):
    assert src.count(old)==1, old
    return src.replace(old, new, 1)

if "return AgendaIconCatalogData.has(icon);" not in base:
    base = replace(base,
        "for(String key:OPTIONS)if(key.equals(icon))return true;\n        return false;",
        "for(String key:OPTIONS)if(key.equals(icon))return true;\n        return AgendaIconCatalogData.has(icon);")
    base = replace(base,
        'return "General";', 'String title=AgendaIconCatalogData.label(key);\n        return title==null?"General":title;')
render = appearance.read_text(encoding="utf-8")
if "AgendaSubjectIcons.pick" not in render:
    render = replace(render, 'int res=IconografiaFase26.drawable(c,"ic_subject_"+key);',
        "int res=AgendaSubjectIcons.drawable(c,key);\n"
        "        if(res==0)res=AgendaSubjectIcons.drawable(c,CourseIconPolicy.suggested(course));")
    render = render.split("        ScrollView scroll=new WindowLayout.DialogScroll(a);", 1)[0] + (
        "        String suggested=CourseIconPolicy.suggested(course);\n"
        "        String active=CourseIconPolicy.resolve(course,saved(a,scheduleId,course),draft);\n"
        '        AgendaSubjectIcons.pick(a,"Ícono del curso",active,\n'
        '            "Usar sugerencia · "+CourseIconPolicy.label(suggested),CourseIconPolicy.AUTO,selection);\n'
        "    }\n"
        "}\n")
    render = re.sub(r"import android\.(app\.AlertDialog|view\.\w+|widget\.(GridLayout|LinearLayout|ScrollView|TextView));\n","",render)

def has_transparent_png(path):
    raw = path.read_bytes()
    if len(raw)<33 or raw[:8]!=b"\x89PNG\r\n\x1a\n" or raw[12:16]!=b"IHDR":
        return False
    width,height,bpc,colortype = struct.unpack(">IIBB",raw[16:26])
    # Check that alpha is representable; CI artwork validation additionally checks real transparency.
    return width==height==256 and (colortype in (4,6) or b"tRNS" in raw)

installed = [main/"res/drawable-nodpi"/item["file"] for item in entries]
found = [p for p in installed if p.exists()]
assert all(has_transparent_png(p) for p in found), "Expected transparent-capable 256×256 PNG"
if flags.require_assets and len(found)!=len(installed):
    raise SystemExit(f"Faltan {len(installed)-len(found)} PNG; no publicar catálogo incompleto")
print(f"AGENDA_ICON_ASSETS_PRESENT={len(found)}/{len(installed)}")

java_out = {
    "AgendaIconCatalogData.java":catalog,
    "AgendaSubjectIcons.java":(here/"AgendaSubjectIcons.java").read_text(encoding="utf-8"),
    "CourseIconPolicy.java":base,
    "CourseIconAppearance.java":render,
}

if flags.test:
    with tempfile.TemporaryDirectory() as d:
        temp=Path(d)
        pure=[]
        for name in ("AgendaIconCatalogData.java", "CourseIconPolicy.java"):
            p=temp/name
            p.write_text(java_out[name],encoding="utf-8")
            pure.append(str(p))
        subprocess.run(["javac","-d",d,*pure,
                        str(here/"CourseIconPolicyTests.java"),str(here/"ExpandedIconCatalogChecks.java")],check=True)
        for name in ("CourseIconPolicyTests","ExpandedIconCatalogChecks"):
            subprocess.run(["java","-cp",d,"pe.agendaclara.app."+name],check=True)

for name,content in java_out.items():
    (java/name).write_text(content,encoding="utf-8")
raw=main/"res/raw"
raw.mkdir(parents=True,exist_ok=True)
(raw/"agenda_catalog_keep.xml").write_text(
    '<resources xmlns:tools="http://schemas.android.com/tools" '
    'tools:keep="@drawable/ic_subject_*,@drawable/ic_agenda_*" />\n',encoding="utf-8")
print(f"AGENDA_ICON_CATALOG_READY={len(legacy)+len(keys)}")
