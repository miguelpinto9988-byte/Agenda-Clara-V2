from pathlib import Path
p=Path('AgendaClara/app/build.gradle')
s=p.read_text()
edits={
    'versionCode 77':'versionCode 78',
    "versionName '3.15.10'":"versionName '3.15.11'",
    'buildTypes { debug { signingConfig signingConfigs.development } }':"""buildTypes {
        debug { signingConfig signingConfigs.development }
        release { signingConfig signingConfigs.development }
    }"""
}
for old,new in edits.items():
    assert s.count(old)==1,old
    s=s.replace(old,new)
p.write_text(s)
