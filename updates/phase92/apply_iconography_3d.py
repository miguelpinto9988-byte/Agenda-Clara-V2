#!/usr/bin/env python3
"""Apply the 3D iconography without changing routes, state, data, or version."""
from pathlib import Path
import argparse
import re
import struct

PHASE = Path(__file__).resolve().parent
JAVA = "app/src/main/java/pe/agendaclara/app"
RES = "app/src/main/res"
NAMES = "bell calendar folder gear grad home inbox launcher mic more note study tasks".split()

ICON_CLASS = '''package pe.agendaclara.app;

import android.widget.ImageView;

/** Shared artwork; the view still owns its layout, selection and accessibility. */
final class AgendaReliefIcons {
    private AgendaReliefIcons() {}
    static void show(ImageView view, String role) {
        final int art;
        switch (role) {
            case "Inicio": art=R.drawable.ac_relief_home; break;
            case "Tareas": case "check": art=R.drawable.ac_relief_tasks; break;
            case "Estudio": art=R.drawable.ac_relief_study; break;
            case "Calendario": case "calendar": art=R.drawable.ac_relief_calendar; break;
            case "Más": art=R.drawable.ac_relief_more; break;
            case "graduation": art=R.drawable.ac_relief_grad; break;
            case "notes": art=R.drawable.ac_relief_note; break;
            case "folder": art=R.drawable.ac_relief_folder; break;
            case "inbox": art=R.drawable.ac_relief_inbox; break;
            case "link": art=R.drawable.ic_ref_whatsapp; break;
            case "mic": art=R.drawable.ac_relief_mic; break;
            case "bell": art=R.drawable.ac_relief_bell; break;
            case "gear": art=R.drawable.ac_relief_gear; break;
            default: throw new IllegalArgumentException("Unknown Agenda Clara icon: " + role);
        }
        view.setScaleType(ImageView.ScaleType.FIT_CENTER);
        view.setImageResource(art);
    }
}
'''

LEGACY = '''<bitmap xmlns:android="http://schemas.android.com/apk/res/android"
    android:src="@drawable/ac_relief_launcher" android:gravity="fill"/>
'''
ADAPTIVE = '''<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ac_launcher_background"/>
    <foreground android:drawable="@drawable/ac_launcher_foreground"/>
</adaptive-icon>
'''
BACKGROUND = '''<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <gradient android:angle="315" android:startColor="#397EE5" android:endColor="#17265C"/>
</shape>
'''
FOREGROUND = '''<inset xmlns:android="http://schemas.android.com/apk/res/android"
    android:insetLeft="10%" android:insetTop="10%" android:insetRight="10%" android:insetBottom="10%">
    <bitmap android:src="@drawable/ac_relief_launcher" android:gravity="fill"/>
</inset>
'''
REPLACEMENTS = {
    "MainActivity.java": [
        ("""            int tabColor=active?0xff1468d0:MUTED;
            if(!(tabIcon.getTag() instanceof Integer)||((Integer)tabIcon.getTag())!=tabColor){
                tabIcon.setImageTintList(null);
                tabIcon.setImageDrawable(new UiDesign.OutlineIcon(UiDesign.statusIcon(navLabel),tabColor));
                tabIcon.setTag(tabColor);
            }
""", ""),
        ("icon.setImageDrawable(new UiDesign.OutlineIcon(UiDesign.statusIcon(labels[n]),MUTED));",
         "AgendaReliefIcons.show(icon,labels[n]);"),
    ],
    "MiDiaMorePage.java": [
        ("icon.setImageDrawable(new UiDesign.OutlineIcon(symbol, BLUE));", "AgendaReliefIcons.show(icon, symbol);"),
        ('"Usar el dictado de voz de Agenda Clara", "bell",', '"Usar el dictado de voz de Agenda Clara", "mic",'),
    ],
    "MiDiaHeaderView.java": [
        ("pictogram.setImageDrawable(new UiDesign.OutlineIcon(iconName, INK));", "AgendaReliefIcons.show(pictogram, iconName);"),
        ('dateIcon.setImageDrawable(new UiDesign.OutlineIcon("calendar", ACCENT));', 'AgendaReliefIcons.show(dateIcon, "calendar");'),
    ],
    "MiDiaDashboard.java": [
        ('else icon.setImageDrawable(new UiDesign.OutlineIcon("check", fallbackIconColor));',
         'else AgendaReliefIcons.show(icon, "check");'),
    ],
    "MiDiaClassCard.java": [
        ('else cap.setImageDrawable(new UiDesign.OutlineIcon("graduation", VIOLET));',
         'else AgendaReliefIcons.show(cap, "graduation");'),
    ],
    "MiDiaStudyPage.java": [
        ('icon.setImageDrawable(new UiDesign.OutlineIcon("graduation", PURPLE));',
         'AgendaReliefIcons.show(icon, "graduation");'),
    ],
}

def replace(source, before, after, name):
    if source.count(before) != 1:
        if before not in source and (not after or source.count(after) == 1):
            return source
        raise ValueError(f"{name}: unexpected icon anchor")
    return source.replace(before, after, 1)

def apply(root):
    java, res = root / JAVA, root / RES
    manifest = (root / "app/src/main/AndroidManifest.xml").read_text()
    gradle = (root / "app/build.gradle").read_text()
    if not re.search(r"\bversionCode\s+77\b", gradle) or "versionName '3.15.10'" not in gradle:
        raise ValueError("Expected 3.15.10 / 77, no files changed")
    if 'android:icon="@drawable/ic_app"' not in manifest:
        raise ValueError("Launcher icon anchor changed")
    assets = {}
    for name in NAMES:
        data = (PHASE / "icons" / (name + ".png")).read_bytes()
        if data[:16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" or struct.unpack(">II", data[16:24]) != (192, 192):
            raise ValueError("Unexpected icon PNG: " + name)
        assets[res / "drawable-nodpi" / ("ac_relief_" + name + ".png")] = data
    if not (res / "drawable-nodpi/ic_ref_whatsapp.png").is_file():
        raise ValueError("The approved WhatsApp reference is missing")
    outputs = {
        java / "AgendaReliefIcons.java": ICON_CLASS,
        res / "drawable/ic_app.xml": LEGACY,
        res / "drawable/ac_launcher_background.xml": BACKGROUND,
        res / "drawable/ac_launcher_foreground.xml": FOREGROUND,
        res / "drawable-v26/ic_app.xml": ADAPTIVE,
    }
    for name, replacements in REPLACEMENTS.items():
        dst = java / name
        source = dst.read_text()
        for before, after in replacements:
            source = replace(source, before, after, name)
        outputs[dst] = source
    for dst, contents in outputs.items():
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(contents)
    for dst, data in assets.items():
        dst.write_bytes(data)
    print(f"Applied {len(assets)} relief icons, including adaptive launcher; WhatsApp artwork unchanged")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("AgendaClara"))
    apply(parser.parse_args().root)
