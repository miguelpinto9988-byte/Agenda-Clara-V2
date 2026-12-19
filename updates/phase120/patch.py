from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text(encoding="utf-8")
old="String source=joinRelativeAlert(readDeadlineWeekday(normalizeMoonshineCorrection(spoken.trim()),today),today);"
anchor="    private static final Pattern WEEKDAY_WITH_CLOCK"
insert=r'''    private static final String CONTRAST_DAY="(?:hoy|pasado\\s+mañana|mañana|(?:el|este)\\s+"+
        "(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo))";
    private static final Pattern EXPLICIT_DATE_CONTRAST=Pattern.compile(
        "(?iu)(?:\\s*[,.;]\\s*|\\s+)no\\s+("+CONTRAST_DAY+")\\s*[,;]?\\s+sino\\s+(?:que\\s+sea\\s+)?("+
        CONTRAST_DAY+")\\b(.*)$");
    private static String applyDateContrast(String source,LocalDate today){
        Matcher clash=EXPLICIT_DATE_CONTRAST.matcher(source);
        if(!clash.find()||clash.start()==0)return source;
        String head=source.substring(0,clash.start()).trim();
        String tail=clash.group(3).trim();
        Result task=parseNaturalTask(head,today);
        if(task.title.isEmpty()||task.hadDate||task.hadReminder||task.hadTime||
            normalized(head).matches("^(?:no|nunca|jam[aá]s)\\b.*")||
            normalized(head).matches("(?s).*\\b(?:tema|mensaje|frase|cita|texto|titulo|dijo|dice|decir|comentar|contar|explicar|leer|escribio)\\b.*"))
            return source;
        String before=clash.group(1),after=clash.group(2);
        LocalDate rejected=parseDate(before,today),wanted=parseDate(after,today);
        if(rejected==null||wanted==null||rejected.equals(wanted))return source;
        if(!tail.matches("[\\s.!?]*")){
            if(!normalized(tail).matches("(?s)^(?:a\\s+las?\\s+|al\\s+mediodia\\b|a\\s+medianoche\\b).*"))return source;
            Result proposed=parseNaturalTask(after+" "+tail,today);
            if(!proposed.hadTime||!proposed.validTime||!wanted.equals(proposed.date)
                ||!proposed.title.replaceAll("[,.!?;]","").trim().isEmpty())return source;
        }
        return head+" "+after+(tail.isEmpty()?"":" "+tail);
    }
'''
assert s.count(old)==1 and s.count(anchor)==1
p.write_text(s.replace(old,"String source=joinRelativeAlert(readDeadlineWeekday(applyDateContrast(normalizeMoonshineCorrection(spoken.trim()),today),today),today);").replace(anchor,insert+anchor),encoding="utf-8")
