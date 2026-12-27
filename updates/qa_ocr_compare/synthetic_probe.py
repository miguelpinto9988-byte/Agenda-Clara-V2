from pathlib import Path
p=Path('AgendaClara/app/src/debug/java/pe/agendaclara/app/BlockPhotoProbe.java')
s=p.read_text()
def edit(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new,1)
edit('''        super.onCreate(state);
        getApplication().registerActivityLifecycleCallbacks(this);''','''        super.onCreate(state);
        if(getIntent().getBooleanExtra("verifySaved",false)){verifySaved();return;}
        getApplication().registerActivityLifecycleCallbacks(this);''')
edit('''                    chosen.add(i%2==0);
                    if(i%2==0)approved.add(parsed.candidates.get(i).copy());''','''                    boolean select=!ScheduleParser.fold(parsed.candidates.get(i).course).contains("investigacion");
                    chosen.add(select);
                    if(select)approved.add(parsed.candidates.get(i).copy());''')
edit('''                Method m=ScheduleActivity.class.getDeclaredMethod("confirmPhotoGroupSummary",ArrayList.class,Runnable.class);
                m.setAccessible(true);m.invoke(activity,approved,(Runnable)()->Log.i(TAG,"CONFIRMED_ALL"));''','''                if(approved.size()!=4||parsed.candidates.size()!=6)throw new AssertionError("Expected 4 included, 2 excluded");
                for(String field:new String[]{"photoFirst","profileId","detectedTitle"}){
                    Field v=ScheduleActivity.class.getDeclaredField(field);v.setAccessible(true);
                    if(field.equals("photoFirst"))v.setBoolean(activity,true);
                    else v.set(activity,field.equals("profileId")?"":"QA Horario Sintético");
                }
                Method m=ScheduleActivity.class.getDeclaredMethod("confirmPhotoGroupSummary",ArrayList.class,Runnable.class);
                Method preview=ScheduleActivity.class.getDeclaredMethod("showSchedulePreview",ArrayList.class);
                m.setAccessible(true);preview.setAccessible(true);
                m.invoke(activity,approved,(Runnable)()->{
                    try{
                        int tendencias=0,historia=0;
                        org.json.JSONArray expected=new org.json.JSONArray();
                        for(ScheduleEntry e:approved){
                            String n=ScheduleParser.fold(e.course);
                            if(n.contains("tendencias"))tendencias++;
                            if(n.contains("historia"))historia++;
                            if(n.contains("investigacion"))throw new AssertionError("Unchecked session leaked");
                            expected.put(row(e));
                        }
                        if(tendencias!=3||historia!=1)throw new AssertionError("Automatic yes/no and manual unrelated merge were not persisted in draft");
                        if(ScheduleCourseRecognition.compare("Historia","Tendencias educativas")!=ScheduleCourseRecognition.Relation.DIFFERENT)
                            throw new AssertionError("Manual test subjects unexpectedly similar");
                        java.nio.file.Files.write(new java.io.File(getFilesDir(),"qa-save-expected.json").toPath(),
                            expected.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        Log.i(TAG,"CONFIRMED_ALL");
                        preview.invoke(activity,approved);
                    }catch(Throwable t){Log.e(TAG,"FAIL",t);}
                });''')
edit('''    public void onActivityCreated(Activity a,Bundle b){}''','''    private static String row(ScheduleEntry e){
        return e.course+"|"+e.day+"|"+e.start+"|"+e.end+"|"+e.room;
    }
    private void verifySaved(){
        try{
            AcademicSchedules.Profile profile=null;
            for(AcademicSchedules.Profile p:AcademicSchedules.all(this))
                if(p.name.equals("QA Horario Sintético")){if(profile!=null)throw new AssertionError("duplicate profile");profile=p;}
            if(profile==null)throw new AssertionError("Synthetic schedule not saved");
            org.json.JSONArray expected=new org.json.JSONArray(new String(java.nio.file.Files.readAllBytes(
                new java.io.File(getFilesDir(),"qa-save-expected.json").toPath()),java.nio.charset.StandardCharsets.UTF_8));
            java.util.ArrayList<String> want=new java.util.ArrayList<>(),got=new java.util.ArrayList<>();
            for(int i=0;i<expected.length();i++)want.add(expected.getString(i));
            for(ScheduleEntry e:ScheduleDatabase.get(this).all(profile.id))got.add(row(e));
            java.util.Collections.sort(want);java.util.Collections.sort(got);
            if(want.size()!=4||!want.equals(got))throw new AssertionError("Saved course/day/start/end/room mismatch");
            Log.i(TAG,"REOPEN_PASS 4 included, 2 excluded, 2 distinct course names after inline and manual decisions, exact fields after process restart");
        }catch(Throwable t){Log.e(TAG,"FAIL",t);}
        finish();
    }
    public void onActivityCreated(Activity a,Bundle b){}''')
p.write_text(s)

s=p.read_text()
a='''        if(getIntent().getBooleanExtra("verifySaved",false)){verifySaved();return;}'''
assert s.count(a)==1
s=s.replace(a,a+'''
        if(getIntent().getBooleanExtra("cancelTest",false)){
            try(java.io.InputStream src=getAssets().open("qa_schedule_photo.png")){
                java.io.File sample=new java.io.File(getCacheDir(),"qa-ocr-fixture-1.jpg");
                java.nio.file.Files.copy(src,sample.toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                startActivity(new Intent(this,ScheduleActivity.class)
                    .putExtra("new_from_photo",true).putExtra("qa_cache_fixture",sample.getName()));
            }catch(Exception e){Log.e(TAG,"FAIL",e);}
            finish();return;
        }
        if(getIntent().getBooleanExtra("checkCancel",false)){
            if(AcademicSchedules.all(this).isEmpty())Log.i(TAG,"CANCEL_PASS no schedule was created");
            else Log.e(TAG,"FAIL cancel created a schedule");
            finish();return;
        }''')
p.write_text(s)
