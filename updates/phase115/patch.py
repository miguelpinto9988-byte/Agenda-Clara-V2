from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text()
anchor=r'''        Pattern selection=Pattern.compile'''
insert=r'''        // The voice editor supports relative alerts, not separate absolute alert dates.
        // An explicit alert clause must never populate the task's deadline.
        String alertClock="(?:(?:a|para)\\s+las?\\s+"+duration+part+"|al\\s+mediod[ií]a|a\\s+medianoche)";
        String alertWhen="(?:"+endpoint+"(?:\\s+"+alertClock+")?|"+alertClock+"(?:\\s+"+endpoint+")?)";
        Matcher absoluteAlert=Pattern.compile("(?iu)(?:\\s+|\\s*[,.!?;]\\s*)(?:y\\s+)?"+
            "(?:av[ií]sa(?:me|rme)|recu[eé]rdame|notif[ií]ca(?:me|rme)|ponme\\s+un\\s+recordatorio)"+
            "\\s+(?:para\\s+)?("+alertWhen+")\\s*[.!?]*$").matcher(spoken);
        String unsupportedAlert="";
        if(absoluteAlert.find()&&absoluteAlert.start()>0){
            String head=spoken.substring(0,absoluteAlert.start()).trim();
            if(!fold(head).matches("^[\\s,.!?;]*(?:por favor|oye)[\\s,.!?;]*$")){
                unsupportedAlert=absoluteAlert.group(1);
                spoken=head.replaceFirst("[,.;!?]+$","").trim();
            }
        }
'''
old=r'''        if(m.find()){out.hadReminder=true;out.reminderText="sin recordatorio";out.beforeMinutes=0;add(spans,m);}
        else {m=REMINDER.matcher(v);'''
new=r'''        if(!unsupportedAlert.isEmpty()){
            out.hadReminder=true;out.validReminder=false;out.reminderText=unsupportedAlert;
        }
        else if(m.find()){out.hadReminder=true;out.reminderText="sin recordatorio";out.beforeMinutes=0;add(spans,m);}
        else {m=REMINDER.matcher(v);'''
if 'String unsupportedAlert=' not in s:
    assert s.count(anchor)==1 and s.count(old)==1
    s=s.replace(anchor,insert+anchor).replace(old,new)
    p.write_text(s)
print("Una fecha de aviso independiente nunca se convierte en el vencimiento")
