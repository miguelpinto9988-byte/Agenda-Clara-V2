package pe.agendaclara.app;

import android.graphics.*;
import com.google.android.gms.tasks.Task;
import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognizer;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** Read each physically delimited cell in isolation, then map it back to its row and day. */
final class ScheduleExplicitReread {
    private ScheduleExplicitReread(){}
    static ScheduleParser.Result recover(TextRecognizer scanner,Bitmap photo,List<ScheduleGridInterpreter.Line> headings)
            throws InterruptedException {
        int iw=photo.getWidth(),ih=photo.getHeight();
        ScheduleParser.Result empty=new ScheduleParser.Result();
        if(iw<650||ih<150||iw*ih>6_000_000)return empty;
        ScheduleGridInterpreter.Line header=ScheduleExplicitCells.header(headings,iw);
        if(header==null)return empty;
        int[] ink=new int[iw*ih];
        photo.getPixels(ink,0,iw,0,0,iw,ih);
        for(int i=0;i<ink.length;i++){
            int p=ink[i];ink[i]=(Color.red(p)*54+Color.green(p)*183+Color.blue(p)*19)>>8;
        }
        ScheduleExplicitCells.Layout grid=ScheduleExplicitCells.layout(headings,header,ink,iw,ih);
        if(grid==null)return empty;
        int slotH=ScheduleExplicitCells.SLOT_H,slotW=ScheduleExplicitCells.SLOT_W,titleW=ScheduleExplicitCells.TITLE_W;
        int width=titleW+(grid.cols.size()-1)*slotW;
        Bitmap sheet=Bitmap.createBitmap(width,grid.rows.size()*slotH,Bitmap.Config.ARGB_8888);
        Task<Text> task=null;
        try{
            Canvas canvas=new Canvas(sheet);canvas.drawColor(Color.WHITE);
            Paint paint=new Paint(Paint.FILTER_BITMAP_FLAG);
            Map<Integer,Integer> drawn=new HashMap<>();
            for(int r=0;r<grid.rows.size();r++)for(int c=0;c<grid.cols.size();c++){
                int[] row=grid.rows.get(r);
                ScheduleExplicitCells.Column col=grid.cols.get(c);
                Rect src=new Rect(col.left+3,row[0]+3,col.right-3,row[1]-2);
                if(src.width()<12||src.height()<8)continue;
                int l=src.right,t=src.bottom,rt=src.left,b=src.top,dark=0;
                for(int y=src.top;y<src.bottom;y++)for(int x=src.left;x<src.right;x++){
                    if(ink[y*iw+x]>=173)continue;
                    l=Math.min(l,x);rt=Math.max(rt,x);t=Math.min(t,y);b=Math.max(b,y);dark++;
                }
                if(dark<18||rt-l<5||b-t<4)continue;
                src.set(Math.max(src.left,l-1),Math.max(src.top,t-1),Math.min(src.right,rt+2),Math.min(src.bottom,b+2));
                int left=c==0?0:titleW+(c-1)*slotW,cw=c==0?titleW:slotW;
                float scale=Math.min(3.6f,Math.min((cw-36)/(float)src.width(),(slotH-36)/(float)src.height()));
                int dw=Math.round(src.width()*scale),dh=Math.round(src.height()*scale),dx=left+18,dy=r*slotH+(slotH-dh)/2;
                canvas.drawBitmap(photo,src,new Rect(dx,dy,dx+dw,dy+dh),paint);
                drawn.put(r*grid.cols.size()+c,1);
            }
            task=scanner.process(InputImage.fromBitmap(sheet,0));
            Text result=Tasks.await(task,5000,TimeUnit.MILLISECONDS);
            Map<Integer,List<ScheduleGridInterpreter.Line>> seen=new HashMap<>();
            for(ScheduleGridInterpreter.Line line:ScheduleOcr.geometry(result)){
                int c=line.x()<titleW?0:1+(line.x()-titleW)/slotW,r=line.y()/slotH;
                int left=c==0?0:titleW+(c-1)*slotW,right=left+(c==0?titleW:slotW);
                if(line.left<left||line.right>right||line.top<r*slotH||line.bottom>(r+1)*slotH)continue;
                int key=r*grid.cols.size()+c;
                if(!drawn.containsKey(key))continue;
                seen.computeIfAbsent(key,k->new ArrayList<>()).add(line);
            }
            ScheduleParser.Result out=new ScheduleParser.Result();
            Set<Integer> occupiedDays=new HashSet<>();
            for(int r=0;r<grid.rows.size();r++){
                String name=join(seen.get(r*grid.cols.size()));
                if(name.length()<3||name.length()>115||name.matches(".*\\d{4,}.*")||!name.matches(".*[\\p{L}].*"))continue;
                String folded=ScheduleParser.fold(name);
                if(folded.matches("(?:no hay|sin) clases|recreo|receso|descanso|almuerzo|libre|feriado|asignatura|curso|docente"))continue;
                for(int c=1;c<grid.cols.size();c++)for(int[] pair:ScheduleExplicitCells.ranges(join(seen.get(r*grid.cols.size()+c)))){
                    ScheduleEntry e=new ScheduleEntry();
                    e.course=name;e.day=grid.cols.get(c).day;e.start=pair[0];e.end=pair[1];
                    e.color=ScheduleCourseColors.deterministic(name);
                    if(out.reviewOnlyKeys.add(ScheduleOcrFusion.key(e)))out.candidates.add(e);
                    occupiedDays.add(e.day);
                }
            }
            if(out.candidates.size()<3||occupiedDays.size()<2)return empty;
            out.uncertain.add("Cada franja pertenece a una celda de día leída por separado. Confirma el curso, el día y tu sección antes de seleccionar.");
            return out;
        }catch(InterruptedException interrupted){throw interrupted;}
        catch(Exception failed){return empty;}
        finally{
            if(task!=null&&!task.isComplete())task.addOnCompleteListener(Runnable::run,done->sheet.recycle());
            else sheet.recycle();
        }
    }
    private static String join(List<ScheduleGridInterpreter.Line> lines){
        if(lines==null||lines.size()>3)return "";
        lines.sort(Comparator.comparingInt((ScheduleGridInterpreter.Line l)->l.y()/9).thenComparingInt(l->l.x()));
        ArrayList<String> parts=new ArrayList<>();
        for(ScheduleGridInterpreter.Line line:lines)parts.add(line.text);
        return String.join(" ",parts).trim();
    }
}
