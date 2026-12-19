package pe.agendaclara.app;
import java.time.LocalDate;
import java.time.LocalTime;

public final class WeekdayLinkTests {
    private static final LocalDate TODAY=LocalDate.of(2026,12,18);
    private static QuickTaskVoiceParser.Result parse(String s){return QuickTaskVoiceParser.parse(s,TODAY);}
    private static void same(String heard,String title,int day,int hour){
        var r=parse(heard);
        if(!r.title.equalsIgnoreCase(title)||!TODAY.withDayOfMonth(day).equals(r.date)
            ||!LocalTime.of(hour,0).equals(r.time)||!r.validDate||!r.validTime)
            throw new AssertionError(heard+" => "+r.title+" "+r.date+" "+r.time);
    }
    private static void noDate(String s){
        var r=parse(s);
        if(r.date!=null)throw new AssertionError(s+" => date "+r.date);
    }
    public static void main(String[] args){
        same("Preparar las maletas en martes a las seis de la tarde","Preparar las maletas",22,18);
        same("Devolver la consola en miércoles a las dos de la tarde","Devolver la consola",23,14);
        same("Pasar la reunión al jueves a las tres de la tarde","Pasar la reunión",24,15);
        same("Pasar la clase del martes al viernes a las ocho de la mañana","Pasar la clase del martes",25,8);
        same("Posponer el envío al lunes al mediodía","Posponer el envío",21,12);
        same("Ajustar el reloj al sábado a medianoche","Ajustar el reloj",19,0);
        same("Leer el manual en sábado para las nueve de la mañana","Leer el manual",19,9);
        same("Confirmar el turno el martes a las tres de la tarde","Confirmar el turno",22,15);
        if(parse("Preparar las maletas en martes a las seis de la tarde, me avisas dos horas antes").beforeMinutes!=120)
            throw new AssertionError("V8 reminder was lost");
        if(!TODAY.plusDays(1).equals(parse("Llevar la carta mañana al martes a las seis de la tarde").date))
            throw new AssertionError("existing date changed");
        noDate("Revisar el informe del martes a las tres de la tarde");
        noDate("Enviar el pedido no al martes a las seis de la tarde");
        noDate("Entregar la caja excepto en martes a las seis de la tarde");
        noDate("Revisar el contrato en martes a las cinco");
        noDate("Leer el texto en martes a las nueve de la mañana");
        noDate("Revisar el archivo «Mañana» en martes a las seis de la tarde");
        noDate("Llevar el contrato en jueves sin hora");
        noDate("Enviar al grupo en martes a las ocho de la mañana o en jueves a las nueve de la mañana");
        noDate("Comprar el archivo en martes a las tres de la tarde o al miércoles");
        noDate("Revisar la cláusula hasta en martes a las siete de la noche");
        noDate("Completar las copias en martes a las cuatro de la tarde, mejor el día que confirme");
        noDate("Leer el libro en martes a las cinco de la tarde hablando de otra cosa");
        System.out.println("VOICE_WEEKDAY_LINK_PASS");
    }
}
