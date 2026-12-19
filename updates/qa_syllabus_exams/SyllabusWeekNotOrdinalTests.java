package pe.agendaclara.app;
import java.time.LocalDate;
import java.util.List;
import java.util.stream.Collectors;

public final class SyllabusWeekNotOrdinalTests {
    private static final String HEAD="SEMANA TEMA DOCENTE % ACUM.\n";
    private static final String ROW="4 Examen Parcial Y. Pérez/A. Villanueva 1 35.00";
    private static List<SyllabusEventParser.Event> exams(String text){
        return SyllabusImportPipeline.extract(List.of(new SyllabusEventParser.Page(5,text)))
            .stream().filter(e->"Examen".equals(e.type)).collect(Collectors.toList());
    }
    private static void ok(boolean cond,String what){if(!cond)throw new AssertionError(what);}
    public static void main(String[] args){
        ok(exams(HEAD+ROW).isEmpty(),"week 4 not a fourth exam");
        ok(exams(ROW).size()==1,"absence of proven table header");
        ok(exams(HEAD.replace("SEMANA","ORDEN")+ROW).size()==1,"explicit order may convey ordinal");
        var actual=exams(HEAD+"4 Examen Parcial 2 M. Reyes 2 70.00");
        ok(actual.size()==1&&actual.get(0).title.startsWith("Segundo"),"keep ordinal in label column");
        actual=exams(HEAD+"7 Examen Parcial 1 M. Reyes 5 41.00");
        ok(actual.size()==1&&actual.get(0).title.startsWith("Primer"),"keep explicit first exam");
        actual=exams(HEAD+"4 Examen Parcial 10/10/2026 M. Reyes 5 41.00");
        ok(actual.size()==1&&LocalDate.of(2026,10,10).equals(actual.get(0).date),"do not discard dated event");
        ok(exams(HEAD+"4to Examen parcial M. Reyes 5 41.00").size()==1,"explicit ordinal mark");
        ok(exams(HEAD+"IV Examen Parcial M. Reyes 5 41.00").size()==1,"Roman ordinal");
        ok(exams(HEAD+"Cuarto examen parcial M. Reyes 5 41.00").size()==1,"ordinal word");
        ok(exams(HEAD+"4 Examen Parcial M. Reyes").size()==1,"no progress tail, not assumed");
        ok(exams(HEAD+"8. EVALUACIONES\n"+ROW).size()==1,"no carry across sections");
        ok(exams(HEAD+"Técnicas de estudio\n"+ROW+"\n9. METODOLOGÍA\nCuarto examen parcial 21-11-2026").get(0).date!=null,
            "separate dated exam retained");
        actual=exams(HEAD+ROW+"\nTercera Evaluación Parcial 14-07-2025 14% 20% 34%");
        ok(actual.size()==1&&actual.get(0).title.startsWith("Tercer")&&LocalDate.of(2025,7,14).equals(actual.get(0).date),"valid date remains");
        System.out.println("SYLLABUS_WEEK_NOT_ORDINAL_PASS");
    }
}
