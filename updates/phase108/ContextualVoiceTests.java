package pe.agendaclara.app;
import java.time.*;
public final class ContextualVoiceTests {
    private static final LocalDate TODAY=LocalDate.of(2026,12,18);
    private static int checks;
    static QuickTaskVoiceParser.Result parse(String phrase){
        return QuickTaskVoiceParser.parse(phrase,TODAY);
    }
    static void ok(String label,boolean test){
        if(!test)throw new AssertionError(label);checks++;
    }
    static void fields(String phrase,String title,LocalDate day,LocalTime time){
        var v=parse(phrase);
        if(!v.title.equalsIgnoreCase(title)||!java.util.Objects.equals(v.date,day)||
          !java.util.Objects.equals(v.time,time)||v.cancelled)
            throw new AssertionError(phrase+" -> "+v.title+", "+v.date+", "+v.time);
        checks++;
    }
    public static void main(String[] args){
        LocalDate tomorrow=TODAY.plusDays(1), monday=TODAY.plusDays(3);
        LocalTime four=LocalTime.of(16,0);
        fields("Anota entregar el ensayo mañana a las cuatro de la tarde","entregar el ensayo",tomorrow,four);
        fields("Tengo que pagar la luz mañana a las cuatro","pagar la luz",tomorrow,null);
        ok("AM or PM",!parse("Pagar la luz mañana a las cuatro").validTime);
        fields("Anota repasar inglés el lunes","repasar inglés",monday,LocalTime.of(23,59));
        fields("Oye, anótame que tengo que pagar el agua","pagar el agua",null,null);
        fields("Necesito revisar el informe mañana a las cuatro de la tarde, mejor el lunes","revisar el informe",monday,four);
        fields("Enviar el informe mañana a las cuatro de la tarde, digo a las cinco de la tarde","enviar el informe",tomorrow,LocalTime.of(17,0));
        fields("Enviar el informe mañana a las cuatro de la tarde perdón a las cinco de la tarde","enviar el informe",tomorrow,LocalTime.of(17,0));
        fields("Enviar el informe mañana a las cuatro de la tarde, mejor a las cinco","enviar el informe",tomorrow,null);
        fields("Pagar la luz mañana por la tarde","pagar la luz",tomorrow,null);
        fields("Leer por la mañana","leer",null,null);
        fields("Anota leer el cuento a las cuatro","leer el cuento",null,null);
        fields("Anota enviar correo mañana a las cuatro y cuarto de la tarde","enviar correo",tomorrow,LocalTime.of(16,15));
        fields("Comprar una agenda mejor para la universidad mañana","comprar una agenda mejor para la universidad",tomorrow,LocalTime.of(23,59));
        ok("explicit cancellation 1",parse("No anotes enviar correo mañana").cancelled);
        ok("explicit cancellation 2",parse("Enviar correo mañana, olvídalo").cancelled);
        ok("do not lose a known reminder",parse("Enviar correo mañana a las ocho de la mañana, avísame dos horas antes").beforeMinutes==120);
        ok("missing date stays unresolved",!parse("Leer a las cuatro de la tarde").validDate);
        ok("family reminder not cancellation",!parse("No me dejes olvidar pagar el agua").cancelled);
        System.out.println("PASS: "+checks+" contextual offline dictation cases");
    }
}
