package pe.agendaclara.app;

import android.graphics.Rect;
import java.util.*;
import java.util.regex.*;

/** Geometry-based regular schedules with two or more independent time columns.
 * Course names are never consulted to locate cells. Each weekday x row is
 * cropped as one rectangle, including wrapped titles. */
final class ScheduleMultiAxisCrops {
    private ScheduleMultiAxisCrops(){}
    private static final Pattern CLOCK=Pattern.compile(
      "^([01]?\\d|2[0-3])[:.]([0-5]\\d)\\s*([ap]\\.?\\s*m\\.?)?\\s*[-–—]\\s*([01]?\\d|2[0-3])[:.]([0-5]\\d)\\s*([ap]\\.?\\s*m\\.?)?\\s*[|]?$");
    private static final class Head {
        final ScheduleGridInterpreter.Line line;final int day;
        Head(ScheduleGridInterpreter.Line l,int day){line=l;this.day=day;}
    }
    private static final class Slot {
        final int y,start,end;final boolean uncertain;
        Slot(int y,int start,int end,boolean uncertain){this.y=y;this.start=start;this.end=end;this.uncertain=uncertain;}
    }
    static final class Cell {
        final Rect bounds;final int day,start,end;final boolean uncertain;
        Cell(Rect b,int day,Slot s){bounds=b;this.day=day;start=s.start;end=s.end;uncertain=s.uncertain;}
    }
    static final class PanelPlan {
        final String label;final List<Cell> cells=new ArrayList<>();
        PanelPlan(String label){this.label=label;}
    }
    static final class Plan {
        final List<PanelPlan> panels=new ArrayList<>();
        List<Rect> rectangles(){
            List<Rect> out=new ArrayList<>();
            for(PanelPlan p:panels)for(Cell c:p.cells)out.add(c.bounds);
            return out;
        }
    }
    private static boolean axisHeader(String s){
        return ScheduleParser.fold(s).replaceAll("[^a-z]","").matches("hora(?:s|dia)?|horariodia");
    }
    private static int minutes(String h,String m,String meridian){
        int hour=Integer.parseInt(h);
        if(meridian!=null){
            if(hour<1||hour>12)return -1;
            hour=hour%12+(meridian.startsWith("p")?12:0);
        }
        return 60*hour+Integer.parseInt(m);
    }
    private static Slot slot(ScheduleGridInterpreter.Line l){
        String s=ScheduleTableCells.restoreClockSeparator(ScheduleParser.fold(l.text).trim()
            .replaceAll("\\s*([:.])\\s*","$1").replaceAll("\\s+"," "));
        Matcher m=CLOCK.matcher(s);
        if(!m.matches())return null;
        String a=m.group(3),b=m.group(6);
        if(a==null)a=b;if(b==null)b=a;
        int start=minutes(m.group(1),m.group(2),a),end=minutes(m.group(4),m.group(5),b);
        boolean pending=false;
        // A morning interval followed by 12:00 a.m. is inconsistent.
        // Suggest the plausible noon only as a visibly unselected correction.
        if(start>=9*60&&start<12*60&&end==0&&"12".equals(m.group(4))&&b!=null&&b.startsWith("a")){
            end=12*60;pending=true;
        }
        if(start<0||end<=start||end-start>180)return null;
        return new Slot(l.y(),start,end,pending);
    }
    private static int closest(List<Head> heads,int x){
        int best=0,dist=Integer.MAX_VALUE;
        for(int i=0;i<heads.size();i++){
            int d=Math.abs(x-heads.get(i).line.x());
            if(d<dist){dist=d;best=i;}
        }return best;
    }
    static Plan plan(List<ScheduleGridInterpreter.Line> axes,int w,int h){
        Plan out=new Plan();
        List<Head> headings=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:axes){
            int d=ScheduleStrictBlockRecognition.weekday(l.text);
            if(d>0||axisHeader(l.text))headings.add(new Head(l,d));
        }
        headings.sort(Comparator.comparingInt(a->a.line.y()));
        List<List<Head>> bands=new ArrayList<>();int tolerance=Math.max(7,h/50);
        for(Head x:headings){
            if(bands.isEmpty()||Math.abs(x.line.y()-bands.get(bands.size()-1).get(0).line.y())>tolerance)
                bands.add(new ArrayList<>());
            bands.get(bands.size()-1).add(x);
        }
        bands.removeIf(b->b.stream().filter(x->x.day==0).count()<2||
            b.stream().filter(x->x.day>0).map(x->x.day).distinct().count()<3);
        for(int k=0;k<bands.size();k++){
            List<Head> band=bands.get(k);band.sort(Comparator.comparingInt(x->x.line.x()));
            // Suppress duplicate day/axis anchors from slightly different OCR boxes.
            Set<Integer> seenDays=new HashSet<>();List<Head> unique=new ArrayList<>();
            for(Head hd:band){
                if(hd.day>0){if(!seenDays.add(hd.day))continue;}
                else if(unique.stream().anyMatch(a->a.day==0&&Math.abs(a.line.x()-hd.line.x())<w*.03))continue;
                unique.add(hd);
            }
            band=unique;
            if(band.size()<5||band.get(0).day!=0)continue;
            int bottom=band.stream().mapToInt(x->x.line.bottom).max().orElse(0);
            int next=k+1<bands.size()?bands.get(k+1).stream().mapToInt(x->x.line.top).min().orElse(h):h;
            Map<Integer,List<Slot>> rows=new HashMap<>();
            for(ScheduleGridInterpreter.Line l:axes){
                if(l.y()<=bottom||l.y()>=next)continue;
                int col=closest(band,l.x());if(band.get(col).day!=0)continue;
                Slot found=slot(l);if(found!=null)rows.computeIfAbsent(col,z->new ArrayList<>()).add(found);
            }
            for(List<Slot> row:rows.values()){
                row.sort(Comparator.comparingInt(a->a.y));
                for(int j=row.size()-1;j>0;j--)if(Math.abs(row.get(j).y-row.get(j-1).y)<=Math.max(4,h/130))row.remove(j);
            }
            if(rows.values().stream().filter(a->a.size()>=3).count()<2)continue;
            // Require the regular table's independent axes to cover the
            // same row centers. Otherwise use the other crop-only parser.
            List<List<Slot>> timeAxes=new ArrayList<>(rows.values());
            int expectedRows=timeAxes.stream().mapToInt(List::size).max().orElse(0);
            if(timeAxes.stream().anyMatch(a->a.size()!=expectedRows)){
                if(bands.size()>1)continue;
                // On a single regular grid, locate the missing row from
                // the independent axis on the same printed table. Its name
                // is still read from the cell. No clock is guessed.
                List<Slot> fullest=timeAxes.stream().max(Comparator.comparingInt(List::size)).orElse(Collections.emptyList());
                List<Slot> reference=new ArrayList<>(fullest);
                for(List<Slot> axis:timeAxes){
                    if(axis.size()==expectedRows)continue;
                    for(Slot row:reference){
                        if(axis.stream().noneMatch(x->Math.abs(x.y-row.y)<=Math.max(6,h/55)))
                            axis.add(new Slot(row.y,-1,-1,true));
                    }
                    axis.sort(Comparator.comparingInt(x->x.y));
                }
            }
            PanelPlan panel=new PanelPlan("Tabla "+(k+1));
            boolean complete=true;
            for(int c=1;c<band.size();c++){
                Head hd=band.get(c);if(hd.day==0)continue;
                int axis=c-1;while(axis>=0&&band.get(axis).day!=0)axis--;
                List<Slot> time=rows.get(axis);if(time==null||time.size()<3){complete=false;break;}
                int x=hd.line.x(),left=(band.get(c-1).line.x()+x)/2;
                int right=c+1<band.size()?(x+band.get(c+1).line.x())/2:Math.min(w,x+(x-band.get(c-1).line.x())/2);
                List<Integer> gaps=new ArrayList<>();for(int r=1;r<time.size();r++)gaps.add(time.get(r).y-time.get(r-1).y);
                Collections.sort(gaps);int pitch=gaps.get(gaps.size()/2);
                if(pitch<14||pitch>h*.25||right-left<20){complete=false;break;}
                for(int r=0;r<time.size();r++){
                    Slot slot=time.get(r);
                    int top=r==0?Math.max(bottom+1,slot.y-pitch/2):(time.get(r-1).y+slot.y)/2;
                    int end=r+1==time.size()?Math.min(next-1,slot.y+pitch/2):(slot.y+time.get(r+1).y)/2;
                    if(end-top<14){complete=false;break;}
                    panel.cells.add(new Cell(new Rect(left,top,right,end),hd.day,slot));
                }
            }
            if(complete&&!panel.cells.isEmpty())out.panels.add(panel);
        }
        // If any coherent panel couldn't be bounded, do not silently drop it.
        if(out.panels.size()!=bands.size())out.panels.clear();
        return out;
    }
    static ScheduleParser.Result parse(Plan plan,List<ScheduleGridInterpreter.Line> read){
        ScheduleParser.Result total=new ScheduleParser.Result();
        for(PanelPlan p:plan.panels){
            ScheduleParser.Result result=new ScheduleParser.Result();
            for(Cell cell:p.cells){
                List<ScheduleGridInterpreter.Line> inside=new ArrayList<>();
                for(ScheduleGridInterpreter.Line l:read){
                    if(l.left>=cell.bounds.left-2&&l.right<=cell.bounds.right+2&&
                       l.top>=cell.bounds.top-2&&l.bottom<=cell.bounds.bottom+2&&
                       !ScheduleStrictBlockRecognition.axis(l.text))inside.add(l);
                }
                inside.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::y).thenComparingInt(ScheduleGridInterpreter.Line::x));
                StringBuilder caption=new StringBuilder();for(ScheduleGridInterpreter.Line l:inside){
                    if(caption.length()>0)caption.append(" ");caption.append(l.text);
                }
                String name=caption.toString().trim().replaceAll("\\s+"," ");
                if(name.isEmpty())continue;
                if(name.length()>120||name.length()<3||!name.matches(".*[\\p{L}].*")){
                    result.uncertain.add("Confirma el nombre de "+ScheduleEntry.dayName(cell.day)+" "+ScheduleEntry.clock(cell.start)+".");continue;
                }
                if(cell.start<0||cell.end<=cell.start){
                    result.uncertain.add(ScheduleEntry.dayName(cell.day)+" · «"+name+
                        "»: se leyó el bloque, pero la hora no es legible. Corrige o añade la sesión desde la foto.");
                    continue;
                }
                ScheduleEntry e=new ScheduleEntry();e.course=name;e.day=cell.day;e.start=cell.start;e.end=cell.end;
                e.color=ScheduleCourseColors.deterministic(name);result.candidates.add(e);
                if(cell.uncertain){result.reviewOnlyKeys.add(ScheduleOcrFusion.key(e));result.uncertain.add("La foto indica medianoche en una franja de mañana. Confirma la hora de "+ScheduleEntry.dayName(cell.day)+".");}
            }
            if(plan.panels.size()==1)return result;
            total.photoPanels.add(new ScheduleTableCells.Panel(p.label,result));
        }
        return total;
    }
}
