"""Keep explicit exam periods and administrative deadlines from becoming a single day."""
from pathlib import Path
from sys import argv
root=Path(argv[1] if len(argv)>1 else "AgendaClara/app/src/main/java/pe/agendaclara/app")
def update(name,pairs):
    p=root/name
    s=p.read_text(encoding="utf-8")
    for old,new in pairs:
        if s.count(old)!=1: raise SystemExit(f"Unexpected reconstruction: {name}: {old}")
        s=s.replace(old,new)
    p.write_text(s,encoding="utf-8")

update("SyllabusDateInterpreter.java",[
("    public static Temporal interpret(String value,CalendarInfo calendar){",r'''    private static final String FIELD_DATE="(?:"+NUMERIC.pattern()+"|"+ISO.pattern()+"|"+MONTH_DATE.pattern()+")";
    private static final Pattern DATED_WINDOW_FRAGMENT=Pattern.compile(
        "(?iu)\\b(?:del?|desde|entre)[ \\t]+(?:el[ \\t]+)?"+FIELD_DATE+
        "[ \\t]*(?:\\b(?:al|a|hasta|y)\\b|[–—]|[ \\t]-[ \\t]*)");
    private static final Pattern DATED_DEADLINE=Pattern.compile(
        "(?iu)\\b(?:hasta|a\\s+m[aá]s\\s+tardar)(?:[ \\t]+el)?[ \\t]+"+FIELD_DATE);
    static boolean nonExactDateEvidence(String text){
        return text!=null&&(DATED_WINDOW_FRAGMENT.matcher(text).find()||DATED_DEADLINE.matcher(text).find());
    }
    public static Temporal interpret(String value,CalendarInfo calendar){
        return interpret(value,calendar,false);
    }
    static Temporal interpretExam(String value,CalendarInfo calendar){
        return interpret(value,calendar,true);
    }
    private static Temporal interpret(String value,CalendarInfo calendar,boolean exam){'''),
('''        if(dates!=null){first=dates[0];last=dates[1];}
        else {''','''        if(dates!=null){first=dates[0];last=dates[1];}
        else if(!exam||!nonExactDateEvidence(raw)){''')])
update("SyllabusEventParser.java",[
('''SyllabusDateInterpreter.Temporal date=SyllabusDateInterpreter.interpret(line,calendar);''',
'''SyllabusDateInterpreter.Temporal date=assessmentTemporal(line,calendar,type);'''),
("SyllabusDateInterpreter.interpret(previous,calendar);","assessmentTemporal(previous,calendar,type);"),
("SyllabusDateInterpreter.interpret(next,calendar);","assessmentTemporal(next,calendar,type);"),
("    public static LocalDate explicitDate(",'''    private static SyllabusDateInterpreter.Temporal assessmentTemporal(String line,SyllabusDateInterpreter.CalendarInfo calendar,String type){
        return "Examen".equals(type)?SyllabusDateInterpreter.interpretExam(line,calendar):
            SyllabusDateInterpreter.interpret(line,calendar);
    }
    public static LocalDate explicitDate('''),('''                if(date.exact==null&&date.rangeStart==null){
                    // A date can be a table cell immediately BEFORE the exam label.''',
'''                if(date.exact==null&&date.rangeStart==null&&
                        !("Examen".equals(type)&&SyllabusDateInterpreter.nonExactDateEvidence(line))){
                    // Do not borrow a date-only adjacent cell to complete a clipped exam window.
                    // A date can be a table cell immediately BEFORE the exam label.''')])
update("SyllabusTableInterpreter.java",[
('''                if(conflictingDates)date=null;''',
'''                if(conflictingDates||("Examen".equals(kind)&&SyllabusDateInterpreter.nonExactDateEvidence(line)))date=null;''')])
update("SyllabusContextualPartials.java",[
('''        Matcher matcher = DATE_TOKEN.matcher(text);
        int tokens = 0;''',
'''        if (SyllabusDateInterpreter.nonExactDateEvidence(text)) return new DateFinding(null, true);
        Matcher matcher = DATE_TOKEN.matcher(text);
        int tokens = 0;''')])
print("Parcialidades y plazos: una fecha visible no equivale a un día de examen")
