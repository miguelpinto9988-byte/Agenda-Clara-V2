from pathlib import Path
root=Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
p=root/"QuickTaskVoiceParser.java"
s=p.read_text()
def once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
s=once(s,"public boolean cancelled;","public boolean cancelled, multipleTasks;")
s=once(s,"        if(!result.hadDate&&!result.hadTime){result.date=null;result.time=null;}",
'''        if(!result.cancelled && hasDistinctTaskRequests(normalized,today)){
            Result separate=new Result();
            separate.multipleTasks=true;
            return separate;
        }
        if(!result.hadDate&&!result.hadTime){result.date=null;result.time=null;}''')
insert=r'''    // Two independently dated requests with an explicit boundary are beyond
    // the one-task editor. Never combine them into a plausible single task.
    private static final Pattern NEXT_TASK=Pattern.compile(
        "(?:[.;!?]\\s*(?:y\\s+)?|,?\\s+y\\s+(?=(?:agrega|anota|apunta|crea|registra)\\b)|\\s+(?=(?:ahora\\s+(?:agrega|anota|apunta|crea|registra)\\s+otra|como\\s+otra|una\\s+segunda)\\s+tarea\\b))"+
        "(?:ahora\\s+)?(?:(?:agrega|anota|apunta|crea|registra)\\s+|como\\s+)?"+
        "(?:otra\\s+tarea|(?:una\\s+)?segunda\\s+tarea)\\b\\s*[:,]?\\s*(?:para\\s+)?"+
        "(?=[a-z]+(?:ar|er|ir)\\b)");
    private static boolean hasDistinctTaskRequests(String source,LocalDate today){
        Matcher next=NEXT_TASK.matcher(source);
        while(next.find()){
            String lead=source.substring(0,next.start()).trim();
            // A dictated quote can cause punctuation even without quote marks.
            if(lead.matches("(?s).*(?:\\b(?:frase|texto|mensaje|leyenda|letrero|cita)(?:\\s+(?:que\\s+)?dice)?|\\bdijo|\\bescribio)\\s*[:,]?$"))
                continue;
            Result first=parseNaturalTask(lead,today), second=parseNaturalTask(source.substring(next.end()),today);
            if(first.hadDate&&second.hadDate&&first.date!=null&&first.validDate&&second.date!=null&&second.validDate
                &&!first.date.equals(second.date)&&!first.title.isEmpty()&&!second.title.isEmpty())return true;
        }
        return false;
    }
'''
s=once(s,"    private static final Pattern INDEPENDENT_CANCEL",insert+"    private static final Pattern INDEPENDENT_CANCEL")
p.write_text(s)
p=root/"VoiceQuickTask.java"
s=p.read_text()
s=once(s,"            // Match user-created category names",'''            if(parsed.multipleTasks){
                status("No guardé ninguna tarea.");
                if(partial!=null)partial.setText("Detecté dos tareas. Cierra y dicta una a la vez.");
                return;
            }
            // Match user-created category names''')
p.write_text(s)
