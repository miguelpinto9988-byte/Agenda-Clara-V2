package pe.agendaclara.app;
import java.time.*;
public final class TerminalCancelTests {
 static int n;
 static final LocalDate TODAY=LocalDate.of(2026,12,18);
 static QuickTaskVoiceParser.Result p(String s){return QuickTaskVoiceParser.parse(s,TODAY);}
 static void check(boolean ok,String s){if(!ok)throw new AssertionError(s);n++;}
 public static void main(String[] args){
  for(String x:new String[]{". No guardes esta tarea",". No anotes la tarea","; no agendes esta tarea, por favor",
     ". No apuntes esta tarea.",", mejor no registres esta tarea"," mejor no crees esta tarea",
     "! No guardes la tarea", ". Mejor no guardes esta tarea por favor"})
    check(p("Preparar la exposición mañana a las siete de la noche"+x).cancelled,x);
  for(String x:new String[]{"Escribir esta frase. No guardes esta tarea","Avisar a Ana que no guarde la tarea",
     "Guardar la nota «No guardes esta tarea»","Escribir lo que Ana dijo. No guardes la tarea",
     "Mandar el documento. No guardes esta tarea sin el adjunto","Entregar el documento mañana. No guardes la copia",
     "Copiar las instrucciones: no guardes esta tarea","Entregar el documento mañana no guardes esta tarea",
     "Pagar la luz mañana. Guardes esta tarea","Enviar el archivo mañana a las siete de la noche. No, a las ocho de la noche"})
    check(!p(x).cancelled,x);
  check(p("No guardes esta tarea de comprar material").cancelled,"existing initial command");
  check(p("Buscar ejemplos mañana. Cancela esta tarea").cancelled,"existing final command");
  System.out.println("PASS: "+n+" independent cancellation and false-cancel controls");
 }
}
