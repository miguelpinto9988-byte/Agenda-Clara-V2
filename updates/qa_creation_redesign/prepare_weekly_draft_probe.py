from pathlib import Path
p=Path("AgendaClara/app/src/debug/java/pe/agendaclara/app/SyllabusInsetsProbe.java")
s=p.read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b,1)
replace('    private boolean manual;', '''    private boolean manual;
    private boolean testedWeeklyDraft;''')
replace('''        if(a instanceof ScheduleActivity)
            a.getWindow().getDecorView().postDelayed(()->checkPhoto(a),500);''','''        if(a instanceof ScheduleActivity){
            a.getWindow().getDecorView().postDelayed(()->{
                if(a.getIntent().getBooleanExtra("new_manual",false))checkWeeklyDraft(a);
                else checkPhoto(a);
            },500);
        }''')
replace('''            Log.i(TAG,"PHOTO_NAVIGATION_PASS");
            finish();''','''            Log.i(TAG,"PHOTO_NAVIGATION_PASS");
            getWindow().getDecorView().postDelayed(()->startActivity(new Intent(this,ScheduleActivity.class)
                .putExtra("new_manual",true)),250);''')
replace('    @Override protected void onDestroy()', '''    private void checkWeeklyDraft(Activity a){
        if(testedWeeklyDraft)return;
        testedWeeklyDraft=true;
        try{
            View decor=a.getWindow().getDecorView();
            String[] days={"Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"};
            for(String day:days)
                if(described(decor,"Agregar clase el "+day)==null)
                    throw new AssertionError("Missing editable weekday "+day);
            View monday=described(decor,"Agregar clase el Lunes");
            int hour=WindowLayout.dp(a,49);
            if(monday.getWidth()<=0||monday.getHeight()<hour*3)
                throw new AssertionError("Draft calendar not measured");
            int before=ScheduleDatabase.get(a).all().size();
            long now=android.os.SystemClock.uptimeMillis();
            float x=monday.getWidth()/2f;
            float y=hour*2+hour/2f+1; // default grid opens 07:00; target 09:30.
            android.view.MotionEvent down=android.view.MotionEvent.obtain(now,now,android.view.MotionEvent.ACTION_DOWN,x,y,0);
            android.view.MotionEvent up=android.view.MotionEvent.obtain(now,now+30,android.view.MotionEvent.ACTION_UP,x,y,0);
            try{
                if(!monday.dispatchTouchEvent(down)||!monday.dispatchTouchEvent(up))
                    throw new AssertionError("Editable block ignored touch");
            }finally{down.recycle();up.recycle();}
            decor.postDelayed(()->{
                if(a.isFinishing()||a.hasWindowFocus()){
                    failWeekly(a,new AssertionError("Touch did not open a dialog"));return;
                }
                Log.i(TAG,"WEEK_DRAFT_OPEN_0930");
                final int[] poll={0};
                final Runnable[] awaitCancel=new Runnable[1];
                awaitCancel[0]=()->{
                    try{
                        if(a.isFinishing())throw new AssertionError("Back left the draft screen");
                        if(a.hasWindowFocus()){
                            if(ScheduleDatabase.get(a).all().size()!=before)
                                throw new AssertionError("Cancel changed persisted classes");
                            if(described(decor,"Agregar clase el Domingo")==null)
                                throw new AssertionError("Back did not restore the calendar");
                            Log.i(TAG,"WEEK_DRAFT_RETURN_PASS");
                            a.finish();finish();return;
                        }
                        if(++poll[0]>80)throw new AssertionError("Timed out waiting for cancel");
                        decor.postDelayed(awaitCancel[0],250);
                    }catch(Throwable t){failWeekly(a,t);}
                };
                decor.postDelayed(awaitCancel[0],250);
            },350);
        }catch(Throwable problem){failWeekly(a,problem);}
    }
    private void failWeekly(Activity a,Throwable t){
        Log.e(TAG,"WEEK_DRAFT_FAIL",t);a.finish();finish();
    }
'''+ '    @Override protected void onDestroy()')
p.write_text(s)
