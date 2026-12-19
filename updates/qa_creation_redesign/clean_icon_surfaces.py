from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/ScheduleActivity.java")
s=p.read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a))
    s=s.replace(a,b)
sub('button.setBackground(UiDesign.tintedBackground(this,0xff3864f4,14,13));',
    'button.setBackgroundColor(android.graphics.Color.TRANSPARENT);')
sub('        header.setBackground(UiDesign.tintedBackground(this,BLUE,13,10));\n',
    '        header.setBackgroundColor(android.graphics.Color.TRANSPARENT);\n')
sub('        header.addView(academicArt(R.drawable.agenda_art_cat_estudios,25));\n','')
sub('preview?"Aún no se guardó":"Semana completa"','preview?"Semana de clases · borrador":"Semana de clases"')
sub('String icon=heading.contains("foto")?"photo":',
    'String icon=heading.equals("Armar horario")||heading.equals("Horario por voz")?"schedule":\n                    heading.contains("foto")?"photo":')
sub('head(options,scheduleVoiceMode?"Horario por voz":"Agregar cursos manualmente",',
    'head(options,scheduleVoiceMode?"Horario por voz":"Armar horario",')
p.write_text(s)
