package pe.agendaclara.app;

import android.graphics.Bitmap;
import android.graphics.Color;
import java.util.*;

/** Detects long ruled row separators rather than deriving row boundaries from
 * the nearest text line (which is unsafe when a subject wraps). */
final class ScheduleHorizontalRules {
    private ScheduleHorizontalRules(){}
    static List<Integer> find(Bitmap photo){
        int iw=photo.getWidth(),ih=photo.getHeight();
        if(iw<550||iw<2.2*ih)return Collections.emptyList();
        int width=Math.min(760,iw);
        Bitmap small=Bitmap.createScaledBitmap(photo,width,ih,true);
        try{
            int[] row=new int[width];
            int start=Math.max(1,width/18),end=width-start;
            ArrayList<Integer> edges=new ArrayList<>();
            int runTop=-1,runBottom=-1;
            for(int y=1;y<ih-1;y++){
                small.getPixels(row,0,width,0,y,width,1);
                int dark=0,longest=0,connected=0,lightRun=0;
                for(int x=start;x<end;x++){
                    int k=row[x];
                    if(Color.red(k)*54+Color.green(k)*183+Color.blue(k)*19<126*256){
                        dark++;connected+=1+lightRun;lightRun=0;
                        longest=Math.max(longest,connected);
                    }else if(++lightRun>2){connected=0;lightRun=0;}
                }
                boolean rule=dark>(end-start)*.62&&longest>(end-start)*.36;
                if(rule){
                    if(runTop<0)runTop=y;
                    runBottom=y;
                }else if(runTop>=0){
                    if(runBottom-runTop<=Math.max(5,ih/85))edges.add((runBottom+runTop)/2);
                    runTop=runBottom=-1;
                }
            }
            if(edges.size()<5||edges.size()>50)return Collections.emptyList();
            return edges;
        }finally{if(small!=photo)small.recycle();}
    }
    static int[] bounds(List<Integer> edges,int y,int minGap,int maxGap){
        for(int i=1;i<edges.size();i++){
            int a=edges.get(i-1),b=edges.get(i);
            if(a<y&&y<b&&b-a>=minGap&&b-a<=maxGap)return new int[]{a,b};
        }
        return null;
    }
}
