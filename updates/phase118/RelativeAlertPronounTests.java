package pe.agendaclara.app;
import java.time.LocalDate;

public final class RelativeAlertPronounTests {
    private static final LocalDate TODAY=LocalDate.of(2026,12,18);
    static QuickTaskVoiceParser.Result parse(String s){return QuickTaskVoiceParser.parse(s,TODAY);}
    static void equal(String s,String expected,int before,int repeat){
        var r=parse(s);
        if(!r.title.equalsIgnoreCase(expected)||!r.hadReminder||!r.validReminder||r.beforeMinutes!=before||r.repeatMinutes!=repeat)
            throw new AssertionError(s+" => "+r.title+" | "+r.beforeMinutes+" / "+r.repeatMinutes);
    }
    static void unchanged(String s,boolean had){
        var r=parse(s);
        if(r.hadReminder!=had)throw new AssertionError(s+" => "+r.reminderText);
    }
    public static void main(String[] args){
        String lead="Enviar el contrato mañana a las cuatro de la tarde";
        String title="Enviar el contrato";
        equal(lead+" avisa a me treinta minutos antes.",title,30,0);
        equal(lead+", avisa me diez minutos antes",title,10,0);
        equal(lead+"; recuérda me dos horas antes",title,120,0);
        equal(lead+" y notifica a me cada tres horas",title,-1,180);
        equal(lead+" y me avisas quince minutos antes",title,15,0);
        equal(lead+". Me recuerdas media hora antes",title,30,0);
        equal(lead+"; me notificas dos horas antes",title,120,0);
        equal(lead+" y me avisas cada dos días",title,-1,2880);
        equal(lead+"; avísame dos horas antes",title,120,0);
        if(!parse(lead+" y me avisas dos horas antes").date.equals(LocalDate.of(2026,12,19)))throw new AssertionError("due date changed");
        unchanged("Mañana a las siete me avisas quince minutos antes",false);
        unchanged("Entregar el trabajo mañana me avisas dos horas antes",false);
        unchanged("Enviar la guía a las tres de la tarde me avisas una hora antes",false);
        unchanged(lead+" y avisa a Miriam dos horas antes",false);
        unchanged(lead+" y me avisas si llega el proveedor",false);
        unchanged(lead+" y me avisas dos horas",false);
        unchanged(lead+" y me avisas el viernes a las seis de la tarde",false);
        unchanged("Copiar el mensaje mañana a las cuatro de la tarde y me avisas dos horas antes",false);
        unchanged("Leer mañana a las cuatro de la tarde el texto «Me avisas cinco minutos antes»",false);
        unchanged(lead+" y me avisas dos horas antes que llegue Rosa",false);
        unchanged("Leer «avisa a me quince minutos antes» mañana a las tres de la tarde",false);
        unchanged(lead+" y me avisas cero horas antes",false);
        System.out.println("RELATIVE_ALERT_PRONOUN_PASS");
    }
}
