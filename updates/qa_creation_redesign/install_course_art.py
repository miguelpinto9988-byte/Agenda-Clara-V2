from pathlib import Path
import shutil
from PIL import Image
base=Path("AgendaClara/app/src/main/res/drawable-nodpi")
assets=Path(__file__).with_name("course_art")
assets_set={p.name for p in assets.glob("ic_subject_*.png")}
old={p.name for p in base.glob("ic_subject_*.png")}
if len(old)!=40 or assets_set!=old:
    raise AssertionError(f"Course asset mismatch: missing {sorted(old-assets_set)}, unexpected {sorted(assets_set-old)}")
for name in sorted(assets_set):
    with Image.open(assets/name) as im:
        if im.size!=(256,256) or im.mode!="RGBA" or im.getpixel((0,0))[3]!=0:
            raise AssertionError(f"Invalid dimensions or transparency: {name}")
        if any(im.getpixel(xy)[3]!=0 for xy in [(0,255),(255,0),(255,255)]):
            raise AssertionError(f"Opaque corner: {name}")
for name in sorted(assets_set):
    shutil.copyfile(assets/name,base/name)
print(f"COURSE_ART_ASSETS_PASS {len(assets_set)}")
