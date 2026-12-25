from pathlib import Path
root=Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
src=Path(__file__).parent
(root/"ScheduleBlockReread.java").write_text((src/"ScheduleBlockReread.java").read_text())
p=root/"ScheduleOcr.java"; s=p.read_text()
a="        return analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),lines,refined.notices,ScheduleHorizontalRules.find(bitmap));"
assert s.count(a)==1
s=s.replace(a,'''        List<Integer> rules=ScheduleHorizontalRules.find(bitmap);
        ScheduleParser.Result normal=analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),lines,refined.notices,rules);
        ScheduleBlockReread.Result blocks=ScheduleBlockReread.run(scanner,bitmap,lines,tiles);
        if(blocks.read>0){
            ScheduleParser.Result local=analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),blocks.lines,
                java.util.Collections.emptyList(),rules);
            normal=ScheduleBlockReread.compare(normal,local);
            normal.uncertain.add("Se leyeron "+blocks.read+" recuadros individualmente y se contrastaron con la foto completa.");
        }
        if(blocks.incomplete)normal.uncertain.add("Algunos recuadros no pudieron releerse. Comprueba las propuestas con la foto.");
        return normal;''')
p.write_text(s)
p=root/"ScheduleActivity.java"; s=p.read_text()
a=s.index("    private void confirmPhotoGroupSummary(")
b=s.index("    /** Old incorrectly separated course groups",a)
s=s[:a]+r'''    private void confirmPhotoGroupSummary(ArrayList<ScheduleEntry> approved,Runnable proceed){
        // Include every detected name, not just selected or uncertain sessions.
        ArrayList<ScheduleEntry> all=new ArrayList<>();
        if(detected!=null)all.addAll(detected.candidates);
        for(ScheduleEntry e:approved)if(!all.contains(e))all.add(e);
        Map<String,List<ScheduleEntry>> groups=ScheduleCourseColors.groups(all);
        LinearLayout panel=col();panel.setPadding(dp(16),dp(10),dp(16),dp(12));
        panel.addView(txt(groups.size()+" cursos detectados · "+approved.size()+" sesiones seleccionadas",15,INK,true));
        panel.addView(txt("Comprueba TODOS los nombres. Corrige el nombre de cada curso; para unir dos lecturas, escribe el mismo nombre en ambas. No cambia el horario ni selecciona clases adicionales.",12,MUTED,false));space(panel,12);
        ArrayList<EditText> fields=new ArrayList<>();
        ArrayList<List<ScheduleEntry>> entries=new ArrayList<>();
        for(List<ScheduleEntry> course:groups.values()){
            ScheduleEntry first=course.get(0);
            LinearLayout item=col();UiDesign.card(item);item.setPadding(dp(12),dp(8),dp(12),dp(8));
            EditText name=new EditText(this);name.setText(first.course);name.setSingleLine(true);
            name.setTextColor(INK);name.setTextSize(14);UiDesign.input(name);
            name.setContentDescription("Confirmar nombre de "+first.course);item.addView(name);
            int selected=0;
            for(ScheduleEntry e:course)if(approved.contains(e))selected++;
            item.addView(txt(course.size()+" sesiones detectadas · "+selected+" seleccionadas",12,MUTED,false));
            for(ScheduleEntry e:course)item.addView(txt(ScheduleEntry.dayName(e.day)+" · "+ScheduleEntry.clock(e.start)+"–"+ScheduleEntry.clock(e.end)+(e.room.isEmpty()?"":" · "+e.room),12,MUTED,false));
            panel.addView(item);space(panel,8);fields.add(name);entries.add(course);
        }
        for(String alert:ScheduleCourseSemanticGuard.audit(approved))panel.addView(txt(alert,12,MUTED,false));
        ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);scroll.addView(panel);
        AlertDialog dialog=scheduleDialog().setTitle("Verificación final de los cursos")
            .setView(scroll).setNegativeButton("Volver a la fotografía",(d,w)->show(5))
            .setPositiveButton("Confirmar todos los nombres",null).create();
        dialog.setOnShowListener(v->dialog.getButton(-1).setOnClickListener(button->{
            ArrayList<String> names=new ArrayList<>();
            for(EditText field:fields){
                String value=field.getText().toString().trim();
                if(value.length()<2||value.length()>120){field.setError("Nombre inválido");return;}
                names.add(value);
            }
            // Apply all explicit edits atomically after validation.
            for(int i=0;i<entries.size();i++)for(ScheduleEntry e:entries.get(i))e.course=names.get(i);
            ScheduleCourseColors.align(all,ScheduleDatabase.get(this).all(profileId));
            dialog.dismiss();proceed.run();
        }));
        dialog.show();
    }
''' + s[b:]
p.write_text(s)
