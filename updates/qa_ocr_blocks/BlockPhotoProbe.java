package pe.agendaclara.app;

import android.app.*;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.os.Bundle;
import android.util.Log;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.TextRecognizer;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;
import java.lang.reflect.*;
import java.util.*;

public class BlockPhotoProbe extends Activity implements Application.ActivityLifecycleCallbacks {
    private ScheduleParser.Result parsed;
    private boolean delivered;
    private static final String TAG="BlockPhotoQA";
    @Override protected void onCreate(Bundle state){
        super.onCreate(state);
        getApplication().registerActivityLifecycleCallbacks(this);
        new Thread(()->{
            try{
                Bitmap photo=BitmapFactory.decodeStream(getAssets().open("qa_schedule_photo.png"));
                try(TextRecognizer scanner=TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
                    SchedulePhotoRecognition.Scan scan=SchedulePhotoRecognition.process(getApplicationContext(),photo,scanner)){
                    parsed=scan.result;
                    boolean course=false,history=false,blocks=false;
                    for(ScheduleEntry e:parsed.candidates){
                        String n=ScheduleParser.fold(e.course);
                        if(n.contains("tendencias educativas"))course=true;
                        if(n.contains("historia de la educacion"))history=true;
                    }
                    for(String notice:parsed.uncertain)if(notice.contains("recuadros individualmente"))blocks=true;
                    if(!course||!history||!blocks)throw new AssertionError("Photo did not recover verified full course names / independent reads");
                    Log.i(TAG,"PHOTO_PASS "+parsed.candidates.size());
                }finally{photo.recycle();}
                runOnUiThread(()->startActivity(new Intent(this,ScheduleActivity.class)));
            }catch(Throwable t){Log.e(TAG,"FAIL",t);}
        }).start();
    }
    @Override public void onActivityResumed(Activity activity){
        if(!(activity instanceof ScheduleActivity)||delivered)return;
        delivered=true;
        activity.getWindow().getDecorView().postDelayed(()->{
            try{
                Field d=ScheduleActivity.class.getDeclaredField("detected");d.setAccessible(true);d.set(activity,parsed);
                Field c=ScheduleActivity.class.getDeclaredField("chosen");c.setAccessible(true);
                @SuppressWarnings("unchecked") ArrayList<Boolean> chosen=(ArrayList<Boolean>)c.get(activity);
                chosen.clear();
                ArrayList<ScheduleEntry> approved=new ArrayList<>();
                for(int i=0;i<parsed.candidates.size();i++){
                    chosen.add(i%2==0);
                    if(i%2==0)approved.add(parsed.candidates.get(i).copy());
                }
                Method m=ScheduleActivity.class.getDeclaredMethod("confirmPhotoGroupSummary",ArrayList.class,Runnable.class);
                m.setAccessible(true);m.invoke(activity,approved,(Runnable)()->Log.i(TAG,"CONFIRMED_ALL"));
                Log.i(TAG,"SUMMARY_OPEN "+approved.size()+"/"+parsed.candidates.size());
            }catch(Throwable t){Log.e(TAG,"FAIL",t);}
        },800);
    }
    public void onActivityCreated(Activity a,Bundle b){}
    public void onActivityStarted(Activity a){}
    public void onActivityPaused(Activity a){}
    public void onActivityStopped(Activity a){}
    public void onActivitySaveInstanceState(Activity a,Bundle b){}
    public void onActivityDestroyed(Activity a){}
    @Override protected void onDestroy(){getApplication().unregisterActivityLifecycleCallbacks(this);super.onDestroy();}
}
