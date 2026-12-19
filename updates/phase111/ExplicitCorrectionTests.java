package pe.agendaclara.app;
import java.time.*;
public final class ExplicitCorrectionTests {
 static QuickTaskVoiceParser.Result s(String phrase){return QuickTaskVoiceParser.parse(phrase,LocalDate.of(2026,12,18));}
 static void f(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
   var a=s("Leer las rúbricas mañana a las dos de la tarde. No, a las tres de la tarde");
   f(LocalTime.of(15,0).equals(a.time)&&a.title.equalsIgnoreCase("Leer las rúbricas"));
   var b=s("Llamar el lunes a las seis de la tarde. No, el martes");
   f(LocalDate.of(2026,12,22).equals(b.date)&&LocalTime.of(18,0).equals(b.time));
   var c=s("Llamar mañana a las seis de la tarde. No, a las ocho");
   f(!c.validTime&&c.time==null&&LocalDate.of(2026,12,19).equals(c.date));
   var d=s("Buscar la palabra no, mañana a las ocho de la mañana");
   f(d.title.equalsIgnoreCase("Buscar la palabra no")&&LocalTime.of(8,0).equals(d.time));
   var e=s("Leer el mensaje «No, el lunes» mañana");
   f(e.title.equalsIgnoreCase("Leer el mensaje No, el lunes")&&LocalDate.of(2026,12,19).equals(e.date));
   f(s("Revisar informes mañana. No lo guardes").cancelled);
   for(String hour : new String[]{"a las dos de la tarde no a las tres de la tarde","a las 14:00 no a las 15:00","a la una no a las siete de la mañana","para las ocho de la noche no a las nueve de la noche"}){
     var r=s("Enviar las cartas mañana "+hour);
     f(!r.validTime&&r.time==null&&LocalDate.of(2026,12,19).equals(r.date));
     f(r.title.equalsIgnoreCase("Enviar las cartas"));
   }
   var g=s("Mandar el correo mañana a las dos de la tarde no olvides adjuntar el acta");
   f(g.time.equals(LocalTime.of(14,0))&&g.title.contains("adjuntar"));
   var h=s("Anota «No a las tres» como título para mañana a las dos de la tarde");
   f(h.time.equals(LocalTime.of(14,0))&&h.title.contains("No a las tres"));
   System.out.println("PASS: 16 punctuation, correction, and negative checks");
 }
}
