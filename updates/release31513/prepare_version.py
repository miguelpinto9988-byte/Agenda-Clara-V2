from pathlib import Path
p = Path("AgendaClara/app/build.gradle")
s = p.read_text()
for old,new in [("versionCode 79","versionCode 80"),("versionName '3.15.12'","versionName '3.15.13'")]:
    assert s.count(old)==1,old
    s=s.replace(old,new)
p.write_text(s)
