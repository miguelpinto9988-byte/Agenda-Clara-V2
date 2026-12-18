package pe.agendaclara.app;

import java.util.*;

public final class SchedulePortableLayoutsTest {
    static void check(boolean ok){if(!ok)throw new AssertionError("portable layout assertion");}
    static ScheduleGridInterpreter.Line line(String label,int x,int y){
        int dx=Math.max(15,Math.min(75,label.length()*3));
        return new ScheduleGridInterpreter.Line(label,x-dx,y-9,x+dx,y+9);
    }
    public static void main(String[] args){
        List<ScheduleGridInterpreter.Line> transposed=new ArrayList<>();
        transposed.add(line("08:00–08:55",248,90));
        transposed.add(line("08:55–09:50",430,90));
        transposed.add(line("10:00–10:55",622,90));
        transposed.add(line("Lunes",80,170));transposed.add(line("Miércoles",80,250));transposed.add(line("Sábado",80,330));
        transposed.add(line("Química II",430,250));
        transposed.add(line("Historia",248,170));transposed.add(line("Arte",622,330));
        ScheduleParser.Result one=SchedulePortableLayouts.parse(transposed,790,470);
        check(one.candidates.size()==3);
        check(one.reviewOnlyKeys.size()==3);
        check(one.candidates.stream().anyMatch(e->e.day==3&&e.start==535&&e.end==590&&e.course.equals("Química II")));
        ScheduleParser.Result two=SchedulePortableLayouts.parse(Arrays.asList(
            line("Lunes",75,150),line("Arte",380,150),line("08:00 a 09:00",675,150),
            line("Martes",75,220),line("Lectura",380,220),line("10:00 a 11:00",675,220),
            line("Sábado",75,290),line("Música",380,290),line("09:00 a 09:45",675,290)
        ),790,470);
        check(two.candidates.size()==3);
        check(two.reviewOnlyKeys.size()==3);
        check(two.candidates.stream().anyMatch(e->e.day==6&&e.start==540&&e.end==585&&e.course.equals("Música")));
        ScheduleParser.Result unsupported=SchedulePortableLayouts.parse(Arrays.asList(
            line("Lunes 08:00 a 09:00 mantenimiento",225,150),
            line("Martes 10:00 a 11:00 limpieza",225,220),
            line("Sábado 09:00 a 09:45 cierre",225,290)
        ),790,470);
        check(unsupported.candidates.isEmpty());
        ScheduleParser.Result raw=ScheduleParser.parse("Lunes 08:00 - 08:50 Arte");
        check(raw.candidates.size()==1);
        SchedulePortableLayouts.requireReview(raw,"Confirma la fuente");
        check(raw.reviewOnlyKeys.size()==1);
        List<ScheduleGridInterpreter.Line> dayColumns=new ArrayList<>(Arrays.asList(
            line("ASIGNATURA",190,74),line("CÓDIGO",85,74),line("DOCENTE",350,74),
            line("Lunes",430,74),line("Martes",525,74),line("Sábado",650,74),
            line("Álgebra II",190,132),line("Música",190,202),line("Cívica",190,272),
            line("08:00-09:00",430,132),line("09:00-09:45",650,202),line("10:00-10:55",525,272)
        ));
        ScheduleParser.Result inside=SchedulePortableLayouts.parse(dayColumns,790,470);
        check(inside.candidates.size()==3);check(inside.reviewOnlyKeys.size()==3);
        check(inside.candidates.stream().anyMatch(x->x.course.equals("Álgebra II")&&x.day==1&&x.start==480));
        System.out.println("12 portable layout and review checks passed");
    }
}
