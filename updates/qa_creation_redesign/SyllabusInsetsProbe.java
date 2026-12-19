package pe.agendaclara.app;

import android.app.Activity;
import android.app.Application;
import android.content.Intent;
import android.graphics.Insets;
import android.os.Bundle;
import android.util.Log;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.widget.Button;
import android.widget.TextView;

public final class SyllabusInsetsProbe extends Activity implements Application.ActivityLifecycleCallbacks {
    private static final String TAG="AgendaInsetsQA";
    private boolean manual;
    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        getApplication().registerActivityLifecycleCallbacks(this);
        start(false);
    }
    private void start(boolean manual){
        this.manual=manual;
        startActivity(new Intent(this,SyllabusImportActivity.class).putExtra("manual",manual));
    }
    @Override public void onActivityResumed(Activity a) {
        if(a instanceof SyllabusImportActivity)
            a.getWindow().getDecorView().postDelayed(()->check(a),500);
    }
    private static TextView find(View node,String label){
        if(node instanceof TextView&&label.contentEquals(((TextView)node).getText()))return (TextView)node;
        if(node instanceof ViewGroup){
            ViewGroup group=(ViewGroup)node;
            for(int i=0;i<group.getChildCount();i++){
                TextView v=find(group.getChildAt(i),label);if(v!=null)return v;
            }
        }
        return null;
    }
    private void check(Activity a){
        try{
            View root=a.getWindow().getDecorView();
            TextView title=find(root,"Exámenes y productos finales");
            TextView upload=find(root,"Subir sílabo · PDF, DOC o DOCX");
            TextView add=find(root,"Agregar examen o producto final manualmente");
            if(title==null||!(upload instanceof Button)||!(add instanceof Button))throw new AssertionError("Missing syllabus screen");
            Insets safe=a.getWindowManager().getCurrentWindowMetrics().getWindowInsets()
                .getInsetsIgnoringVisibility(WindowInsets.Type.statusBars()|WindowInsets.Type.displayCutout());
            int[] pt=new int[2];title.getLocationOnScreen(pt);
            int min=safe.top+WindowLayout.dp(a,15),max=safe.top+WindowLayout.dp(a,28);
            if(safe.top<=0||pt[1]<min||pt[1]>max)
                throw new AssertionError("Header outside safe top: y="+pt[1]+" safe="+safe.top+" expected="+min+".."+max);
            if(upload.getCompoundDrawablesRelative()[0]==null||add.getCompoundDrawablesRelative()[0]==null)
                throw new AssertionError("Missing current icon");
            Log.i(TAG,"SYLLABUS_INSETS_CASE "+(manual?"manual":"upload")+" TOP="+pt[1]+" BAR="+safe.top);
            a.finish();
            if(!manual)getWindow().getDecorView().postDelayed(()->start(true),200);
            else {Log.i(TAG,"SYLLABUS_INSETS_PASS");finish();}
        }catch(Throwable t){
            Log.e(TAG,"SYLLABUS_INSETS_FAIL",t);a.finish();finish();
        }
    }
    @Override protected void onDestroy(){getApplication().unregisterActivityLifecycleCallbacks(this);super.onDestroy();}
    @Override public void onActivityCreated(Activity a,Bundle b){}
    @Override public void onActivityStarted(Activity a){}
    @Override public void onActivityPaused(Activity a){}
    @Override public void onActivityStopped(Activity a){}
    @Override public void onActivitySaveInstanceState(Activity a,Bundle b){}
    @Override public void onActivityDestroyed(Activity a){}
}
