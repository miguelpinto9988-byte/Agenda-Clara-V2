package pe.agendaclara.app;

import android.content.Context;
import android.graphics.*;
import android.os.SystemClock;
import android.util.Log;
import ai.onnxruntime.*;
import com.google.android.gms.tasks.Task;
import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognizer;
import java.io.*;
import java.nio.FloatBuffer;
import java.nio.LongBuffer;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/** Offline table assistance. Table Transformer locates cells; ML Kit reads the same pixels. */
final class ScheduleHybridRecognition {
    private static final String TAG="ScheduleHybrid";
    private static final String MODEL="schedule_table_transformer_c11f4033.onnx";
    private static OrtSession session;
    private static final AtomicInteger attempts=new AtomicInteger(), completions=new AtomicInteger();
    static int attempts(){return attempts.get();}
    static int completions(){return completions.get();}
    private static final class Box {
        final Rect r; final int id; final double score;
        Box(Rect r,int id,double s){this.r=r;this.id=id;this.score=s;}
    }
    private static synchronized OrtSession session(Context c) throws Exception {
        if(session!=null)return session;
        File model=new File(c.getCacheDir(),MODEL);
        if(!model.isFile()){
            File tmp=new File(c.getCacheDir(),MODEL+".tmp");
            try(InputStream in=c.getAssets().open(MODEL)){
                Files.copy(in,tmp.toPath(),StandardCopyOption.REPLACE_EXISTING);
            }
            Files.move(tmp.toPath(),model.toPath(),StandardCopyOption.REPLACE_EXISTING);
        }
        try(OrtSession.SessionOptions opts=new OrtSession.SessionOptions()){
            opts.setIntraOpNumThreads(3);opts.setInterOpNumThreads(1);
            session=OrtEnvironment.getEnvironment().createSession(model.getPath(),opts);
        }
        return session;
    }
    static ScheduleParser.Result run(Context c,TextRecognizer scanner,Bitmap image,Text recognized)
            throws InterruptedException {
        return run(c,scanner,image,recognized,null);
    }
    static ScheduleParser.Result run(Context c,TextRecognizer scanner,Bitmap image,Text recognized,ScheduleParser.Result global)
            throws InterruptedException {
        final long began=SystemClock.elapsedRealtime();int n=0;String stage="gated";
        ScheduleParser.Result empty=new ScheduleParser.Result();
        try{
            int w=image.getWidth(),h=image.getHeight();
            // Every timetable photo reaches the model, even when ordinary OCR already succeeded.
            attempts.incrementAndGet();
            List<Box> boxes=detect(c,image);
            completions.incrementAndGet();
            // Reuse this existing model inference if the first physical/colour
            // reader could not isolate any rectangle. No second model call.
            if(global!=null&&global.individualRectsPlanned==0){
                List<Rect> colsForCrop=new ArrayList<>(),rowsForCrop=new ArrayList<>();
                for(Box box:boxes){
                    if(box.score<.78)continue;
                    if(box.id==1)colsForCrop.add(box.r);
                    if(box.id==2)rowsForCrop.add(box.r);
                }
                List<ScheduleGridInterpreter.Line> linesForCrop=ScheduleOcr.geometry(recognized);
                List<Rect> cells=ScheduleBlockReread.modelRegions(rowsForCrop,colsForCrop,linesForCrop,global,w,h);
                if(!cells.isEmpty()){
                    ScheduleBlockReread.Result block=ScheduleBlockReread.runRegions(scanner,image,linesForCrop,cells);
                    ScheduleBlockReread.record(global,block);
                    ScheduleParser.Result independent=ScheduleOcr.analyzeStrips(recognized,Collections.emptyList(),image,block.lines);
                    ScheduleBlockReread.compare(global,independent);
                }
            }
            // The validated merged-title reader is conservative about which results it can add.
            // Unsupported layouts still retain the normal ML Kit interpretation.
            if(w<650||h<150||w*1.0/h<2.2){stage="keep_general";return empty;}
            List<ScheduleGridInterpreter.Line> original=ScheduleOcr.geometry(recognized);
            final List<ScheduleGridInterpreter.Line> days=dayBand(original,w);
            if(days.size()<4){stage="weekday_band";return empty;}
            ArrayList<Box> cols=new ArrayList<>(), spans=new ArrayList<>();
            for(Box b:boxes){
                if(b.id==1&&b.score>=.78&&b.r.width()>14)cols.add(b);
                if(b.id==5&&b.score>=.50)spans.add(b);
            }
            cols.sort(Comparator.comparingInt(b->b.r.centerX()));
            if(cols.size()<days.size()+2||cols.size()>18||spans.isEmpty()){stage="no_columns_or_spans";return empty;}
            int earliest=days.stream().mapToInt(ScheduleGridInterpreter.Line::x).min().orElse(0);
            int first=0;for(ScheduleGridInterpreter.Line d:days)
                if(cols.stream().anyMatch(x->d.x()>=x.r.left-4&&d.x()<=x.r.right+4))first++;
            if(first<days.size()-1){stage="weekday_column";return empty;}
            List<Box> left=new ArrayList<>();
            for(Box b:cols)if(b.r.right<earliest-8)left.add(b);
            List<ScheduleGridInterpreter.Line> headings=readHeaders(scanner,image,left,days);
            if(headings.size()!=1){stage="unverified_subject";return empty;}
            ScheduleGridInterpreter.Line subject=headings.get(0);
            ScheduleExplicitCells.Layout grid=ScheduleExplicitReread.modelLayout(image,days,subject);
            if(grid==null||!grid.hasSpans()){stage="unverified_rails";return empty;}
            boolean merged=false;
            ScheduleExplicitCells.Column title=grid.cols.get(0);
            for(int[] span:grid.subjects){
                int expected=0;
                for(int[] row:grid.rows)if(row[0]>=span[0]&&row[1]<=span[1])expected++;
                if(expected<2)continue;
                for(Box b:spans){
                    if(b.r.centerX()<=title.left||b.r.centerX()>=title.right)continue;
                    int inside=0,outside=0;
                    for(int[] row:grid.rows){
                        int y=(row[0]+row[1])/2;
                        if(y<b.r.top||y>b.r.bottom)continue;
                        if(y>=span[0]&&y<=span[1])inside++;else outside++;
                    }
                    if(inside==expected&&outside==0){merged=true;break;}
                }
            }
            if(!merged){stage="unverified_merge";return empty;}
            ScheduleParser.Result hit=ScheduleExplicitReread.modelRead(scanner,image,original,grid);
            n=hit.candidates.size();stage=n>0?"read":"no_classes";
            return hit;
        }catch(InterruptedException ex){stage="interrupted";throw ex;}
        catch(Exception|LinkageError ex){stage="error-"+ex.getClass().getSimpleName();return empty;}
        finally{if(Boolean.getBoolean("agenda.explicit.qa"))
            Log.i(TAG,image.getWidth()+"x"+image.getHeight()+" "+stage+" "+n+" "+(SystemClock.elapsedRealtime()-began)+"ms");}
    }
    static ScheduleParser.Result combine(ScheduleParser.Result normal,ScheduleParser.Result hybrid){
        if(hybrid.candidates.isEmpty()||!normal.photoPanels.isEmpty())return normal;
        if(normal.candidates.isEmpty())return hybrid;
        boolean added=false;
        for(ScheduleEntry candidate:hybrid.candidates){
            // Do not create conflicting bookings or replace existing proposals.
            if(normal.candidates.stream().anyMatch(old->old.day==candidate.day&&old.start<candidate.end&&candidate.start<old.end))continue;
            normal.candidates.add(candidate);
            normal.reviewOnlyKeys.add(ScheduleOcrFusion.key(candidate));
            added=true;
        }
        if(added)normal.uncertain.add("El análisis de la tabla encontró otras clases posibles. Quedan sin marcar hasta que las confirmes.");
        return normal;
    }
    private static List<ScheduleGridInterpreter.Line> dayBand(List<ScheduleGridInterpreter.Line> lines,int w){
        List<ScheduleGridInterpreter.Line> best=new ArrayList<>();
        for(ScheduleGridInterpreter.Line seed:lines){
            if(weekday(seed.text)==0||seed.x()<w*.48)continue;
            Map<Integer,ScheduleGridInterpreter.Line> row=new LinkedHashMap<>();
            for(ScheduleGridInterpreter.Line l:lines){
                int d=weekday(l.text);if(d==0||l.x()<w*.48||Math.abs(l.y()-seed.y())>7)continue;
                row.putIfAbsent(d,l);
            }
            if(row.size()>best.size())best=new ArrayList<>(row.values());
        }
        return best;
    }
    private static int weekday(String text){
        String t=ScheduleParser.fold(text).trim();
        return t.matches("lunes|martes|miercoles|jueves|viernes|sabado|domingo")?ScheduleParser.day(t):0;
    }
    private static List<ScheduleGridInterpreter.Line> readHeaders(TextRecognizer scanner,
            Bitmap image,List<Box> left,List<ScheduleGridInterpreter.Line> days) throws Exception {
        List<ScheduleGridInterpreter.Line> out=new ArrayList<>();
        if(left.isEmpty()||left.size()>12)return out;
        int top=image.getHeight(),bottom=0;
        for(ScheduleGridInterpreter.Line l:days){top=Math.min(top,l.top);bottom=Math.max(bottom,l.bottom);}
        final int mid=(top+bottom)/2;
        top=Math.max(0,top-4);bottom=Math.min(image.getHeight(),bottom+5);
        final int height=118,maxWidth=1050;
        Bitmap sheet=Bitmap.createBitmap(maxWidth,left.size()*height,Bitmap.Config.ARGB_8888);
        Task<Text> pending=null;
        try{
            Canvas canvas=new Canvas(sheet);canvas.drawColor(Color.WHITE);
            Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
            for(int i=0;i<left.size();i++){
                Rect r=left.get(i).r;
                Rect cut=new Rect(r.left+4,top,r.right-4,bottom);
                if(cut.width()<12)continue;
                float scale=Math.min(5f,Math.min((maxWidth-40f)/cut.width(),(height-30f)/cut.height()));
                int h=Math.round(cut.height()*scale), y=height*i+(height-h)/2;
                canvas.drawBitmap(image,cut,new Rect(18,y,18+Math.round(cut.width()*scale),y+h),paint);
            }
            pending=scanner.process(InputImage.fromBitmap(sheet,0));
            Text reread=Tasks.await(pending,7000,TimeUnit.MILLISECONDS);
            Set<Integer> hit=new HashSet<>();
            for(ScheduleGridInterpreter.Line l:ScheduleOcr.geometry(reread)){
                String n=ScheduleParser.fold(l.text).trim().replaceAll("[.:]+$","");
                if(!n.matches("asignatura|materia|curso|nombre del curso"))continue;
                int i=l.y()/height;
                if(i<0||i>=left.size()||l.top<height*i||l.bottom>height*(i+1)||!hit.add(i))continue;
                Rect r=left.get(i).r;int x=r.centerX();
                out.add(new ScheduleGridInterpreter.Line(n,x-6,mid-6,x+6,mid+6));
            }
            return out;
        }finally{
            if(pending!=null&&!pending.isComplete())pending.addOnCompleteListener(Runnable::run,t->sheet.recycle());
            else sheet.recycle();
        }
    }
    private static List<Box> detect(Context c,Bitmap im) throws Exception {
        OrtEnvironment env=OrtEnvironment.getEnvironment();
        OrtSession s=session(c);
        final int w=im.getWidth(),h=im.getHeight();
        final float scale=Math.min(800f/Math.min(w,h),1000f/Math.max(w,h));
        int iw=Math.round(w*scale),ih=Math.round(h*scale),size=iw*ih;
        Bitmap scaled=Bitmap.createScaledBitmap(im,iw,ih,true);
        int[] p=new int[size];scaled.getPixels(p,0,iw,0,0,iw,ih);
        if(scaled!=im)scaled.recycle();
        float[] f=new float[size*3];
        for(int i=0;i<size;i++){
            f[i]=((Color.red(p[i])/255f)-.485f)/.229f;
            f[size+i]=((Color.green(p[i])/255f)-.456f)/.224f;
            f[2*size+i]=((Color.blue(p[i])/255f)-.406f)/.225f;
        }
        long[] mask=new long[size];Arrays.fill(mask,1L);
        try(OnnxTensor value=OnnxTensor.createTensor(env,FloatBuffer.wrap(f),new long[]{1,3,ih,iw});
            OnnxTensor pixels=OnnxTensor.createTensor(env,LongBuffer.wrap(mask),new long[]{1,ih,iw})){
            Map<String,OnnxTensor> inputs=new HashMap<>();
            inputs.put("pixel_values",value);
            if(s.getInputNames().contains("pixel_mask"))inputs.put("pixel_mask",pixels);
            try(OrtSession.Result result=s.run(inputs)){
                float[][] logits=((float[][][])result.get("logits").get().getValue())[0];
                float[][] bounds=((float[][][])result.get("pred_boxes").get().getValue())[0];
                ArrayList<Box> out=new ArrayList<>();
                for(int i=0;i<logits.length;i++){
                    float[] a=logits[i];int k=0;
                    for(int j=1;j<a.length-1;j++)if(a[j]>a[k])k=j;
                    if(k!=1&&k!=2&&k!=5)continue;
                    double sum=0;for(float v:a)sum+=Math.exp(v-a[k]);
                    double score=1/sum;if(score<.50)continue;
                    float[] b=bounds[i];
                    Rect r=new Rect(Math.max(0,Math.round(w*(b[0]-b[2]/2))),Math.max(0,Math.round(h*(b[1]-b[3]/2))),
                        Math.min(w,Math.round(w*(b[0]+b[2]/2))),Math.min(h,Math.round(h*(b[1]+b[3]/2))));
                    if(r.width()>0&&r.height()>0)out.add(new Box(r,k,score));
                }
                return out;
            }
        }
    }
}
