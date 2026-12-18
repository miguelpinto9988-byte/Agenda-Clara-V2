package pe.agendaclara.app;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Rect;
import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognizer;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;

/** Two views of uncertain lines in one local ML Kit call. A source line is
 * changed only if both views agree and the change is narrowly justified. */
final class ScheduleCellReread {
    private ScheduleCellReread(){}
    private static final int MAX_LINES=8, ROW=68, WIDTH=860;
    private static final Pattern ROMAN=Pattern.compile("(?iu).*\\p{L}{4,}\\s+(?:[I1l|]{1,3})(?:\\s*\\(E\\))?$");
    private static final Pattern BAD_HOUR=Pattern.compile("^\\s*[:.]\\d{2}\\s*[-–—].*");
    private static String stable(String text){
        return ScheduleParser.fold(text).replaceAll("[^a-z0-9]","");
    }
    private static boolean worthReading(String value){
        return value.contains("|")||ROMAN.matcher(value).matches()||BAD_HOUR.matcher(value).matches();
    }
    static final class Result {
        final List<ScheduleGridInterpreter.Line> lines=new ArrayList<>();
        final List<String> notices=new ArrayList<>();
    }
    static Result run(TextRecognizer scanner,List<ScheduleGridInterpreter.Line> base,Bitmap image){
        Result out=new Result();out.lines.addAll(base);
        List<Integer> selected=new ArrayList<>();
        for(int i=0;i<base.size();i++){
            ScheduleGridInterpreter.Line line=base.get(i);
            if(line.bottom>line.top&&line.right>line.left&&line.bottom-line.top<image.getHeight()/6
                &&line.right-line.left<image.getWidth()*.90&&worthReading(line.text))selected.add(i);
        }
        // Missing digits or visible OCR artefacts are more important than a
        // plausible Roman numeral simply ending in I.
        selected.sort(Comparator.comparingInt(i->BAD_HOUR.matcher(base.get(i).text).matches()?0:
            base.get(i).text.contains("|")?1:2));
        if(selected.size()>MAX_LINES)selected=new ArrayList<>(selected.subList(0,MAX_LINES));
        if(selected.isEmpty())return out;
        Bitmap sheet=Bitmap.createBitmap(WIDTH,ROW*2*selected.size(),Bitmap.Config.ARGB_8888);
        com.google.android.gms.tasks.Task<Text> job=null;
        try{
            Canvas canvas=new Canvas(sheet);
            canvas.drawColor(Color.WHITE);
            Paint paint=new Paint(Paint.FILTER_BITMAP_FLAG);
            for(int i=0;i<selected.size();i++){
                ScheduleGridInterpreter.Line line=base.get(selected.get(i));
                for(int view=0;view<2;view++)draw(canvas,paint,image,line,2*i+view,view);
            }
            job=scanner.process(InputImage.fromBitmap(sheet,0));
            Text recognized=Tasks.await(job,4500,TimeUnit.MILLISECONDS);
            Map<Integer,List<ScheduleGridInterpreter.Line>> rows=new HashMap<>();
            for(ScheduleGridInterpreter.Line line:ScheduleOcr.geometry(recognized)){
                int row=line.y()/ROW;
                if(row>=0&&row<selected.size()*2 && line.top>=row*ROW && line.bottom<=(row+1)*ROW)
                    rows.computeIfAbsent(row,k->new ArrayList<>()).add(line);
            }
            for(int i=0;i<selected.size();i++){
                int pos=selected.get(i);
                ScheduleGridInterpreter.Line original=base.get(pos);
                String a=read(rows.get(2*i)),b=read(rows.get(2*i+1));
                if(!agree(original.text,a,b))continue;
                out.lines.set(pos,new ScheduleGridInterpreter.Line(a,original.left,original.top,original.right,original.bottom));
                out.notices.add("Segunda lectura del texto: «"+original.text+"» → «"+a+"». Comprueba la fotografía.");
            }
        }catch(InterruptedException stop){
            Thread.currentThread().interrupt();
        }catch(Exception ignored){
            // A slow or unreadable sheet never loses the full-photo reading.
        }finally{
            if(job!=null&&!job.isComplete())job.addOnCompleteListener(Runnable::run,x->sheet.recycle());
            else sheet.recycle();
        }
        return out;
    }
    private static void draw(Canvas canvas,Paint paint,Bitmap image,ScheduleGridInterpreter.Line line,int index,int view){
        int h=Math.max(1,line.bottom-line.top);
        int dx=Math.max(5,h/(view==0?3:2)), dy=Math.max(2,h/(view==0?6:4));
        if(BAD_HOUR.matcher(line.text).matches())dx+=h;
        Rect src=new Rect(Math.max(0,line.left-dx),Math.max(0,line.top-dy),
            Math.min(image.getWidth(),line.right+dx),Math.min(image.getHeight(),line.bottom+dy));
        if(src.width()<=0||src.height()<=0)return;
        double factor=Math.min((view==0?43d:53d)/src.height(),(WIDTH-30d)/src.width());
        int width=Math.max(1,(int)Math.round(src.width()*factor));
        int height=Math.max(1,(int)Math.round(src.height()*factor));
        int top=index*ROW+(ROW-height)/2;
        canvas.drawBitmap(image,src,new Rect(12,top,12+width,top+height),paint);
    }
    private static String read(List<ScheduleGridInterpreter.Line> lines){
        if(lines==null||lines.isEmpty())return "";
        int top=lines.stream().mapToInt(l->l.top).min().orElse(0);
        int max=lines.stream().mapToInt(l->l.top).max().orElse(0);
        if(max-top>13)return "";
        lines.sort(Comparator.comparingInt(l->l.left));
        return String.join(" ",lines.stream().map(l->l.text).toArray(String[]::new)).trim();
    }
    private static boolean agree(String original,String a,String b){
        if(a.isEmpty()||b.isEmpty()||!stable(a).equals(stable(b))||a.equalsIgnoreCase(original)||a.length()>120)return false;
        if(BAD_HOUR.matcher(original).matches()){
            String old=stable(original),candidate=stable(a);
            return candidate.length()==old.length()+1&&candidate.endsWith(old)
                &&Character.isDigit(candidate.charAt(0))&&ScheduleParser.TIME.matcher(a).find();
        }
        if(!ROMAN.matcher(original).matches())return false;
        String x=stable(original),y=stable(a);
        if(x.length()<5||y.length()<5||Math.abs(x.length()-y.length())>1)return false;
        int prefix=0;
        while(prefix<Math.min(x.length(),y.length())&&x.charAt(prefix)==y.charAt(prefix))prefix++;
        return prefix>=Math.min(x.length(),y.length())-1 && a.matches("(?iu).*[IVX]\\s*(?:\\(E\\))?$");
    }
}
