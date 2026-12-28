package pe.agendaclara.app;

import android.graphics.Bitmap;
import android.graphics.Rect;
import com.google.mlkit.vision.text.TextRecognizer;
import java.util.*;
import java.util.regex.*;

/** Re-read missing axis labels as independent rectangles. The row pitch
 * only locates the pixels; no start or end time is invented. */
final class ScheduleClockAxisCrops {
    private ScheduleClockAxisCrops(){}
    private static final Pattern CLOCK=Pattern.compile(
      "^([01]?\\d|2[0-3])[:.]([0-5]\\d)\\s*([ap]\\.?\\s*m\\.?)?\\s*[-–—]\\s*([01]?\\d|2[0-3])[:.]([0-5]\\d)\\s*([ap]\\.?\\s*m\\.?)?\\s*[|]?$");
    private static String normalize(String raw){
        String s=ScheduleParser.fold(raw).trim().replaceAll("\\s*([:.])\\s*","$1").replaceAll("\\s+"," ");
        return ScheduleTableCells.restoreClockSeparator(s);
    }
    private static boolean clock(String s){return CLOCK.matcher(normalize(s)).matches();}
    private static final class Group {
        final List<ScheduleGridInterpreter.Line> rows=new ArrayList<>();
        int x(){return (int)Math.round(rows.stream().mapToInt(ScheduleGridInterpreter.Line::x).average().orElse(0));}
        int minY(){return rows.stream().mapToInt(ScheduleGridInterpreter.Line::y).min().orElse(0);}
        int maxY(){return rows.stream().mapToInt(ScheduleGridInterpreter.Line::y).max().orElse(0);}
        int pitch(){
            List<Integer> gaps=new ArrayList<>();
            for(int i=1;i<rows.size();i++){
                int gap=rows.get(i).y()-rows.get(i-1).y();
                if(gap>7)gaps.add(gap);
            }
            if(gaps.size()<2)return 0;
            Collections.sort(gaps);
            // A gap from an omitted cell is an integer multiple, not the pitch.
            return gaps.get((gaps.size()-1)/2);
        }
    }
    static final class Recovered {
        final List<ScheduleGridInterpreter.Line> axes;
        ScheduleBlockReread.Result reads;
        Recovered(List<ScheduleGridInterpreter.Line> axes){this.axes=axes;}
        void appendCounts(ScheduleBlockReread.Result to){
            if(reads==null)return;
            to.planned+=reads.planned;to.read+=reads.read;to.requests+=reads.requests;
            to.pending.addAll(reads.pending);to.pendingEvidence.addAll(reads.pendingEvidence);
        }
    }
    static Recovered recover(TextRecognizer scanner,Bitmap bitmap,List<ScheduleGridInterpreter.Line> original)throws InterruptedException{
        int w=bitmap.getWidth(),h=bitmap.getHeight();
        Recovered out=new Recovered(new ArrayList<>(original));
        List<ScheduleGridInterpreter.Line> dayHeads=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:original)if(ScheduleStrictBlockRecognition.weekday(l.text)>0)dayHeads.add(l);
        // A row band of at least three independently recognized days.
        List<List<ScheduleGridInterpreter.Line>> bands=new ArrayList<>();
        dayHeads.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::y));
        for(ScheduleGridInterpreter.Line l:dayHeads){
            if(bands.isEmpty()||l.y()-bands.get(bands.size()-1).get(0).y()>Math.max(8,h/50))bands.add(new ArrayList<>());
            bands.get(bands.size()-1).add(l);
        }
        bands.removeIf(b->b.stream().map(l->ScheduleStrictBlockRecognition.weekday(l.text)).distinct().count()<3);
        List<Rect> crops=new ArrayList<>();
        for(int b=0;b<bands.size();b++){
            List<ScheduleGridInterpreter.Line> band=bands.get(b);
            int top=band.stream().mapToInt(l->l.bottom).max().orElse(0);
            int bottom=b+1<bands.size()?bands.get(b+1).stream().mapToInt(l->l.top).min().orElse(h):h;
            List<ScheduleGridInterpreter.Line> clocks=new ArrayList<>();
            for(ScheduleGridInterpreter.Line l:original)
                if(l.y()>top&&l.y()<bottom&&clock(l.text))clocks.add(l);
            clocks.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::x));
            List<Group> groups=new ArrayList<>();
            for(ScheduleGridInterpreter.Line l:clocks){
                Group g=null;for(Group candidate:groups)if(Math.abs(candidate.x()-l.x())<=w*.055){g=candidate;break;}
                if(g==null){g=new Group();groups.add(g);}
                g.rows.add(l);
            }
            for(Group g:groups){
                g.rows.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::y));
                for(int i=g.rows.size()-1;i>0;i--)if(g.rows.get(i).y()-g.rows.get(i-1).y()<Math.max(4,h/130))g.rows.remove(i);
            }
            groups.removeIf(g->g.rows.size()<3||g.pitch()<14||g.pitch()>h*.24);
            for(Group g:groups){
                int pitch=g.pitch(),center=g.x();
                int colLeft=g.rows.stream().mapToInt(l->l.left).min().orElse(center-w/22);
                int colRight=g.rows.stream().mapToInt(l->l.right).max().orElse(center+w/22);
                int padding=Math.max(5,(colRight-colLeft)/9);
                int left=Math.max(0,colLeft-padding),right=Math.min(w,colRight+padding);
                List<Integer> missing=new ArrayList<>();
                // Rows missing inside one detected axis.
                for(int i=1;i<g.rows.size();i++){
                    int a=g.rows.get(i-1).y(),z=g.rows.get(i).y(),delta=z-a,n=Math.round(delta/(float)pitch);
                    if(n<2||n>7||Math.abs(delta-n*pitch)>pitch*.26)continue;
                    for(int r=1;r<n;r++)missing.add(a+Math.round(r*delta/(float)n));
                }
                // Independent time columns in the same table share row
                // positions, even when their actual clock values differ.
                for(Group other:groups)if(other!=g&&Math.abs(g.x()-other.x())>w*.12&&
                    Math.abs(other.pitch()-pitch)<pitch*.25&&
                    Math.max(g.minY(),other.minY())<=Math.min(g.maxY(),other.maxY())){
                    for(ScheduleGridInterpreter.Line l:other.rows){
                        int y=l.y();
                        if(y<g.minY()-pitch*1.25||y>g.maxY()+pitch*1.25)continue;
                        if(g.rows.stream().noneMatch(x->Math.abs(x.y()-y)<=pitch*.35))missing.add(y);
                    }
                }
                missing.sort(Integer::compare);
                List<Integer> distinct=new ArrayList<>();
                for(int y:missing)if(distinct.stream().noneMatch(prior->Math.abs(prior-y)<pitch*.35))distinct.add(y);
                for(int y:distinct){
                    Rect r=new Rect(left,Math.max(top+1,y-(int)(pitch*.43)),right,Math.min(bottom-1,y+(int)(pitch*.43)));
                    if(r.width()>=19&&r.height()>=14&&crops.stream().noneMatch(old->ScheduleStrictBlockRecognition.overlaps(old,r)))crops.add(r);
                }
            }
        }
        if(crops.isEmpty())return out;
        out.reads=ScheduleBlockReread.runRegions(scanner,bitmap,Collections.emptyList(),crops);
        for(Rect region:crops){
            List<ScheduleGridInterpreter.Line> lines=new ArrayList<>();
            for(ScheduleGridInterpreter.Line l:out.reads.lines)
                if(l.left>=region.left-2&&l.right<=region.right+2&&l.top>=region.top-2&&l.bottom<=region.bottom+2)lines.add(l);
            lines.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::y).thenComparingInt(ScheduleGridInterpreter.Line::x));
            StringBuilder s=new StringBuilder();
            for(ScheduleGridInterpreter.Line l:lines){if(s.length()>0)s.append(" ");s.append(l.text);}
            String normalized=normalize(s.toString());
            if(clock(normalized)){
                out.axes.add(new ScheduleGridInterpreter.Line(normalized,region.left,region.top,region.right,region.bottom));
            }else{
                // A missing clock cannot be replaced with an assumed time.
                out.reads.pending.add("Tramo horario sin lectura completa; comprueba las clases de esta fila en la foto.");
                out.reads.pendingEvidence.add(Collections.emptyList());
            }
        }
        return out;
    }
}
