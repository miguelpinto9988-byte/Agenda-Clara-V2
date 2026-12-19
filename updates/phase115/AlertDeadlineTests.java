package pe.agendaclara.app;
import java.time.*;

public final class AlertDeadlineTests {
    private static final LocalDate TODAY=LocalDate.of(2026,12,18);
    static int n;
    static QuickTaskVoiceParser.Result p(String text){return QuickTaskVoiceParser.parse(text,TODAY);}
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);n++;}
    public static void main(String[] args){
        for(String alert:new String[]{"avísame a las cuatro de la tarde", "recuérdame el domingo a las cinco de la tarde",
                "notifícame mañana","ponme un recordatorio el diecinueve de diciembre", "avísame al mediodía",
                "avísame a las cuatro de la tarde mañana", "avísame para mañana", "avisarme a las cuatro", "avísame el 19/12/2026"}){
            var result=p("Entregar el resumen el lunes a las seis de la tarde, "+alert);
            check(TODAY.plusDays(3).equals(result.date)&&LocalTime.of(18,0).equals(result.time)&&
                result.hadReminder&&!result.validReminder&&result.title.equals("Entregar el resumen"),alert+" => "+result.title+" "+result.date+" "+result.time);
            var chosen=new QuickTaskVoiceParser.Result();
            QuickTaskVoiceParser.parseReminder(result.reminderText,chosen);
            check(!chosen.validReminder,"editor must not validate an unsupported alert: "+alert);
        }
        var noDue=p("Llamar a la editorial y avísame mañana a las nueve de la mañana");
        check(noDue.date==null&&noDue.time==null&&!noDue.hadDate&&!noDue.hadTime&&noDue.hadReminder&&!noDue.validReminder,"do not copy a reminder into an absent deadline");
        check(p("Entregar el informe el lunes a las seis de la tarde, avísame media hora antes").beforeMinutes==30,"relative alert");
        check(p("Recuérdame entregar el informe mañana a las cuatro de la tarde").time.equals(LocalTime.of(16,0)),"leading reminder as task request");
        check(p("Entregar el resumen mañana a las seis de la tarde, sin recordatorio").beforeMinutes==0,"explicit no alert");
        check(!p("Guardar la frase «Avísame mañana» el martes").hadReminder,"quoted text");
        check(!p("Guardar la frase notifícame por correo mañana a las tres de la tarde").hadReminder,"non-temporal clause not parsed");
        System.out.println("PASS: "+n+" absolute-reminder separation and controls");
    }
}
