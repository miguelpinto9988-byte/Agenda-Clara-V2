package pe.agendaclara.app;
import java.util.*;

public final class ScheduleSplitClockTest{
    static ScheduleGridInterpreter.Line line(String s,int x,int y){return new ScheduleGridInterpreter.Line(s,x-14,y-6,x+14,y+6);}
    static void check(boolean e){if(!e)throw new AssertionError("split clocks");}
    public static void main(String[] args){
        List<ScheduleGridInterpreter.Line> raw=new ArrayList<>();
        String[] t={"8:00","8:50","9:40","10:30","11:20","12:10"};
        for(int i=0;i<t.length-1;i++){
            raw.add(line(t[i],60,140+i*48));raw.add(line(t[i+1],125,141+i*48));
        }
        raw.add(line("Miércoles",500,93));
        ScheduleSplitClock.Axes merged=ScheduleSplitClock.merge(raw,980,610);
        check(merged.reconstructed);check(merged.lines.size()==6);
        check(merged.lines.stream().anyMatch(l->l.text.equals("8:00 - 8:50")));
        check(!ScheduleSplitClock.merge(raw.subList(0,5),980,610).reconstructed);
        ScheduleParser.Result d=new ScheduleParser.Result();
        ScheduleEntry e=new ScheduleEntry();e.course="Historia (P1)- Nombre externo";d.candidates.add(e);
        ScheduleSplitClock.separateCourseType(d);
        check(e.course.equals("Historia"));check(d.reviewOnlyKeys.size()==1);
        ScheduleParser.Result a=new ScheduleParser.Result();
        ScheduleEntry u=new ScheduleEntry();u.course="Geometría lIl";a.candidates.add(u);
        ScheduleSplitClock.markTextUnclear(a);check(a.reviewOnlyKeys.size()==1);
        System.out.println("7 dual-hour column and uncertainty checks passed");
    }
}
