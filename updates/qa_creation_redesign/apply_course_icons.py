from pathlib import Path
import re
from xml.etree import ElementTree

root=Path("AgendaClara/app/src/main")
java=root/"java/pe/agendaclara/app"
res=root/"res/layout"
here=Path(__file__).resolve().parent

def edit(p,*changes):
    s=p.read_text()
    for old,new in changes:
        count=s.count(old)
        assert count==1,(p.name,count,old[:140])
        s=s.replace(old,new,1)
    p.write_text(s)

for name in ("CourseIconPolicy.java","CourseIconAppearance.java"):
    (java/name).write_text((here/name).read_text())

edit(java/"ScheduleEntry.java",
    ('public String course="",room="",teacher="",notes="",scheduleId="";',
     'public String course="",room="",teacher="",notes="",scheduleId="",courseIcon="";'),
    ('s.color=color;s.reminder=reminder;s.enabled=enabled;s.scheduleId=scheduleId;',
     's.color=color;s.reminder=reminder;s.enabled=enabled;s.scheduleId=scheduleId;s.courseIcon=courseIcon;'))

edit(java/"ScheduleDatabase.java",
    ('super(c,"class_schedule.db",null,2);','super(c,"class_schedule.db",null,3);'),
    ('    @Override public void onCreate(SQLiteDatabase db){',
     '''    private static void createCourseIcons(SQLiteDatabase db){
        db.execSQL("CREATE TABLE IF NOT EXISTS course_icons (schedule_id TEXT NOT NULL, course_key TEXT NOT NULL, icon TEXT NOT NULL, PRIMARY KEY(schedule_id,course_key))");
    }
    @Override public void onCreate(SQLiteDatabase db){
        createCourseIcons(db);'''),
    ('    @Override public void onUpgrade(SQLiteDatabase db,int old,int current){',
     '''    @Override public void onUpgrade(SQLiteDatabase db,int old,int current){
        if(old<3)createCourseIcons(db);'''),
    ('    private static boolean allowedReminder(int n){',
     '''    private static String iconFor(SQLiteDatabase db,String scheduleId,String name){
        String key=ScheduleCourseColors.identity(name);
        if(scheduleId==null||scheduleId.isEmpty()||key.isEmpty())return "";
        try(Cursor c=db.query("course_icons",new String[]{"icon"},
            "schedule_id=? AND course_key=?",new String[]{scheduleId,key},null,null,null)){
            return c.moveToFirst()?c.getString(0):"";
        }
    }
    public synchronized String courseIcon(String scheduleId,String name){
        return iconFor(getReadableDatabase(),scheduleId,name);
    }
    private static boolean applyIcon(SQLiteDatabase db,String scheduleId,String name,String choice){
        String key=ScheduleCourseColors.identity(name);
        if(scheduleId==null||scheduleId.isEmpty()||key.isEmpty()||!CourseIconPolicy.draftChoice(choice))
            return false;
        if(CourseIconPolicy.AUTO.equals(choice)){
            db.delete("course_icons","schedule_id=? AND course_key=?",new String[]{scheduleId,key});
            return true;
        }
        ContentValues cv=new ContentValues();cv.put("schedule_id",scheduleId);cv.put("course_key",key);cv.put("icon",choice);
        if(db.insertWithOnConflict("course_icons",null,cv,SQLiteDatabase.CONFLICT_REPLACE)<0)
            throw new IllegalStateException("No se guardó el ícono");
        return true;
    }
    public synchronized boolean saveCourseIcon(String scheduleId,String name,String choice){
        if(scheduleId==null||scheduleId.isEmpty()||!CourseIconPolicy.draftChoice(choice))return false;
        SQLiteDatabase db=getWritableDatabase();
        db.beginTransaction();
        try{
            // Do not create course appearance records for an unsaved draft.
            for(ScheduleEntry s:all(scheduleId)){
                if(!ScheduleCourseColors.same(s.course,name))continue;
                boolean saved=applyIcon(db,scheduleId,name,choice);
                if(saved)db.setTransactionSuccessful();
                return saved;
            }
            return false;
        }finally{db.endTransaction();}
    }
    private static boolean allowedReminder(int n){'''),
    ('''        if(s.id==0){
            s.id=db.insert("sessions",null,cv);
            return s.id>0;
        }
        return db.update("sessions",cv,"id=?",new String[]{Long.toString(s.id)})==1;''',
     '''        db.beginTransaction();
        try{
            long inserted=s.id==0?db.insert("sessions",null,cv):0;
            boolean saved=s.id==0?inserted>0:db.update("sessions",cv,"id=?",
                new String[]{Long.toString(s.id)})==1;
            if(!saved)return false;
            applyIcon(db,s.scheduleId,s.course,s.courseIcon);
            db.setTransactionSuccessful();
            if(inserted>0)s.id=inserted;
            return true;
        }finally{db.endTransaction();}'''),
    ('''        if(scheduleId!=null&&!scheduleId.isEmpty())
            getWritableDatabase().delete("sessions","schedule_id=?",new String[]{scheduleId});''',
     '''        if(scheduleId!=null&&!scheduleId.isEmpty()){
            SQLiteDatabase db=getWritableDatabase();db.beginTransaction();
            try{
                db.delete("sessions","schedule_id=?",new String[]{scheduleId});
                db.delete("course_icons","schedule_id=?",new String[]{scheduleId});
                db.setTransactionSuccessful();
            }finally{db.endTransaction();}
        }'''),
    ('''                if(duplicate)continue;
                long id=db.insert("sessions",null,values(s));
                if(id>0){s.id=id;inserted++;existing.add(s);}''',
     '''                if(duplicate){applyIcon(db,scheduleId,s.course,s.courseIcon);continue;}
                long id=db.insert("sessions",null,values(s));
                if(id>0){
                    applyIcon(db,scheduleId,s.course,s.courseIcon);
                    s.id=id;inserted++;existing.add(s);
                }'''),
    ('''            if(count<2)throw new IllegalStateException("No hay sesiones para agrupar");
            db.setTransactionSuccessful();''',
     '''            if(count<2)throw new IllegalStateException("No hay sesiones para agrupar");
            String picked=iconFor(db,profileId,canonical);
            if(picked.isEmpty())picked=iconFor(db,profileId,first);
            if(picked.isEmpty())picked=iconFor(db,profileId,second);
            if(!picked.isEmpty())applyIcon(db,profileId,canonical,picked);
            String canonicalKey=ScheduleCourseColors.identity(canonical);
            for(String former:new String[]{first,second}){
                String formerKey=ScheduleCourseColors.identity(former);
                if(!formerKey.equals(canonicalKey))
                    db.delete("course_icons","schedule_id=? AND course_key=?",
                        new String[]{profileId,formerKey});
            }
            db.setTransactionSuccessful();'''))

edit(java/"MiDiaClassCard.java",
    ('''        int subjectIcon = selection == null ? 0 :
                IconografiaFase26.subjectDrawable(a, selection.entry.course);
        if (subjectIcon != 0) cap.setImageResource(subjectIcon);
        else AgendaReliefIcons.show(cap, "graduation");
        cap.setContentDescription(null);
        LinearLayout.LayoutParams imageSize = new LinearLayout.LayoutParams(a.dp(31), a.dp(31));''',
    '''        if(selection!=null){
            ScheduleEntry entry=selection.entry;
            CourseIconAppearance.bind(cap,entry.scheduleId,entry.course);
            cap.setPadding(a.dp(5),a.dp(5),a.dp(5),a.dp(5));
            cap.setContentDescription("Cambiar ícono de "+entry.course);
            cap.setFocusable(true);
            cap.setOnClickListener(v->CourseIconAppearance.choose(a,entry.scheduleId,entry.course,null,choice->{
                CourseIconAppearance.save(a,entry.scheduleId,entry.course,choice);
                CourseIconAppearance.bind(cap,entry.scheduleId,entry.course);
            }));
        }else {
            AgendaReliefIcons.show(cap,"graduation");
            cap.setContentDescription(null);
        }
        LinearLayout.LayoutParams imageSize = new LinearLayout.LayoutParams(a.dp(48), a.dp(48));'''))

for layout in ("widget_academic_day.xml","widget_academic_day_compact.xml"):
    p=res/layout
    s=p.read_text()
    counter=[0]
    def tag(m):
        counter[0]+=1
        return '<ImageView android:id="@+id/academic_day_course_icon_'+str(counter[0])+'"'+m.group(1)+' android:scaleType="fitCenter" android:contentDescription="@null" />'
    s=re.sub(r'<ImageView( android:layout_width="43dp" android:layout_height="43dp" android:src="@drawable/(?:agenda_art_events|agenda_art_cat_estudios)" android:layout_marginStart="3dp") />',tag,s)
    assert counter[0]==6,(layout,counter)
    ElementTree.fromstring(s);p.write_text(s)
edit(res/"widget_today_course.xml",
    ('<ImageView android:layout_width="34dp" android:layout_height="34dp" android:layout_marginStart="4dp"',
     '<ImageView android:id="@+id/today_course_icon" android:scaleType="fitCenter" android:layout_width="34dp" android:layout_height="34dp" android:layout_marginStart="4dp"'))
edit(java/"AcademicDayWidget.java",
    ('    private static final DateTimeFormatter DATE =',
     '''    private static final int[] ICON={R.id.academic_day_course_icon_1,R.id.academic_day_course_icon_2,
        R.id.academic_day_course_icon_3,R.id.academic_day_course_icon_4,R.id.academic_day_course_icon_5,
        R.id.academic_day_course_icon_6};
    private static final DateTimeFormatter DATE ='''),
    ('    private static void showCard(RemoteViews v,int index,ScheduleEntry entry,',
     '    private static void showCard(Context c,RemoteViews v,int index,ScheduleEntry entry,'),
    ('        v.setTextViewText(course,privateTitles?"Clase programada":entry.course);',
     '''        v.setTextViewText(course,privateTitles?"Clase programada":entry.course);
        v.setImageViewResource(ICON[index],privateTitles?R.drawable.ic_subject_general:
            CourseIconAppearance.drawable(c,entry.scheduleId,entry.course));'''),
    ('        v.setTextViewText(R.id.academic_day_course,title);',
     '''        v.setTextViewText(R.id.academic_day_course,title);
        v.setImageViewResource(ICON[0],R.drawable.ic_subject_general);'''),
    ('showCard(v,i,today.get(i),','showCard(c,v,i,today.get(i),'),
    ('showCard(v,0,next.entry,','showCard(c,v,0,next.entry,'))
edit(java/"AcademicWeekWidget.java",
    ('                    v.setTextViewText(R.id.today_course_name,privacy?"Clase programada":entry.course);',
     '''                    v.setTextViewText(R.id.today_course_name,privacy?"Clase programada":entry.course);
                    v.setImageViewResource(R.id.today_course_icon,privacy?R.drawable.ic_subject_general:
                        CourseIconAppearance.drawable(c,entry.scheduleId,entry.course));'''))
