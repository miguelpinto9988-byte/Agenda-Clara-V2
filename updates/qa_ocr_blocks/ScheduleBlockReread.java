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
        int read;
        boolean incomplete;
        Result(List<ScheduleGridInterpreter.Line> in){lines=new ArrayList<>(in);}
    }
    static Result run(TextRecognizer scanner,Bitmap image,List<ScheduleGridInterpreter.Line> base,
                      List<ScheduleGridInterpreter.Tile> tiles)throws InterruptedException{
        Result out=new Result(base);
        int w=image.getWidth(),h=image.getHeight();
        long deadline=SystemClock.elapsedRealtime()+45000;
        List<Rect> regions=new ArrayList<>();
        for(ScheduleGridInterpreter.Tile tile:tiles)regions.add(new Rect(tile.left,tile.top,tile.right,tile.bottom));
        // Independent physical rails: also handle colorless ruled timetables.
        for(Rect rule:ruledRects(image)){
            boolean overlaps=false;
            for(Rect existing:regions){
                Rect common=new Rect(existing);
                if(common.intersect(rule)&&common.width()*common.height()>Math.min(
                    existing.width()*existing.height(),rule.width()*rule.height())*.12){overlaps=true;break;}
            }
            if(!overlaps)regions.add(rule);
        }
        for(Rect tile:regions){
            Rect bounds=new Rect(Math.max(0,tile.left+2),Math.max(0,tile.top+2),
                    Math.min(w,tile.right-2),Math.min(h,tile.bottom-2));
            if(bounds.width()<15||bounds.height()<10||
               bounds.width()>w*.85||bounds.height()>h*.85)continue;
            // Nested or materially overlapping detections do not have unique ownership.
            boolean unique=true;
            for(Rect other:regions)if(other!=tile){
                Rect r=new Rect(other);
                if(r.intersect(bounds)&&r.width()*r.height()>bounds.width()*bounds.height()*.12){
                    unique=false;break;
                }
            }
            if(!unique)continue;
            long remaining=deadline-SystemClock.elapsedRealtime();
            if(remaining<=0||out.read>=120){out.incomplete=true;break;}
            float scale=Math.min(3.5f,Math.min(1200f/bounds.width(),600f/bounds.height()));
            int dw=Math.max(1,Math.round(bounds.width()*scale)),dh=Math.max(1,Math.round(bounds.height()*scale));
            Bitmap crop=Bitmap.createBitmap(dw+24,dh+24,Bitmap.Config.ARGB_8888);
            Task<Text> task=null;
            try{
                Canvas c=new Canvas(crop);c.drawColor(Color.WHITE);
                c.drawBitmap(image,bounds,new Rect(12,12,dw+12,dh+12),new Paint(Paint.FILTER_BITMAP_FLAG));
                task=scanner.process(InputImage.fromBitmap(crop,0));
                Text text=Tasks.await(task,Math.min(3500,remaining),TimeUnit.MILLISECONDS);
                List<ScheduleGridInterpreter.Line> reread=new ArrayList<>();
                for(ScheduleGridInterpreter.Line l:ScheduleOcr.geometry(text)){
                    if(l.left<12||l.top<12||l.right>dw+12||l.bottom>dh+12)continue;
                    reread.add(new ScheduleGridInterpreter.Line(l.text,
                        bounds.left+Math.round((l.left-12)/scale),bounds.top+Math.round((l.top-12)/scale),
                        bounds.left+Math.round((l.right-12)/scale),bounds.top+Math.round((l.bottom-12)/scale)));
                }
                out.read++;
                if(reread.isEmpty())continue;
                // Do not discard a globally recognized classroom, time, or course line
                // merely because the crop missed it. Only use a crop when its content
                // is at least as complete by non-whitespace symbol count.
                List<ScheduleGridInterpreter.Line> inside=new ArrayList<>();
                for(ScheduleGridInterpreter.Line l:base)if(l.left>=tile.left&&l.right<=tile.right
                    &&l.top>=tile.top&&l.bottom<=tile.bottom)inside.add(l);
                int before=length(inside),after=length(reread);
                if(after<before)continue;
                out.lines.removeAll(inside);out.lines.addAll(reread);
            }catch(InterruptedException e){throw e;}
            catch(Exception e){out.incomplete=true;}
            finally{
                if(task!=null&&!task.isComplete())task.addOnCompleteListener(Runnable::run,done->crop.recycle());
                else crop.recycle();
            }
        }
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
