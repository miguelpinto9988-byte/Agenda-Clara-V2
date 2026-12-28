from pathlib import Path
p = Path("AgendaClara/app/build.gradle")
s = p.read_text()
for old,new in [("versionCode 80","versionCode 81"),("versionName '3.15.13'","versionName '3.15.14'")]:
    assert s.count(old)==1,old
    s=s.replace(old,new)
p.write_text(s)
