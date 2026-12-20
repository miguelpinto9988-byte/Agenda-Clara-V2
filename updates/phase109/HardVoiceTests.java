package pe.agendaclara.app;
import java.time.LocalDate;
import java.time.LocalTime;
public final class HardVoiceTests {
    static final LocalDate START=LocalDate.of(2026,12,18);
    static QuickTaskVoiceParser.Result parse(String phrase){return QuickTaskVoiceParser.parse(phrase,START);}
    static void check(String phrase,boolean success){if(!success)throw new AssertionError(phrase);}
    public static void main(String[] args){
        var a=parse("Recoger los lentes el lunes o el martes");
        check("alternative days require review",!a.validDate&&a.date==null&&a.time==null&&a.title.equalsIgnoreCase("recoger los lentes"));
        var b=parse("Pagar la factura el treinta y uno de febrero");
        check("impossible date",!b.validDate&&b.date==null&&b.title.equalsIgnoreCase("pagar la factura"));
        var c=parse("El miércoles a las seis de la tarde revisar el dossier avísame treinta minutos antes");
        check("word reminders",c.beforeMinutes==30&&c.time.equals(LocalTime.of(18,0)));
        var d=parse("Enviar la versión final el lunes a medianoche");
        check("midnight excluded from title",d.time.equals(LocalTime.MIDNIGHT)&&d.title.equalsIgnoreCase("enviar la versión final"));
        var e=parse("Comprar el pasaje mañana a las siete de la noche. Mejor es Domingo.");
        check("segmented correction",e.date.equals(START.plusDays(2))&&e.time.equals(LocalTime.of(19,0))&&e.title.equalsIgnoreCase("comprar el pasaje"));
        var f=parse("Subir los documentos mañana a las tres de la tarde. Perdona las seis de la tarde.");
        check("connected correction",f.time.equals(LocalTime.of(18,0))&&f.title.equalsIgnoreCase("subir los documentos"));
        var g=parse("Preparar un ejemplo sobre el perdón a las cuatro de la tarde mañana.");
        check("forgiveness belongs to task title",g.title.equalsIgnoreCase("preparar un ejemplo sobre el perdón")&&g.time.equals(LocalTime.of(16,0)));
        var h=parse("Preparar el proyecto para el martes por la tarde, no lo guardes");
        check("cancel explicitly",h.cancelled);
        var i=parse("No te olvides de enviar el resumen mañana a las siete de la mañana");
        check("positive reminder is not cancellation",!i.cancelled&&i.time.equals(LocalTime.of(7,0)));
        var j=parse("Anota pagar la matrícula mañana avísame media hora antes");
        check("half hour means 30",j.beforeMinutes==30);
        System.out.println("PASS: ten difficult task dictation regressions");
    }
}
