from pathlib import Path
p=Path("AgendaClara/app/src/debug/java/pe/agendaclara/app/SyllabusInsetsProbe.java")
s=p.read_text()
a='''        if(a instanceof SyllabusImportActivity)
            a.getWindow().getDecorView().postDelayed(()->check(a),500);'''
assert s.count(a)==1
s=s.replace(a,a+'''
        if(a instanceof ScheduleActivity)
            a.getWindow().getDecorView().postDelayed(()->checkPhoto(a),500);''')
a='''            else {Log.i(TAG,"SYLLABUS_INSETS_PASS");finish();}'''
assert s.count(a)==1
s=s.replace(a,'''            else {
                Log.i(TAG,"SYLLABUS_INSETS_PASS");
                getWindow().getDecorView().postDelayed(()->startActivity(new Intent(this,ScheduleActivity.class)
                    .putExtra("new_from_photo",true)),200);
            }''')
a='    @Override protected void onDestroy()'
assert s.count(a)==1
s=s.replace(a,'''    private static View described(View v,String description){
        if(description.equals(v.getContentDescription()))return v;
        if(v instanceof ViewGroup){
            ViewGroup g=(ViewGroup)v;
            for(int i=0;i<g.getChildCount();i++){
                View f=described(g.getChildAt(i),description);if(f!=null)return f;
            }
        }
        return null;
    }
    private void checkPhoto(Activity a){
        try {
            View root=a.getWindow().getDecorView();
            android.widget.ImageButton back=(android.widget.ImageButton)described(root,"Volver");
            android.widget.ImageButton help=(android.widget.ImageButton)described(root,"Ayuda del horario");
            TextView heading=find(root,"Crear desde foto");
            if(heading==null||back==null||help==null)throw new AssertionError("Missing photo navigation");
            int min=WindowLayout.dp(a,48),image=WindowLayout.dp(a,27);
            int[] b=new int[2],h=new int[2],t=new int[2];
            back.getLocationOnScreen(b);help.getLocationOnScreen(h);heading.getLocationOnScreen(t);
            for(android.widget.ImageButton v:new android.widget.ImageButton[]{back,help}){
                if(v.getWidth()<min||v.getHeight()<min||v.getWidth()-v.getPaddingLeft()-v.getPaddingRight()<image
                    ||v.getDrawable()==null||!v.isClickable()||!v.isFocusable())
                    throw new AssertionError("Navigation target is too small");
            }
            if(b[0]+back.getWidth()>t[0]||t[0]+heading.getWidth()>h[0])
                throw new AssertionError("Navigation overlaps heading");
            if(!back.performClick()||!a.isFinishing())throw new AssertionError("Back did not close new photo flow");
            Log.i(TAG,"PHOTO_NAVIGATION_PASS");
            finish();
        }catch(Throwable t){
            Log.e(TAG,"SYLLABUS_INSETS_FAIL",t);a.finish();finish();
        }
    }
'''+a)
p.write_text(s)
