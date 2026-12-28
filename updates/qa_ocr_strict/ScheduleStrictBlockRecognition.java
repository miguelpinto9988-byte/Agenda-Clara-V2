package pe.agendaclara.app;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Rect;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognizer;
import java.util.*;

/**
 * A whole-image scan is used only to locate table axes and headers. All course
 * text reaching the production parser must come from an isolated pixel crop.
 * There is no text-only or global line fallback, including when a crop fails.
 */
final class ScheduleStrictBlockRecognition {
    private ScheduleStrictBlockRecognition() {}
    static boolean axis(String raw){
        String n=ScheduleParser.fold(raw).trim();
        return n.matches("(lunes|martes|miercoles|jueves|viernes|sabado|domingo|lun|mar|mie|jue|vie|sab|dom)\\.?") ||
               n.matches("hora(?:s| dia| inicio| fin)?|horario(?: dia)?|asignatura|materia|curso|ciclo|semestre|docente|profesor|aula|turno|grupo|seccion|codigo|plan|clave") ||
               (n.matches("[0-9: .–—/|apmh-]+")&&(n.contains(":")||n.contains(".")));
    }
    static List<ScheduleGridInterpreter.Line> axes(List<ScheduleGridInterpreter.Line> all){
        List<ScheduleGridInterpreter.Line> out=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:all)if(axis(l.text))out.add(l);
        return out;
    }
    static boolean overlaps(Rect a,Rect b){
        Rect c=new Rect(a);
        return c.intersect(b)&&(long)c.width()*c.height()>
                .12*Math.min((long)a.width()*a.height(),(long)b.width()*b.height());
    }
    static void addRegions(List<Rect> out,List<Rect> candidates,int w,int h){
        for(Rect value:candidates){
            Rect r=new Rect(value);
            if(!r.intersect(0,0,w,h)||r.width()<19||r.height()<14||
                    r.width()>w*.85||r.height()>h*.85)continue;
            if(out.stream().noneMatch(prior->overlaps(prior,r)))out.add(r);
        }
    }
    static String courseKey(String value){
        return ScheduleCourseColors.key(value).replace(" ","");
    }
    static void retainIsolatedNames(ScheduleParser.Result result,List<ScheduleGridInterpreter.Line> lines,
                                    List<Rect> regions,int w,int h){
        List<String> evidence=new ArrayList<>();
        for(Rect r:regions){
            List<ScheduleGridInterpreter.Line> inside=new ArrayList<>();
            for(ScheduleGridInterpreter.Line l:lines)if(l.left>=r.left-2&&l.right<=r.right+2&&
                   l.top>=r.top-2&&l.bottom<=r.bottom+2&&!axis(l.text))inside.add(l);
            inside.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::y).thenComparingInt(ScheduleGridInterpreter.Line::x));
            StringBuilder caption=new StringBuilder();
            for(ScheduleGridInterpreter.Line l:inside)caption.append(courseKey(l.text));
            if(caption.length()>0)evidence.add(caption.toString());
        }
        Iterator<ScheduleEntry> it=result.candidates.iterator();
        while(it.hasNext()){
            ScheduleEntry candidate=it.next();String key=courseKey(candidate.course);
            if(key.isEmpty()||evidence.stream().noneMatch(e->e.contains(key))){
                result.reviewOnlyKeys.remove(ScheduleOcrFusion.key(candidate));it.remove();
                result.uncertain.add("Recuadro sin nombre íntegro comprobable: "+
                    ScheduleEntry.dayName(candidate.day)+" "+ScheduleEntry.clock(candidate.start)+"–"+ScheduleEntry.clock(candidate.end)+
                    ". Comprueba la foto o añade el curso manualmente.");
            }
        }
    }
    static ScheduleParser.Result run(Context context,TextRecognizer scanner,Bitmap bitmap,Text global,
                                      List<ScheduleGridInterpreter.Tile> tiles)throws InterruptedException{
        int w=bitmap.getWidth(),h=bitmap.getHeight();
        List<ScheduleGridInterpreter.Line> headers=axes(ScheduleOcr.geometry(global));
        // Only explicit structural header tokens are recovered from merged OCR
        // heading lines. No course words, titles, rooms or course candidates.
        for(Text.TextBlock b:global.getTextBlocks())for(Text.Line l:b.getLines())
            for(Text.Element element:l.getElements()){
                Rect r=element.getBoundingBox();String s=element.getText();
                if(r!=null&&axis(s)&&headers.stream().noneMatch(hd->
                    ScheduleCourseColors.key(hd.text).equals(ScheduleCourseColors.key(s))&&
                    Math.abs(hd.x()-r.centerX())<=3&&Math.abs(hd.y()-r.centerY())<=3))
                    headers.add(new ScheduleGridInterpreter.Line(s,r.left,r.top,r.right,r.bottom));
            }
        headers=ScheduleAxisReread.recover(scanner,bitmap,headers);
        List<Rect> regions=new ArrayList<>(),physical=new ArrayList<>();
        for(ScheduleGridInterpreter.Tile t:tiles)physical.add(new Rect(t.left,t.top,t.right,t.bottom));
        // Physical colored/white class shapes take precedence over row subdivisions.
        physical.sort((a,b)->Long.compare((long)b.width()*b.height(),(long)a.width()*a.height()));
        addRegions(regions,physical,w,h);
        addRegions(regions,ScheduleBlockReread.ruledRects(bitmap),w,h);
        addRegions(regions,ScheduleHybridRecognition.strictRegions(context,bitmap),w,h);
        ScheduleBlockReread.Result read=ScheduleBlockReread.runRegions(scanner,bitmap,Collections.emptyList(),regions);
        List<ScheduleGridInterpreter.Line> lines=new ArrayList<>(headers);
        // Only isolated crop lines carry text that can become a course.
        lines.addAll(read.lines);
        List<ScheduleGridInterpreter.Tile> verified=new ArrayList<>();
        for(Rect r:regions)verified.add(new ScheduleGridInterpreter.Tile(r.left,r.top,r.right,r.bottom));
        ScheduleParser.Result result=ScheduleOcr.parseStrictGeometry(lines,verified,w,h,ScheduleHorizontalRules.find(bitmap));
        // A candidate name must be contained in a single successful rectangle,
        // not constructed by stitching text from neighboring crops or axes.
        retainIsolatedNames(result,read.lines,regions,w,h);
        for(ScheduleTableCells.Panel panel:result.photoPanels)
            retainIsolatedNames(panel.result,read.lines,regions,w,h);
        // The special title/day table uses a separate bounded-cell parser
        // with the same independent reader. Its title is read in one merged cell.
        if(result.photoPanels.isEmpty()&&w>=650&&h>=150&&w/(double)h>=2.2){
            ScheduleParser.Result explicit=ScheduleExplicitReread.recover(scanner,bitmap,global);
            if(!explicit.candidates.isEmpty()&&explicit.candidates.size()>=result.candidates.size()){
                explicit.individualRectsPlanned+=read.planned;
                explicit.individualRectsRead+=read.read;
                explicit.individualRectRequests+=read.requests;
                explicit.individualRectPending.addAll(read.pending);
                explicit.individualRectEvidence.addAll(read.pendingEvidence);
                result=explicit;
            }else ScheduleBlockReread.record(result,read);
        }else ScheduleBlockReread.record(result,read);
        ScheduleSplitClock.markTextUnclear(result);
        ScheduleBlockReread.finishReview(result);
        return result;
    }
}
