package pe.agendaclara.app;

import android.graphics.*;
import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognizer;
import java.util.*;
import java.util.regex.Pattern;

/** Lighting and small-angle normalization, offline, with the same ML Kit scanner. */
final class SchedulePhotoRecognition {
    private SchedulePhotoRecognition() {}
    private static final Pattern DAYS=Pattern.compile("lunes|martes|miercoles|jueves|viernes|sabado|domingo");
    static final class Scan implements AutoCloseable {
        final Bitmap image,source;
        final Text recognized;
        final List<ScheduleGridInterpreter.Tile> tiles;
        final ScheduleParser.Result result;
        Scan(Bitmap image,Bitmap source,Text recognized,List<ScheduleGridInterpreter.Tile> tiles,ScheduleParser.Result result){
            this.image=image;this.source=source;this.recognized=recognized;this.tiles=tiles;this.result=result;
        }
        public void close(){if(image!=source&&!image.isRecycled())image.recycle();}
    }
    private static Text read(TextRecognizer scanner,Bitmap p)throws Exception{
        return Tasks.await(scanner.process(InputImage.fromBitmap(p,0)));
    }
    static Scan process(Bitmap source,TextRecognizer scanner)throws Exception{
        Bitmap p=brighten(source);
        try{
            Text text=read(scanner,p);
            double slope=headingSlope(ScheduleOcr.geometry(text),p.getWidth());
            if(Math.abs(slope)>=.040){
                Matrix m=new Matrix();
                m.setRotate((float)-Math.toDegrees(Math.atan(slope)));
                Bitmap rotated=Bitmap.createBitmap(p,0,0,p.getWidth(),p.getHeight(),m,true);
                if(rotated!=p){
                    Bitmap flat=Bitmap.createBitmap(rotated.getWidth(),rotated.getHeight(),Bitmap.Config.ARGB_8888);
                    Canvas canvas=new Canvas(flat);canvas.drawColor(Color.WHITE);canvas.drawBitmap(rotated,0,0,null);
                    rotated.recycle();
                    try{
                        Text unskewed=read(scanner,flat);
                        if(dayCount(ScheduleOcr.geometry(unskewed))>=dayCount(ScheduleOcr.geometry(text))
                                &&unskewed.getText().length()>=text.getText().length()*.87){
                            if(p!=source)p.recycle();
                            p=flat;text=unskewed;
                        }else flat.recycle();
                    }catch(Exception e){
                        flat.recycle();
                        if(e instanceof InterruptedException)throw e;
                    }
                }
            }
            List<ScheduleGridInterpreter.Tile> tiles=ScheduleImageBlocks.detect(p);
            ScheduleParser.Result output=ScheduleOcr.analyzePhoto(text,tiles,p,scanner);
            if(p!=source){
                String warning="La imagen necesitó ajustar la luz o la inclinación. Revisa las propuestas antes de marcarlas.";
                SchedulePortableLayouts.requireReview(output,warning);
                for(ScheduleTableCells.Panel panel:output.photoPanels)
                    SchedulePortableLayouts.requireReview(panel.result,warning);
            }
            return new Scan(p,source,text,tiles,output);
        }catch(Exception e){
            if(p!=source&&!p.isRecycled())p.recycle();
            throw e;
        }
    }
    private static int exactDay(ScheduleGridInterpreter.Line l){
        String s=ScheduleParser.fold(l.text).trim();
        return DAYS.matcher(s).matches()?ScheduleParser.day(s):0;
    }
    private static int dayCount(List<ScheduleGridInterpreter.Line> lines){
        Set<Integer> days=new HashSet<>();
        for(ScheduleGridInterpreter.Line line:lines){int d=exactDay(line);if(d>0)days.add(d);}
        return days.size();
    }
    private static double headingSlope(List<ScheduleGridInterpreter.Line> lines,int w){
        ArrayList<ScheduleGridInterpreter.Line> days=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:lines)if(exactDay(l)>0&&days.size()<28)days.add(l);
        int best=3;double bestResidual=w, slope=0;
        for(ScheduleGridInterpreter.Line a:days)for(ScheduleGridInterpreter.Line b:days){
            int dx=b.x()-a.x();
            if(dx<w*.35||exactDay(b)<=exactDay(a))continue;
            double m=(double)(b.y()-a.y())/dx;
            if(Math.abs(m)>.21)continue;
            Set<Integer> observed=new HashSet<>();double residual=0;
            for(ScheduleGridInterpreter.Line c:days){
                int d=exactDay(c);
                if((c.x()<a.x()&&d>=exactDay(a))||(c.x()>b.x()&&d<=exactDay(b)))continue;
                double distance=Math.abs(c.y()-a.y()-m*(c.x()-a.x()));
                if(distance<=Math.max(8,w*.011)&&observed.add(d))residual+=distance;
            }
            if(observed.size()>best||(observed.size()==best&&best>3&&residual<bestResidual)){
                best=observed.size();bestResidual=residual;slope=m;
            }
        }
        return slope;
    }
    private static Bitmap brighten(Bitmap input){
        Bitmap small=Bitmap.createScaledBitmap(input,72,72,true);
        int[] pixels=new int[72*72],hist=new int[256];small.getPixels(pixels,0,72,0,0,72,72);
        if(small!=input)small.recycle();
        for(int p:pixels)hist[(Color.red(p)*54+Color.green(p)*183+Color.blue(p)*19)/256]++;
        int high=0,n=0;
        for(;high<255;high++){n+=hist[high];if(n>=pixels.length*.85)break;}
        if(high<65||high>=211)return input;
        float gain=Math.min(1.68f,245f/high);
        ColorMatrix normalize=new ColorMatrix(new float[]{gain,0,0,0,0,0,gain,0,0,0,0,0,gain,0,0,0,0,0,1,0});
        Bitmap light=Bitmap.createBitmap(input.getWidth(),input.getHeight(),Bitmap.Config.ARGB_8888);
        Paint p=new Paint(Paint.FILTER_BITMAP_FLAG);p.setColorFilter(new ColorMatrixColorFilter(normalize));
        new Canvas(light).drawBitmap(input,0,0,p);
        return light;
    }
}
