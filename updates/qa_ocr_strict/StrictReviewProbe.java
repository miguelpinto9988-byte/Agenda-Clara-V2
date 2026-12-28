package pe.agendaclara.app;

import android.app.*;
import android.content.Intent;
import android.os.Bundle;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.util.Log;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.TextRecognizer;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;
import java.lang.reflect.*;
import java.util.*;

/** Debug-only QA. The real photo engine reads a synthetic fixture; review
 * actions use an explicit independent fixture with duplicates and matches. */
public final class StrictReviewProbe extends Activity implements Application.ActivityLifecycleCallbacks{
    private static final String TAG="StrictReviewQA";
    private boolean delivered;
    static ScheduleEntry entry(String name,int day,int start,int end){
        ScheduleEntry e=new ScheduleEntry();e.course=name;e.day=day;e.start=start;e.end=end;
        e.color=ScheduleCourseColors.deterministic(name);return e;
    }
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        if(getIntent().getBooleanExtra("checkSaved",false)){
            try{
                AcademicSchedules.Profile p=AcademicSchedules.find(this,AcademicSchedules.activeId(this));
                if(p==null)throw new AssertionError("No saved schedule");
                List<ScheduleEntry> all=ScheduleDatabase.get(this).all(p.id);
                int tutor=0,tend=0,hist=0;boolean monday=false,thursday=false;
                for(ScheduleEntry e:all){
                    if(ScheduleCourseColors.same(e.course,"TUTORÍA EDUCATIVA")){tutor++;monday|=e.day==1;thursday|=e.day==4;}
                    if(ScheduleCourseColors.same(e.course,"Tendencias educativas"))tend++;
                    if(ScheduleCourseColors.same(e.course,"Historia"))hist++;
                }
                if(tutor!=2||!monday||!thursday||tend!=2||hist!=2)throw new AssertionError("Saved sessions not preserved: "+tutor+"/"+tend);
                Log.i(TAG,"SAVE_PASS "+all.size());
            }catch(Throwable t){Log.e(TAG,"FAIL save",t);}
            finish();return;
        }
        getApplication().registerActivityLifecycleCallbacks(this);
        new Thread(()->{
            try{
                Bitmap photo=BitmapFactory.decodeStream(getAssets().open("strict_synthetic.png"));
                try(TextRecognizer scanner=TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
                    SchedulePhotoRecognition.Scan scan=SchedulePhotoRecognition.process(getApplicationContext(),photo,scanner)){
                    List<ScheduleEntry> all=scan.result.candidates;
                    if(scan.result.individualRectsRead==0||scan.result.individualRectRequests==0)throw new AssertionError("Independent reader not exercised");
                    boolean t=false,h=false;
                    for(ScheduleEntry e:all){
                        String key=ScheduleCourseColors.key(e.course);
                        if(key.contains("falso")||key.contains("intruso"))throw new AssertionError("Text outside rectangles was admitted");
                        t|=key.contains("tendencias educativas");h|=key.contains("historia de la educacion");
                    }
                    if(!t||!h||all.size()<5){
                        for(ScheduleEntry e:all)Log.e(TAG,"Synthetic proposal "+e.course+" "+e.day+" "+e.start+" "+e.end);
                        for(String v:scan.result.uncertain)Log.e(TAG,"Synthetic warning "+v);
                        throw new AssertionError("Synthetic valid cells missing: "+all.size());
                    }
                    Log.i(TAG,"OCR_PASS "+all.size()+" cells="+scan.result.individualRectsRead+"/"+scan.result.individualRectsPlanned);
                }finally{photo.recycle();}
                runOnUiThread(()->startActivity(new Intent(this,ScheduleActivity.class).putExtra("new_from_photo",true)));
            }catch(Throwable t){Log.e(TAG,"FAIL OCR",t);}
        }).start();
    }
    @Override public void onActivityResumed(Activity a){
        if(!(a instanceof ScheduleActivity)||delivered)return;delivered=true;
        a.getWindow().getDecorView().postDelayed(()->{
            try{
                ScheduleParser.Result out=new ScheduleParser.Result();
                out.candidates.add(entry("TUTORÍA EDUCATIVA",1,530,630));
                out.candidates.add(entry("TUTORÍA EDUCATIVA",4,530,630));
                out.candidates.add(entry("TUTORÍA EDUCATIVA",1,530,630));
                out.candidates.add(entry("Tendencias educativas",2,700,760));
                out.candidates.add(entry("Tendencias",5,700,760));
                out.candidates.add(entry("Historia",3,700,760));
                out.candidates.add(entry("Historia de la educación",4,800,860));
                Method apply=ScheduleActivity.class.getDeclaredMethod("applyDetectedPhoto",ScheduleParser.Result.class);
                apply.setAccessible(true);apply.invoke(a,out);
                Method show=ScheduleActivity.class.getDeclaredMethod("show",int.class);show.setAccessible(true);show.invoke(a,5);
                Log.i(TAG,"REVIEW_OPEN");
            }catch(Throwable t){Log.e(TAG,"FAIL review",t);}
        },650);
    }
    public void onActivityCreated(Activity a,Bundle b){}
    public void onActivityStarted(Activity a){}
    public void onActivityPaused(Activity a){}
    public void onActivityStopped(Activity a){}
    public void onActivitySaveInstanceState(Activity a,Bundle b){}
    public void onActivityDestroyed(Activity a){}
    @Override protected void onDestroy(){getApplication().unregisterActivityLifecycleCallbacks(this);super.onDestroy();}
}
