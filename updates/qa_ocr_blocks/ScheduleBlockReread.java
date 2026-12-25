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
    static final class Result {
        final List<ScheduleGridInterpreter.Line> lines;
        int read,planned,requests,fallbacks;
        boolean incomplete;
        Result(List<ScheduleGridInterpreter.Line> in){lines=new ArrayList<>(in);}
    }
    /** Per-crop plan. A task always contains exactly one rectangle; no atlas. */
    private static final class Plan {
        final Rect tile,bounds;
        final List<ScheduleGridInterpreter.Line> inside=new ArrayList<>();
        final float original,adaptive;
        Plan(Rect tile,Rect bounds,List<ScheduleGridInterpreter.Line> base){
            this.tile=tile;this.bounds=bounds;
            original=Math.min(3.5f,Math.min(1200f/bounds.width(),600f/bounds.height()));
            float size=1f;
            for(ScheduleGridInterpreter.Line l:base)
                if(l.left>=tile.left&&l.right<=tile.right&&l.top>=tile.top&&l.bottom<=tile.bottom){
                    inside.add(l);
                    int chars=Math.max(1,l.text.codePointCount(0,l.text.length()));
                    float height=Math.max(1,l.bottom-l.top),width=Math.max(1,l.right-l.left)/(float)chars;
                    // ML Kit advises ~16 px per character. Keep a margin for
                    // line-height/average-width estimates and never reduce original pixels.
                    size=Math.max(size,Math.max(30f/height,20f/width));
                }
            // Unknown text has no measured character size: retain previous scale.
            adaptive=inside.isEmpty()?original:Math.min(original,Math.max(1f,size));
        }
    }
    private static final class Job {
        final Plan plan;final Bitmap crop;final Task<Text> task;
        final float scale;final int width,height;
        Job(Plan p,Bitmap c,Task<Text> t,float s,int w,int h){plan=p;crop=c;task=t;scale=s;width=w;height=h;}
        void release(){
            if(task!=null&&!task.isComplete())task.addOnCompleteListener(Runnable::run,done->crop.recycle());
            else crop.recycle();
        }
    }
    private static Job start(TextRecognizer scanner,Bitmap image,Plan p,float scale,Result out){
        int dw=Math.max(1,Math.round(p.bounds.width()*scale)),dh=Math.max(1,Math.round(p.bounds.height()*scale));
        Bitmap crop=Bitmap.createBitmap(dw+24,dh+24,Bitmap.Config.ARGB_8888);
        try{
            Canvas c=new Canvas(crop);c.drawColor(Color.WHITE);
            c.drawBitmap(image,p.bounds,new Rect(12,12,dw+12,dh+12),new Paint(Paint.FILTER_BITMAP_FLAG));
            Task<Text> task=scanner.process(InputImage.fromBitmap(crop,0));
            out.requests++;
            return new Job(p,crop,task,scale,dw,dh);
        }catch(RuntimeException e){crop.recycle();throw e;}
    }
    private static List<ScheduleGridInterpreter.Line> read(Job job,long deadline)throws Exception{
        long remaining=deadline-SystemClock.elapsedRealtime();
        if(!job.task.isComplete()&&remaining<=0)throw new java.util.concurrent.TimeoutException("OCR budget");
        Text text=Tasks.await(job.task,Math.max(1,Math.min(4500,remaining)),TimeUnit.MILLISECONDS);
        List<ScheduleGridInterpreter.Line> out=new ArrayList<>();
        Rect bounds=job.plan.bounds;
        for(ScheduleGridInterpreter.Line l:ScheduleOcr.geometry(text)){
            if(l.left<12||l.top<12||l.right>job.width+12||l.bottom>job.height+12)continue;
            out.add(new ScheduleGridInterpreter.Line(l.text,
                bounds.left+Math.round((l.left-12)/job.scale),bounds.top+Math.round((l.top-12)/job.scale),
                bounds.left+Math.round((l.right-12)/job.scale),bounds.top+Math.round((l.bottom-12)/job.scale)));
        }
        return out;
    }
    static Result run(TextRecognizer scanner,Bitmap image,List<ScheduleGridInterpreter.Line> base,
                      List<ScheduleGridInterpreter.Tile> tiles)throws InterruptedException{
        Result out=new Result(base);
        int w=image.getWidth(),h=image.getHeight();
        long deadline=SystemClock.elapsedRealtime()+45000;
        List<Rect> regions=new ArrayList<>();
        for(ScheduleGridInterpreter.Tile tile:tiles)regions.add(new Rect(tile.left,tile.top,tile.right,tile.bottom));
        for(Rect rule:ruledRects(image)){
            boolean overlaps=false;
            for(Rect existing:regions){
                Rect common=new Rect(existing);
                if(common.intersect(rule)&&common.width()*common.height()>Math.min(
                    existing.width()*existing.height(),rule.width()*rule.height())*.12){overlaps=true;break;}
            }
            if(!overlaps)regions.add(rule);
        }
        List<Plan> plans=new ArrayList<>();
        for(Rect tile:regions){
            Rect bounds=new Rect(Math.max(0,tile.left+2),Math.max(0,tile.top+2),
                    Math.min(w,tile.right-2),Math.min(h,tile.bottom-2));
            if(bounds.width()<15||bounds.height()<10||
               bounds.width()>w*.85||bounds.height()>h*.85)continue;
            boolean unique=true;
            for(Rect other:regions)if(other!=tile){
                Rect r=new Rect(other);
                if(r.intersect(bounds)&&r.width()*r.height()>bounds.width()*bounds.height()*.12){
                    unique=false;break;
                }
            }
            if(unique)plans.add(new Plan(tile,bounds,base));
        }
        out.planned=plans.size();
        final int queue=3;
        for(int off=0;off<plans.size();off+=queue){
            if(SystemClock.elapsedRealtime()>=deadline){out.incomplete=true;break;}
            List<Job> jobs=new ArrayList<>();
            // ML Kit calls are asynchronous. Submit only a small bounded queue
            // from this worker thread, reusing the existing single recognizer.
            // Each request sees one bitmap only. Await in deterministic order.
            try{
                for(int i=off;i<Math.min(off+queue,plans.size());i++){
                    Plan p=plans.get(i);
                    if(SystemClock.elapsedRealtime()>=deadline){out.incomplete=true;break;}
                    try{jobs.add(start(scanner,image,p,p.adaptive,out));}
                    catch(RuntimeException error){out.incomplete=true;}
                }
                for(Job j:jobs){
                    try{
                        Plan p=j.plan;
                        List<ScheduleGridInterpreter.Line> detected=read(j,deadline);
                        int before=length(p.inside);
                        // A reduced crop that misses any known content must
                        // be reread independently at the previous full scale.
                        if(p.adaptive<p.original-.05f&&(length(detected)<before||
                                detected.size()<p.inside.size())){
                            if(SystemClock.elapsedRealtime()>=deadline){out.incomplete=true;continue;}
                            out.fallbacks++;
                            Job retry=start(scanner,image,p,p.original,out);
                            try{detected=read(retry,deadline);}finally{retry.release();}
                        }
                        out.read++;
                        if(detected.isEmpty()||length(detected)<before)continue;
                        out.lines.removeAll(p.inside);out.lines.addAll(detected);
                    }catch(InterruptedException stop){throw stop;}
                    catch(Exception error){out.incomplete=true;}
                }
            }finally{
                for(Job j:jobs)j.release();
            }
        }
        if(out.read<out.planned)out.incomplete=true;
        return out;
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
        if(xs.size()<3||ys.size()<3||xs.size()>28||ys.size()>42)return Collections.emptyList();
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
