package pe.agendaclara.app;
import java.util.*;
import java.time.LocalDate;
public final class SyllabusOrdinalDateTests{
 static int n;
 static List<SyllabusEventParser.Event> read(String s){return SyllabusImportPipeline.extract(List.of(new SyllabusEventParser.Page(1,s)));}
 static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);n++;}
 static void assertExam(String text,String kind,LocalDate date){
  var events=read(text);
  check(events.size()==1&&events.get(0).title.startsWith(kind)&&Objects.equals(events.get(0).date,date),text);
 }
 public static void main(String[] args){
  for(int day=1;day<=10;day++){
   var d=LocalDate.of(2026,11,day);
   assertExam("Primera Evaluación Parcial "+day+"-11-2026 13% 20% 33%","Primer",d);
   assertExam("Tercera Evaluación Parcial "+day+"/11/2026 33%","Tercer",d);
  }
  assertExam("Parcial 2 | 4 de marzo de 2024","Segundo",LocalDate.of(2024,3,4));
  assertExam("Evaluación parcial IV 10-10-2026","Cuarto",LocalDate.of(2026,10,10));
  assertExam("Parcial 3 | 2026-02-04","Tercer",LocalDate.of(2026,2,4));
  check(read("Examen Parcial 10-10-2026").stream().noneMatch(e->e.title.startsWith("Décimo")),"unnumbered is not tenth");
  check(read("Examen Parcial 10 de mayo").stream().noneMatch(e->e.title.startsWith("Décimo")),"no phantom date fragment with named month");
  check(read("Primer examen parcial 10-10-2026\nPrimer examen parcial 12-10-2026").stream().anyMatch(e->e.date==null&&e.title.contains("Verificar")),"two explicit conflicting dates still pending");
  System.out.println("PASS: "+n+" ordinal-date overlap controls");
 }
}
