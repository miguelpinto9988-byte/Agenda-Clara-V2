package pe.agendaclara.app;
import java.util.*;
public final class ScheduleClockRangesTest {
    static void check(boolean e){if(!e)throw new AssertionError("intervalos compuestos");}
    public static void main(String[] args){
        List<int[]> a=ScheduleClockRanges.readMultiple("18:00-19:30 /1930-\n 21:00");
        check(a.size()==2&&a.get(0)[0]==1080&&a.get(0)[1]==1170&&a.get(1)[0]==1170&&a.get(1)[1]==1260);
        check(ScheduleClockRanges.readMultiple("14:30–16:00 / 16:00 - 17:30").size()==2);
        check(ScheduleClockRanges.readMultiple("18:00-19:30 / 19:30-21:0").isEmpty());
        check(ScheduleClockRanges.readMultiple("08:00-10:00 / 09:30-11:00").isEmpty());
        check(ScheduleClockRanges.readMultiple("18:00-19:30 19:30-21:00").isEmpty());
        check(ScheduleClockRanges.readMultiple("18:00-19:30 / Aula 302").isEmpty());
        check(ScheduleClockRanges.readMultiple("23:00-23:50 / 23:50-00:30").isEmpty());
        System.out.println("7 explicit multi-interval and safety checks passed");
    }
}
