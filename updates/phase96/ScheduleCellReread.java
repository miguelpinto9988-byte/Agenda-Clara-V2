package pe.agendaclara.app;

import android.graphics.Bitmap;
import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognizer;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;

/** Bounded local second pass: the very same ML Kit model sees a larger view of
 * uncertain lines. Two crop readings must agree before a replacement is used. */
final class ScheduleCellReread {
    private ScheduleCellReread(){}
    private static final int MAX_LINES=9;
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
    static Result run(TextRecognizer scanner,Text text,Bitmap bitmap){
        Result out=new Result();
        List<ScheduleGridInterpreter.Line> base=ScheduleOcr.geometry(text);
        int attempted=0,bw=bitmap.getWidth(),bh=bitmap.getHeight();
        long deadline=android.os.SystemClock.elapsedRealtime()+8000L;
        for(ScheduleGridInterpreter.Line line:base){
            String chosen=line.text;
            if(attempted<MAX_LINES && worthReading(line.text) && android.os.SystemClock.elapsedRealtime()<deadline){
                attempted++;
                int h=Math.max(1,line.bottom-line.top),w=Math.max(1,line.right-line.left);
                if(h<bh/6 && w<bw*.92){
                    try{
                        String a=read(scanner,bitmap,line,h,1,deadline);
                        String b=read(scanner,bitmap,line,h,2,deadline);
                        if(agree(line.text,a,b)){
                            chosen=a;
                            out.notices.add("Segunda lectura del texto: «"+line.text+"» → «"+a+"». Comprueba la fotografía.");
                        }
                    }catch(InterruptedException stop){
                        Thread.currentThread().interrupt();
                    }catch(Exception ignored){
                        // An unreadable crop must not lose the full-photo result.
                    }
                }
            }
            out.lines.add(new ScheduleGridInterpreter.Line(chosen,line.left,line.top,line.right,line.bottom));
        }
        return out;
    }
    private static boolean agree(String original,String a,String b){
        if(a.isEmpty()||b.isEmpty()||!a.equalsIgnoreCase(b)||a.equalsIgnoreCase(original)||a.length()>120)return false;
        if(BAD_HOUR.matcher(original).matches()){
            String old=ScheduleParser.fold(original).replaceAll("[^a-z0-9]","");
            String candidate=ScheduleParser.fold(a).replaceAll("[^a-z0-9]","");
            return candidate.length()==old.length()+1&&candidate.endsWith(old)
                &&Character.isDigit(candidate.charAt(0))&&ScheduleParser.TIME.matcher(a).find();
        }
        // Limit edits to one OCR character in the same line. If the two
        // readings differ by more, leave the source for manual review.
        String x=stable(original),y=stable(a);
        if(x.length()<5||y.length()<5||Math.abs(x.length()-y.length())>1)return false;
        int prefix=0;
        while(prefix<Math.min(x.length(),y.length())&&x.charAt(prefix)==y.charAt(prefix))prefix++;
        return prefix>=Math.min(x.length(),y.length())-1 && a.matches("(?iu).*[IVX]\\s*(?:\\(E\\))?$");
    }
    private static String read(TextRecognizer scanner,Bitmap image,ScheduleGridInterpreter.Line line,int h,int pass,long deadline)throws Exception{
        int marginX=Math.max(4,h/(pass==1?3:2)),marginY=Math.max(2,h/(pass==1?7:5));
        if(BAD_HOUR.matcher(line.text).matches())marginX+=h;
        int x=Math.max(0,line.left-marginX), y=Math.max(0,line.top-marginY);
        int right=Math.min(image.getWidth(),line.right+marginX),bottom=Math.min(image.getHeight(),line.bottom+marginY);
        if(right<=x||bottom<=y)return "";
        Bitmap crop=Bitmap.createBitmap(image,x,y,right-x,bottom-y);
        Bitmap scaled=crop;
        com.google.android.gms.tasks.Task<Text> job=null;
        try{
            float factor=Math.min(3f,Math.max(pass==1?1.4f:1.85f,48f/crop.getHeight()));
            factor=Math.min(factor,1024f/Math.max(crop.getWidth(),crop.getHeight()));
            scaled=Bitmap.createScaledBitmap(crop,Math.max(32,Math.round(crop.getWidth()*factor)),Math.max(32,Math.round(crop.getHeight()*factor)),true);
            long remaining=deadline-android.os.SystemClock.elapsedRealtime();
            if(remaining<120)return "";
            job=scanner.process(InputImage.fromBitmap(scaled,0));
            Text recognized=Tasks.await(job,Math.min(2300,remaining),TimeUnit.MILLISECONDS);
            String value=recognized.getText().trim().replaceAll("[ \\t]+"," ");
            return value.contains("\n")?"":value;
        }finally{
            if(job!=null&&!job.isComplete()){
                final Bitmap pendingScaled=scaled;
                job.addOnCompleteListener(Runnable::run,done->{
                    if(pendingScaled!=crop)pendingScaled.recycle();
                    if(crop!=image)crop.recycle();
                });
            }else{
                if(scaled!=crop)scaled.recycle();
                if(crop!=image)crop.recycle();
            }
        }
    }
}
