from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/ScheduleActivity.java")
s=p.read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a))
    s=s.replace(a,b)
sub('preview?"Aún no se guardó":"Semana completa"','preview?"Semana de clases · borrador":"Semana de clases"')
sub('String icon=heading.contains("foto")?"photo":',
    'String icon=heading.equals("Armar horario")||heading.equals("Horario por voz")?"schedule":\n                    heading.contains("foto")?"photo":')
sub('head(options,scheduleVoiceMode?"Horario por voz":"Agregar cursos manualmente",',
    'head(options,scheduleVoiceMode?"Horario por voz":"Armar horario",')
p.write_text(s)
