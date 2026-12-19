from pathlib import Path
base=Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
p=base/"QuickTaskVoiceParser.java"
s=p.read_text()
if "parseNaturalTask(" not in s:
    key="        if(LEGACY.matcher(spoken).find())return parseCommands(spoken,today);"
    assert s.count(key)==1
    s=s.replace(key,r'''        if(LEGACY.matcher(spoken).find())return parseCommands(spoken,today);
        String source=spoken.trim();
        Matcher changes=Pattern.compile(
            "(?iu)(?:[,;.]\\s*|\\s+)(?:mejor|digo|perd[oó]n|quise decir)\\s*[,;:]?\\s+"
        ).matcher(source);
        ArrayList<String> pieces=new ArrayList<>();int begin=0;
        while(changes.find()){pieces.add(source.substring(begin,changes.start()));begin=changes.end();}
        if(!pieces.isEmpty())pieces.add(source.substring(begin));
        Result result=parseNaturalTask(pieces.isEmpty()?source:pieces.get(0),today);
        if(pieces.size()>1){
            for(int i=1;i<pieces.size();i++){
                String piece=pieces.get(i);
                Result correction=parseNaturalTask(piece,today);
                // Only interpret a correction when it names a field, not when
                // “mejor” simply belongs to the content of the task.
                if((!correction.hadDate&&!correction.hadTime&&!correction.hadReminder)
                    ||!correction.title.trim().isEmpty())
                    {result=parseNaturalTask(source,today);break;}
                if(correction.hadDate){result.hadDate=true;result.date=correction.date;
                    result.dateText=correction.dateText;result.validDate=correction.validDate;}
                if(correction.hadTime){result.hadTime=true;result.time=correction.time;
                    result.timeText=correction.timeText;result.validTime=correction.validTime;}
                if(correction.hadReminder){result.hadReminder=true;result.reminderText=correction.reminderText;
                    result.repeatMinutes=correction.repeatMinutes;result.beforeMinutes=correction.beforeMinutes;
                    result.validReminder=correction.validReminder;}
            }
        }
        String normalized=fold(source);
        result.cancelled=normalized.matches("(?s)^\\s*(?:no (?:anotes|agendes|guardes|crees|registres|apuntes|me recuerdes)|cancela (?:la|esta) tarea)\\b.*")
            || normalized.matches("(?s).*(?:[,;.]\\s*|\\s+)(?:olvidalo|cancela esta tarea|no lo guardes)\\s*[.!]?$");
        if(!result.hadDate&&!result.hadTime){result.date=null;result.time=null;}
        else if(!result.hadDate){result.date=null;result.validDate=false;}
        else if(!result.hadTime)result.time=result.date==null?null:DEFAULT_DEADLINE;
        result.contextHint=(!result.validDate?"¿Qué fecha debe tener la tarea? ":"")
            +(!result.validTime?"¿A qué hora exactamente? ":"")
            +(!result.validReminder?"¿Cuándo quieres el aviso?":"");
        return result;
    }
    private static Result parseNaturalTask(String spoken,LocalDate today){
        Result out=new Result();''')
    key='if(!out.hadDate){m=TOMORROW.matcher(v);if(m.find()){'
    assert s.count(key)==1
    s=s.replace(key,r"""if(!out.hadDate){m=TOMORROW.matcher(v);while(m.find()){
        if(m.group().equals("manana")&&v.substring(Math.max(0,m.start()-12),m.start())
                .matches("(?s).*(?:de|por|en)\\s+la\\s+$"))continue;""")
    key='today.plusDays(2);add(spans,m);}}'
    assert s.count(key)==1
    s=s.replace(key,'today.plusDays(2);add(spans,m);break;}}')
    key='("+NUM+")(?:'
    # Do not parse “para la universidad” as the time “una”.
    line=next(x for x in s.splitlines() if 'Pattern TIME=' in x)
    assert key in line
    s=s.replace(line,line.replace(key,'("+NUM+")(?![a-z])(?:'),1)
    field="        public boolean hadDate,hadTime,hadReminder,validDate=true,validTime=true,validReminder=true;"
    assert s.count(field)==1
    s=s.replace(field,field+"\n        public boolean cancelled;")
    key="            out.title=context.title;"
    assert s.count(key)==1
    s=s.replace(key,r'''            out.title=stripSpokenLead(context.title);
        }
        out.title=stripSpokenLead(out.title);
        // A named part of day without a clock time is a question, not 23:59.
        if(!out.hadTime){
            Matcher period=Pattern.compile("(?iu)\\b(?:por|en)\\s+la\\s+(?:mañana|tarde|noche|madrugada)\\b").matcher(spoken);
            if(period.find()){
                out.hadTime=true;out.validTime=false;out.time=null;out.timeText=period.group();
                out.title=out.title.replace(period.group(),"").trim();
            }
        }
        return out;
    }
    private static String stripSpokenLead(String value){
        return value.replaceFirst("(?iu)^(?:[\\s,;:.!¿?¡-]*(?:por favor|oye|an[oó]ta(?:me)?|apunta(?:me)?|ag[eé]nda(?:me)?|registra(?:me)?|recu[eé]rda(?:me)?|necesito|tengo (?:que|pendiente)|tenemos que|hay que|no me dejes olvidar|no te olvides de)\\b\\s*[,;:]?\\s*|que\\s+)+","").trim();''')
    duplicate="    }\n        }\n        return out;\n    }\n    private static Result parseCommands"
    # The old block close and return follow the replacement.
    suffix="\n        }\n        return out;\n    }\n    private static Result parseCommands"
    left=s.index("    private static String stripSpokenLead(")
    at=s.index(suffix,left)
    s=s[:at]+"\n    }\n    private static Result parseCommands"+s[at+len(suffix):]
    p.write_text(s)

p=base/"AcademicContextInterpreter.java"
s=p.read_text()
old='value.substring(Math.max(0,m.start()-6),m.start()).matches'
new='value.substring(Math.max(0,m.start()-14),m.start()).matches'
if old in s:p.write_text(s.replace(old,new,1))
else:assert new in s

p=base/"VoiceQuickTask.java";s=p.read_text()
if "pendingDeadline" not in s:
    key="            QuickTaskVoiceParser.Result parsed=QuickTaskVoiceParser.parse(spoken,recordingDate);"
    assert s.count(key)==1
    s=s.replace(key,key+r'''
            if(parsed.cancelled){
                status("No guardé ninguna tarea.");
                if(partial!=null)partial.setText("El dictado se canceló.");
                return;
            }''')
    key='            String defaults=(parsed.hadDate?"":"Fecha no mencionada: hoy.  ")+(parsed.hadTime?"":"Hora no mencionada: 11:59 p. m.");'
    assert s.count(key)==1
    s=s.replace(key,r'''            String defaults=(date[0]==null&&time[0]==null&& !parsed.hadDate&&!parsed.hadTime)
                ?"Sin fecha límite. Puedes agregarla si quieres."
                :(!parsed.hadTime&&date[0]!=null?"Sin hora indicada: se propone el final del día.":"");''')
    key='            if(!parsed.validDate||!parsed.validTime){TextView warning=text("Revisa la fecha u hora: no se pudo interpretar con seguridad.",13,UiDesign.BLUE,true);box.addView(warning);gap(box,10);}'
    assert s.count(key)==1
    s=s.replace(key,r'''            final boolean[] pendingDeadline={!parsed.validDate||!parsed.validTime};
            if(pendingDeadline[0]){
                Button noDeadline=button("Dejar la tarea sin vencimiento",false);
                box.addView(noDeadline);gap(box,8);
                noDeadline.setOnClickListener(v->{
                    date[0]=null;time[0]=null;pendingDeadline[0]=false;
                    v.setEnabled(false);
                    ((Button)v).setText("Tarea sin vencimiento");
                    View dateView=box.findViewWithTag("spoken_review_date"),timeView=box.findViewWithTag("spoken_review_time");
                    if(dateView instanceof Button)((Button)dateView).setText("Seleccionar fecha");
                    if(timeView instanceof Button)((Button)timeView).setText("Seleccionar hora");
                });
            }''')
    s=s.replace('ApprovedPng.button(dateButton,"voice_calendar",25);box.addView(dateButton);','ApprovedPng.button(dateButton,"voice_calendar",25);dateButton.setTag("spoken_review_date");box.addView(dateButton);')
    s=s.replace('ApprovedPng.button(timeButton,"voice_clock",25);box.addView(timeButton);','ApprovedPng.button(timeButton,"voice_clock",25);timeButton.setTag("spoken_review_time");box.addView(timeButton);')
    key='            LinearLayout reminderRow=new LinearLayout(activity);'
    opt=r'''            if(!parsed.validTime&&parsed.hadTime&&parsed.timeText.matches("(?iu).+")){
                final LocalTime am=QuickTaskVoiceParser.parseTime(parsed.timeText+" a. m.");
                final LocalTime pm=QuickTaskVoiceParser.parseTime(parsed.timeText+" p. m.");
                if(am!=null&&pm!=null&&!am.equals(pm)){
                    LinearLayout choices=new LinearLayout(activity);
                    for(LocalTime option:new LocalTime[]{am,pm}){
                        Button choice=button(formatTime(option),false);
                        choices.addView(choice,new LinearLayout.LayoutParams(0,dp(47),1));
                        choice.setOnClickListener(v->{time[0]=option;timeButton.setText("Hora: "+formatTime(option));});
                    }
                    box.addView(choices);gap(box,8);
                }
            }
'''
    assert s.count(key)==1
    s=s.replace(key,opt+key)
    key='                if((date[0]==null)!=(time[0]==null)){'
    assert s.count(key)==1
    s=s.replace(key,'''                if(pendingDeadline[0]&&date[0]==null&&time[0]==null){
                    new AlertDialog.Builder(activity,R.style.DialogTheme)
                        .setMessage("Aclara el vencimiento o elige dejar la tarea sin fecha.")
                        .setPositiveButton("Entendido",null).show();return;
                }
'''+key)
    p.write_text(s)
print("Dictado de tareas: correcciones, ambigüedad y guardado explícito")
