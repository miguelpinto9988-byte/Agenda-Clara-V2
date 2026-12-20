from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text(encoding="utf-8")
old="String source=joinRelativeAlert(normalizeMoonshineCorrection(spoken.trim()),today);"
insert=r'''    private static final Pattern WEEKDAY_WITH_CLOCK=Pattern.compile(
        "(?iu)\\b(?:en|al)\\s+(lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)"+
        "(?=\\s+(?:(?:a|para)\\s+las?\\s+(?:"+NUM+")(?![\\p{L}])"+
        "|al\\s+mediod[ií]a\\b|a\\s+(?:la\\s+)?medianoche\\b))");
    private static String readDeadlineWeekday(String source,LocalDate today){
        Matcher link=WEEKDAY_WITH_CLOCK.matcher(source);
        if(!link.find()||link.start()==0)return source;
        int from=link.start(),end=link.end();
        String named=link.group(1);
        if(link.find())return source;
        String lead=source.substring(0,from).trim();
        String tail=source.substring(end);
        // Do not trade a clear date for the result of recognizing a preposition.
        // Quoted titles are already masked, and obvious prose/title cues stay literal.
        Result old=parseNaturalTask(lead,today);
        String normalizedLead=fold(lead).replaceFirst("[,.!?;:]+$","").trim();
        if(old.hadDate||old.hadTime||old.title.isEmpty()
            ||normalizedLead.matches("(?s).*(?:\\b(?:titulado|titulada|llamado|llamada|mensaje|frase|texto|cita|letrero|direccion)\\b|\\bliteralagendaclave[a-z]+\\b).*")
            ||normalizedLead.matches("(?s).*\\b(?:no|nunca|salvo|excepto|entre|desde|hasta|ni|sin)\\s*$"))return source;
        if(fold(tail).matches("(?s).*\\b(?:hasta\\s+el|o\\s+(?:el|en|al)|mejor|digo|perdon|quise decir)\\b.*"))return source;
        Result candidate=parseNaturalTask(lead+" el "+named+tail,today);
        if(!candidate.hadDate||!candidate.validDate||!candidate.hadTime||!candidate.validTime||candidate.date==null||candidate.time==null
            ||!candidate.date.equals(weekdayDate(fold(named),today)))return source;
        String foldedTail=normalized(tail),clock=normalized(candidate.timeText);
        if(clock.isEmpty()||!foldedTail.startsWith(clock))return source;
        String rest=foldedTail.substring(clock.length()).replaceFirst("^[\\s,.!?;]+","").trim();
        if(!rest.isEmpty()){
            String possible=rest.replaceFirst("^y\\s+","");
            Matcher relative=REMINDER.matcher(possible);
            boolean ordinary=relative.lookingAt()&&possible.substring(relative.end()).matches("[\\s.!?]*");
            boolean conversational=SPLIT_RELATIVE_ALERT.matcher(" "+rest).matches();
            if(!ordinary&&!conversational)return source;
        }
        return lead+" el "+named+tail;
    }
'''
anchor="    private static final Pattern SPLIT_RELATIVE_ALERT"
assert s.count(old)==1 and s.count(anchor)==1
p.write_text(s.replace(old,"String source=joinRelativeAlert(readDeadlineWeekday(normalizeMoonshineCorrection(spoken.trim()),today),today);").replace(anchor,insert+anchor),encoding="utf-8")
