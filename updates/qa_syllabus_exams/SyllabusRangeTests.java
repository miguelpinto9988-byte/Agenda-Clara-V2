package pe.agendaclara.app;
import java.time.LocalDate;
import java.util.*;
public final class SyllabusRangeTests{
 static int n;
 static void check(boolean ok,String m){if(!ok)throw new AssertionError(m);n++;}
 static List<SyllabusEventParser.Event> read(String s){return SyllabusImportPipeline.extract(Collections.singletonList(new SyllabusEventParser.Page(1,s)));}
 static final LocalDate first=LocalDate.of(2025,11,24);
 public static void main(String[] args){
  String[] bad={"Examen final del 24/11/25 al","Examen final del 24/11/25 al 29/07/25",
   "Examen final hasta el 24/11/25","Examen final a más tardar el 24/11/25",
   "Examen final desde el 24/11/2025 hasta","Examen final entre el 24 de noviembre de 2025 y",
   "Del 24/11/25 al | Examen Final; Examen Sustitutorio; Examen de Aplazados.\n29/07/25)",
   "Semana | Evaluación | Fecha\n16 | Examen final | Del 24/11/25 al",
   "Primer examen parcial del 24/11/25 al\n29/07/25",
   "Segundo examen parcial hasta el 24/11/25"};
  for(String s:bad){var events=read(s);check(!events.isEmpty()&&events.stream().noneMatch(e->e.date!=null),s);}
  var merged=read("Semana | Evaluación | Fecha\n16 | Examen final | Del 24/11/25 al");
  check(merged.stream().anyMatch(e->e.week==16&&e.date==null),"week kept");
  var safe=read("Examen final del 24/11/25");
  check(safe.stream().anyMatch(e->first.equals(e.date)),"unqualified exact date");
  var range=read("Examen final del 24/11/25 al 29/11/25");
  check(range.stream().anyMatch(e->e.date==null&&first.equals(e.windowStart)&&
      LocalDate.of(2025,11,29).equals(e.windowEnd)),"valid range kept");
  check(read("Primer examen parcial 24/11/25").stream().anyMatch(e->first.equals(e.date)),"numbered exact exam");
  check(read("Examen final\n24/11/25").stream().anyMatch(e->first.equals(e.date)),"unambiguous next-cell day");
  check(read("Entrega del proyecto final hasta el 24/11/25").stream().anyMatch(e->first.equals(e.date)),"non-exam deadlines unchanged");
  System.out.println("PASS: "+n+" exams, dated windows and deadline controls");
 }
}
