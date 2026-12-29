from pathlib import Path

gradle = Path("AgendaClara/app/build.gradle")
source = gradle.read_text(encoding="utf-8")
if "versionCode 82" not in source or "versionName '3.15.15'" not in source:
    assert source.count("versionCode 81") == 1
    assert source.count("versionName '3.15.14'") == 1
    source = source.replace("versionCode 81", "versionCode 82", 1)
    source = source.replace("versionName '3.15.14'", "versionName '3.15.15'", 1)
if "applicationId 'pe.agendaclara.app.review'" not in source:
    assert source.count("applicationId 'pe.agendaclara.app'") == 1
    source = source.replace("applicationId 'pe.agendaclara.app'", "applicationId 'pe.agendaclara.app.review'", 1)
gradle.write_text(source, encoding="utf-8")
