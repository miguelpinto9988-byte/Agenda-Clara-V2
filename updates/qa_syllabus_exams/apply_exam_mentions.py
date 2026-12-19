from pathlib import Path
from sys import argv
root=Path(argv[1] if len(argv)>1 else "AgendaClara/app/src/main/java/pe/agendaclara/app")
p=root/"SyllabusImportPipeline.java"
s=p.read_text()
anchor="    private static boolean unscheduledExamPolicy"
insert=r'''    // These undated clauses explain preparation, composition or grading;
    // they are not a separate exam appointment.
    private static final Pattern POLICY_MENTION=Pattern.compile(
        "\\ben preparacion para (?:el|un) examen\\b|"+
        "\\bevaluacion de resultados\\b.{0,120}\\bse realiza mediante la aplicacion de un examen\\b|"+
        "\\bsistema de ingreso de notas\\b.{0,160}\\bpor la naturaleza de la asignatura\\b");
'''
old="return POLICY_CONDITION.matcher(text).find()||POLICY_GRADE.matcher(text).find();"
assert s.count(anchor)==1 and s.count(old)==1
p.write_text(s.replace(anchor,insert+anchor).replace(old,old[:-1]+"||POLICY_MENTION.matcher(text).find();"))
