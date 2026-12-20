package pe.agendaclara.app;
import java.time.*;

public final class AdjacentDatesTests {
    private static final LocalDate TODAY=LocalDate.of(2026,12,18);
    private static int n;
    private static QuickTaskVoiceParser.Result p(String s){return QuickTaskVoiceParser.parse(s,TODAY);}
    private static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);n++;}
    public static void main(String[] args){
        for(String expr:new String[]{"el lunes el miércoles","el lunes. El miércoles","el lunes, el miércoles",
                "el quince de enero, veinte de enero","el 5 de enero 8 de febrero",
                "mañana pasado mañana","del diez de enero el doce de enero"}){
            var out=p("Recoger el uniforme "+expr+" a las cinco de la tarde");
            check(out.hadDate&&!out.validDate&&out.date==null&&LocalTime.of(17,0).equals(out.time)&&
                out.title.equals("Recoger el uniforme"),expr+" => "+out.title+" | "+out.date);
        }
        for(String expr:new String[]{"mañana mañana","mañana, mañana","mañana. Mañana"}){
            var out=p("Recoger el uniforme "+expr+" a las cinco de la tarde");
            check(TODAY.plusDays(1).equals(out.date)&&out.validDate&&out.title.equals("Recoger el uniforme"),expr);
        }
        check(TODAY.plusDays(4).equals(p("Recoger el uniforme el martes el martes a las cinco de la tarde").date),"repeat weekday");
        check(LocalDate.of(2027,1,10).equals(p("Entregar el formulario el diez de enero el 10 de enero").date),"equivalent exact dates");
        check(TODAY.plusDays(3).equals(p("Recoger el uniforme el lunes 21 de diciembre a las cinco de la tarde").date),"weekday plus literal date");
        check(TODAY.plusDays(2).equals(p("Leer «El lunes el martes» el domingo").date),"quoted title");
        check(TODAY.plusDays(4).equals(p("Enviar la maqueta el lunes, mejor el martes").date),"explicit correction");
        check(TODAY.plusDays(1).equals(p("Entregar el archivo a las ocho de la mañana mañana").date),"period of day plus real date");
        System.out.println("PASS: "+n+" adjacent calendar expressions and controls");
    }
}
