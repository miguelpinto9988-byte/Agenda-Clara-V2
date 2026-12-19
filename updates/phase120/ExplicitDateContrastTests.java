package pe.agendaclara.app;
import java.time.LocalDate;
import java.time.LocalTime;

public class ExplicitDateContrastTests {
    static final LocalDate NOW=LocalDate.of(2026,12,18);
    static QuickTaskVoiceParser.Result parse(String s){return QuickTaskVoiceParser.parse(s,NOW);}
    static void eq(String s,String title,int day,int hour){
        var r=parse(s);
        if(!title.equalsIgnoreCase(r.title)||!NOW.withDayOfMonth(day).equals(r.date)||
           !(hour<0?QuickTaskVoiceParser.DEFAULT_DEADLINE:LocalTime.of(hour,0)).equals(r.time))
            throw new AssertionError(s+" => "+r.title+" "+r.date+" "+r.time);
    }
    static void notNormalized(String s){
        var r=parse(s);
        if(!r.title.toLowerCase(java.util.Locale.ROOT).contains("sino"))
            throw new AssertionError("unexpected rewrite: "+s+" => "+r.title);
    }
    public static void main(String[] args){
        eq("Enviar el contrato no el lunes sino el jueves","Enviar el contrato",24,-1);
        eq("Llevar la libreta no mañana sino el miércoles","Llevar la libreta",23,-1);
        eq("Entregar el informe no el martes sino el domingo a las cinco de la tarde","Entregar el informe",20,17);
        eq("Pagar el servicio no hoy sino mañana","Pagar el servicio",19,-1);
        eq("Traer las llaves, no el sábado, sino pasado mañana","Traer las llaves",20,-1);
        eq("Mover la reunión, no el lunes; sino que sea el jueves a las doce de la tarde","Mover la reunión",24,12);
        notNormalized("No enviar el informe no el martes sino el jueves");
        notNormalized("Copiar el mensaje «no el martes sino el jueves»");
        notNormalized("Leer el texto no el martes sino el jueves");
        notNormalized("Completar mañana no el martes sino el jueves");
        notNormalized("Completar el trámite no mañana sino el sábado");
        notNormalized("Completar el trámite no el martes sino el jueves o el viernes");
        notNormalized("Completar el trámite no el martes sino el jueves a las cuatro");
        notNormalized("Completar el trámite no el martes sino el jueves a las siete de la noche si se confirma");
        if(parse("Llevar los libros el lunes o el miércoles").validDate)
            throw new AssertionError("alternative became a definite date");
        System.out.println("VOICE_EXPLICIT_DATE_CONTRAST_PASS");
    }
}
