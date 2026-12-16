#!/usr/bin/env python3
"""Verify this phase only changes designated UI files and new resources."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET
from PIL import Image
from zipfile import ZipFile
from apply_iconography_3d import JAVA, RES, NAMES, ORIGINALS, BASE_ART, REPLACEMENTS

before, after = map(Path, sys.argv[1:3])
def inventory(root):
    return {path.relative_to(root).as_posix(): sha256(path.read_bytes()).hexdigest()
            for path in root.rglob("*") if path.is_file()}
old, current = inventory(before), inventory(after)
changed = {key for key,value in current.items() if old.get(key) != value}
assert old.keys() <= current.keys(), "Deleted original files"
expected = {f"{JAVA}/{name}" for name in REPLACEMENTS}
expected.add(f"{JAVA}/AgendaReliefIcons.java")
expected.update(f"{RES}/drawable-nodpi/ac_relief_{name}.png" for name in NAMES)
expected.update(f"{RES}/drawable-nodpi/{name}.png" for name in ORIGINALS)
assert changed == expected, changed ^ expected
with ZipFile(BASE_ART) as source:
    for name in ORIGINALS + ["ic_midia_tareas", "ic_midia_estudio", "ic_midia_eventos", "ic_midia_logros"]:
        path = after / RES / "drawable-nodpi" / (name + ".png")
        assert path.read_bytes() == source.read(path.name), name
for n in NAMES:
    path = after / RES / "drawable-nodpi" / f"ac_relief_{n}.png"
    with Image.open(path) as image:
        image.load()
        assert image.mode == "RGBA" and image.size == (512, 512), n
        x1,y1,x2,y2 = image.getchannel("A").getbbox()
        assert x1>=22 and y1>=22 and x2<=490 and y2<=490, (n,x1,y1,x2,y2)
legacy = f"{RES}/drawable/ic_app.xml"
assert old[legacy] == current[legacy], "Original icon changed"
assert not (after / RES / "drawable-v26/ic_app.xml").exists()
assert ET.parse(after / legacy).getroot().tag == "vector"
nav = (after / JAVA / "MainActivity.java").read_text()
assert "item.setSelected(active);" in nav and "MiDiaNavigation.open(this,index)" in nav
assert "item.setContentDescription(navLabel+(active?" in nav
assert "row.setOnClickListener(v -> action.run());" in (after / JAVA / "MiDiaMorePage.java").read_text()
assert "art=R.drawable.ic_ref_whatsapp;" in (after / JAVA / "AgendaReliefIcons.java").read_text()
subprocess.run([sys.executable, str(Path(__file__).with_name("apply_iconography_3d.py")), "--root", str(after)],check=True)
assert current == inventory(after), "Applying twice changes output"
print(f"PASS: {len(NAMES)} complementary assets and byte-identical original family; {len(expected)} changed files, stable repeat, original launcher, WhatsApp and all non-visual files intact")
