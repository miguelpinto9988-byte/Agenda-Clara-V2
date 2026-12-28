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
               n.matches("hora(?:s|[ /-]+dia| inicio| fin)?|horario(?:[ /-]+dia)?|inicio|fin|dia|asignatura|materia|curso|nombre del curso|ciclo|semestre|docente|profesor|aula|turno|grupo|seccion|codigo|plan|clave|creditos|hrs") ||
               (n.matches("[0-9: .–—/|apmh-]+")&&(n.contains(":")||n.contains(".")));
    }
    static List<ScheduleGridInterpreter.Line> axes(List<ScheduleGridInterpreter.Line> all){
        List<ScheduleGridInterpreter.Line> out=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:all)if(axis(l.text))out.add(l);
        return out;
    }
    static int weekday(String raw){
        String n=ScheduleParser.fold(raw).trim().replace(".","");
        if(!n.matches("lunes|martes|miercoles|jueves|viernes|sabado|domingo|lun|mar|mie|jue|vie|sab|dom"))return 0;
        return ScheduleParser.day(n);
    }
    static List<ScheduleGridInterpreter.Line> coherentAxes(List<ScheduleGridInterpreter.Line> lines,int w,int h){
        List<ScheduleGridInterpreter.Line> days=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:lines)if(weekday(l.text)>0)days.add(l);
        Set<ScheduleGridInterpreter.Line> allowed=Collections.newSetFromMap(new IdentityHashMap<>());
        int horizontalTolerance=Math.max(7,h/55),verticalTolerance=Math.max(7,w/55);
        for(ScheduleGridInterpreter.Line center:days){
            Set<Integer> row=new HashSet<>();
            for(ScheduleGridInterpreter.Line l:days)if(Math.abs(l.y()-center.y())<=horizontalTolerance)row.add(weekday(l.text));
            if(row.size()>=2)for(ScheduleGridInterpreter.Line l:days)if(Math.abs(l.y()-center.y())<=horizontalTolerance)allowed.add(l);
        }
        if(allowed.isEmpty()){
            // Some real timetables list the day vertically. Only accept a
            // coherent column, not a lone unrelated note underneath a table.
            for(ScheduleGridInterpreter.Line center:days){
                Set<Integer> col=new HashSet<>();
                for(ScheduleGridInterpreter.Line l:days)if(Math.abs(l.x()-center.x())<=verticalTolerance)col.add(weekday(l.text));
                if(col.size()>=2)for(ScheduleGridInterpreter.Line l:days)if(Math.abs(l.x()-center.x())<=verticalTolerance)allowed.add(l);
            }
        }
        List<ScheduleGridInterpreter.Line> out=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:lines){
            if(weekday(l.text)>0&&!allowed.isEmpty()&&!allowed.contains(l))continue;
            if(axis(l.text)&&out.stream().anyMatch(old->
                ScheduleCourseColors.key(old.text).equals(ScheduleCourseColors.key(l.text))&&
                Math.abs(old.x()-l.x())<=Math.max(4,w/130)&&Math.abs(old.y()-l.y())<=Math.max(4,h/130)))continue;
            out.add(l);
        }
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
                // Do not split a complete time range into individual clock
                // tokens, since that duplicates/invalidates the row anchors.
                if(axis(l.getText())&&weekday(l.getText())==0)continue;
                if(r!=null&&axis(s)&&headers.stream().noneMatch(hd->
                    ScheduleCourseColors.key(hd.text).equals(ScheduleCourseColors.key(s))&&
                    Math.abs(hd.x()-r.centerX())<=3&&Math.abs(hd.y()-r.centerY())<=3))
                    headers.add(new ScheduleGridInterpreter.Line(s,r.left,r.top,r.right,r.bottom));
            }
        headers=ScheduleAxisReread.recover(scanner,bitmap,coherentAxes(headers,w,h));
        ScheduleClockAxisCrops.Recovered recoveredClock=ScheduleClockAxisCrops.recover(scanner,bitmap,headers);
        headers=coherentAxes(recoveredClock.axes,w,h);
        List<Rect> regions=new ArrayList<>(),physical=new ArrayList<>();
        for(ScheduleGridInterpreter.Tile t:tiles)physical.add(new Rect(t.left,t.top,t.right,t.bottom));
        // Physical colored/white class shapes take precedence over row subdivisions.
        physical.sort((a,b)->Long.compare((long)b.width()*b.height(),(long)a.width()*a.height()));
        addRegions(regions,physical,w,h);
        addRegions(regions,ScheduleBlockReread.ruledRects(bitmap),w,h);
        List<Rect> modelRegions=ScheduleHybridRecognition.strictRegions(context,bitmap);
        ScheduleMultiAxisCrops.Plan multi=ScheduleMultiAxisCrops.plan(headers,w,h);
        if(!multi.panels.isEmpty()){
            // These regular tables have explicitly identified day and hour axes.
            // Unlike arbitrary subdivisions, every rectangle is a teaching slot.
            List<Rect> cells=multi.rectangles();
            ScheduleBlockReread.Result mr=ScheduleBlockReread.runRegions(scanner,bitmap,Collections.emptyList(),cells);
            ScheduleParser.Result parsed=ScheduleMultiAxisCrops.parse(multi,mr.lines);
            recoveredClock.appendCounts(mr);
            ScheduleBlockReread.record(parsed,mr);
            ScheduleSplitClock.markTextUnclear(parsed);ScheduleBlockReread.finishReview(parsed);
            return parsed;
        }
        addRegions(regions,modelRegions,w,h);
        ScheduleBlockReread.Result read=ScheduleBlockReread.runRegions(scanner,bitmap,Collections.emptyList(),regions);
        List<ScheduleGridInterpreter.Line> lines=new ArrayList<>(headers);
        // Only isolated crop lines carry text that can become a course.
        final List<ScheduleGridInterpreter.Line> fixedHeaders=headers;
        for(ScheduleGridInterpreter.Line local:read.lines){
            // A whole-image scan is allowed for axes only. If a fully read
            // clock reference already occupies this position, don't create
            // a competing second period from a noisy crop.
            if(axis(local.text)&&fixedHeaders.stream().anyMatch(g->
                axis(g.text)&&Math.abs(g.x()-local.x())<=Math.max(7,w/70)&&
                Math.abs(g.y()-local.y())<=Math.max(5,h/95)&&
                (weekday(g.text)>0&&weekday(local.text)>0||
                    ScheduleParser.TIME.matcher(g.text).find()&&ScheduleParser.TIME.matcher(local.text).find())))continue;
            lines.add(local);
        }
        lines=coherentAxes(lines,w,h);
        List<ScheduleGridInterpreter.Tile> verified=new ArrayList<>();
        for(Rect r:regions)verified.add(new ScheduleGridInterpreter.Tile(r.left,r.top,r.right,r.bottom));
        ScheduleParser.Result result=ScheduleOcr.parseStrictGeometry(lines,verified,w,h,ScheduleHorizontalRules.find(bitmap));
        recoveredClock.appendCounts(read);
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
