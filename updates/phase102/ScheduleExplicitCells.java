package pe.agendaclara.app;

import java.util.*;
import java.util.regex.Pattern;

/** Geometry of ruled tables whose weekday cells contain explicit hours. */
final class ScheduleExplicitCells {
    private static final Pattern DAY=Pattern.compile("lunes|martes|miercoles|jueves|viernes|sabado|domingo");
    private static final Pattern COURSE=Pattern.compile("asignatura|materia|curso|nombre del curso");
    private static final Pattern OTHER=Pattern.compile("codigo|clave|plan|ciclo|semestre|docente|profesor|aula|hrs.*|creditos|turno|grupo|seccion");
    static final int SLOT_W=220,SLOT_H=142,TITLE_W=520;
    static final class Column {
        final int day,left,right;
        Column(int d,int l,int r){day=d;left=l;right=r;}
    }
    static final class Layout {
        final List<Column> cols;
        final List<int[]> rows;
        Layout(List<Column> c,List<int[]> r){cols=c;rows=r;}
    }
    private static String fold(String s){return ScheduleParser.fold(s).trim();}
    static ScheduleGridInterpreter.Line header(List<ScheduleGridInterpreter.Line> lines,int w){
        for(ScheduleGridInterpreter.Line s:lines){
            if(s.x()>w*.62||!COURSE.matcher(fold(s.text)).matches())continue;
            HashSet<Integer> days=new HashSet<>();int others=0;
            for(ScheduleGridInterpreter.Line v:lines){
                if(Math.abs(s.y()-v.y())>Math.max(5,(s.bottom-s.top)))continue;
                String t=fold(v.text);
                if(v.x()>s.x()+w*.15&&DAY.matcher(t).matches())days.add(ScheduleParser.day(t));
                if(OTHER.matcher(t).matches())others++;
            }
            if(days.size()>=4&&others>=2)return s;
        }
        return null;
    }
    static Layout layout(List<ScheduleGridInterpreter.Line> lines,ScheduleGridInterpreter.Line header,int[] pixels,int w,int h){
        int origin=header.y(),first=-1,previous=-1;
        int start=w/40,end=w-start;
        List<int[]> rows=new ArrayList<>();
        // Retain only full-width physical separators. The first can be the bottom of a filled header.
        for(int y=Math.max(0,origin);y<h;y++){
            int dark=0;
            for(int x=start;x<end;x++)if(pixels[y*w+x]<147)dark++;
            if(dark>=(end-start)*.71){if(first<0)first=y;continue;}
            if(first<0)continue;
            int span=y-first;
            int edge=previous<0?y-1:(y+first-1)/2;
            if(previous<0&&first-origin<=Math.max(11,header.bottom-header.top+6)){
                previous=edge;
            }else if(previous>=0&&span<=5){
                if(edge-previous>=14&&edge-previous<=Math.min(140,h*.40))rows.add(new int[]{previous,edge});
                else if(!rows.isEmpty())break;
                previous=edge;
            }else if(previous>=0&&!rows.isEmpty())break;
            first=-1;
            if(rows.size()>18)return null;
        }
        if(rows.size()<3)return null;
        int top=rows.get(0)[0]+3,bottom=rows.get(rows.size()-1)[1]-2;
        if(bottom-top<52)return null;
        ArrayList<Integer> rails=new ArrayList<>();
        int a=-1;
        for(int x=0;x<w;x++){
            int dark=0;
            for(int y=top;y<bottom;y++)if(pixels[y*w+x]<154)dark++;
            if(dark>(bottom-top)*.81){if(a<0)a=x;continue;}
            if(a>=0&&x-a<=6)rails.add((a+x-1)/2);
            a=-1;
        }
        if(rails.size()<6)return null;
        ArrayList<Column> columns=new ArrayList<>();
        Column title=around(rails,header.x(),0);
        if(title==null||title.right-title.left<w*.095||title.right-title.left>w*.35)return null;
        // Independent heading corroboration prevents accidentally sharing a rail interval
        // between an instructor/code and a course, or between two weekdays.
        for(ScheduleGridInterpreter.Line item:lines){
            if(item==header||Math.abs(item.y()-origin)>Math.max(5,header.bottom-header.top))continue;
            String name=fold(item.text);
            if(OTHER.matcher(name).matches()&&item.x()>title.left&&item.x()<title.right)return null;
            if(!DAY.matcher(name).matches()||item.x()<=title.right)continue;
            Column d=around(rails,item.x(),ScheduleParser.day(name));
            if(d==null||d.right-d.left<w*.032||d.right-d.left>w*.18)return null;
            for(Column c:columns)if(c.day==d.day||c.left==d.left)return null;
            columns.add(d);
        }
        if(columns.size()<4)return null;
        columns.sort(Comparator.comparingInt(c->c.left));
        for(int i=1;i<columns.size();i++)if(columns.get(i-1).day>=columns.get(i).day)return null;
        columns.add(0,title);
        return new Layout(columns,rows);
    }
    private static Column around(List<Integer> rails,int x,int day){
        for(int i=1;i<rails.size();i++)
            if(x>rails.get(i-1)+2&&x<rails.get(i)-2)return new Column(day,rails.get(i-1),rails.get(i));
        return null;
    }
    static List<int[]> ranges(String text){
        String value=text.trim();
        if(!value.contains("/")){
            // Require two real minute pairs; never pad guessed/missing digits.
            if(!value.matches("[0-9: .–—-]{7,26}"))return Collections.emptyList();
            value=value.replaceAll("\\s*([:.–—-])\\s*","$1").replaceAll("\\s+"," ");
            if(value.contains(":"))
                value=value.replaceFirst("^([0-2]?\\d)[:.-]([0-5]\\d)[-–—]([0-2]?\\d)[:.-]([0-5]\\d)$","$1:$2-$3:$4");
            int[] one=ScheduleClockRanges.readSingle(value);
            return one==null?Collections.emptyList():Collections.singletonList(one);
        }
        return ScheduleClockRanges.readMultiple(value);
    }
}
