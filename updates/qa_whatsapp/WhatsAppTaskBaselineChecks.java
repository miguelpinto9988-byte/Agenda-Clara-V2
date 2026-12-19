package pe.agendaclara.app;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.List;
final class WhatsAppTaskBaselineChecks {
    static final ZoneId Z=ZoneId.of("America/Lima");
    static final long NOW=ZonedDateTime.of(2026,12,19,13,0,0,0,Z).toInstant().toEpochMilli();
    static int passed, failed;
    static void check(String text,int expected,int day,int h,int m){
        List<MessageParser.Proposal> p=MessageParser.parse(text,NOW,Z,false);
        long due=day>0?ZonedDateTime.of(2026,12,day,h,m,0,0,Z).toInstant().toEpochMilli():0;
        boolean result=p.size()==expected&&(day==0||(p.get(0).hasExplicitSchedule()&&p.get(0).due==due));
        if(result)passed++;else {failed++;System.out.println("MISS "+text+" displayed="+p.size()+(p.isEmpty()?"":" due="+p.get(0).due));}
    }
    public static void main(String[] args){
        for(String n:new String[]{"La tarea se hizo ayer","El informe ya se presentó ayer","El trabajo ya lo subieron a Moodle hoy",
            "La entrega quedó completada ayer","El grupo se llama Historia 2026","¿Quién envía el afiche mañana?",
            "No hace falta entregar el afiche","La exposición fue ayer 17:00","Hoy estoy cansado; nos vemos mañana","Se canceló la tarea de hoy"})
            check(n,0,0,0,0);
        check("Entregar el informe mañana a las 17:30",1,20,17,30);
        check("Chicos, tienen que subir la ficha el 21 de diciembre de 2026 a las 18:30",1,21,18,30);
        check("El informe vence el 24/12/2026 a las 18:30",1,24,18,30);
        check("El trabajo ya lo subieron a Moodle hoy; entregar el resumen mañana a las 17:30",1,20,17,30);
        check("Entregar el resumen mañana a las 6",1,0,0,0);
        System.out.println("WHATSAPP_TASK_CASES "+passed+"/"+(passed+failed));
        if(failed>0&&args.length==0)System.exit(1);
    }
}
