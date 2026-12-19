package pe.agendaclara.app;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

public final class SyllabusScannedListTests {
    static SyllabusScannedWeek.Box b(String t,int x,int y,int w){
        return new SyllabusScannedWeek.Box(t,x,y,x+w,y+19);
    }
    static List<SyllabusScannedWeek.Box> source(String names){
        return new ArrayList<>(List.of(b("SEMANA",256,304,64),b("Semana N 14",241,583,97),
            b("Semana N 15",244,671,94),b("Semana N° 16",244,745,94),
            b("(Del 24/11/25 al",245,766,89),b("29/11/25)",255,789,76),b(names,370,766,427)));
    }
    static List<SyllabusEventParser.Event> get(List<SyllabusScannedWeek.Box> boxes){
        return SyllabusScannedWeek.find(5,1929,1363,boxes);
    }
    static void yes(boolean cond,String what){if(!cond)throw new AssertionError(what);}
    public static void main(String[] args){
        String labels="Examen Final; Examen Sustitutorio; Examen de Aplazados.";
        var good=get(source(labels));
        yes(good.size()==3,"three distinct names");
        yes(good.stream().allMatch(e->e.week==16&&e.date==null&&e.windowStart==null&&e.windowEnd==null),"shared week only");
        yes(good.stream().anyMatch(e->e.title.equals("Examen de aplazados")),"recognized makeup");
        yes(get(source(labels.replace("Aplazados","Aplazdos"))).size()==3,"missing letter in label");
        yes(get(source(labels.replace("; ",", "))).size()==3,"comma as delimiter");
        yes(get(source("Examen Final; Examen Sustitutorio")).size()==2,"two explicitly named exams");
        yes(get(source("Examen Sustitutorio; Examen de Aplazados")).isEmpty(),"no clear final context");
        yes(get(source(labels+"; informes")).isEmpty(),"not an all-exam list");
        yes(get(source("Examen Final; Examen Final")).isEmpty(),"duplicate labels");
        yes(get(source("Examen Final; Examen Sustitutorio según reglamento")).isEmpty(),"prose");
        yes(get(source("Exámenes final, sustitutorio y de aplazados")).isEmpty(),"unconfirmed omitted prefixes");
        yes(get(source("Examen Final, Examen Sustitutorio, hasta el 26/11/25")).isEmpty(),"due date not list");
        yes(get(source("Examen Final: 26/11/25; Examen Sustitutorio: 28/11/25")).isEmpty(),"exact dates owned by original parser");
        var exactInAnother=source(labels);exactInAnother.add(b("26/11/25",880,766,83));
        yes(get(exactInAnother).isEmpty(),"explicit date adjacent");
        var newHeading=source(labels);newHeading.add(b("SEMANA",256,754,64));
        yes(get(newHeading).isEmpty(),"do not use rows before new header");
        var tooFar=source(labels);tooFar.set(6,b(labels,370,1000,427));
        yes(get(tooFar).isEmpty(),"no unrelated row");
        var noHeader=source(labels);noHeader.remove(0);
        yes(get(noHeader).isEmpty(),"no layout bridge");
        var prior=new SyllabusEventParser.Event("Examen sustitutorio","Examen",LocalDate.of(2025,11,27),5,"impresa");
        var out=SyllabusScannedWeek.supplement(List.of(new SyllabusEventParser.Page(5,"","",good)),List.of(prior));
        yes(out.size()==3&&prior.date.equals(out.get(0).date),"exact prior survives");
        System.out.println("SYLLABUS_SCAN_LIST_PASS");
    }
}
