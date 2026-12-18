package pe.agendaclara.app;

import android.graphics.*;
import com.google.android.gms.tasks.Task;
import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognizer;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;

/** Looks at the pixels in an empty clock cell; it never derives a missing
 * start from the previous end, because the schedule may have a break. */
final class ScheduleAxisReread {
    private static final Pattern CLOCK=Pattern.compile("^(?:[01]?\\d|2[0-3])[:.][0-5]\\d$");
    private static final int ROW=66, WIDTH=190;
    private ScheduleAxisReread(){}
    private static final class Hole {
        final int x,y,halfWidth,halfHeight;
        final boolean start;
        final String other;
        Hole(int x,int y,int hw,int hh,boolean start,String other){this.x=x;this.y=y;halfWidth=hw;halfHeight=hh;this.start=start;this.other=other;}
    }
    static List<ScheduleGridInterpreter.Line> recover(TextRecognizer scanner,Bitmap image,
            List<ScheduleGridInterpreter.Line> lines) throws InterruptedException {
        int w=image.getWidth(),h=image.getHeight();
        if(!ScheduleSplitClock.merge(lines,w,h).reconstructed)return lines;
        ArrayList<ScheduleGridInterpreter.Line> clocks=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:lines)if(l.x()<w*.29&&CLOCK.matcher(l.text).matches())clocks.add(l);
        clocks.sort(Comparator.comparingInt(ScheduleGridInterpreter.Line::x));
        List<List<ScheduleGridInterpreter.Line>> groups=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:clocks){
            if(groups.isEmpty()||l.x()-groups.get(groups.size()-1).get(0).x()>w*.018)groups.add(new ArrayList<>());
            groups.get(groups.size()-1).add(l);
        }
        groups.removeIf(g->g.size()<4);
        if(groups.size()!=2)return lines;
        ArrayList<Hole> holes=new ArrayList<>();
        int tolerance=Math.max(6,h/110);
        for(int side=0;side<2;side++){
            List<ScheduleGridInterpreter.Line> absent=groups.get(side),present=groups.get(1-side);
            int x=(int)Math.round(absent.stream().mapToInt(ScheduleGridInterpreter.Line::x).average().orElse(0));
            int hw=Math.max(13,(int)Math.round(absent.stream().mapToInt(l->l.right-l.left).average().orElse(28)*.81));
            int hh=Math.max(9,(int)Math.round(absent.stream().mapToInt(l->l.bottom-l.top).average().orElse(18)*.82));
            for(ScheduleGridInterpreter.Line l:present){
                if(holes.size()>=4)break;
                if(absent.stream().anyMatch(a->Math.abs(a.y()-l.y())<=tolerance))continue;
                holes.add(new Hole(x,l.y(),hw,hh,side==0,l.text));
            }
        }
        if(holes.isEmpty())return lines;
        Bitmap sheet=Bitmap.createBitmap(WIDTH,2*holes.size()*ROW,Bitmap.Config.ARGB_8888);
        Task<Text> task=null;
        try{
            Canvas canvas=new Canvas(sheet);canvas.drawColor(Color.WHITE);
            Paint paint=new Paint(Paint.FILTER_BITMAP_FLAG);
            for(int i=0;i<holes.size();i++){
                Hole p=holes.get(i);
                for(int j=0;j<2;j++){
                    int dx=p.halfWidth+j*4,dy=p.halfHeight+j*2;
                    Rect src=new Rect(Math.max(0,p.x-dx),Math.max(0,p.y-dy),Math.min(w,p.x+dx),Math.min(h,p.y+dy));
                    if(src.width()<2||src.height()<2)continue;
                    int targetH=j==0?45:54;
                    int targetW=Math.min(WIDTH-10,Math.round(targetH*(src.width()/(float)src.height())));
                    int y=(i*2+j)*ROW+(ROW-targetH)/2;
                    canvas.drawBitmap(image,src,new Rect(5,y,5+targetW,y+targetH),paint);
                }
            }
            task=scanner.process(InputImage.fromBitmap(sheet,0));
            Text text=Tasks.await(task,3500,TimeUnit.MILLISECONDS);
            Map<Integer,String> found=new HashMap<>();
            for(ScheduleGridInterpreter.Line item:ScheduleOcr.geometry(text)){
                String value=item.text.replace(" ","").replace('.',':');
                int row=item.y()/ROW;
                if(CLOCK.matcher(value).matches()&&!found.containsKey(row))found.put(row,value);
                else if(found.containsKey(row))found.put(row,"");
            }
            ArrayList<ScheduleGridInterpreter.Line> out=new ArrayList<>(lines);
            for(int i=0;i<holes.size();i++){
                String a=found.getOrDefault(i*2,""),b=found.getOrDefault(i*2+1,"");
                if(a.isEmpty()||!a.equals(b))continue;
                Hole p=holes.get(i);
                int diff=p.start?minute(p.other)-minute(a):minute(a)-minute(p.other);
                if(diff<=0||diff>180)continue;
                int dx=Math.max(7,p.halfWidth/2),dy=Math.max(5,p.halfHeight/2);
                out.add(new ScheduleGridInterpreter.Line(a,p.x-dx,p.y-dy,p.x+dx,p.y+dy));
            }
            return out;
        }catch(InterruptedException stop){throw stop;}
        catch(Exception failed){return lines;}
        finally{
            if(task!=null&&!task.isComplete())task.addOnCompleteListener(Runnable::run,done->sheet.recycle());
            else sheet.recycle();
        }
    }
    private static int minute(String value){
        String[] parts=value.replace('.',':').split(":");
        return Integer.parseInt(parts[0])*60+Integer.parseInt(parts[1]);
    }
}
