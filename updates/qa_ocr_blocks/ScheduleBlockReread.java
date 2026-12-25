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
        for(ScheduleGridInterpreter.Tile tile:tiles){
            Rect bounds=new Rect(Math.max(0,tile.left+2),Math.max(0,tile.top+2),
                    Math.min(w,tile.right-2),Math.min(h,tile.bottom-2));
            if(bounds.width()<15||bounds.height()<10||
               bounds.width()>w*.85||bounds.height()>h*.85)continue;
            // Nested or materially overlapping detections do not have unique ownership.
            boolean unique=true;
            for(ScheduleGridInterpreter.Tile other:tiles)if(other!=tile){
                Rect r=new Rect(other.left,other.top,other.right,other.bottom);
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
    private static int length(List<ScheduleGridInterpreter.Line> lines){
        int n=0;for(ScheduleGridInterpreter.Line l:lines)n+=l.text.replaceAll("\\s+","").length();return n;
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
