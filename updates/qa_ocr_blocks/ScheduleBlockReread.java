package pe.agendaclara.app;

import android.graphics.*;
import android.os.SystemClock;
import com.google.android.gms.tasks.Task;
import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognizer;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** Read each detected, isolated class rectangle on its own. Map text back to
 * full-photo coordinates; surrounding day/time headers stay available to the global parser. */
final class ScheduleBlockReread {
    interface Progress {void update(int processed,int total,int pending);}
    private static final ThreadLocal<Progress> progress=new ThreadLocal<>();
    static void setProgress(Progress listener){progress.set(listener);}
    static void clearProgress(){progress.remove();}
    private static void notifyProgress(int processed,int total,int pending){
        Progress p=progress.get();if(p!=null)p.update(processed,total,pending);
    }
    static final class Result {
        final List<ScheduleGridInterpreter.Line> lines;
        final List<String> pending=new ArrayList<>();
        final List<List<String>> pendingEvidence=new ArrayList<>();
        int read,planned,requests;
        Result(List<ScheduleGridInterpreter.Line> in){lines=new ArrayList<>(in);}
    }
    static Result run(TextRecognizer scanner,Bitmap image,List<ScheduleGridInterpreter.Line> base,
                      List<ScheduleGridInterpreter.Tile> tiles)throws InterruptedException{
        List<Rect> regions=new ArrayList<>();
        for(ScheduleGridInterpreter.Tile tile:tiles){
            Rect r=new Rect(tile.left,tile.top,tile.right,tile.bottom);
            if(!regions.contains(r))regions.add(r);
        }
        for(Rect rule:ruledRects(image)){
            boolean overlaps=false;
            for(Rect existing:regions){
                Rect common=new Rect(existing);
                if(common.intersect(rule)&&common.width()*common.height()>Math.min(
                    existing.width()*existing.height(),rule.width()*rule.height())*.12){overlaps=true;break;}
            }
            if(!overlaps)regions.add(rule);
        }
        return runRegions(scanner,image,base,regions);
    }
    /** Every eligible rectangle gets a separate ML Kit request. No elapsed
     * photo budget and no fixed number of cells. The caller runs off the UI
     * thread and can interrupt on cancellation. */
    static Result runRegions(TextRecognizer scanner,Bitmap image,List<ScheduleGridInterpreter.Line> base,
                             List<Rect> regions)throws InterruptedException{
        Result out=new Result(base);int w=image.getWidth(),h=image.getHeight();
        List<Rect> plans=new ArrayList<>();
        for(Rect tile:regions){
            Rect bounds=new Rect(Math.max(0,tile.left+2),Math.max(0,tile.top+2),
                    Math.min(w,tile.right-2),Math.min(h,tile.bottom-2));
            if(bounds.width()<15||bounds.height()<10||
               bounds.width()>w*.85||bounds.height()>h*.85)continue;
            if(!plans.contains(tile))plans.add(tile);
        }
        out.planned=plans.size();int processed=0;
        notifyProgress(0,out.planned,0);
        for(Rect tile:plans){
            if(Thread.currentThread().isInterrupted())throw new InterruptedException("photo cancelled");
            Rect bounds=new Rect(Math.max(0,tile.left+2),Math.max(0,tile.top+2),Math.min(w,tile.right-2),Math.min(h,tile.bottom-2));
            boolean unique=true;
            for(Rect other:plans)if(other!=tile){
                Rect r=new Rect(other);
                if(r.intersect(bounds)&&r.width()*r.height()>bounds.width()*bounds.height()*.12){unique=false;break;}
            }
            float scale=Math.min(3.5f,Math.min(1200f/bounds.width(),600f/bounds.height()));
            int dw=Math.max(1,Math.round(bounds.width()*scale)),dh=Math.max(1,Math.round(bounds.height()*scale));
            List<ScheduleGridInterpreter.Line> inside=new ArrayList<>();
            for(ScheduleGridInterpreter.Line l:base)if(l.left>=tile.left&&l.right<=tile.right
                    &&l.top>=tile.top&&l.bottom<=tile.bottom)inside.add(l);
            Bitmap crop=Bitmap.createBitmap(dw+24,dh+24,Bitmap.Config.ARGB_8888);
            Task<Text> task=null;
            try{
                Canvas c=new Canvas(crop);c.drawColor(Color.WHITE);
                c.drawBitmap(image,bounds,new Rect(12,12,dw+12,dh+12),new Paint(Paint.FILTER_BITMAP_FLAG));
                task=scanner.process(InputImage.fromBitmap(crop,0));out.requests++;
                // No per-photo cap. Only an individual stalled recognizer
                // request times out and becomes a pending correction.
                Text text=Tasks.await(task,20,TimeUnit.SECONDS);
                List<ScheduleGridInterpreter.Line> reread=new ArrayList<>();
                for(ScheduleGridInterpreter.Line l:ScheduleOcr.geometry(text)){
                    if(l.left<12||l.top<12||l.right>dw+12||l.bottom>dh+12)continue;
                    reread.add(new ScheduleGridInterpreter.Line(l.text,
                        bounds.left+Math.round((l.left-12)/scale),bounds.top+Math.round((l.top-12)/scale),
                        bounds.left+Math.round((l.right-12)/scale),bounds.top+Math.round((l.bottom-12)/scale)));
                }
                out.read++;
                if(!unique){
                    pending(out,inside,location(tile,w,h)+" · contornos superpuestos; confirma en la foto.");
                    continue;
                }
                int before=length(inside),after=length(reread);
                if(reread.isEmpty()&&inside.isEmpty())continue;
                if(after<before){
                    pending(out,inside,location(tile,w,h)+" · la relectura fue parcial; confirma el contenido.");
                    continue;
                }
                out.lines.removeAll(inside);out.lines.addAll(reread);
            }catch(InterruptedException e){throw e;}
            catch(Exception e){pending(out,inside,location(tile,w,h)+" · no se pudo releer; corrige manualmente.");}
            finally{
                if(task!=null&&!task.isComplete())task.addOnCompleteListener(Runnable::run,done->crop.recycle());
                else crop.recycle();
                processed++;notifyProgress(processed,out.planned,out.pending.size());
            }
        }
        return out;
    }
    private static void pending(Result out,List<ScheduleGridInterpreter.Line> inside,String message){
        out.pending.add(message);
        List<String> texts=new ArrayList<>();
        for(ScheduleGridInterpreter.Line line:inside)if(line.text.matches(".*[\\p{L}].*"))texts.add(line.text);
        if(!texts.isEmpty())texts.add(String.join(" ",texts));
        out.pendingEvidence.add(texts);
    }
    private static String location(Rect r,int w,int h){
        return "Recuadro @ "+Math.round(100f*r.centerX()/w)+"% horizontal, "+Math.round(100f*r.centerY()/h)+"% vertical";
    }
    /** TATR row/column intersections are accepted only when model boxes
     * agree on a cell containing a course already evidenced by global OCR.
     * Empty cells, arbitrary subdivisions and title/header crops are not invented. */
    static List<Rect> modelRegions(List<Rect> rows,List<Rect> cols,List<ScheduleGridInterpreter.Line> lines,
                                   ScheduleParser.Result global,int w,int h){
        List<String> names=new ArrayList<>();
        for(ScheduleEntry e:global.candidates)names.add(e.course);
        for(ScheduleTableCells.Panel p:global.photoPanels)for(ScheduleEntry e:p.result.candidates)names.add(e.course);
        if(rows.size()<2||cols.size()<2||names.isEmpty())return Collections.emptyList();
        List<Rect> out=new ArrayList<>();
        for(Rect row:rows)for(Rect col:cols){
            Rect cell=new Rect(row);
            if(!cell.intersect(col)||cell.width()<15||cell.height()<10||cell.width()>w*.85||cell.height()>h*.85)continue;
            List<ScheduleGridInterpreter.Line> inside=new ArrayList<>();
            for(ScheduleGridInterpreter.Line l:lines)
                if(l.left>=cell.left-2&&l.right<=cell.right+2&&l.top>=cell.top-2&&l.bottom<=cell.bottom+2)
                    inside.add(l);
            if(inside.isEmpty())continue;
            inside.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::y).thenComparingInt(ScheduleGridInterpreter.Line::x));
            List<String> observed=new ArrayList<>();
            for(ScheduleGridInterpreter.Line l:inside)if(l.text.matches(".*[\\p{L}].*"))observed.add(l.text);
            if(observed.isEmpty())continue;
            observed.add(String.join(" ",observed));boolean courseEvidence=false;
            for(String value:observed)for(String name:names){
                if(value.length()<3||name.length()<3)continue;
                ScheduleCourseRecognition.Relation rel=ScheduleCourseRecognition.compare(value,name);
                if(rel==ScheduleCourseRecognition.Relation.EXACT||
                        (rel==ScheduleCourseRecognition.Relation.TRUNCATED&&value.length()>=8)){courseEvidence=true;break;}
            }
            if(courseEvidence&&!out.contains(cell))out.add(cell);
        }
        return out;
    }
    static void record(ScheduleParser.Result normal,Result block){
        normal.individualRectsPlanned=block.planned;
        normal.individualRectsRead=block.read;
        normal.individualRectRequests=block.requests;
        normal.individualRectPending.clear();normal.individualRectPending.addAll(block.pending);
        normal.individualRectEvidence.clear();normal.individualRectEvidence.addAll(block.pendingEvidence);
    }
    static void transfer(ScheduleParser.Result from,ScheduleParser.Result to){
        if(from==to)return;
        to.individualRectsPlanned=from.individualRectsPlanned;
        to.individualRectsRead=from.individualRectsRead;
        to.individualRectRequests=from.individualRectRequests;
        to.individualRectPending.clear();to.individualRectPending.addAll(from.individualRectPending);
        to.individualRectEvidence.clear();to.individualRectEvidence.addAll(from.individualRectEvidence);
    }
    static void finishReview(ScheduleParser.Result result){
        if(result.individualRectsPlanned>0)
            result.uncertain.add("Se leyeron "+result.individualRectsRead+" de "+result.individualRectsPlanned+
                " recuadros individualmente y se contrastaron con la foto completa.");
        boolean pending=!result.individualRectPending.isEmpty()||
            result.individualRectsRead<result.individualRectsPlanned||result.individualRectsPlanned==0;
        if(!pending)return;
        List<ScheduleParser.Result> panels=new ArrayList<>();panels.add(result);
        for(ScheduleTableCells.Panel p:result.photoPanels)panels.add(p.result);
        boolean all=result.individualRectsPlanned==0||result.individualRectEvidence.size()!=result.individualRectPending.size();
        Set<ScheduleEntry> affected=new HashSet<>();
        for(List<String> evidence:result.individualRectEvidence){
            boolean match=false;
            for(ScheduleParser.Result panel:panels)for(ScheduleEntry e:panel.candidates)for(String value:evidence){
                ScheduleCourseRecognition.Relation rel=ScheduleCourseRecognition.compare(value,e.course);
                if(rel==ScheduleCourseRecognition.Relation.EXACT||rel==ScheduleCourseRecognition.Relation.TRUNCATED||
                        rel==ScheduleCourseRecognition.Relation.OCR_VARIANT){
                    affected.add(e);match=true;break;
                }
            }
            if(!match)all=true;
        }
        String notice=result.individualRectsPlanned==0?
            "No se encontraron recuadros de clase delimitables. Revisa manualmente todas las propuestas.":
            "Hay "+result.individualRectPending.size()+" recuadros pendientes de confirmación. "+
                (all?"Revisa todas las propuestas manualmente.":"Las propuestas afectadas requieren confirmación manual.");
        for(ScheduleParser.Result panel:panels){
            panel.uncertain.add(notice);panel.uncertain.addAll(result.individualRectPending);
            for(ScheduleEntry e:panel.candidates)if(all||affected.contains(e))
                panel.reviewOnlyKeys.add(ScheduleOcrFusion.key(e));
        }
    }
    // Infer rectangles only where four actual ruled edges exist. A merged
    // cell needs the complete outer rectangle; missing internal rules are
    // not synthesized. Explicit merged-subject reader and TATR remain active.
    static List<Rect> ruledRects(Bitmap bitmap){
        int w=bitmap.getWidth(),h=bitmap.getHeight();
        if(w<100||h<100||((long)w*h)>6000000)return Collections.emptyList();
        int[] ink=new int[w*h];bitmap.getPixels(ink,0,w,0,0,w,h);
        for(int i=0;i<ink.length;i++){
            int p=ink[i];ink[i]=(Color.red(p)*54+Color.green(p)*183+Color.blue(p)*19)>>8;
        }
        List<Integer> xs=rails(ink,w,h,false),ys=rails(ink,w,h,true);
        if(xs.size()<3||ys.size()<3)return Collections.emptyList();
        List<Rect> out=new ArrayList<>();
        for(int j=1;j<ys.size();j++)for(int i=1;i<xs.size();i++){
            Rect r=new Rect(xs.get(i-1),ys.get(j-1),xs.get(i),ys.get(j));
            if(r.width()<18||r.height()<12)continue;
            if(edge(ink,w,h,r.left,r.top,r.right,true)<.75||
               edge(ink,w,h,r.left,r.bottom,r.right,true)<.75||
               edge(ink,w,h,r.top,r.left,r.bottom,false)<.75||
               edge(ink,w,h,r.top,r.right,r.bottom,false)<.75)continue;
            out.add(r);
        }
        return out;
    }
    static List<Integer> rails(int[] ink,int w,int h,boolean horizontal){
        ArrayList<Integer> out=new ArrayList<>();int extent=horizontal?h:w, span=horizontal?w:h,begin=-1;
        for(int pos=0;pos<=extent;pos++){
            double support=pos==extent?0:edge(ink,w,h,0,pos,span-1,horizontal);
            if(support>=.60){if(begin<0)begin=pos;continue;}
            if(begin>=0){if(pos-begin<=7)out.add((begin+pos-1)/2);begin=-1;}
        }
        return out;
    }
    private static double edge(int[] ink,int w,int h,int start,int position,int end,boolean horizontal){
        int hit=0,n=0;
        for(int k=start;k<=end;k++){
            boolean dark=false;
            for(int delta=-1;delta<=1;delta++){
                int x=horizontal?k:position+delta,y=horizontal?position+delta:k;
                if(x>=0&&x<w&&y>=0&&y<h&&ink[y*w+x]<155)dark=true;
            }
            if(dark)hit++;n++;
        }
        return hit/(double)Math.max(1,n);
    }
    private static int length(List<ScheduleGridInterpreter.Line> lines){
        int n=0;for(ScheduleGridInterpreter.Line l:lines)n+=l.text.replaceAll("\\s+","").length();return n;
    }
    /** Global mutually unique suggestions. No course is renamed here.
     * Shared-start suggestions require a complete-word prefix, and never
     * permit different explicit levels. User must explicitly confirm. */
    static List<int[]> proposeNames(List<String> names){
        int n=names.size();int[] preferred=new int[n];Arrays.fill(preferred,-1);
        for(int i=0;i<n;i++){
            int count=0;
            for(int j=0;j<n;j++)if(i!=j){
                ScheduleCourseRecognition.Relation rel=ScheduleCourseRecognition.compare(names.get(i),names.get(j));
                String a=ScheduleParser.fold(names.get(i)).trim().replaceAll("\\s+"," ");
                String b=ScheduleParser.fold(names.get(j)).trim().replaceAll("\\s+"," ");
                boolean prefix=Math.min(a.length(),b.length())>=6&&(a.startsWith(b+" ")||b.startsWith(a+" "));
                if(rel==ScheduleCourseRecognition.Relation.TRUNCATED||
                   rel==ScheduleCourseRecognition.Relation.OCR_VARIANT||
                   (rel==ScheduleCourseRecognition.Relation.SHARED_START&&prefix)){
                    preferred[i]=j;count++;
                }
            }
            if(count!=1)preferred[i]=-1;
        }
        ArrayList<int[]> pairs=new ArrayList<>();
        for(int i=0;i<n;i++)if(preferred[i]>i&&preferred[preferred[i]]==i)pairs.add(new int[]{i,preferred[i]});
        return pairs;
    }
    /** Keep the baseline layout and all its sessions. Block-derived proposals
     * are only added when a time slot doesn't conflict, or a verified longer
     * course title corresponds to the identical day/time. Never silently accept. */
    static ScheduleParser.Result compare(ScheduleParser.Result normal,ScheduleParser.Result blocks){
        if(!normal.photoPanels.isEmpty()||!blocks.photoPanels.isEmpty())return normal;
        for(ScheduleEntry item:blocks.candidates){
            ScheduleEntry match=null;boolean overlap=false;
            for(ScheduleEntry old:normal.candidates)if(old.day==item.day&&old.start<item.end&&item.start<old.end){
                overlap=true;
                if(old.start==item.start&&old.end==item.end){
                    if(match!=null){match=null;break;}
                    match=old;
                }
            }
            if(match!=null){
                if(ScheduleCourseRecognition.compare(match.course,item.course)==ScheduleCourseRecognition.Relation.TRUNCATED
                    &&ScheduleCourseRecognition.preferred(match.course,item.course).equals(item.course)){
                    normal.reviewOnlyKeys.remove(ScheduleOcrFusion.key(match));
                    match.course=item.course;
                    normal.reviewOnlyKeys.add(ScheduleOcrFusion.key(match));
                }
            }else if(!overlap){
                normal.candidates.add(item);normal.reviewOnlyKeys.add(ScheduleOcrFusion.key(item));
            }
        }
        return normal;
    }
}
