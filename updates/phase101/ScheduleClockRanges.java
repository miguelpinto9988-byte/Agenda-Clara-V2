package pe.agendaclara.app;

import java.util.*;
import java.util.regex.*;

/** Reads explicit multi-interval cells. Joins a line break but never supplies
 * missing digits, a missing separator between intervals, or a next-day time. */
final class ScheduleClockRanges {
    private ScheduleClockRanges(){}
    private static final Pattern HHMM=Pattern.compile("(?<![0-9:])([01][0-9]|2[0-3])([0-5][0-9])(?![0-9:])");
    private static final Pattern RANGE=Pattern.compile(
        "^\\s*([01]?\\d|2[0-3])[:.]([0-5]\\d)\\s*[-–—]\\s*([01]?\\d|2[0-3])[:.]([0-5]\\d)\\s*$");
    static List<int[]> readMultiple(String text){
        String compact=text.trim().replaceAll("\\s*([:/–—-])\\s*","$1");
        if(!compact.contains("/")||!compact.matches("[0-9: ./–—-]{12,80}"))return Collections.emptyList();
        String[] parts=compact.split("/",-1);
        if(parts.length<2||parts.length>3)return Collections.emptyList();
        ArrayList<int[]> out=new ArrayList<>();
        int previousEnd=-1;
        for(String raw:parts){
            String candidate=HHMM.matcher(raw).replaceAll("$1:$2");
            Matcher m=RANGE.matcher(candidate);
            if(!m.matches())return Collections.emptyList();
            int start=60*Integer.parseInt(m.group(1))+Integer.parseInt(m.group(2));
            int end=60*Integer.parseInt(m.group(3))+Integer.parseInt(m.group(4));
            if(start<previousEnd||end<=start||end-start>240)return Collections.emptyList();
            out.add(new int[]{start,end});
            previousEnd=end;
        }
        return out;
    }
}
