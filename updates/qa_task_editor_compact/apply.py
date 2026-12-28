#!/usr/bin/env python3
"""Reflow existing task editor controls into approved compact V2 layout, no persistence changes outside the duration field."""
from pathlib import Path
from shutil import copyfile

here = Path(__file__).resolve().parent
src = Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
main = src / "MainActivity.java"
original = main.read_text(encoding="utf-8")
start = original.index("    void openEditor(long taskId,Store.Inbox proposal,Bundle draft){")
end = original.index("\n    void showCategories(){", start)
s = original[start:end]
if "TaskEditorCompact.Row compactDate" in s:
    assert (src / "TaskEditorCompact.java").is_file()
    print("Task editor compact V2 already installed")
    raise SystemExit(0)

def one(old, new):
    global s
    assert s.count(old) == 1, f"Unexpected task editor anchor: {old[:200]!r} ({s.count(old)})"
    s = s.replace(old,new,1)

# The exact same controls and their listeners remain; the main form gets three summary rows.
one('''        final boolean voiceEligible=existing==null&&proposal==null;''','''        box.setPadding(dp(16),dp(10),dp(16),dp(16));
        final TaskEditorCompact.Row compactDate=new TaskEditorCompact.Row(this,"date","Fecha y hora límite","");
        final TaskEditorCompact.Row compactReminder=new TaskEditorCompact.Row(this,"bell","Avisos","");
        final TaskEditorCompact.Row compactCategory=new TaskEditorCompact.Row(this,"folder","Categoría y curso","");
        final TaskEditorCompact.Row compactRepeat=new TaskEditorCompact.Row(this,"repeat","Repetición del aviso","");
        final TaskEditorCompact.Row compactDuration=new TaskEditorCompact.Row(this,"clock","Duración del evento","");
        final TaskEditorCompact.Row compactMore=new TaskEditorCompact.Row(this,null,"Más opciones","");
        final boolean voiceEligible=existing==null&&proposal==null;''')
one('''
        ItemCatalogIcon.bind(taskIconButton,taskIcon[0],"task");''',
    '''
        TaskEditorCompact.icon(this,taskIconButton,taskIcon[0],title.getText());''')
one('''            ItemCatalogIcon.bind(taskIconButton,taskIcon[0],"task");''',
    '''            TaskEditorCompact.icon(this,taskIconButton,taskIcon[0],title.getText());''')
one('''        box.addView(taskIconButton);''','''        box.addView(taskIconButton);
        title.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence value,int start,int count,int after){}
            public void onTextChanged(CharSequence value,int start,int before,int count){
                if(taskIcon[0].isEmpty())TaskEditorCompact.icon(MainActivity.this,taskIconButton,taskIcon[0],value);
            }
            public void afterTextChanged(android.text.Editable value){}
        });''')
one('''        if(proposal!=null){box.addView(text(proposal.reason,12,MUTED,false));TextView original=text(proposal.original,13,MUTED,false);original.setVisibility(View.GONE);box.addView(button("Ver mensaje original",()->original.setVisibility(original.getVisibility()==View.GONE?View.VISIBLE:View.GONE)));box.addView(original);}''',
'''        LinearLayout proposalPane=column();
        if(proposal!=null){proposalPane.addView(text(proposal.reason,12,MUTED,false));TextView original=text(proposal.original,13,MUTED,false);original.setVisibility(View.GONE);proposalPane.addView(button("Ver mensaje original",()->original.setVisibility(original.getVisibility()==View.GONE?View.VISIBLE:View.GONE)));proposalPane.addView(original);}''')
one('''timeBtn.setEnabled(schedule.isChecked());};''','''timeBtn.setEnabled(schedule.isChecked());
            compactDate.setSummary(TaskEditorCompact.due(schedule.isChecked(),dateSet[0],timeSet[0],date[0],time[0]));};''')

# Keep the existing category picker, source-aware icons, category creation, and academic selection.
one('''        final AcademicCourseMatcher.Course[] chosenAcademicCourse={null};''','''        final AcademicCourseMatcher.Course[] chosenAcademicCourse={null};''')  # strict recognition
one('''        box.addView(academicCourseButton);gap(box,9);''','''        AcademicTaskLinks.Link previousCourse=existing!=null?AcademicTaskLinks.get(this).find(t.id):null;
        if(previousCourse!=null)academicCourseButton.setText("Curso: "+previousCourse.course+"  ›");
        if(draft!=null&&!draft.getString("compact_course_profile","").isEmpty()){
            for(AcademicCourseMatcher.Course item:AcademicCourseRouting.catalog(this))
                if(item.profileId.equals(draft.getString("compact_course_profile"))&&item.name.equals(draft.getString("compact_course_name"))){
                    chosenAcademicCourse[0]=item;
                    academicCourseButton.setText("Curso: "+item.name+" · "+item.category+"  ›");
                    break;
                }
        }
        box.addView(academicCourseButton);gap(box,9);''')
# Category callbacks are created before academicCourseButton's declaration, so defer the summary update
# through a harmless mutable Runnable (no data write, and valid Java effectively-final capture).
one('''        Button categoryDisplay=button(TaskOrganization.category(currentCategory)+"  ›",()->{});''','''        final Runnable[] updateCategoryCard={()->{}};
        Button categoryDisplay=button(TaskOrganization.category(currentCategory)+"  ›",()->{});''')
one('''                categoryHeadingIcon.setImageDrawable(ApprovedPng.drawable(this,CategoryRegistry.icon(this,selected)));''',
'''                categoryHeadingIcon.setImageDrawable(ApprovedPng.drawable(this,CategoryRegistry.icon(this,selected)));
                updateCategoryCard[0].run();''')
one('''            academicCourseButton.setText("Curso: "+chosen.name+" · "+chosen.category+"  ›");''',
'''            academicCourseButton.setText("Curso: "+chosen.name+" · "+chosen.category+"  ›");
            updateCategoryCard[0].run();''')
one('''        box.addView(button("＋  Crear nueva categoría",()->showCategoryEditor(null,newName->{''',
'''        Button newCategoryButton=button("＋  Crear nueva categoría",()->showCategoryEditor(null,newName->{''')
one('''            categoryHeadingIcon.setImageDrawable(ApprovedPng.drawable(this,CategoryRegistry.icon(this,newName)));
        })));''','''            categoryHeadingIcon.setImageDrawable(ApprovedPng.drawable(this,CategoryRegistry.icon(this,newName)));
            updateCategoryCard[0].run();
        }));
        box.addView(newCategoryButton);
        updateCategoryCard[0]=()->compactCategory.setSummary(TaskEditorCompact.category(categoryDisplay,academicCourseButton));
        updateCategoryCard[0].run();''')
# The original reminder picker including Personalizar remains the single selection flow.
one('''reminderButton.setText(labels.isEmpty()?"Sin recordatorios · cambiar":android.text.TextUtils.join(" · ",labels)+" · cambiar");};''',
'''reminderButton.setText(labels.isEmpty()?"Sin recordatorios · cambiar":android.text.TextUtils.join(" · ",labels)+" · cambiar");
            compactReminder.setSummary(labels.isEmpty()?"Sin recordatorios":android.text.TextUtils.join(" · ",labels));};''')
one('''        Button repeatButton=button(ModernRepeat.title(rv)+"  ›",()->{});''',
'''        Button repeatButton=button(ModernRepeat.title(rv)+"  ›",()->{});
        compactRepeat.setSummary(ModernRepeat.title(rv));''')
one('''            repeatButton.setText(ModernRepeat.title(chosenValue)+"  ›");''',
'''            repeatButton.setText(ModernRepeat.title(chosenValue)+"  ›");
            compactRepeat.setSummary(ModernRepeat.title(chosenValue));''')
one('''                    repeatButton.setText(ModernRepeat.title(repeatMinutes[0])+"  ›");''',
'''                    repeatButton.setText(ModernRepeat.title(repeatMinutes[0])+"  ›");
                    compactRepeat.setSummary(ModernRepeat.title(repeatMinutes[0]));''')
# Restore explicitly requested duration editing. Retain existing task duration/default 60
# and use the original validated 5..1440 minute range. Only applied at Guardar.
one('''        CheckBox google=new CheckBox(this);''','''        final int[] durationMinutes={draft!=null?draft.getInt("duration",t.duration):t.duration};
        compactDuration.setSummary(durationMinutes[0]+" minutos");
        compactDuration.setOnClickListener(v->{
            LinearLayout durationPane=column();durationPane.setPadding(dp(16),dp(8),dp(16),dp(12));
            EditText amount=input("Duración en minutos",String.valueOf(durationMinutes[0]),android.text.InputType.TYPE_CLASS_NUMBER);
            durationPane.addView(amount);
            AlertDialog durationDialog=dialogBuilder().setTitle("Duración del evento").setIcon(AgendaIconography.dialogIcon(this,"clock"))
                .setView(durationPane).setNegativeButton("Cancelar",null).setPositiveButton("Listo",null).create();
            durationDialog.setOnShowListener(d->durationDialog.getButton(-1).setOnClickListener(b->{
                try{int value=Integer.parseInt(amount.getText().toString().trim());if(value<5||value>1440)throw new NumberFormatException();
                    durationMinutes[0]=value;compactDuration.setSummary(value+" minutos");durationDialog.dismiss();}
                catch(NumberFormatException e){amount.setError("Entre 5 y 1440 minutos.");}
            }));durationDialog.show();
        });
        android.widget.Switch google=new android.widget.Switch(this);''')
one('''        editor=dialogBuilder().setTitle(existing==null?"Nueva tarea":"Editar tarea").setView(scroll).setNegativeButton("Volver",null).setPositiveButton("Guardar",null).create();''',
'''        // Move the already-configured editor controls; all original listeners and draft arrays survive.
        // Neither a secondary selector nor Listo writes a task to storage.
        TaskEditorCompact.detach(notes);TaskEditorCompact.detach(done);
        TaskEditorCompact.detach(schedule);TaskEditorCompact.detach(dateSection);TaskEditorCompact.detach(dateHeading);
        TaskEditorCompact.detach(categoryPicker);TaskEditorCompact.detach(categoryDisplay);
        TaskEditorCompact.detach(academicCourseButton);TaskEditorCompact.detach(newCategoryButton);
        TaskEditorCompact.detach(title);TaskEditorCompact.detach(taskIconButton);
        TaskEditorCompact.detach(dictate);TaskEditorCompact.detach(google);
        box.removeAllViews();
        TaskEditorCompact.put(box,TaskEditorCompact.header(this,existing==null?"Nueva tarea":"Editar tarea",()->{if(editor!=null)editor.dismiss();}));
        gap(box,12);
        if(voiceEligible){dictate.setText("Dictar por voz  ›");dictate.setGravity(Gravity.CENTER_VERTICAL|Gravity.START);TaskEditorCompact.put(box,dictate);gap(box,12);}
        box.addView(text("Nombre de la tarea",15,INK,true));gap(box,5);
        LinearLayout compactTitle=row();
        compactTitle.setBackground(UiDesign.shape(this,0xfff5f8fc,17,UiDesign.BORDER));
        title.setBackgroundColor(android.graphics.Color.TRANSPARENT);title.setHint("Ej. Entregar el ensayo");
        title.setPadding(dp(12),dp(10),dp(5),dp(10));
        compactTitle.addView(title,new LinearLayout.LayoutParams(0,-2,1));
        View iconDivider=new View(this);iconDivider.setBackgroundColor(UiDesign.BORDER);
        compactTitle.addView(iconDivider,new LinearLayout.LayoutParams(dp(1),dp(38)));
        compactTitle.addView(taskIconButton,new LinearLayout.LayoutParams(dp(66),-2));
        box.addView(compactTitle);gap(box,12);
        box.addView(text("Notas (opcional)",15,INK,true));gap(box,5);
        notes.setHint("Añade un detalle…");notes.setBackground(UiDesign.shape(this,0xfff5f8fc,17,UiDesign.BORDER));
        TaskEditorCompact.put(box,notes);gap(box,12);
        if(proposal!=null){TaskEditorCompact.put(box,proposalPane);gap(box,12);}
        // Keep the hidden original category Spinner attached so its selected item is captured normally.
        box.addView(categoryPicker,new LinearLayout.LayoutParams(dp(1),dp(1)));categoryPicker.setVisibility(View.GONE);
        LinearLayout fields=TaskEditorCompact.group(this);
        fields.addView(compactDate,new LinearLayout.LayoutParams(-1,-2));TaskEditorCompact.divide(this,fields);
        fields.addView(compactReminder,new LinearLayout.LayoutParams(-1,-2));TaskEditorCompact.divide(this,fields);
        fields.addView(compactCategory,new LinearLayout.LayoutParams(-1,-2));
        box.addView(fields);gap(box,12);
        LinearLayout datePane=column();datePane.setPadding(dp(12),dp(4),dp(12),dp(10));
        TaskEditorCompact.put(datePane,schedule);TaskEditorCompact.put(datePane,dateSection);
        compactDate.setOnClickListener(v->TaskEditorCompact.show(this,"Fecha y hora límite","date",datePane,refresh));
        compactReminder.setOnClickListener(v->reminderButton.performClick());
        LinearLayout categoryPane=column();categoryPane.setPadding(dp(12),dp(4),dp(12),dp(10));
        categoryPane.addView(text("Categoría",15,INK,true));TaskEditorCompact.put(categoryPane,categoryDisplay);
        gap(categoryPane,8);TaskEditorCompact.put(categoryPane,newCategoryButton);gap(categoryPane,14);
        categoryPane.addView(text("Curso vinculado (opcional)",15,INK,true));TaskEditorCompact.put(categoryPane,academicCourseButton);
        compactCategory.setOnClickListener(v->TaskEditorCompact.show(this,"Categoría y curso","folder",categoryPane,updateCategoryCard[0]));

        LinearLayout extra=TaskEditorCompact.group(this);
        extra.addView(compactMore);box.addView(extra);
        LinearLayout morePane=column();morePane.setPadding(dp(12),dp(4),dp(12),dp(12));
        LinearLayout options=TaskEditorCompact.group(this);
        options.addView(compactRepeat);TaskEditorCompact.divide(this,options);options.addView(compactDuration);morePane.addView(options);
        compactRepeat.setOnClickListener(v->repeatButton.performClick());
        gap(morePane,12);
        LinearLayout device=TaskEditorCompact.group(this),deviceRow=row();
        deviceRow.setPadding(dp(4),dp(8),dp(4),dp(8));
        deviceRow.addView(AgendaIconography.decorative(this,"device_calendar",30),new LinearLayout.LayoutParams(dp(32),dp(32)));
        LinearLayout deviceCopy=column();deviceCopy.setPadding(dp(9),0,dp(7),0);
        deviceCopy.addView(text("Calendario del teléfono",15,INK,true));deviceCopy.addView(text("Crear evento si tiene fecha",12,MUTED,false));
        deviceRow.addView(deviceCopy,new LinearLayout.LayoutParams(0,-2,1));
        google.setText("");google.setContentDescription("Crear evento en el calendario del teléfono");
        deviceRow.addView(google,new LinearLayout.LayoutParams(-2,-2));device.addView(deviceRow);morePane.addView(device);
        if(!available){gap(morePane,6);morePane.addView(text("Elige tu calendario en Conexiones para activar esta opción.",12,MUTED,false));}
        compactMore.setOnClickListener(v->TaskEditorCompact.show(this,"Más opciones","task",morePane,null));
        if(existing!=null){gap(box,10);TaskEditorCompact.put(box,done);}
        editor=dialogBuilder().setView(scroll).setNegativeButton("Cancelar",null).setPositiveButton("Guardar",null).create();''')
# Capture duration and explicitly chosen academic link across a configuration restore.
one('''b.putBoolean("google",google.isChecked());''','''b.putBoolean("google",google.isChecked());b.putInt("duration",durationMinutes[0]);
            if(chosenAcademicCourse[0]!=null){b.putString("compact_course_profile",chosenAcademicCourse[0].profileId);b.putString("compact_course_name",chosenAcademicCourse[0].name);}''')
one('''t.repeatMinutes=repeatMinutes[0];t.calendarEnabled=google.isChecked()&&schedule.isChecked();''','''t.repeatMinutes=repeatMinutes[0];t.duration=durationMinutes[0];t.calendarEnabled=google.isChecked()&&schedule.isChecked();''')
# The main dialog is still the only place that real task save/edit/delete runs.
one('''            editor.getButton(-1).setTag("task_save");editor.getButton(-2).setTag("task_cancel");title.setTag("task_title");''',
'''            editor.getButton(-1).setTag("task_save");editor.getButton(-2).setTag("task_cancel");title.setTag("task_title");
            UiDesign.button(editor.getButton(-1),true);UiDesign.button(editor.getButton(-2),false);''')

# Guard against accidental removal of data-path semantics.
for fragment in (
    'VoiceQuickTask.captureText(this,"Dictar tarea"', 'QuickTaskVoiceParser.parse(heard,LocalDate.now())',
    'captureDraft=()->{', 'Store.get(this).acceptProposal(t,inboxId)', 'Store.get(this).save(t)',
    'AcademicCourseRouting.review(this,t.title+" "+t.notes,t.category,finishSave)',
    'AcademicTaskLinks.get(this).assign(t.id,match.profileId,match.name)',
    'Reminders.schedule(this,t)', 'CalendarBridge.upsert(this,t)',
    '.setNeutralButton("Personalizar"', 'ModernPickers.showDate(', 'ModernPickers.showTime(',
    'ModernRepeat.show(', 'showCategoryEditor(null,newName->{', 'TaskIconSheet.open(',
    't.title=value;t.iconKey=taskIcon[0];', 't.urgent=false;t.done=done.isChecked();',
    't.duration=durationMinutes[0];', 'Reminders.cancel(this,t.id);Store.get(this).delete(t.id)',
):
    assert fragment in s, f"Lost original editor behavior: {fragment}"
assert s.count("Store.get(this).save(t)")==1
assert s.count("Store.get(this).acceptProposal(t,inboxId)")==1
assert s.count("TaskEditorCompact.show(this,")==3
assert s.count('TaskEditorCompact.detach(notes)')==1
new = original[:start]+s+original[end:]
copyfile(here / "TaskEditorCompact.java", src / "TaskEditorCompact.java")
main.write_text(new, encoding="utf-8")
print("PASS: task editor V2 reflow; date, reminders, academic routing, existing draft, edit/delete and save preserved.")
