package pe.agendaclara.app;
import java.util.List;
final class CourseWidgetCheck {
    static ScheduleEntry row(int start,int end){ScheduleEntry e=new ScheduleEntry();e.start=start;e.end=end;return e;}
    static void need(boolean value){if(!value)throw new AssertionError();}
    public static void main(String[] args){
        List<ScheduleEntry> rows=List.of(row(480,540),row(570,660),row(700,770));
        need(CourseWidgetSelection.automatic(List.of(),600)==-1);
        need(CourseWidgetSelection.automatic(rows,450)==0);
        need(CourseWidgetSelection.automatic(rows,480)==0);
        need(CourseWidgetSelection.automatic(rows,540)==1);
        need(CourseWidgetSelection.automatic(rows,601)==1);
        need(CourseWidgetSelection.automatic(rows,780)==2);
        need(CourseWidgetSelection.shift(0,-1,3)==0);
        need(CourseWidgetSelection.shift(2,1,3)==2);
        need(CourseWidgetSelection.nextBoundary(rows,601)==660);
        need(CourseWidgetSelection.nextBoundary(rows,800)==1440);
        System.out.println("PASS: auto-focus, boundaries, empty day and arrow limits");
    }
}
