package pe.agendaclara.app;
import java.util.List;

/** Sessions are sorted by start time and already filtered to the displayed day. */
final class CourseWidgetSelection {
    private CourseWidgetSelection(){}
    static int automatic(List<ScheduleEntry> sessions,int minute){
        if(sessions.isEmpty())return -1;
        for(int i=0;i<sessions.size();i++){
            ScheduleEntry s=sessions.get(i);
            if(s.start<=minute&&minute<s.end)return i;
        }
        for(int i=0;i<sessions.size();i++)if(sessions.get(i).start>minute)return i;
        return sessions.size()-1;
    }
    static int shift(int index,int delta,int count){
        if(count==0)return -1;
        return Math.max(0,Math.min(count-1,index+delta));
    }
    static int nextBoundary(List<ScheduleEntry> sessions,int minute){
        int next=1440;
        for(ScheduleEntry s:sessions){
            if(s.start>minute)next=Math.min(s.start,next);
            if(s.end>minute)next=Math.min(s.end,next);
        }
        return next;
    }
    static String status(ScheduleEntry s,int minute){
        if(minute<s.start)return "Próxima clase";
        return minute<s.end?"En curso":"Clase finalizada";
    }
}
