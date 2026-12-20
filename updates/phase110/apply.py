from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text()
if "parseWithoutQuotes" not in s:
    def exact(a,b):
        global s
        assert s.count(a)==1,a
        s=s.replace(a,b,1)
    exact("    public static Result parse(String spoken,LocalDate today){",r'''    public static Result parse(String spoken,LocalDate today){
        if(spoken==null||today==null)return new Result();
        // Keep quoted book, file, activity, or project titles literal.
        Matcher quoted=Pattern.compile("[«]([^»]{1,300})[»]|[“]([^”]{1,300})[”]|\"([^\"]{1,300})\"").matcher(spoken);
        StringBuffer masked=new StringBuffer();
        ArrayList<String> normal=new ArrayList<>(),keys=new ArrayList<>();
        while(quoted.find()){
            String key="literalagendaclave"+(char)('a'+keys.size());
            while(spoken.contains(key))key+="x";
            keys.add(key);normal.add(quoted.group(1)!=null?quoted.group(1):quoted.group(2)!=null?quoted.group(2):quoted.group(3));
            quoted.appendReplacement(masked,Matcher.quoteReplacement(key));
        }
        quoted.appendTail(masked);
        Result r=parseWithoutQuotes(masked.toString(),today);
        for(int i=0;i<keys.size();i++){
            r.title=r.title.replace(keys.get(i),normal.get(i));r.notes=r.notes.replace(keys.get(i),normal.get(i));
        }
        return r;
    }
    private static Result parseWithoutQuotes(String spoken,LocalDate today){''')
    begin=s.index('        String day="(?:lunes|martes|miercoles|jueves|viernes|sabado|domingo)";')
    end=s.index("        result.cancelled=",begin)
    s=s[:begin]+s[end:]
    exact(r'''(?:olvidalo|cancela esta tarea|no lo guardes)\\s*[.!]?$''',r'''(?:olvidalo|cancelalo|cancela esta tarea|no lo guardes|no la guardes)(?:\\s*[,;]?\\s+por favor)?\\s*[.!]?$''')
    exact('''    private static Result parseNaturalTask(String spoken,LocalDate today){
        Result out=new Result();''',r'''    private static Result parseNaturalTask(String spoken,LocalDate today){
        // A recognizer may insert a sentence break while the user pauses.
        spoken=spoken.replaceAll("(?iu)(\\b(?:a|para|hasta)\\s+las?\\s+(?:"+NUM+
            ")(?:\\s+y\\s+(?:media|cuarto))?)\\s*[.,;]\\s*(?=de la (?:mañana|tarde|noche|madrugada)\\b)","$1 ");
        String day="(?:(?:el\\s+)?(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)|hoy|pasado\\s+mañana|mañana)";
        String duration="(?:"+NUM+")(?::[0-5]\\d|\\s+y\\s+(?:media|cuarto))?";
        String part="(?:\\s+de\\s+la\\s+(?:mañana|tarde|noche|madrugada)|\\s+[ap]\\s*\\.?\\s*m\\.?)?";
        Matcher dateChoice=Pattern.compile("(?iu)\\b(?:para\\s+)?"+day+"\\s+o\\s+"+day+"\\b").matcher(spoken);
        boolean undecidedDate=dateChoice.find();
        String dateAlternatives=undecidedDate?dateChoice.group():"";
        if(undecidedDate)spoken=dateChoice.replaceFirst(" ");
        Matcher timeChoice=Pattern.compile("(?iu)\\b(?:a|para)\\s+las?\\s+"+duration+part+
            "\\s+o\\s+(?:(?:a\\s+)?las?\\s+)?"+duration+part+"\\b(?=\\s*(?:[,;.!?]|$)|\\s+(?:mañana|hoy|el\\s|para\\s))").matcher(spoken);
        boolean undecidedTime=timeChoice.find();
        String hours=undecidedTime?timeChoice.group():"";
        if(undecidedTime)spoken=timeChoice.replaceFirst(" ");
        Result out=new Result();''')
    end=s.index("    private static String stripSpokenLead")
    before=s[:end]
    b=before.rindex("        return out;")
    s=s[:b]+'''        if(undecidedDate){out.hadDate=true;out.validDate=false;out.date=null;out.dateText=dateAlternatives;}
        if(undecidedTime){out.hadTime=true;out.validTime=false;out.time=null;out.timeText=hours;}
'''+s[b:]
    p.write_text(s)
print("Reglas generales: títulos citados, horas partidas, alternativas y cancelaciones")
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/VoiceQuickTask.java")
s=p.read_text()
old='&&parsed.timeText.matches("(?iu).+")){'
new='&&parsed.timeText.matches("(?iu).+")&&!parsed.timeText.matches("(?is).*\\\\s+o\\\\s+.*")){'
if old in s:
    assert s.count(old)==1
    p.write_text(s.replace(old,new))
else:assert new in s
