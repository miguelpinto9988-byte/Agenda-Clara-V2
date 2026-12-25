from pathlib import Path
p=Path("AgendaClara/app/src/debug/java/pe/agendaclara/app/BlockPhotoProbe.java")
s=p.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b,1)
edit('''    private boolean delivered;''','''    private boolean delivered,cancelMode;''')
edit('''        if(getIntent().getBooleanExtra("cancelTest",false)){
            try(java.io.InputStream''','''        if(getIntent().getBooleanExtra("cancelTest",false)){
            cancelMode=true;
            getApplication().registerActivityLifecycleCallbacks(this);
            try(java.io.InputStream''')
edit('''            finish();return;
        }
        if(getIntent().getBooleanExtra("checkCancel",false)){''','''            return;
        }
        if(getIntent().getBooleanExtra("checkCancel",false)){''')
edit('''        delivered=true;
        activity.getWindow().getDecorView().postDelayed(()->{''','''        delivered=true;
        if(cancelMode){checkProgress(activity,0);return;}
        activity.getWindow().getDecorView().postDelayed(()->{''')
anchor='''    private static String row(ScheduleEntry e){'''
helper='''    private String visibleText(android.view.View v){
        if(v instanceof android.widget.TextView)return ((android.widget.TextView)v).getText().toString();
        if(v instanceof android.view.ViewGroup){
            android.view.ViewGroup group=(android.view.ViewGroup)v;
            StringBuilder b=new StringBuilder();
            for(int i=0;i<group.getChildCount();i++)b.append(visibleText(group.getChildAt(i))).append(' ');
            return b.toString();
        }
        return "";
    }
    private void checkProgress(Activity activity,int attempt){
        if(attempt>=100){Log.e(TAG,"FAIL progress control never reached counted state");return;}
        activity.getWindow().getDecorView().postDelayed(()->{
            try{
                Field f=ScheduleActivity.class.getDeclaredField("individualProgress");f.setAccessible(true);
                AlertDialog dialog=(AlertDialog)f.get(activity);
                if(dialog==null||!dialog.isShowing()||dialog.getWindow()==null){
                    if(attempt%10==0)Log.i(TAG,"PROGRESS_WAIT "+attempt);
                    checkProgress(activity,attempt+1);return;
                }
                String text=visibleText(dialog.getWindow().getDecorView());
                if(!text.contains("Recuadros revisados:")){
                    if(attempt%10==0)Log.i(TAG,"PROGRESS_INITIAL "+attempt);
                    checkProgress(activity,attempt+1);return;
                }
                android.widget.Button cancel=dialog.getButton(AlertDialog.BUTTON_NEGATIVE);
                if(cancel==null||!cancel.isShown()||!cancel.isEnabled())throw new AssertionError("Cancel button unavailable");
                Log.i(TAG,"PROGRESS_VISIBLE");
                if(!cancel.performClick())throw new AssertionError("Cancel action did not run");
                new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
                    try{
                        Field io=ScheduleActivity.class.getDeclaredField("io");io.setAccessible(true);
                        java.util.concurrent.ExecutorService worker=(java.util.concurrent.ExecutorService)io.get(activity);
                        if(!worker.isShutdown()||(!activity.isFinishing()&&!activity.isDestroyed()))
                            throw new AssertionError("Cancellation did not stop worker and close activity");
                        Log.i(TAG,"CANCEL_UI_PASS");finish();
                    }catch(Throwable t){Log.e(TAG,"FAIL",t);}
                },350);
            }catch(Throwable t){Log.e(TAG,"FAIL",t);}
        },200);
    }
'''
edit(anchor,helper+anchor)
p.write_text(s)
