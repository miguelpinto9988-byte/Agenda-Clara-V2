from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/CalendarStudyPanel.java")
s=p.read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
sub('    private CalendarStudyPanel(){}','''    private CalendarStudyPanel(){}
    private static android.widget.Button action(MainActivity a,String label,String icon,Runnable onClick){
        android.widget.Button button=a.button(label,onClick);
        ApprovedPng.button(button,icon,24);
        button.setSingleLine(false);
        button.setMaxLines(3);
        return button;
    }
    private static LinearLayout labeled(MainActivity a,String icon,String label,int size){
        LinearLayout line=a.row();
        line.setGravity(Gravity.CENTER_VERTICAL);
        android.widget.ImageView art=ApprovedPng.view(a,icon,26);
        art.setContentDescription(null);
        art.setImportantForAccessibility(android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        LinearLayout.LayoutParams artParams=new LinearLayout.LayoutParams(a.dp(30),a.dp(30));
        artParams.setMarginEnd(a.dp(8));line.addView(art,artParams);
        line.addView(a.text(label,size,INK,true),new LinearLayout.LayoutParams(0,-2,1));
        return line;
    }''')
sub('a.text("Horarios",20,INK,true)','labeled(a,"schedule","Horarios",20)')
sub('a.text(p.name+"   ›",16,INK,true)','labeled(a,"schedule",p.name+"   ›",16)')
sub('a.button("＋  Nuevo horario",()->chooseMethod(a))','action(a,"Nuevo horario","add",()->chooseMethod(a))')
sub('a.button("Crear horario desde foto",()->importPhoto(a))','action(a,"Crear horario desde foto","photo",()->importPhoto(a))')
sub('a.text("Exámenes y parciales",19,INK,true)','labeled(a,"exam","Exámenes y parciales",19)')
sub('a.button("Subir sílabo · PDF, DOC o DOCX",','action(a,"Subir sílabo · PDF, DOC o DOCX","syllabus",')
sub('a.button("Agregar examen o entrega manualmente",()->{','action(a,"Agregar examen o entrega manualmente","exam",()->{')
sub('a.button("Subir imagen del horario",()->{})','action(a,"Subir imagen del horario","photo",()->{})')
sub('a.button("Agregar cursos manualmente",()->{})','action(a,"Agregar cursos manualmente","manual",()->{})')
sub('a.dialogBuilder().setTitle("¿Cómo crearás tu horario?")','a.dialogBuilder().setTitle("¿Cómo crearás tu horario?").setIcon(AgendaIconography.dialogIcon(a,"schedule"))')
for label,icon in [('Abrir clases de este horario','schedule'),('Añadir foto a este horario','photo'),('Agregar curso','study'),('Cambiar nombre','edit'),('Eliminar este horario','trash')]:
    sub(f'a.button("{label}",',f'action(a,"{label}","{icon}",')
p.write_text(s)
