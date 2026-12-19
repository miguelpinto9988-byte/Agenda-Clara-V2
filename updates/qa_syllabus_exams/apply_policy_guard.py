"""Reject unscheduled exam policy prose without changing graded assignment handling."""
from pathlib import Path
from sys import argv
from subprocess import run
from tempfile import TemporaryDirectory
args = [arg for arg in argv[1:] if arg != "--test"]
target = Path(args[0] if args else
    "AgendaClara/app/src/main/java/pe/agendaclara/app/SyllabusImportPipeline.java")
source = target.read_text(encoding="utf-8")
edits = {
    "import java.util.Set;": "import java.util.Set;\nimport java.util.regex.Pattern;",
    "    private SyllabusImportPipeline(){}": r'''    private SyllabusImportPipeline(){}
    // Exam eligibility, absences, grading and score replacement are rules, not appointments.
    private static final Pattern POLICY_CONDITION = Pattern.compile(
        "\\b(?:podr[aá]n?|tendr[aá]n?\\s+derecho\\s+a)\\s+(?:tomar|rendir|dar|solicitar)\\b|"+
        "\\b(?:rendir[aá]n?|dar[aá]n?|tomar[aá]n?)\\b.{0,120}\\b(?:quienes|los(?:\\s+[^ ]+){0,3}\\s+que)\\b");
    private static final Pattern POLICY_GRADE = Pattern.compile(
        "\\b(?:inasistencia|ausencia|incomparecencia)\\b.{0,120}\\b(?:injustificad[ao]|califica|calificad[ao]|calificara|sanci[oó]n)\\b|"+
        "\\b(?:alumn[oa]s?|estudiantes?)\\s+que\\s+no\\s+(?:rinda[n]?|asista[n]?|presente[n]?)\\b|"+
        "\\b(?:la\\s+nota|el\\s+puntaje|la\\s+calificaci[oó]n)\\s+(?:obtenid[oa]|resultante)\\b|"+
        "\\bpara\\s+aprobar\\b.{0,120}\\b(?:necesita[n]?|debe[n]?|requiere[n]?)\\b");
    private static boolean unscheduledExamPolicy(SyllabusEventParser.Event event) {
        if(!"Examen".equals(event.type)||event.date!=null||event.week>0||
            event.windowStart!=null||event.windowEnd!=null)return false;
        String text=SyllabusReviewIntelligence.fold(event.sourceText);
        return POLICY_CONDITION.matcher(text).find()||POLICY_GRADE.matcher(text).find();
    }''',
    "        if(e==null)return;": "        if(e==null||unscheduledExamPolicy(e))return;"
}
for old, new in edits.items():
    if source.count(old) != 1:
        raise SystemExit(f"Expected exactly one original anchor: {old}")
    source = source.replace(old, new)
target.write_text(source, encoding="utf-8")

# Run against an already reconstructed QA worktree with a JDK: python3 updates/qa_syllabus_exams/apply_policy_guard.py --test
if "--test" in argv:
    with TemporaryDirectory() as tmp:
        fixture = Path(tmp) / "PolicyTests.java"
        fixture.write_text("package pe.agendaclara.app;\nimport java.util.List;\nimport java.time.LocalDate;\npublic final class PolicyTests {\n    static void ok(boolean condition, String label) { if (!condition) throw new AssertionError(label); }\n    public static void main(String[] args) {\n        var e=SyllabusImportPipeline.extract(List.of(\n            new SyllabusEventParser.Page(1, \"En caso de ausencia injustificada al examen, se aplicará la sanción reglamentaria.\"),\n            new SyllabusEventParser.Page(2, \"Quienes falten al examen tendrán derecho a solicitar una nueva evaluación.\"),\n            new SyllabusEventParser.Page(3, \"La calificación resultante de este examen corresponde a dos unidades.\"),\n            new SyllabusEventParser.Page(4, \"Para aprobar la materia se requiere rendir el examen escrito.\"),\n            new SyllabusEventParser.Page(5, \"Semana 7: Podrán rendir el examen sustitutorio quienes cumplan los requisitos.\"),\n            new SyllabusEventParser.Page(6, \"Examen de recuperación: 18/12/2026. Podrán rendirlo quienes acrediten la falta.\"),\n            new SyllabusEventParser.Page(7, \"Examen práctico\"),\n            new SyllabusEventParser.Page(8, \"Semana 12: Entrega del proyecto final\")\n        ));\n        for(int p=1;p<=4;p++) { final int page=p; ok(e.stream().noneMatch(x->x.page==page),\"falsa cita en página \"+p); }\n        ok(e.stream().anyMatch(x->x.page==5&&x.week==7&&x.date==null),\"semana sin día exacto\");\n        ok(e.stream().anyMatch(x->x.page==6&&LocalDate.of(2026,12,18).equals(x.date)),\"convocatoria con requisitos y fecha expresa\");\n        ok(e.stream().anyMatch(x->x.page==7&&x.date==null),\"conservar examen sin día realmente anunciado\");\n        ok(e.stream().anyMatch(x->x.page==8&&x.week==12&&x.type.equals(\"Proyecto final\")),\"no cambiar entregas\");\n        System.out.println(\"PASS: 8 independent exam-policy controls\");\n    }\n}\n", encoding="utf-8")
        names = ("EventParser", "DateInterpreter", "ReviewIntelligence", "TableInterpreter",
                 "RevisionComparator", "ImportPipeline", "ContextualPartials")
        run(["javac", "-encoding", "UTF-8", "-d", tmp, str(fixture),
             *[str(target.with_name("Syllabus" + name + ".java")) for name in names]], check=True)
        run(["java", "-cp", tmp, "pe.agendaclara.app.PolicyTests"], check=True)
