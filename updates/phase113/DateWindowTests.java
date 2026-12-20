package pe.agendaclara.app;
import java.time.*;
public final class DateWindowTests {
    private static final LocalDate TODAY=LocalDate.of(2026,12,18);
    private static int n;
    private static QuickTaskVoiceParser.Result p(String s){return QuickTaskVoiceParser.parse(s,TODAY);}
    private static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);n++;}
    public static void main(String[] args){
        for(String expression:new String[]{
            "el lunes o el martes", "mañana no el lunes", "mañana. No el lunes",
            "el diez de enero o el doce de enero", "el 10/01/2027 o el 12/01/2027",
            "entre el lunes y el miércoles", "desde el lunes hasta el miércoles"}){
            var r=p("Recoger el uniforme "+expression+" a las cinco de la tarde");
            check(r.hadDate&&!r.validDate&&r.date==null&&LocalTime.of(17,0).equals(r.time)
                &&r.title.equals("Recoger el uniforme"),expression+" => "+r.title+" | "+r.date);
        }
        var exact=p("Recoger el uniforme el lunes, no, el martes a las cinco de la tarde");
        check(TODAY.plusDays(4).equals(exact.date)&&exact.validDate,"explicit correction");
        var rem=p("Recoger el uniforme entre el lunes y el miércoles a las cinco de la tarde, avísame una hora antes");
        check(!rem.validDate&&rem.beforeMinutes==60&&rem.validTime,"keep the reminder pending date");
        check(p("Leer «Entre el lunes y el miércoles» mañana").title.contains("Entre el lunes y el miércoles"),"quotes");
        check(p("Comparar entre dos y cuatro proveedores el lunes").title.contains("entre dos y cuatro"),"ordinary quantities");
        check(TODAY.plusDays(1).equals(p("Comprar el pasaje mañana no olvides la tarjeta").date),"not a date alternative");
        check(TODAY.plusDays(1).equals(p("Guardar el archivo mañana, mejor a las cuatro de la tarde").date),"keep original day");
        check(p("Recoger el paquete entre el lunes y el miércoles, mejor el martes").date.equals(TODAY.plusDays(4)),"resolve window with explicit correction");
        System.out.println("PASS: "+n+" date windows, alternatives and safe controls");
    }
}
