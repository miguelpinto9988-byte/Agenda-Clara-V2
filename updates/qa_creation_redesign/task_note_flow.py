from pathlib import Path
import sys
root = Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
dry = "--check" in sys.argv

def one(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(f"Expected exactly one match: {old[:180]!r}; got {text.count(old)}")
    return text.replace(old,new,1)

def edit(name, transform):
    p = root / (name + ".java")
    result=transform(p.read_text())
    if not dry:
        p.write_text(result)
    print("Verified" if dry else "Patched", p.name)

def voice(s):
    s=one(s,'''        active=new Session(activity);active.open();
    }''','''        active=new Session(activity,null,null,null);active.open();
    }
    /** Records off-line and returns only the transcript, without interpreting or saving it. */
    public static void captureText(Activity activity,String heading,String instruction,
            java.util.function.Consumer<String> onTranscript){
        if(activity.isFinishing()||activity.isDestroyed()||onTranscript==null)return;
        if(active!=null)active.close();
        active=new Session(activity,heading,instruction,onTranscript);active.open();
    }''')
    s=one(s,'''        final LocalDate recordingDate;''','''        final LocalDate recordingDate;
        final String captureHeading,captureInstruction;
        final java.util.function.Consumer<String> onTranscript;''')
    s=one(s,'''        Session(Activity a){activity=a;recordingDate=LocalDate.now();blue=a instanceof WidgetTaskActivity?0xff6946F2:UiDesign.BLUE;}''','''        Session(Activity a,String heading,String instruction,java.util.function.Consumer<String> callback){
            activity=a;recordingDate=LocalDate.now();blue=a instanceof WidgetTaskActivity?0xff6946F2:UiDesign.BLUE;
            captureHeading=heading;captureInstruction=instruction;onTranscript=callback;
        }''')
    s=one(s,'''            TextView heading=text("Tarea rápida",24,UiDesign.INK,true);''','''            TextView heading=text(onTranscript==null?"Tarea rápida":captureHeading,24,UiDesign.INK,true);''')
    s=one(s,'''            TextView sub=text("Cuéntame tu tarea con tus propias palabras",13,UiDesign.MUTED,false);''','''            TextView sub=text(onTranscript==null?"Cuéntame tu tarea con tus propias palabras":captureInstruction,
                13,UiDesign.MUTED,false);''')
    s=one(s,'''            TextView help=text("Sin comandos: título, fecha, hora y recordatorio se detectan automáticamente",12,blue,true);''','''            TextView help=text(onTranscript==null?
                "Sin comandos: título, fecha, hora y recordatorio se detectan automáticamente":
                "Al finalizar podrás revisar y editar. No se guardará nada automáticamente.",12,blue,true);''')
    s=one(s,'''            status("Interpretando tu tarea…");finish.setEnabled(false);''','''            status(onTranscript==null?"Interpretando tu tarea…":"Transcribiendo…");finish.setEnabled(false);''')
    s=one(s,'''            example.setPadding(dp(11),dp(10),dp(11),dp(10));content.addView(example);gap(content,12);''','''            if(onTranscript==null){
                example.setPadding(dp(11),dp(10),dp(11),dp(10));content.addView(example);gap(content,12);
            }''')
    return one(s,'''        void openReview(String spoken){
            QuickTaskVoiceParser.Result parsed''','''        void openReview(String spoken){
            if(onTranscript!=null){
                String heard=spoken==null?"":spoken.trim();
                if(heard.isEmpty()){status("No se detectó voz.");return;}
                close();
                if(!activity.isFinishing()&&!activity.isDestroyed())onTranscript.accept(heard);
                return;
            }
            QuickTaskVoiceParser.Result parsed''')

def menu(s):
    s=one(s,'''Runnable taskAction,Runnable noteAction,Runnable voiceAction''','''Runnable taskAction,Runnable noteAction''')
    s=one(s,'''        LinearLayout voice=choice(a,"Tarea rápida","Dictar con comandos · sin grabación guardada","voice_microphone");
''','')
    s=one(s,'''        LinearLayout.LayoutParams top=new LinearLayout.LayoutParams(-1,dp(a,72));
        top.bottomMargin=dp(a,7);
        floating.addView(voice,top);
''','')
    return one(s,'''        voice.setOnClickListener(v->{menu.dismiss();voiceAction.run();});
''','')

def notes(s):
    s=one(s,'''        heading.addView(header,headingText);form.addView(heading);a.gap(form,14);''','''        heading.addView(header,headingText);form.addView(heading);a.gap(form,14);
        Button dictate=a.button("Dictar por voz",()->{});
        dictate.setTag("new_note_dictate");
        ApprovedPng.button(dictate,"voice_microphone",24);
        form.addView(dictate);a.gap(form,8);
        form.addView(text(a,"O escribe la nota debajo",12,UiDesign.MUTED));a.gap(form,12);''')
    return one(s,'''        dialog.setOnShowListener(d->{
            if(original!=null)''','''        dictate.setOnClickListener(v->VoiceQuickTask.captureText(a,"Dictar nota",
            "Di el texto que quieres añadir a la nota.",heard->{
                if(!dialog.isShowing())return;
                String previous=body.getText().toString();
                String separator=previous.isEmpty()||previous.endsWith("\\n")?"":"\\n";
                if(previous.length()+separator.length()+heard.length()>2000){
                    a.toast("El dictado no cabe. Puedes acortar el texto o dictar en partes.");return;
                }
                body.append(separator+heard);
                body.setSelection(body.length());
                a.toast("Texto añadido al borrador.");
            }));
        dialog.setOnDismissListener(d->VoiceQuickTask.closeFor(a));
        dialog.setOnShowListener(d->{
            if(original!=null)''')

def task(s):
    s=one(s,'''                .setItems(new String[]{"Tarea rápida por voz","Nueva tarea","Nueva nota"},
                    (d,index)->{
                        if(index==0)VoiceQuickTask.show(this);
                        else if(index==1)openEditor(-1,null,null);
                        else StickyNotesUi.showEditor(this,null);
                    })''','''                .setItems(new String[]{"Nueva tarea","Nueva nota"},
                    (d,index)->{
                        if(index==0)openEditor(-1,null,null);
                        else StickyNotesUi.showEditor(this,null);
                    })''')
    s=one(s,'''            ()->StickyNotesUi.showEditor(this,null),()->VoiceQuickTask.show(this));''','''            ()->StickyNotesUi.showEditor(this,null));''')
    cut=s.index("    void openEditor(long taskId,Store.Inbox proposal,Bundle draft){")
    prefix,s=s[:cut],s[cut:]
    s=one(s,'''        EditText title=input("Nombre de la tarea"''','''        final boolean voiceEligible=existing==null&&proposal==null;
        final boolean[] changed={draft!=null && draft.getBoolean("voice_date_edited"),
            draft!=null && draft.getBoolean("voice_time_edited"),
            draft!=null && draft.getBoolean("voice_schedule_edited"),
            draft!=null && draft.getBoolean("voice_alert_edited"),
            draft!=null && draft.getBoolean("voice_alert_filled")};
        Button dictate=button("Dictar por voz",()->{});
        if(voiceEligible){
            dictate.setTag("new_task_dictate");
            ApprovedPng.button(dictate,"voice_microphone",24);
            box.addView(dictate);gap(box,8);
            box.addView(text("O completa los campos a mano",12,MUTED,false));gap(box,8);
        }
        EditText title=input("Nombre de la tarea"''')
    s=one(s,'''date[0]=LocalDate.now();dateSet[0]=true;refresh.run();});tomorrow.setOnClickListener(v->{date[0]=LocalDate.now().plusDays(1);dateSet[0]=true;refresh.run();''','''date[0]=LocalDate.now();dateSet[0]=true;changed[0]=true;refresh.run();});tomorrow.setOnClickListener(v->{date[0]=LocalDate.now().plusDays(1);dateSet[0]=true;changed[0]=true;refresh.run();''')
    s=one(s,'''chosenDate->{date[0]=chosenDate;dateSet[0]=true;refresh.run();''','''chosenDate->{date[0]=chosenDate;dateSet[0]=true;changed[0]=true;refresh.run();''')
    s=one(s,'''chosenTime->{time[0]=chosenTime;timeSet[0]=true;refresh.run();''','''chosenTime->{time[0]=chosenTime;timeSet[0]=true;changed[1]=true;refresh.run();''')
    s=one(s,'''        schedule.setOnCheckedChangeListener((v,checked)->refresh.run());refresh.run();''','''        schedule.setOnClickListener(v->changed[2]=true);
        schedule.setOnCheckedChangeListener((v,checked)->refresh.run());refresh.run();''')
    s=one(s,'''offsets.clear();offsets.addAll(pending);redraw.run();''','''offsets.clear();offsets.addAll(pending);changed[3]=true;redraw.run();''')
    s=one(s,'''offsets.add((int)n);redraw.run();custom.dismiss();''','''offsets.add((int)n);changed[3]=true;redraw.run();custom.dismiss();''')
    s=one(s,'''            repeatMinutes[0]=chosenValue;
            repeatButton.setText''','''            repeatMinutes[0]=chosenValue;changed[3]=true;
            repeatButton.setText''')
    s=one(s,'''        captureDraft=()->{''','''        final AlertDialog draftDialog=editor;
        if(voiceEligible)dictate.setOnClickListener(v->VoiceQuickTask.captureText(this,"Dictar tarea",
            "Cuéntame qué necesitas hacer, y cuándo si tiene fecha.",heard->{
                if(!draftDialog.isShowing())return;
                QuickTaskVoiceParser.Result spoken=QuickTaskVoiceParser.parse(heard,LocalDate.now());
                if(spoken.cancelled){toast("No se cambió el borrador.");return;}
                if(spoken.multipleTasks){toast("Dicta una sola tarea a la vez.");return;}
                boolean leftManual=false;
                if(title.getText().toString().trim().isEmpty()&&!spoken.title.isEmpty())title.setText(spoken.title);
                else if(!spoken.title.isEmpty())leftManual=true;
                if(notes.getText().toString().trim().isEmpty()&&!spoken.notes.isEmpty())notes.setText(spoken.notes);
                else if(!spoken.notes.isEmpty())leftManual=true;
                boolean hasWhen=spoken.hadDate||spoken.hadTime;
                if(hasWhen&&(!changed[2]||schedule.isChecked())){
                    if(!changed[2])schedule.setChecked(true);
                    if(!changed[0]){
                        dateSet[0]=spoken.hadDate&&spoken.validDate&&spoken.date!=null;
                        if(dateSet[0])date[0]=spoken.date;
                    }else if(spoken.hadDate)leftManual=true;
                    if(!changed[1]){
                        timeSet[0]=spoken.hadTime&&spoken.validTime&&spoken.time!=null;
                        if(timeSet[0])time[0]=spoken.time;
                    }else if(spoken.hadTime)leftManual=true;
                }else if(hasWhen){
                    leftManual=true; // User explicitly turned scheduling off.
                }else if(!changed[0]&&!changed[1]&&!changed[2]&&!changed[3]&&!changed[4]){
                    // A title-only dictation should not copy the manual form's default due date.
                    schedule.setChecked(false);
                }
                if(!changed[3]&&!changed[4]){
                    // Manual form has preset offsets; only copy alarms mentioned in the dictation.
                    offsets.clear();repeatMinutes[0]=0;
                    if(spoken.hadReminder&&spoken.validReminder&&schedule.isChecked()){
                        if(spoken.beforeMinutes>0)offsets.add(spoken.beforeMinutes);
                        repeatMinutes[0]=spoken.repeatMinutes;
                        changed[4]=true;
                    }
                    repeatButton.setText(ModernRepeat.title(repeatMinutes[0])+"  ›");
                }else if(spoken.hadReminder&&spoken.validReminder)leftManual=true;
                refresh.run();redraw.run();
                ArrayList<String> cautions=new ArrayList<>();
                if(leftManual)cautions.add("Se conservó tu edición");
                if(schedule.isChecked()&&(!dateSet[0]||!timeSet[0]))
                    cautions.add(!dateSet[0]&&!timeSet[0]?"Elige fecha y hora":!dateSet[0]?"Elige la fecha":"Elige la hora");
                if(spoken.hadReminder&&(!spoken.validReminder||!schedule.isChecked()))
                    cautions.add("Revisa el recordatorio");
                toast(cautions.isEmpty()?"Revisa el borrador antes de guardar":
                    android.text.TextUtils.join(" · ",cautions));
            }));
        captureDraft=()->{''')
    s=one(s,'''b.putBoolean("google",google.isChecked());restoreDraft=b;''','''b.putBoolean("google",google.isChecked());
            b.putBoolean("voice_date_edited",changed[0]);b.putBoolean("voice_time_edited",changed[1]);
            b.putBoolean("voice_schedule_edited",changed[2]);b.putBoolean("voice_alert_edited",changed[3]);
            b.putBoolean("voice_alert_filled",changed[4]);
            restoreDraft=b;''')
    s=one(s,'''editor.setOnDismissListener(d->{captureDraft=null;restoreDraft=null;editor=null;});''','''editor.setOnDismissListener(d->{VoiceQuickTask.closeFor(this);captureDraft=null;restoreDraft=null;editor=null;});''')
    return prefix+s

edit("VoiceQuickTask",voice)
edit("CreationChoices",menu)
edit("StickyNotesUi",notes)
edit("MainActivity",task)
