from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text()
a='''        if(!result.cancelled && hasDistinctTaskRequests(normalized,today)){'''
assert s.count(a)==1
s=s.replace(a,'''        if(!result.cancelled && (hasDistinctTaskRequests(normalized,today)||hasTwoDatedObligations(normalized,today))){''')
a='    private static final Pattern INDEPENDENT_CANCEL='
assert s.count(a)==1
s=s.replace(a,r'''    private static final Pattern ALSO_OBLIGED=Pattern.compile(
        "(?:[.;!?]\\s*(?:y\\s+)?|,?\\s+y\\s+)(?:tambien|ademas),?\\s+"+
        "(?:tengo\\s+que|debo|necesito|hay\\s+que)\\s+(?=[a-z]+(?:ar|er|ir)\\s+)");
    private static boolean endsWithDatedField(String raw,Result parsed){
        String last=raw.replaceFirst("[ ,.;!?]+$","").trim();
        return !parsed.dateText.isEmpty()&&last.endsWith(fold(parsed.dateText).trim())
            ||!parsed.timeText.isEmpty()&&last.endsWith(fold(parsed.timeText).trim());
    }
    private static boolean hasTwoDatedObligations(String source,LocalDate today){
        Matcher m=ALSO_OBLIGED.matcher(source);
        if(!m.find())return false;
        String left=source.substring(0,m.start()).trim(),right=source.substring(m.end()).trim();
        if(m.find()||
            !left.matches("^(?:(?:por favor|yo|tengo que|debo|necesito|hay que)\\s+){0,2}[a-z]+(?:ar|er|ir)\\s+.+")||
            left.matches("(?s).*\\b(?:frase|texto|mensaje|letrero|cita|dice|dijo|escribi[oó]|dictado|noticia|si|cuando)\\b.*")||
            right.matches("(?s).*\\b(?:mism[oa]|si|cuando|mejor|digo|perdon|quise decir)\\b.*"))return false;
        Result a=parseNaturalTask(left,today),b=parseNaturalTask(right,today);
        if(!a.hadDate||!b.hadDate||!a.validDate||!b.validDate||!a.validTime||!b.validTime||
            a.date==null||b.date==null||a.date.equals(b.date)||
            a.hadReminder||b.hadReminder||!endsWithDatedField(left,a)||!endsWithDatedField(right,b))return false;
        String x=fold(a.title),y=fold(b.title);
        return x.matches("[a-z]+(?:ar|er|ir)\\s+.+")&&y.matches("[a-z]+(?:ar|er|ir)\\s+.+")&&!x.equals(y);
    }
'''+a)
p.write_text(s)
