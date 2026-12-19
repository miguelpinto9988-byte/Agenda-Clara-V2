package pe.agendaclara.app;
import java.time.LocalDate;
import java.util.List;

public final class SyllabusWeekGeometryTests {
    private static final String HEADER="Tipo de evaluación\tDenominación\tPeso (%)\tSemana\tInstrumento";
    private static List<SyllabusEventParser.Event> run(String rows,SyllabusEventParser.Event... base){
       return SyllabusWeekLayout.supplement(List.of(new SyllabusEventParser.Page(4,"",rows)),List.of(base));
    }
    private static SyllabusEventParser.Event prior(String label,LocalDate exact){
        return new SyllabusEventParser.Event(label,"Examen",exact,4,label);
    }
    private static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}
    public static void main(String[] args){
        String partial="Examen parcial\tEP\t25\t08\tCuestionario";
        String fin="Examen final\tEF\t8\t16\tCuestionario";
        String makeup="Examen sustitutorio\tES\t0\t17\tEscrito";
        String full=HEADER+"\n"+partial+"\n"+fin+"\n"+makeup;
        var e=run(full);
        check(e.size()==3,"three rows");
        check(e.get(0).week==8&&e.get(1).week==16&&e.get(2).week==17,"week not weight");
        check(e.stream().allMatch(x->x.date==null&&x.windowStart==null&&x.windowEnd==null&&x.page==4),"no assigned day");
        check(run(full+"\nPromedio de practicas\tPP\t20\t16\tCuestionario").size()==3,"not an exam");
        check(run(partial).isEmpty(),"no header");
        check(run(HEADER.replace("Semana","Unidad")+"\n"+partial).isEmpty(),"unit not week");
        check(run(HEADER.replace("Semana","Semana de cierre")+"\n"+partial).isEmpty(),"no ambiguous heading");
        check(run(HEADER.replace("Denominación","Semana")+"\n"+partial).isEmpty(),"two week columns");
        check(run(HEADER.replace("Peso (%)","Código")+"\n"+partial).isEmpty(),"unknown numeric metadata");
        check(run(HEADER+"\n"+partial.replace("08","8.5")).isEmpty(),"decimal not week");
        check(run(HEADER+"\n"+partial.replace("08","00")).isEmpty(),"zero not week");
        check(run(HEADER+"\n"+partial.replace("08","30")).isEmpty(),"out of term");
        check(run(HEADER+"\n"+partial.replace("25","EP")+"\n"+fin).isEmpty(),"wrong row cannot bridge");
        check(run(HEADER+"\nExamen parcial\tEP\t08\tCuestionario").isEmpty(),"missing cell");
        check(run(HEADER+"\nExamen parcial\tEP\t25\t08\t12/10/2026").isEmpty(),"exact date from prior parser");
        check(run(HEADER+"\nExamen parcial\tEP\t25\t08\tHasta 12/10/2026").isEmpty(),"deadline not exam day");
        check(run(HEADER+"\n"+partial.replace("Examen parcial","Para rendir examen parcial")).isEmpty(),"policy not exam");
        check(run(HEADER+"\n"+partial.replace("Examen parcial","Examen parcial 1")).isEmpty(),"numbered parser untouched");
        check(run(full,prior("Examen parcial",LocalDate.of(2026,12,10))).get(0).date!=null,"existing date kept");
        var replace=run(full,prior("Examen final",null));
        check(replace.size()==3&&replace.get(0).week==16,"replace a single undated duplicate");
        check(run(full+"\n"+HEADER+"\n"+partial).size()==3,"repeat table does not duplicate same week");
        check(run("Semana\tPeso\tEvaluación\n09\t30%\tEvaluación final").get(0).week==9,"column permutations");
        System.out.println("SYLLABUS_WEEK_LAYOUT_PASS");
    }
}
