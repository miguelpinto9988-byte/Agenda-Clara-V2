package pe.agendaclara.app;

import java.util.*;
import java.util.regex.*;

final class ScheduleSplitClock {
    private ScheduleSplitClock(){}
    private static final Pattern SINGLE=Pattern.compile("^([01]?\\d|2[0-3])\\s*[:.]\\s*([0-5]\\d)$");
    private static final Pattern TYPE=Pattern.compile("(?iu)\\s*\\((?:T|P)\\d{0,2}\\)(?=$|[\\s:–—-])");
    static final class Axes {
        final List<ScheduleGridInterpreter.Line> lines;
        final boolean reconstructed;
        Axes(List<ScheduleGridInterpreter.Line> lines,boolean reconstructed){this.lines=lines;this.reconstructed=reconstructed;}
    }
    static Axes merge(List<ScheduleGridInterpreter.Line> lines,int width,int height){
        ArrayList<ScheduleGridInterpreter.Line> clocks=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:lines)
            if(l.x()<width*.29&&SINGLE.matcher(l.text).matches())clocks.add(l);
        clocks.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::y));
        int dy=Math.max(6,height/110);
        ArrayList<List<ScheduleGridInterpreter.Line>> rows=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:clocks){
            if(rows.isEmpty()||l.y()-rows.get(rows.size()-1).get(0).y()>dy)rows.add(new ArrayList<>());
            rows.get(rows.size()-1).add(l);
        }
        List<ScheduleGridInterpreter.Line[]> pairs=new ArrayList<>();
        for(List<ScheduleGridInterpreter.Line> row:rows){
            if(row.size()!=2)continue;
            row.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::x));
            ScheduleGridInterpreter.Line left=row.get(0),right=row.get(1);
            double dx=right.x()-left.x();
            if(dx<width*.027||dx>width*.18||right.left<=left.right)continue;
            int start=minutes(left.text),end=minutes(right.text);
            if(end<=start||end-start>180)continue;
            pairs.add(new ScheduleGridInterpreter.Line[]{left,right});
        }
        if(pairs.size()<4)return new Axes(lines,false);
        ArrayList<Integer> lx=new ArrayList<>(),rx=new ArrayList<>();
        for(ScheduleGridInterpreter.Line[] p:pairs){lx.add(p[0].x());rx.add(p[1].x());}
        Collections.sort(lx);Collections.sort(rx);
        int middle=pairs.size()/2,startCol=lx.get(middle),endCol=rx.get(middle);
        Set<ScheduleGridInterpreter.Line> consumed=Collections.newSetFromMap(new IdentityHashMap<>());
        ArrayList<ScheduleGridInterpreter.Line> combined=new ArrayList<>();
        int previous=-1;
        for(ScheduleGridInterpreter.Line[] row:pairs){
            ScheduleGridInterpreter.Line l=row[0],r=row[1];
            if(Math.abs(l.x()-startCol)>width*.025||Math.abs(r.x()-endCol)>width*.025)continue;
            int start=minutes(l.text),end=minutes(r.text);
            if(previous>start||end<=start)return new Axes(lines,false);
            previous=end;
            consumed.add(l);consumed.add(r);
            combined.add(new ScheduleGridInterpreter.Line(l.text+" - "+r.text,l.left,
                Math.min(l.top,r.top),r.right,Math.max(l.bottom,r.bottom)));
        }
        if(combined.size()<4)return new Axes(lines,false);
        for(ScheduleGridInterpreter.Line l:lines)if(!consumed.contains(l))combined.add(l);
        return new Axes(combined,true);
    }
    private static int minutes(String s){
        Matcher m=SINGLE.matcher(s);
        if(!m.matches())return -1;
        return 60*Integer.parseInt(m.group(1))+Integer.parseInt(m.group(2));
    }
    static void separateCourseType(ScheduleParser.Result out){
        for(ScheduleEntry e:out.candidates){
            Matcher m=TYPE.matcher(e.course);
            if(m.find()&&m.start()>=3)e.course=e.course.substring(0,m.start()).trim();
        }
        // Re-key using names after trimming type/teacher suffixes.
        out.reviewOnlyKeys.clear();
        SchedulePortableLayouts.requireReview(out,
            "Inicio y fin se leyeron de columnas separadas. Revisa cada tramo, título y aula antes de marcarlo.");
    }
    static void markTextUnclear(ScheduleParser.Result out){
        boolean found=false;
        for(ScheduleEntry e:out.candidates){
            String tail=e.course.trim().split("\\s+")[e.course.trim().split("\\s+").length-1];
            if(e.course.contains("|")||e.course.indexOf('\ufffd')>=0
                    ||(tail.matches("[Il1]{1,4}") && (tail.contains("l")||tail.contains("1")))){
                out.reviewOnlyKeys.add(ScheduleOcrFusion.key(e));found=true;
            }
        }
        if(found)out.uncertain.add(0,"Algunos nombres tienen caracteres dudosos. Ve la foto y confirma los que quedaron sin marcar.");
        for(ScheduleTableCells.Panel panel:out.photoPanels)markTextUnclear(panel.result);
    }
}
