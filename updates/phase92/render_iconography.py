#!/usr/bin/env python3
"""Regenerate the iconographic assets with Inkscape. No network dependencies."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

OUT = Path(__file__).resolve().parent / "icons"
OUT.mkdir(exist_ok=True)

# Assigned by object, not gradients blending different colors: each ramp is a single material.
COLORS = {
    "sky": ("#77ceff", "#2396ee", "#1752af"),
    "blue": ("#7caeff", "#477df2", "#2842a9"),
    "indigo": ("#a0a8ff", "#6770e8", "#3d3d9c"),
    "purple": ("#d6abff", "#9d65e7", "#6038a5"),
    "mint": ("#8af0b7", "#2eba70", "#147248"),
    "aqua": ("#80eee8", "#2bb8bf", "#187582"),
    "gold": ("#fff09a", "#ffca54", "#bc741f"),
    "coral": ("#ffc2b5", "#f58072", "#bc4d49"),
    "paper": ("#ffffff", "#eaf3ff", "#a0b9dc"),
}
def mix(a, b, amount):
    pair = (tuple(int(c[i:i+2],16) for i in (1,3,5)) for c in (a,b))
    left,right = pair
    return "#" + "".join(f"{round(x+(y-x)*amount):02x}" for x,y in zip(left,right))

DEFS = "".join(
    f'<linearGradient id="{n}" x1="12%" x2="83%" y1="0%" y2="100%">'
    f'<stop stop-color="{mix(p[0], "#ffffff", .12)}"/>'
    f'<stop offset=".30" stop-color="{p[0]}"/>'
    f'<stop offset=".80" stop-color="{p[1]}"/>'
    f'<stop offset="1" stop-color="{mix(p[1], p[2], .30)}"/></linearGradient>'
    f'<linearGradient id="{n}-edge" x1="10%" x2="90%" y1="0%" y2="100%">'
    f'<stop stop-color="{p[1]}"/><stop offset="1" stop-color="{p[2]}"/></linearGradient>'
    for n,p in COLORS.items()
)

def path(d, mat, depth=4, gloss=.45):
    highlight=f' stroke="white" stroke-width=".8" stroke-opacity="{gloss}" stroke-linejoin="round"'
    return (f'<path d="{d}" fill="{COLORS[mat][2]}" transform="translate(1.6 {depth+.7})" opacity=".68"/>'
            f'<path d="{d}" fill="url(#{mat}-edge)" transform="translate(1.5 {depth})"/>'
            f'<path d="{d}" fill="url(#{mat})"{highlight}/>')

def bar(d, mat, w=7):
    return (f'<path d="{d}" fill="none" stroke="{COLORS[mat][2]}" stroke-width="{w+1}" '
            'stroke-linecap="round" stroke-linejoin="round" transform="translate(0 2)"/>'
            f'<path d="{d}" fill="none" stroke="url(#{mat})" stroke-width="{w}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')

def rect(x,y,w,h,r,mat,depth=4):
    return path(f'M{x+r} {y}H{x+w-r}Q{x+w} {y} {x+w} {y+r}V{y+h-r}Q{x+w} {y+h} '
                f'{x+w-r} {y+h}H{x+r}Q{x} {y+h} {x} {y+h-r}V{y+r}Q{x} {y} {x+r} {y}Z',mat,depth)

def dot(x,y,r,mat,depth=3):
    return path(f'M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z',mat,depth)

def calendar(launcher=False):
    cover = "blue" if launcher else "coral"
    return (rect(19,19,66,64,13,cover,6)+rect(23,36,58,43,9,"paper",2)
            +bar('M35 16V29M68 16V29',"gold" if launcher else "paper",6)
            +(bar("M36 57l9 9 23-22","mint",7) if launcher else
               dot(36,50,3,"coral")+dot(50,50,3,"coral")+dot(64,50,3,"coral")
               +dot(36,64,3,"coral")+dot(50,64,3,"coral")+dot(64,64,3,"coral")))

ICONS = {
    "home": path("M14 44 44 16Q49 11 55 16L84 43Q88 47 84 52H77V78Q77 84 71 84H28Q22 84 22 78V52H15Q10 49 14 44Z","sky",6)
        +path("M16 41 44 15Q50 10 55 15L83 41Q89 48 82 51L50 24 21 51Q13 52 13 47Z","blue")
        +rect(41,59,19,25,5,"paper",1)+bar("M24 38L43 20","sky",2.2),
    "tasks": rect(23,20,58,64,13,"blue",6)+rect(29,27,46,49,8,"paper",2)
        +rect(39,15,25,16,6,"gold",3)+bar("M44 19H58","paper",2.3)+bar("M39 52l8 8 17-18","mint",6),
    "study": path("M18 23Q34 18 51 29Q68 18 83 23V72Q65 68 51 79Q35 68 18 72Z","purple",7)
        +path("M21 21Q35 17 50 28V70Q35 62 21 67Z","paper",2)
        +path("M52 28Q68 17 80 21V67Q68 62 52 70Z","paper",2)
        +bar("M28 39q8-1 14 3m-14 8q8-1 14 3M61 43q7-4 12-4m-12 15q7-4 12-4","purple",3.5),
    "calendar": calendar(),
    "more": rect(18,27,65,47,17,"indigo",6)+dot(34,49,5,"paper")+dot(51,49,5,"paper")+dot(68,49,5,"paper"),
    "note": path("M23 17H72Q79 17 79 25V60L56 83H23Q17 83 17 76V24Q17 17 23 17Z","gold",5)
        +path("M56 83V66Q56 60 62 60H79Z","paper",1)+bar("M29 38H66M29 51H58M29 64H43","paper",4),
    "folder": path("M14 32Q14 24 22 24H42L51 32H78Q86 32 86 40V70Q86 79 78 79H22Q14 79 14 70Z","gold",6)
        +path("M18 43Q19 39 25 39H82Q88 39 86 46L80 74Q79 79 73 79H23Q17 79 18 73Z","gold",2)
        +bar("M29 49H70","paper",3)+bar("M28 64H55","gold",2.5),
    "inbox": path("M17 51L28 27Q30 22 36 22H68Q74 22 76 27L87 51V74Q87 80 80 80H24Q17 80 17 74Z","aqua",6)
        +path("M23 51H41L47 58H58L64 51H81V72H23Z","paper",3)+bar("M52 31V47M44 40l8 8 8-8","mint",5),
    "bell": dot(51,77,8,"coral",3)
        +path("M22 68L29 60V45Q29 27 44 24V21Q51 15 58 21V24Q74 27 74 45V60L81 68Q81 73 75 73H27Q22 73 22 68Z","gold",4)
        +bar("M38 42Q38 35 44 33","paper",4),
    "gear": path("M43 16H58L62 27 71 31 83 29 90 41 83 51 83 59 90 69 83 81 71 79 62 83 58 92H43L39 83 30 79 18 81 11 69 18 59V51L11 41 18 29 30 31 39 27Z","blue",4)
        +dot(50,54,20,"indigo",3)+dot(50,53,13,"paper",2)+bar("M43 47Q47 42 53 44","paper",2.6),
    "grad": path("M27 46H75V66Q50 85 27 66Z","purple",6)
        +path("M10 44 50 25 90 43 50 64Z","indigo",5)+bar("M50 45L77 53V73","gold",5)
        +dot(77,75,5,"gold",2),
    "mic": rect(37,15,26,48,13,"coral",4)+bar("M27 48v6q0 19 23 19t23-19v-6M50 75v10m-14 1h28","blue",6)
        +bar("M45 26h10m-10 8h10m-10 8h10","paper",2.6),
}

def render(name, artwork, tmp):
    src = tmp / (name+".svg")
    src.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 104 104">{f"<defs>{DEFS}</defs>"}{artwork}</svg>')
    subprocess.run(["inkscape",str(src), "--export-width=512", f"--export-filename={OUT / (name+'.png')}"],
                   check=True, stdout=subprocess.DEVNULL)

# Other roles use the original same-batch archive; Más is assembled from its
# calendar keycaps, not replaced with a new outline or a synthetic redraw.
COMPLEMENTARY = {"folder", "grad", "inbox", "mic", "note"}
with TemporaryDirectory() as folder:
    for name, artwork in ICONS.items():
        if name in COMPLEMENTARY:
            render(name, artwork, Path(folder))
