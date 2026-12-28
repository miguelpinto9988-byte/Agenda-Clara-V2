#!/usr/bin/env python3
"""Install V5 Listados after approved habits and shared icon gallery."""
from pathlib import Path
from shutil import copyfile
here=Path(__file__).parent
base=Path("AgendaClara/app/src/main")
java=base/"java/pe/agendaclara/app"
def change(path,old,new):
    raw=path.read_text(encoding="utf-8")
    if new in raw:return
    assert raw.count(old)==1, f"{path}: missing or duplicate anchor {old!r}"
    path.write_text(raw.replace(old,new,1),encoding="utf-8")
for name in ("ListaStore.java","ListadosActivity.java"):
    copyfile(here/name,java/name)
dst=base/"res/drawable/ic_agenda_listados.xml"
dst.parent.mkdir(parents=True,exist_ok=True)
copyfile(here/"ic_agenda_listados.xml",dst)
more=java/"MiDiaMorePage.java"
change(more,'() -> HabitsActivity.open(a));','''() -> HabitsActivity.open(a));
        link(a, a.body, "Listados", "Compras, materiales y otras listas", "listados",
                () -> ListadosActivity.open(a));''')
change(more,'AgendaReliefIcons.show(icon, symbol);','''if ("listados".equals(symbol)) icon.setImageResource(R.drawable.ic_agenda_listados);
        else AgendaReliefIcons.show(icon, symbol);''')
change(base/"AndroidManifest.xml",'<activity android:name=".HabitsActivity"','''<activity android:name=".ListadosActivity" android:exported="false" android:windowSoftInputMode="adjustResize"/>
        <activity android:name=".HabitsActivity"''')
assert "static void openHabit(" in (java/"TaskIconSheet.java").read_text()
assert "static void captureText(" in (java/"VoiceQuickTask.java").read_text()
assert (java/"MiDiaQuickActions.java").read_text().count("option(activity, parent,")==2
print("Listados V5: colección, detalle, editor y acceso de Organización")
