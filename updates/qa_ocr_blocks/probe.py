from pathlib import Path
src=Path(__file__).parent
root=Path("AgendaClara/app/src/debug")
java=root/"java/pe/agendaclara/app"
java.mkdir(parents=True,exist_ok=True)
(java/"BlockPhotoProbe.java").write_text((src/"BlockPhotoProbe.java").read_text())
assets=root/"assets"
assets.mkdir(parents=True,exist_ok=True)
(assets/"qa_schedule_photo.png").write_bytes(Path("/tmp/horario_ocr_regresion.png").read_bytes())
p=root/"AndroidManifest.xml"
if p.exists():
    s=p.read_text()
    assert s.count("</application>")==1
    p.write_text(s.replace("</application>",'    <activity android:name=".BlockPhotoProbe" android:exported="true" />\n</application>'))
else:
    p.write_text('<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application><activity android:name=".BlockPhotoProbe" android:exported="true"/></application></manifest>')
