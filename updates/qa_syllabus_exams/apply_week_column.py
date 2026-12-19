"""Track explicitly headed week columns for standalone exam rows, never infer exact days."""
from pathlib import Path
from sys import argv
from subprocess import run
from tempfile import TemporaryDirectory
args=[arg for arg in argv[1:] if arg!="--test"]
target=Path(args[0] if args else
    "AgendaClara/app/src/main/java/pe/agendaclara/app/SyllabusTableInterpreter.java")
src=target.read_text(encoding="utf-8")
edits={
    "import java.util.Locale;": "import java.util.Locale;\nimport java.util.regex.Matcher;\nimport java.util.regex.Pattern;",
    "    private SyllabusTableInterpreter(){}": r'''    private SyllabusTableInterpreter(){}
    private static final Pattern WEEK_CELL=Pattern.compile(
        "(?:sem(?:ana)?\\.?)(?: academica)?");
    private static final Pattern FLAT_WEEK_HEADER=Pattern.compile(
        "^sem(?:ana)?\\.?\\s+(?:academica\\s+)?(?:tema|contenido|actividad|evaluacion|sesion|fecha)\\b");
    private static final Pattern WEEK_PREFIX=Pattern.compile("^([1-9][0-9]?|[ivxlcdm]{1,8})\\s+(.+)$",
        Pattern.CASE_INSENSITIVE);
    private static int weekValue(String text){
        if(!text.trim().matches("(?i)[1-9][0-9]?|[ivxlcdm]{1,8}"))return 0;
        return SyllabusReviewIntelligence.week("Semana "+text.trim());
    }''',
    "            boolean inTable=false;": "            boolean inTable=false;\n            int weekColumn=-1;",
    '                if(cells.length<2)continue;': r'''                String folded=SyllabusReviewIntelligence.fold(line);
                int headedWeek=-1;
                for(int col=0;col<cells.length;col++){
                    if(WEEK_CELL.matcher(SyllabusReviewIntelligence.fold(cells[col])).matches()){
                        headedWeek=col;break;
                    }
                }
                boolean hasHeading=folded.matches(".*\\b(?:tema|contenido|actividad|evaluacion|sesion|fecha)\\b.*");
                if(hasHeading&&(headedWeek>=0||FLAT_WEEK_HEADER.matcher(folded).find())&&
                    SyllabusReviewIntelligence.classify(line).isEmpty()){
                    weekColumn=headedWeek>=0?headedWeek:0;inTable=true;continue;
                }
                int verifiedWeek=0;
                if(weekColumn>=0){
                    if(cells.length>1&&weekColumn<cells.length)verifiedWeek=weekValue(cells[weekColumn]);
                    else if(cells.length==1&&weekColumn==0){
                        Matcher row=WEEK_PREFIX.matcher(line);
                        if(row.matches()){
                            verifiedWeek=weekValue(row.group(1));
                            if(verifiedWeek>0&&"Examen".equals(SyllabusReviewIntelligence.classify(row.group(2))))
                                cells=new String[]{row.group(1),row.group(2)};
                        }
                    }
                    if(verifiedWeek==0)weekColumn=-1;
                }
                if(cells.length<2)continue;''',
    '                if(!inTable&&cells.length<3)continue;': '                if(!inTable&&cells.length<3&&verifiedWeek==0)continue;',
    '                if(cells.length>1 && cells[0].trim().matches(': '                if(!"Examen".equals(kind) && cells.length>1 && cells[0].trim().matches(',
    '                result.add(new SyllabusEventParser.Event(title,kind,date,page.number,evidence));': '''                if("Examen".equals(kind)&&verifiedWeek>0){
                    StringBuilder row=new StringBuilder("Semana ").append(verifiedWeek);
                    for(int col=0;col<cells.length;col++)
                        if(col!=weekColumn)row.append(" | ").append(cells[col].trim());
                    evidence=row.toString();
                    result.add(new SyllabusEventParser.Event(title,kind,date,date,date,verifiedWeek,
                        verifiedWeek,page.number,evidence,line));
                }else result.add(new SyllabusEventParser.Event(title,kind,date,page.number,evidence));'''
}
for old,new in edits.items():
    if src.count(old)!=1: raise SystemExit("Unexpected patch target: "+old)
    src=src.replace(old,new)
target.write_text(src,encoding="utf-8")

if "--test" in argv:
    with TemporaryDirectory() as tmp:
        fixture = Path(tmp) / "WeekTests.java"
        fixture.write_text("package pe.agendaclara.app;\nimport java.util.List;\nimport java.time.LocalDate;\npublic final class WeekTests {\n    static void ok(boolean b,String label){if(!b)throw new AssertionError(label);}\n    static List<SyllabusEventParser.Event> events(String text) {\n        return SyllabusImportPipeline.extract(List.of(new SyllabusEventParser.Page(9,text)));\n    }\n    public static void main(String[] args){\n        var linear=events(\"\"\"\n            SEMANA CONTENIDO DOCENTE PESO\n            5 Examen oral Prof. Pérez\n            6 Examen oral Prof. Pérez\n            7 Revisión del módulo\n            Sistema de evaluación\n            Examen práctico\n            \"\"\");\n        ok(linear.stream().anyMatch(e->e.week==5&&e.date==null),\"first distinct session\");\n        ok(linear.stream().anyMatch(e->e.week==6&&e.date==null),\"second distinct session\");\n        ok(linear.size()==3,\"same physical row must not be counted twice\");\n        ok(linear.stream().anyMatch(e->e.week==0&&e.title.contains(\"práctico\")),\"heading not leaked past section\");\n        var explicit=events(\"Sesión | Sem. | Evaluación | Fecha\\n32 | XIV | Examen final | 17/12/2026\");\n        ok(explicit.size()==1&&explicit.get(0).week==14&&LocalDate.of(2026,12,17).equals(explicit.get(0).date),\"week vs session vs date\");\n        var notWeek=events(\"Unidad | Sesión | Evaluación | Fecha\\n3 | 17 | Examen oral | 21/12/2026\");\n        ok(notWeek.size()==1&&notWeek.get(0).week==0&&!notWeek.get(0).sourceText.contains(\"Semana\"),\"unit never pretends to be a week\");\n        var collapsed=events(\"Sesión Semana Evaluación\\n32 14 Examen de recuperación\");\n        ok(collapsed.size()==1&&collapsed.get(0).week==0,\"no inferred column boundaries\");\n        var twoDates=events(\"SEMANA | ACTIVIDAD | FECHA\\n9 | Examen escrito | 17/11/2026\\n9 | Examen escrito | 19/11/2026\");\n        ok(twoDates.size()==2&&twoDates.stream().allMatch(e->e.week==9&&e.date!=null),\"keep both dates even when same title and week\");\n        System.out.println(\"PASS: 8 controls for anchored weeks, exact dates and distinct sessions\");\n    }\n}\n", encoding="utf-8")
        names = ("EventParser", "DateInterpreter", "ReviewIntelligence", "TableInterpreter",
                 "RevisionComparator", "ImportPipeline", "ContextualPartials")
        run(["javac", "-encoding", "UTF-8", "-d", tmp, str(fixture),
             *[str(target.with_name("Syllabus" + name + ".java")) for name in names]], check=True)
        run(["java", "-cp", tmp, "pe.agendaclara.app.WeekTests"], check=True)
