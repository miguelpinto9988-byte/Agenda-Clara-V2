package pe.agendaclara.app;
import java.time.LocalDate;
import java.time.LocalTime;

public class DateContrastAlertTests {
    static final LocalDate NOW=LocalDate.of(2026,12,18);
    static QuickTaskVoiceParser.Result parse(String s){return QuickTaskVoiceParser.parse(s,NOW);}
    static void eq(String s,int before,int repeat){
        var r=parse(s);
        if(!r.validDate||!r.validTime||!r.validReminder||!LocalDate.of(2026,12,24).equals(r.date)
           ||!LocalTime.of(17,0).equals(r.time)||!"Guardar la mochila".equalsIgnoreCase(r.title)
           ||r.beforeMinutes!=before||r.repeatMinutes!=repeat)
            throw new AssertionError(s+" => "+r.title+" "+r.date+" "+r.time+" "+r.beforeMinutes+" "+r.repeatMinutes);
    }
    static void noRewrite(String s){
        var r=parse(s);
        if(!r.title.toLowerCase(java.util.Locale.ROOT).contains("sino"))
            throw new AssertionError("unexpected broadening: "+s+" => "+r.title);
    }
    public static void main(String[]args){
        String h="Guardar la mochila no el martes sino el jueves a las cinco de la tarde";
        eq(h+", avísame media hora antes",30,0);
        eq(h+" y recuérdame una hora antes",60,0);
        eq(h+", me notificas tres días antes",4320,0);
        eq(h+" avisa a me dos horas antes",120,0);
        eq(h+" recuérdame cada dos horas",-1,120);
        eq(h+". Me avisas una hora antes.",60,0);
        noRewrite(h+" recuérdale una hora antes");
        if(parse(h+" avísame mañana a las ocho").beforeMinutes>0) throw new AssertionError("absolute became relative");
        noRewrite(h+" recuérdame una hora antes si se confirma");
        noRewrite(h+" recuérdame cero minutos antes");
        noRewrite(h+" recuérdame una hora antes y avísame dos horas antes");
        noRewrite(h.replace("a las cinco de la tarde","a las cinco")+" avísame una hora antes");
        noRewrite(h.replace("a las cinco de la tarde","o el viernes a las cinco de la tarde")+" avísame una hora antes");
        noRewrite(h.replace("a las cinco de la tarde","")+" avísame una hora antes");
        noRewrite("Leer el mensaje «no el martes sino el jueves a las cinco de la tarde, avísame una hora antes»");
        noRewrite("Completar mañana no el martes sino el jueves a las cinco de la tarde, avísame una hora antes");
        System.out.println("VOICE_DATE_CONTRAST_ALERT_PASS");
    }
}
