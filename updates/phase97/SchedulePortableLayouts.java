package pe.agendaclara.app;

import java.util.*;
import java.util.regex.*;

/** Fallback for positional formats with days down the side, or explicit
 * day/course/time columns. Never guesses a missing field. */
final class SchedulePortableLayouts {
    private SchedulePortableLayouts(){}
    private static final Pattern DAY=Pattern.compile("lun(?:es)?|mar(?:tes)?|mie(?:rcoles)?|jue(?:ves)?|vie(?:rnes)?|sab(?:ado)?|dom(?:ingo)?");
    private static final Pattern RANGE=Pattern.compile(
        "^([01]?\\d|2[0-3])[:.]([0-5]\\d)\\s*([ap]\\.?m\\.?)?\\s*(?:[-–—]|a|hasta)\\s*([01]?\\d|2[0-3])[:.]([0-5]\\d)\\s*([ap]\\.?m\\.?)?$");
    private static final Pattern NON_CLASS=Pattern.compile("(?i)^(?:(?:sin|no hay) clases|recreo|receso|descanso|almuerzo|libre|feriado|correo|horario|hora|dia|curso|asignatura|aula|profesor|docente|observaciones?)$|^(?:avisos|horario|cupos?|docente|profesor|aulas?|s[eé]cci[oó]n|ciclo)\\s*[:·-]");
    private static final class Anchor {
        final ScheduleGridInterpreter.Line line;
        final int d,start,end;
        Anchor(ScheduleGridInterpreter.Line line,int d,int start,int end){this.line=line;this.d=d;this.start=start;this.end=end;}
    }
    private static Anchor day(ScheduleGridInterpreter.Line line){
        String normalized=ScheduleParser.fold(line.text).replace(".","").trim();
        return DAY.matcher(normalized).matches()?new Anchor(line,ScheduleParser.day(normalized),-1,-1):null;
    }
    private static int minute(String h,String m,String meridian){
        int hour=Integer.parseInt(h);
        if(meridian!=null){
            if(hour<1||hour>12)return -1;
            hour=hour%12+(meridian.startsWith("p")?12:0);
        }
        return hour*60+Integer.parseInt(m);
    }
    private static Anchor time(ScheduleGridInterpreter.Line line){
        String normalized=ScheduleTableCells.restoreClockSeparator(ScheduleParser.fold(line.text));
        Matcher m=RANGE.matcher(normalized);
        if(!m.matches())return null;
        String a=m.group(3),b=m.group(6);
        if(a==null)a=b;if(b==null)b=a;
        int start=minute(m.group(1),m.group(2),a),end=minute(m.group(4),m.group(5),b);
        return start>=0&&end>start&&end-start<=240?new Anchor(line,0,start,end):null;
    }
    private static boolean isCourse(String s){
        return s.length()>=3&&s.length()<=97&&!NON_CLASS.matcher(ScheduleParser.fold(s)).find()
            &&s.matches(".*[\\p{L}].*");
    }
    static ScheduleParser.Result parse(List<ScheduleGridInterpreter.Line> lines,int width,int height){
        ScheduleParser.Result empty=new ScheduleParser.Result();
        if(width<150||height<150)return empty;
        ArrayList<Anchor> d=new ArrayList<>(),t=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:lines){
            Anchor a=day(l);if(a!=null){d.add(a);continue;}
            a=time(l);if(a!=null)t.add(a);
        }
        if(d.size()<3||t.size()<3)return empty;
        ScheduleParser.Result normal=rows(lines,d,t,width,height);
        return normal.candidates.isEmpty()?transposed(lines,d,t,width,height):normal;
    }
    private static int minX(List<Anchor> l){return l.stream().mapToInt(a->a.line.x()).min().orElse(0);}
    private static int maxX(List<Anchor> l){return l.stream().mapToInt(a->a.line.x()).max().orElse(0);}
    private static int minY(List<Anchor> l){return l.stream().mapToInt(a->a.line.y()).min().orElse(0);}
    private static int maxY(List<Anchor> l){return l.stream().mapToInt(a->a.line.y()).max().orElse(0);}
    private static void add(ScheduleParser.Result r,String name,Anchor day,Anchor time,boolean optional){
        if(!isCourse(name))return;
        ScheduleEntry e=new ScheduleEntry();e.day=day.d;e.start=time.start;e.end=time.end;e.course=name;
        e.color=ScheduleCourseColors.deterministic(name);
        String key=ScheduleOcrFusion.key(e);
        if(r.candidates.stream().anyMatch(c->ScheduleOcrFusion.key(c).equals(key)))return;
        r.candidates.add(e);
        if(optional)r.reviewOnlyKeys.add(key);
    }
    private static ScheduleParser.Result rows(List<ScheduleGridInterpreter.Line> lines,List<Anchor> ds,List<Anchor> ts,int w,int h){
        ScheduleParser.Result out=new ScheduleParser.Result();
        if(minY(ds)<h*.12||maxY(ds)-minY(ds)<h*.18||maxX(ds)-minX(ds)>w*.12||maxX(ts)-minX(ts)>w*.13)return out;
        boolean timeOnRight=minX(ts)>maxX(ds)+w*.25;
        boolean timeOnLeft=minX(ds)>maxX(ts)+w*.18;
        if(!timeOnRight&&!timeOnLeft)return out;
        Set<Anchor> used=new HashSet<>();
        Set<Integer> days=new HashSet<>();
        int verified=0;
        for(Anchor d:ds){
            Anchor same=null;int pairs=0;
            for(Anchor t:ts)
                if(Math.abs(t.line.y()-d.line.y())<Math.max(7,h*.021)){
                    same=t;pairs++;
                }
            if(pairs!=1||used.contains(same))continue;
            ArrayList<ScheduleGridInterpreter.Line> fields=new ArrayList<>();
            int min=Math.min(d.line.right,same.line.right),max=Math.max(d.line.left,same.line.left);
            for(ScheduleGridInterpreter.Line l:lines){
                if(l.left<min-4||l.right>max+4||Math.abs(l.y()-d.line.y())>Math.max(7,h*.020))continue;
                if(day(l)!=null||time(l)!=null||!isCourse(l.text))continue;
                fields.add(l);
            }
            // An unclear or multi-subject row is left out rather than merged.
            if(fields.size()!=1)continue;
            used.add(same);days.add(d.d);verified++;
            add(out,fields.get(0).text,d,same,true);
        }
        if(verified<3||days.size()<2)return new ScheduleParser.Result();
        out.uncertain.add("Formato de lista: confirma los nombres y horarios antes de seleccionarlos.");
        return out;
    }
    private static int gap(List<Anchor> list,boolean x){
        ArrayList<Integer> deltas=new ArrayList<>();
        for(int i=1;i<list.size();i++){
            int delta=x?list.get(i).line.x()-list.get(i-1).line.x():list.get(i).line.y()-list.get(i-1).line.y();
            if(delta>0)deltas.add(delta);
        }
        Collections.sort(deltas);return deltas.isEmpty()?0:deltas.get(deltas.size()/2);
    }
    private static ScheduleParser.Result transposed(List<ScheduleGridInterpreter.Line> lines,List<Anchor> ds,List<Anchor> ts,int w,int h){
        ScheduleParser.Result out=new ScheduleParser.Result();
        if(maxX(ds)-minX(ds)>w*.11||maxY(ds)-minY(ds)<h*.18||maxY(ts)-minY(ts)>h*.07
                ||maxX(ts)-minX(ts)<w*.32||maxY(ts)+h*.025>minY(ds)||maxX(ds)+w*.06>minX(ts))return out;
        ds.sort(Comparator.comparingInt(a->a.line.y()));
        ts.sort(Comparator.comparingInt(a->a.line.x()));
        if(ds.stream().map(d->d.d).distinct().count()!=ds.size())return out;
        for(int j=1;j<ts.size();j++)if(ts.get(j).start<ts.get(j-1).end)return out;
        int dx=gap(ts,true),dy=gap(ds,false);
        if(dx<w*.04||dy<h*.035)return out;
        for(Anchor day:ds)for(Anchor time:ts){
            List<ScheduleGridInterpreter.Line> interior=new ArrayList<>();
            for(ScheduleGridInterpreter.Line line:lines)
                if(Math.abs(line.x()-time.line.x())<dx*.42&&Math.abs(line.y()-day.line.y())<dy*.37
                    &&isCourse(line.text)&&day(line)==null&&time(line)==null)interior.add(line);
            if(interior.size()==1)add(out,interior.get(0).text,day,time,true);
        }
        if(out.candidates.isEmpty())return out;
        out.uncertain.add("Días en filas: confirma el nombre y el intervalo antes de añadir cada propuesta.");
        return out;
    }
    static void requireReview(ScheduleParser.Result out,String warning){
        for(ScheduleEntry e:out.candidates)out.reviewOnlyKeys.add(ScheduleOcrFusion.key(e));
        if(!out.candidates.isEmpty())out.uncertain.add(0,warning);
    }
}
