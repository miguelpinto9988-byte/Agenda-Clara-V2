#!/usr/bin/env python3
"""Verify this phase only changes designated UI files and new resources."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET
from PIL import Image
from apply_iconography_3d import JAVA, RES, NAMES, REPLACEMENTS

before, after = map(Path, sys.argv[1:3])
def inventory(root):
    return {path.relative_to(root).as_posix(): sha256(path.read_bytes()).hexdigest()
            for path in root.rglob("*") if path.is_file()}
old, current = inventory(before), inventory(after)
changed = {key for key,value in current.items() if old.get(key) != value}
assert old.keys() <= current.keys(), "Deleted original files"
expected = {f"{JAVA}/{name}" for name in REPLACEMENTS}
expected.add(f"{JAVA}/AgendaReliefIcons.java")
expected.update(f"{RES}/{name}" for name in [
    "drawable/ic_app.xml", "drawable/ac_launcher_background.xml",
    "drawable/ac_launcher_foreground.xml", "drawable-v26/ic_app.xml"])
expected.update(f"{RES}/drawable-nodpi/ac_relief_{name}.png" for name in NAMES)
assert changed == expected, changed ^ expected
for n in NAMES:
    path = after / RES / "drawable-nodpi" / f"ac_relief_{n}.png"
    with Image.open(path) as image:
        image.load()
        assert image.mode == "RGBA" and image.size == (192, 192), n
        x1,y1,x2,y2 = image.getchannel("A").getbbox()
        assert x1>=8 and y1>=8 and x2<=184 and y2<=184, (n,x1,y1,x2,y2)
for xml in ("drawable/ic_app", "drawable-v26/ic_app", "drawable/ac_launcher_foreground", "drawable/ac_launcher_background"):
    ET.parse(after / RES / (xml + ".xml"))
nav = (after / JAVA / "MainActivity.java").read_text()
assert "item.setSelected(active);" in nav and "MiDiaNavigation.open(this,index)" in nav
assert "item.setContentDescription(navLabel+(active?" in nav
assert "row.setOnClickListener(v -> action.run());" in (after / JAVA / "MiDiaMorePage.java").read_text()
assert "art=R.drawable.ic_ref_whatsapp;" in (after / JAVA / "AgendaReliefIcons.java").read_text()
subprocess.run([sys.executable, str(Path(__file__).with_name("apply_iconography_3d.py")), "--root", str(after)],check=True)
assert current == inventory(after), "Applying twice changes output"
print(f"PASS: {len(NAMES)} assets, {len(expected)} changed files, stable repeat, original WhatsApp and all non-visual files intact")
