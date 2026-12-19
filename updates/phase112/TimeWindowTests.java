package pe.agendaclara.app;
import java.time.*;
public final class TimeWindowTests{
 static final LocalDate TODAY=LocalDate.of(2026,12,18);
 static QuickTaskVoiceParser.Result p(String x){return QuickTaskVoiceParser.parse(x,TODAY);}
 static int n;
 static void check(boolean ok,String label){if(!ok)throw new AssertionError(label);n++;}
 public static void main(String[] args){
  for(String x:new String[]{"a las ocho de la mañana. No a las diez de la mañana",
      "a las 08:00; no a las 10:00","a las ocho de la mañana, no a las diez de la mañana",
      "a la una de la tarde: no a las tres de la tarde","entre las dos y las cuatro de la tarde",
      "de las seis a las ocho de la noche","desde las 08:00 hasta las 11:00"}){
   var r=p("Entregar el resumen mañana "+x);
   check(!r.validTime&&r.time==null&&TODAY.plusDays(1).equals(r.date)&&r.title.equals("Entregar el resumen"),x);
  }
  var noDay=p("Llamar entre las nueve y las once de la mañana");
  check(noDay.date==null&&noDay.time==null&&!noDay.validDate&&!noDay.validTime,"no invented day");
  var reminder=p("Retirar el paquete mañana entre las tres y las cinco de la tarde, avísame una hora antes");
  check(!reminder.validTime&&reminder.beforeMinutes==60,"reminder kept while time pending");
  check(p("Entregar mañana a las seis de la tarde no olvides la portada").time.equals(LocalTime.of(18,0)),"not an alternative");
  check(p("Entregar mañana a las seis de la tarde, no, a las siete de la tarde").time.equals(LocalTime.of(19,0)),"comma clearly edits");
  check(p("Comparar entre dos y cuatro presupuestos mañana a las once de la mañana").title.contains("entre dos y cuatro"),"ordinary numbers belong in the title");
  check(p("Leer «Entre las tres y las cinco» mañana").time.equals(LocalTime.of(23,59)),"literal title not time");
  check(p("Recoger el pedido mañana entre las tres y las cinco de la tarde, mejor a las cuatro de la tarde").time.equals(LocalTime.of(16,0)),"explicit correction of a range");
  System.out.println("PASS: "+n+" time-window and pause controls");
 }
}
