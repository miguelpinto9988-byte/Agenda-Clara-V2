from pathlib import Path
root=Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
def edit(file,old,new,count=1):
    p=root/file
    s=p.read_text()
    assert s.count(old)==count,(file,s.count(old),old[:160])
    p.write_text(s.replace(old,new))

edit("CourseIconAppearance.java",'    public static void bind(ImageView view,String scheduleId,String course){',
'''    static void bindButton(android.widget.Button button,String scheduleId,String course){
        Context c=button.getContext();
        android.graphics.drawable.Drawable d=c.getDrawable(drawable(c,scheduleId,course));
        if(d==null)return;
        d=d.mutate();
        int size=UiDesign.dp(c,29);d.setBounds(0,0,size,size);
        ApprovedPng.pair(button,d,8,14);
        button.setSingleLine(false);button.setMaxLines(3);
    }
    public static void bind(ImageView view,String scheduleId,String course){''')

edit("ScheduleActivity.java",'        headerIcon.setImageDrawable(ApprovedPng.drawable(this,evaluations?"exam":"task"));',
'''        CourseIconAppearance.bind(headerIcon,profileId,course);''')

edit("SyllabusImportActivity.java",'            Button pick=button(match.name+" · "+timetableName(match),false);',
'''            Button pick=button(match.name+" · "+timetableName(match),false);
            CourseIconAppearance.bindButton(pick,match.profileId,match.name);''')
edit("SyllabusImportActivity.java",'            Button pick=button(course.name+" · "+timetableName(course),false);',
'''            Button pick=button(course.name+" · "+timetableName(course),false);
            CourseIconAppearance.bindButton(pick,course.profileId,course.name);''',2)
edit("SyllabusImportActivity.java",'        courseButton.setOnClickListener(v->chooseCourseDestination());destination.addView(courseButton);',
'''        if(selectedCourse!=null)CourseIconAppearance.bindButton(courseButton,selectedCourse.profileId,selectedCourse.name);
        courseButton.setOnClickListener(v->chooseCourseDestination());destination.addView(courseButton);''')

edit("MiDiaActivitiesUi.java",'        section.addView(text(a, course, 12, 0xff27874f, true));',
'''        LinearLayout courseLabel=a.row();courseLabel.setGravity(Gravity.CENTER_VERTICAL);
        android.widget.ImageView courseArt=new android.widget.ImageView(a);
        CourseIconAppearance.bind(courseArt,next.entry.scheduleId,course);
        courseArt.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        LinearLayout.LayoutParams iconSpace=new LinearLayout.LayoutParams(a.dp(25),a.dp(25));
        iconSpace.setMarginEnd(a.dp(6));courseLabel.addView(courseArt,iconSpace);
        courseLabel.addView(text(a,course,12,0xff27874f,true),new LinearLayout.LayoutParams(0,-2,1));
        section.addView(courseLabel);''')
# Backup compatibility: a missing style remains automatic; old readers ignore the new optional key.
edit("ScheduleBackup.java",'                    .put("enabled",s.enabled));',
'''                    .put("enabled",s.enabled)
                    .put("courseIcon",ScheduleDatabase.get(context).courseIcon(s.scheduleId,s.course)));''')
edit("ScheduleBackup.java",'            s.scheduleId=item.optString("scheduleId","");',
'''            s.scheduleId=item.optString("scheduleId","");
            String icon=item.optString("courseIcon","");
            s.courseIcon=CourseIconPolicy.valid(icon)?icon:"";''')
