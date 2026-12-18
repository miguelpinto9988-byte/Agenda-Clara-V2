package pe.agendaclara.app;

import java.util.*;
import java.util.regex.*;

/** Position-first table reader for weekly panels with multiple time columns.
 * ML Kit supplies text and coordinates; an axis never supplies hours to a
 * column across another time axis or another panel. */
final class ScheduleTableCells {
    private ScheduleTableCells() {}
    private static final Pattern CLOCK = Pattern.compile(
        "^\\s*(1[0-9]|2[0-3]|0?[0-9])[:.]([0-5][0-9])\\s*([ap]\\.?\\s*m\\.?)?\\s*[-–—]\\s*(1[0-9]|2[0-3]|0?[0-9])[:.]([0-5][0-9])\\s*([ap]\\.?\\s*m\\.?)?\\s*[|]?\\s*$");
    private static final Pattern WEEK = Pattern.compile("lunes|martes|miercoles|jueves|viernes|s[aá]bad[o0]|domingo|lun|mar|mie|jue|vie|sab|dom");
    private static final Pattern GRADE = Pattern.compile("(?i)\\b[1-9](?:ro|do|to|er|º|°)\\b.*\\bprimaria\\b");
    private static final class Head {
        final int day,x,y;
        final ScheduleGridInterpreter.Line line;
        Head(int day,ScheduleGridInterpreter.Line line){this.day=day;this.x=line.x();this.y=line.y();this.line=line;}
    }
    private static final class Slot {
        final int y,start,end;
        final String source;
        Slot(int y,int start,int end,String source){this.y=y;this.start=start;this.end=end;this.source=source;}
        boolean valid(){return start>=0&&end>start&&end-start<=180;}
    }
    static final class Panel {
        final String label;
        final ScheduleParser.Result result;
        Panel(String label,ScheduleParser.Result result){this.label=label;this.result=result;}
    }
    private static int weekday(String f){
        String t=f.replace(".","").replace(" ","");
        if(!WEEK.matcher(t).matches())return 0;
        return ScheduleParser.day(t);
    }
    private static boolean axis(String f){
        return f.replaceAll("[^a-z]","").matches("hora(?:s|dia)?|horariodia");
    }
    private static final Pattern MISSING_SEPARATOR=Pattern.compile(
        "^\\s*((?:[01]?[0-9]|2[0-3])[:.][0-5][0-9])(?:[ \\t]+)((?:[01]?[0-9]|2[0-3])[:.][0-5][0-9])\\s*$");
    static String restoreClockSeparator(String text){
        Matcher m=MISSING_SEPARATOR.matcher(text);
        return m.matches()?m.group(1)+" - "+m.group(2):text;
    }
    private static int minutes(String h,String m,String mark){
        int hour=Integer.parseInt(h), min=Integer.parseInt(m);
        if(mark!=null){
            if(hour<1||hour>12)return -1;
            hour=hour%12+(mark.startsWith("p")?12:0);
        }
        return hour*60+min;
    }
    private static Slot time(ScheduleGridInterpreter.Line line){
        String normalized=restoreClockSeparator(ScheduleParser.fold(line.text));
        Matcher m=CLOCK.matcher(normalized);
        if(!m.matches()){
            // Keep the row as a boundary but never use a missing start to
            // move the next class into that row.
            if(normalized.matches("^\\s*[:.]\\d{2}\\s*[-–—].*"))
                return new Slot(line.y(),-1,-1,line.text);
            return null;
        }
        String from=m.group(3), to=m.group(6);
        if(from==null&&to!=null)from=to;
        if(to==null&&from!=null)to=from;
        int start=minutes(m.group(1),m.group(2),from);
        int end=minutes(m.group(4),m.group(5),to);
        return new Slot(line.y(),start,end,line.text);
    }
    private static int closestHead(List<Head> heads,int x){
        int best=0,distance=Integer.MAX_VALUE;
        for(int i=0;i<heads.size();i++){
            int d=Math.abs(heads.get(i).x-x);
            if(d<distance){best=i;distance=d;}
        }
        return best;
    }
    private static int closestSlot(List<Slot> slots,int y){
        int best=0,distance=Integer.MAX_VALUE;
        for(int i=0;i<slots.size();i++){
            int d=Math.abs(slots.get(i).y-y);
            if(d<distance){best=i;distance=d;}
        }
        return best;
    }
    private static int spacing(List<Slot> slots){
        ArrayList<Integer> gaps=new ArrayList<>();
        for(int i=1;i<slots.size();i++){int d=slots.get(i).y-slots.get(i-1).y;if(d>0)gaps.add(d);}
        Collections.sort(gaps);
        return gaps.isEmpty()?1:gaps.get(gaps.size()/2);
    }
    static List<Panel> parse(List<ScheduleGridInterpreter.Line> lines,int width,int height){
        ArrayList<Head> candidates=new ArrayList<>();
        for(ScheduleGridInterpreter.Line line:lines){
            String folded=ScheduleParser.fold(line.text);
            int d=weekday(folded);
            if(d>0||axis(folded))candidates.add(new Head(d,line));
        }
        candidates.sort(Comparator.comparingInt(a->a.y));
        ArrayList<List<Head>> bands=new ArrayList<>();
        int tolerance=Math.max(9,height/55);
        for(Head h:candidates){
            if(bands.isEmpty()||Math.abs(bands.get(bands.size()-1).get(0).y-h.y)>tolerance)bands.add(new ArrayList<>());
            bands.get(bands.size()-1).add(h);
        }
        bands.removeIf(b->b.stream().filter(h->h.day==0).count()<2||b.stream().filter(h->h.day>0).map(h->h.day).distinct().count()<3);
        List<Panel> panels=new ArrayList<>();
        for(int p=0;p<bands.size()&&p<6;p++){
            List<Head> band=bands.get(p);
            band.sort(Comparator.comparingInt(x->x.x));
            // One header per day inside a panel, not globally.
            Set<Integer> daysSeen=new HashSet<>();
            band.removeIf(h->h.day>0&&!daysSeen.add(h.day));
            if(band.get(0).day!=0)continue;
            int bottom=band.stream().mapToInt(h->h.line.bottom).max().orElse(0);
            int next=p+1<bands.size()?bands.get(p+1).stream().mapToInt(h->h.line.top).min().orElse(height):height;
            Map<Integer,List<Slot>> axes=new HashMap<>();
            for(ScheduleGridInterpreter.Line line:lines){
                if(line.y()<=bottom||line.y()>=next)continue;
                int col=closestHead(band,line.x());
                if(band.get(col).day!=0)continue;
                Slot row=time(line);
                if(row!=null)axes.computeIfAbsent(col,k->new ArrayList<>()).add(row);
            }
            for(List<Slot> rows:axes.values()){
                rows.sort(Comparator.comparingInt(r->r.y));
                for(int j=rows.size()-1;j>0;j--)
                    if(rows.get(j).y-rows.get(j-1).y<Math.max(4,height/120)){
                        if(rows.get(j).valid()&&!rows.get(j-1).valid())rows.remove(j-1);
                        else rows.remove(j);
                    }
            }
            if(axes.values().stream().filter(s->s.size()>=3).count()<2)continue;
            ScheduleParser.Result result=new ScheduleParser.Result();
            for(int c=1;c<band.size();c++){
                Head col=band.get(c);
                if(col.day==0)continue;
                int axisIndex=c-1;
                while(axisIndex>=0&&band.get(axisIndex).day!=0)axisIndex--;
                List<Slot> rows=axes.get(axisIndex);
                if(rows==null||rows.size()<3)continue;
                int gap=spacing(rows);
                if(gap<8||gap>height/3)continue;
                List<List<ScheduleGridInterpreter.Line>> cells=new ArrayList<>();
                for(int j=0;j<rows.size();j++)cells.add(new ArrayList<>());
                for(ScheduleGridInterpreter.Line line:lines){
                    if(line.y()<=bottom||line.y()>=next||closestHead(band,line.x())!=c)continue;
                    int r=closestSlot(rows,line.y());
                    if(Math.abs(line.y()-rows.get(r).y)>gap*.44)continue;
                    String folded=ScheduleParser.fold(line.text);
                    if(weekday(folded)>0||axis(folded)||time(line)!=null||GRADE.matcher(folded).find())continue;
                    cells.get(r).add(line);
                }
                for(int j=0;j<rows.size();j++){
                    Slot time=rows.get(j);
                    List<ScheduleGridInterpreter.Line> text=cells.get(j);
                    if(text.isEmpty())continue;
                    text.sort(Comparator.comparingInt((ScheduleGridInterpreter.Line line)->line.y()).thenComparingInt(line->line.x()));
                    String course=String.join(" ",text.stream().map(l->l.text).toArray(String[]::new)).replaceAll("\\s+"," ").trim();
                    if(course.length()<3||course.length()>120||!course.matches(".*[\\p{L}].*"))continue;
                    if(!time.valid()){
                        String warning=ScheduleEntry.dayName(col.day)+" · «"+course+"»: confirma el tramo «"+time.source+"» en la foto.";
                        if(!result.uncertain.contains(warning))result.uncertain.add(warning);
                        continue;
                    }
                    ScheduleEntry e=new ScheduleEntry();
                    e.course=course;e.day=col.day;e.start=time.start;e.end=time.end;
                    e.color=ScheduleCourseColors.deterministic(e.course);
                    result.candidates.add(e);
                }
            }
            if(result.candidates.isEmpty())continue;
            String label="Tabla "+(p+1);
            int headerTop=band.stream().mapToInt(h->h.line.top).min().orElse(0);
            int closest=Integer.MAX_VALUE;
            for(ScheduleGridInterpreter.Line line:lines){
                int delta=headerTop-line.y();String folded=ScheduleParser.fold(line.text);
                if(delta>=0&&delta<Math.max(32,height/10)&&delta<closest&&GRADE.matcher(folded).find()){
                    closest=delta;label=line.text;
                }
            }
            panels.add(new Panel(label,result));
        }
        return panels;
    }
}
