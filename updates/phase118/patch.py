from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text(encoding="utf-8")
old="String source=normalizeMoonshineCorrection(spoken.trim());"
insert=r'''    private static final Pattern SPLIT_RELATIVE_ALERT=Pattern.compile(
        "(?iu)(?:\\s*[,;.!?]\\s*|\\s+)(?:y\\s+)?"+
        "(?:(av[ií]sa|recu[eé]rda|notif[ií]ca)\\s+(?:a\\s+)?me|me\\s+(av[ií]sas|recu[eé]rdas|notif[ií]cas))\\s+"+
        "((?:(?:"+NUM+")\\s+(?:minutos?|horas?|d[ií]as?)\\s+antes|cada\\s+(?:"+NUM+")\\s+(?:minutos?|horas?|d[ií]as?)))"+
        "\\s*[.!?]*$");
    private static String joinRelativeAlert(String source,LocalDate today){
        Matcher clause=SPLIT_RELATIVE_ALERT.matcher(source);
        if(!clause.find()||clause.start()==0)return source;
        String head=source.substring(0,clause.start()).trim();
        Result anchor=parseNaturalTask(head,today);
        if(!anchor.hadDate||!anchor.validDate||!anchor.hadTime||!anchor.validTime
            ||anchor.hadReminder||anchor.date==null||anchor.time==null||anchor.title.isEmpty())return source;
        String normalizedHead=fold(head).replaceFirst("[,.!?;]+$","").trim();
        String clock=fold(anchor.timeText).trim();
        String day=fold(anchor.dateText).trim();
        if(clock.isEmpty()||day.isEmpty()||(!normalizedHead.endsWith(clock)&&!normalizedHead.endsWith(day)))return source;
        // A malformed token may have come from a quotation, prose, or a
        // message to another person. Do not turn that into a personal alert.
        if(fold(anchor.title).matches("(?s).*\\b(?:avisa[rs]?|dile|decir|mensaje|frase|letrero|texto|cita|dictado|instrucci[oó]n|notificar)\\b.*"))return source;
        String trigger=clause.group(1)!=null?clause.group(1):clause.group(2).replaceFirst("(?i)s$","");
        return head+", "+trigger+"me "+clause.group(3);
    }
'''
anchor="    private static final Pattern NEXT_TASK"
assert s.count(old)==1 and s.count(anchor)==1
p.write_text(s.replace(old,"String source=joinRelativeAlert(normalizeMoonshineCorrection(spoken.trim()),today);").replace(anchor,insert+anchor),encoding="utf-8")
