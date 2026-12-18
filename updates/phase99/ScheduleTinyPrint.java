package pe.agendaclara.app;

import android.graphics.Bitmap;
import android.graphics.Rect;
import com.google.android.gms.tasks.Task;
import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognizer;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** Very wide, short tables benefit from reading overlapping enlarged strips.
 * Strip centers own their text; all resulting classes still require review. */
final class ScheduleTinyPrint {
    private ScheduleTinyPrint(){}
    static List<ScheduleGridInterpreter.Line> wide(TextRecognizer scanner,Bitmap image,
            List<ScheduleGridInterpreter.Line> original) throws InterruptedException {
        final int width=image.getWidth(),height=image.getHeight();
        if(width<950||height>680||width<3.55*height)return Collections.emptyList();
        int count=3;
        long deadline=android.os.SystemClock.elapsedRealtime()+7400;
        List<ScheduleGridInterpreter.Line> lines=new ArrayList<>();
        for(int i=0;i<count;i++){
            int ownLeft=i*width/count,ownRight=(i+1)*width/count,overlap=width/12;
            int left=Math.max(0,ownLeft-overlap),right=Math.min(width,ownRight+overlap);
            Bitmap crop=Bitmap.createBitmap(image,left,0,right-left,height),large=crop;
            Task<Text> job=null;
            try{
                int outW=Math.min(1340,Math.round(crop.getWidth()*1.75f)),outH=Math.round(height*outW/(float)crop.getWidth());
                large=Bitmap.createScaledBitmap(crop,outW,outH,true);
                long leftMs=deadline-android.os.SystemClock.elapsedRealtime();
                if(leftMs<250)return Collections.emptyList();
                job=scanner.process(InputImage.fromBitmap(large,0));
                Text result=Tasks.await(job,Math.min(leftMs,2600),TimeUnit.MILLISECONDS);
                for(ScheduleGridInterpreter.Line v:ScheduleOcr.geometry(result)){
                    Rect box=new Rect(left+Math.round(v.left*(right-left)/(float)outW),Math.round(v.top*height/(float)outH),
                        left+Math.round(v.right*(right-left)/(float)outW),Math.round(v.bottom*height/(float)outH));
                    if(box.centerX()>=ownLeft&&box.centerX()<ownRight)
                        lines.add(new ScheduleGridInterpreter.Line(v.text,box.left,box.top,box.right,box.bottom));
                }
            }catch(InterruptedException stop){throw stop;}
            catch(Exception incomplete){return Collections.emptyList();}
            finally{
                final Bitmap b=large;
                Runnable recycle=()->{if(b!=crop)b.recycle();if(crop!=image)crop.recycle();};
                if(job!=null&&!job.isComplete())job.addOnCompleteListener(Runnable::run,finished->recycle.run());
                else recycle.run();
            }
        }
        if(lines.size()<original.size()*.68)return Collections.emptyList();
        return lines;
    }
}
