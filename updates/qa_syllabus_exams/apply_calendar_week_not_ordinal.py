from pathlib import Path
from sys import argv
root=Path(argv[1] if len(argv)>1 else "AgendaClara/app/src/main/java/pe/agendaclara/app")
p=root/"SyllabusContextualPartials.java"
s=p.read_text(encoding="utf-8")
def rep(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
anchor="    private static final Pattern PARTIAL ="
rep(anchor,r'''    // Day order and exam order are distinct from the week number in the
    // first column of progress tables, even when PDFBox flattens columns.
    private static final Pattern WEEK_PROGRESS_HEAD=Pattern.compile(
        "^sem(?:ana)?\\.?\\s+(?:tema|contenido)(?:\\s+tematico)?\\s+"+
        "(?:docente|responsable)(?:\\s+a cargo)?\\s+(?:%|peso|avance|porcentaje)\\s+"+
        "(?:acum\\.?|acumulado|acumulada)(?:\\s*%)?$");
    private static final Pattern WEEK_PROGRESS_ROW=Pattern.compile(
        "^(?:0?[1-9]|1[0-9]|2[0-4])\\s+(?=(?:examen|evaluacion|parcial)\\b)");
    private static final Pattern PROGRESS_TAIL=Pattern.compile(
        "\\s+[0-9]{1,2}(?:\\s*%)?\\s+(?:100|[0-9]{1,2})[.,][0-9]{1,2}\\s*%?$");
    private static final Pattern BREAK_PROGRESS=Pattern.compile(
        "^(?:[ivxlcdm]{1,7}|[0-9]{1,2})[.)]\\s*\\p{L}|"+
        "^(?:unidad|evaluaciones|evaluacion del aprendizaje|estrategias|metodologia|bibliografia|referencias)\\b");
    private static String withoutWeekColumn(String line,boolean schedule){
        if(!schedule)return line;
        String folded=fold(line);
        if(!PROGRESS_TAIL.matcher(folded).find()||DATE_TOKEN.matcher(folded).find())return line;
        Matcher week=WEEK_PROGRESS_ROW.matcher(folded);
        return week.find()?line.replaceFirst("^\\d{1,2}\\s+",""):line;
    }
'''+anchor)
rep('''            String[] lines = page.text.split("\\\\r?\\\\n");
            for (int i = 0; i < lines.length; i++)''','''            String[] lines = page.text.split("\\\\r?\\\\n");
            boolean progressSchedule=false;
            for (int i = 0; i < lines.length; i++)''')
rep('''                int n = ordinal(line);
                if (n == 0) continue;''','''                String context=fold(line);
                if(WEEK_PROGRESS_HEAD.matcher(context).matches()){
                    progressSchedule=true;
                    continue;
                }
                if(BREAK_PROGRESS.matcher(context).find())progressSchedule=false;
                int n = ordinal(withoutWeekColumn(line,progressSchedule));
                if (n == 0) continue;''')
p.write_text(s,encoding="utf-8")
