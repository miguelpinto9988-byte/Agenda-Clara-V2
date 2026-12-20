package pe.agendaclara.app;
import java.time.*;
public final class VoiceGeneralTests {
    static final LocalDate DAY=LocalDate.of(2026,12,18);
    static QuickTaskVoiceParser.Result p(String s){return QuickTaskVoiceParser.parse(s,DAY);}
    static int cases;
    static void c(boolean ok,String label){if(!ok)throw new AssertionError(label);cases++;}
    public static void main(String[] a){
        for(String day:new String[]{"lunes o martes","el lunes o el martes","mañana o el viernes","hoy o el domingo","el sábado o pasado mañana"}){
            var r=p("Llamar a la editorial "+day);
            c(!r.validDate&&r.date==null&&r.title.equals("Llamar a la editorial"),day);
        }
        for(String hour:new String[]{"a las tres o a las cinco de la tarde","a las 13:00 o 18:00","para las ocho de la mañana o las dos de la tarde","a las cuatro y media o a las siete"}){
            var r=p("Comprar cartulinas mañana "+hour);
            c(!r.validTime&&r.time==null&&r.date.equals(DAY.plusDays(1))&&r.title.equals("Comprar cartulinas"),hour);
        }
        for(String quote:new String[]{"«Mañana no habrá clases»","“Mañana no habrá clases”","\"Mañana no habrá clases\""}){
            var r=p("Leer el cuento "+quote);
            c(r.date==null&&r.time==null&&r.title.equals("Leer el cuento Mañana no habrá clases"),quote);
        }
        for(String stop:new String[]{"no lo guardes, por favor","olvídalo por favor","cancélalo","no la guardes"}){
            c(p("Anota revisar la lista mañana, mejor "+stop).cancelled,stop);
        }
        for(String punc:new String[]{". ",", ","; "}){
            var r=p("Mandar el portafolio mañana a las cinco"+punc+"de la tarde");
            c(LocalTime.of(17,0).equals(r.time)&&r.title.equals("Mandar el portafolio"),punc);
        }
        c(p("Comprar el libro de ciencia o la antología mañana a las seis de la tarde").title.contains("o la antología"),"content choice stays");
        c(!p("No te olvides de enviar el informe mañana").cancelled,"positive reminder stays");
        c(p("El lunes leer «A las cinco de la tarde»").time.equals(LocalTime.of(23,59)),"quoted time is not deadline");
        c(LocalDate.of(2026,12,22).equals(p("Llamar el lunes o martes, mejor el martes").date),"resolved choice with explicit correction");
        System.out.println("PASS: "+cases+" grouped uncertainty and control cases");
    }
}
