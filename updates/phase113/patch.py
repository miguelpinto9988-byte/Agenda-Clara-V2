from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text()
old=r'''        Matcher dateChoice=Pattern.compile("(?iu)\\b(?:para\\s+)?"+day+"\\s+o\\s+"+day+"\\b").matcher(spoken);'''
new=r'''        // Both endpoints must be calendar expressions, never arbitrary numbers.
        String month="(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)";
        String endpoint="(?:"+day+"|(?:el\\s+)?(?:\\d{1,2}\\s+(?:de\\s+)?"+month+
            "(?:\\s+del?\\s+\\d{4})?|\\d{1,2}[/.-]\\d{1,2}[/.-]\\d{4}))";
        Pattern selection=Pattern.compile("(?iu)\\b(?:para\\s+)?"+endpoint+
            "(?:\\s+o\\s+|\\s*(?:[.;,:]\\s*)?\\bno\\s+(?=el\\s|para\\s|hoy\\b|mañana\\b|pasado\\s))(?:para\\s+)?"+
            endpoint+"\\b");
        Pattern window=Pattern.compile("(?iu)\\b(?:entre\\s+"+endpoint+"\\s+y\\s+|desde\\s+"+
            endpoint+"\\s+hasta\\s+)"+endpoint+"\\b");
        Matcher dateChoice=selection.matcher(spoken);'''
old2='''        if(undecidedDate)spoken=dateChoice.replaceFirst(" ");'''
new2='''        if (undecidedDate) spoken=dateChoice.replaceFirst(" ");
        else {
            Matcher dateWindow=window.matcher(spoken);
            if (dateWindow.find()) {
                undecidedDate=true;
                dateAlternatives=dateWindow.group();
                spoken=dateWindow.replaceFirst(" ");
            }
        }'''
if 'Pattern selection=Pattern.compile' not in s:
    assert s.count(old)==1 and s.count(old2)==1
    p.write_text(s.replace(old,new).replace(old2,new2))
print("Las fechas alternativas y los rangos no fijan un día exacto")
