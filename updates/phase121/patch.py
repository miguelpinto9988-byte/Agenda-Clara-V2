from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text()
start=s.index('    private static String applyDateContrast(')
end=s.index('    private static final Pattern WEEKDAY_WITH_CLOCK',start)
base=s[start:end]
new=r'''    private static final Pattern TERMINAL_DIRECT_RELATIVE_ALERT=Pattern.compile(
        "(?iu)(?:\\s*[,;.!?]\\s*|\\s+)(?:y\\s+)?"+
        "(?:av[ií]same|recu[eé]rdame|notif[ií]came)\\s+"+
        "(?:(?:"+NUM+")\\s+(?:minutos?|horas?|d[ií]as?)\\s+antes|cada\\s+(?:"+NUM+")\\s+(?:minutos?|horas?|d[ií]as?))"+
        "\\s*[.!?]*$");
    private static String applyDateContrast(String source,LocalDate today){
        String ordinary=applyBareDateContrast(source,today);
        if(!source.equals(ordinary))return ordinary;
        Matcher alert=SPLIT_RELATIVE_ALERT.matcher(source);
        if(!alert.find()){
            alert=TERMINAL_DIRECT_RELATIVE_ALERT.matcher(source);
            if(!alert.find())return source;
        }
        String prefix=source.substring(0,alert.start()).trim();
        String corrected=applyBareDateContrast(prefix,today);
        if(prefix.equals(corrected))return source;
        Result due=parseNaturalTask(corrected,today);
        if(!due.hadTime||!due.validTime||due.time==null||!due.hadDate||!due.validDate||due.date==null
            ||due.hadReminder||due.title.isEmpty())return source;
        String withReminder=joinRelativeAlert(corrected+source.substring(alert.start()),today);
        Result candidate=parseNaturalTask(withReminder,today);
        if(!candidate.hadReminder||!candidate.validReminder
            ||(candidate.beforeMinutes<=0&&candidate.repeatMinutes<=0)
            ||!due.date.equals(candidate.date)||!due.time.equals(candidate.time)||!due.title.equals(candidate.title))return source;
        return withReminder;
    }
'''
p.write_text(s[:start]+new+base.replace('applyDateContrast(', 'applyBareDateContrast(',1)+s[end:])
