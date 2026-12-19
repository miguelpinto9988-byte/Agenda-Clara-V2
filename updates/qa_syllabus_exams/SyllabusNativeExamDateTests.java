package pe.agendaclara.app;
import java.time.LocalDate;
import java.util.*;
import static java.util.Arrays.asList;

public final class SyllabusNativeExamDateTests {
    static SyllabusNativeExamDate.Cell c(String t,int x,int r,int y){return new SyllabusNativeExamDate.Cell(t,x,r,y);}
    static List<SyllabusNativeExamDate.Cell> grid(SyllabusNativeExamDate.Cell... rows){
        List<SyllabusNativeExamDate.Cell> result=new ArrayList<>(asList(
            c("Contenidos",95,148,30),c("Actividades",270,320,30),c("Recursos",440,495,30)));
        result.addAll(asList(rows));return result;
    }
    static void reject(List<SyllabusNativeExamDate.Cell> cells){
        if(!SyllabusNativeExamDate.find(cells).isEmpty())throw new AssertionError("Unanchored day was accepted");
    }
    static void match(List<SyllabusNativeExamDate.Cell> cells, String d, String name) {
        var exams=SyllabusImportPipeline.extract(asList(new SyllabusEventParser.Page(6,"Entrada de prueba","",Collections.emptyList(),cells)));
        if(exams.size()!=1||!LocalDate.parse(d).equals(exams.get(0).date)||!exams.get(0).title.startsWith(name)||exams.get(0).page!=6)
            throw new AssertionError("Missing exam "+name+" "+d);
    }
    public static void main(String[] args){
        var split=c("3er. Examen",158,225,47);
        var partial=c("Parcial Teórico",159,228,59);
        var echo=c("EXAMEN PARCIAL",269,350,59);
        var exact=c("06/09/2025",169,218,79);
        var third=grid(split,partial,echo,exact);
        match(third,"2025-09-06","Tercer");
        var week=c("Semana 18",80,130,47);
        var fourth=c("4to. Examen Parcial",153,246,47);
        var theory=c("Teórico",184,216,58);
        var day=c("22/11/25",89,126,58);
        match(grid(week,fourth,day,theory),"2025-11-22","Cuarto");
        reject(grid(split,partial,exact));
        reject(asList(split,partial,echo,exact));
        reject(grid(split,partial,echo,c("06/09/2025",270,321,79)));
        reject(grid(split,partial,echo,c("Hasta 06/09/2025",162,233,79)));
        reject(grid(split,partial,echo,c("06/09/25-09/09/25",158,229,79)));
        reject(grid(split,partial,echo,c("31/02/25",170,219,79)));
        reject(grid(split,partial,echo,c("06/09/2025",169,218,96)));
        reject(grid(split,partial,echo,c("02/09/25",169,218,69),exact));
        reject(grid(split,partial,echo,c("Entrega de proyecto",155,235,68),exact));
        reject(grid(week,fourth,theory,c("22/11/25",89,126,69)));
        reject(grid(c("Unidad 18",80,130,47),fourth,theory,day));
        reject(grid(c("Examen clínico",150,240,47),partial,echo,exact));
        var a=SyllabusImportPipeline.extract(asList(new SyllabusEventParser.Page(6,"Tercer examen parcial 07/09/2025","",Collections.emptyList(),third)));
        if(a.size()!=1||a.get(0).date!=null||!a.get(0).title.contains("Verificar fecha"))
            throw new AssertionError("Contradictory dates must be left unresolved");
        System.out.println("SYLLABUS_NATIVE_SPLIT_DATE_PASS");
    }
}
