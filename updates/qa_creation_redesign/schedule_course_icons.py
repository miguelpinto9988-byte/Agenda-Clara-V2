from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/ScheduleActivity.java")
source=p.read_text()

def sub(old,new):
    global source
    count=source.count(old)
    assert count==1,(count,old[:180])
    source=source.replace(old,new,1)

sub('    private void review(){LinearLayout top=card();',
'''    private ImageView courseMark(ScheduleEntry item,boolean editable,Runnable after){
        ImageView icon=new ImageView(this);
        CourseIconAppearance.bindDraft(icon,profileId,item.course,item.courseIcon);
        icon.setContentDescription(editable?"Cambiar ícono de "+item.course:null);
        if(!editable){
            icon.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            return icon;
        }
        icon.setPadding(dp(5),dp(5),dp(5),dp(5));icon.setFocusable(true);
        icon.setOnClickListener(v->CourseIconAppearance.choose(this,profileId,item.course,item.courseIcon,choice->{
            if(item.id>0){
                CourseIconAppearance.save(this,profileId,item.course,choice);
            }else{
                item.courseIcon=choice;
                shareDraftCourseIcon(item.course,choice);
            }
            CourseIconAppearance.bindDraft(icon,profileId,item.course,item.courseIcon);
            if(after!=null)after.run();
        }));
        return icon;
    }
    private void shareDraftCourseIcon(String course,String choice){
        if(detected==null||!CourseIconPolicy.draftChoice(choice))return;
        for(ScheduleEntry other:detected.candidates)
            if(ScheduleCourseColors.same(course,other.course))other.courseIcon=choice;
    }
    private void review(){LinearLayout top=card();''')
sub('setOnCheckedChangeListener((b,checked)->chosen.set(index,checked));c.addView(ok);',
'''setOnCheckedChangeListener((b,checked)->chosen.set(index,checked));
            LinearLayout courseLine=row();courseLine.setGravity(Gravity.CENTER_VERTICAL);
            courseLine.addView(courseMark(s,true,()->show(5)),new LinearLayout.LayoutParams(dp(48),dp(48)));
            courseLine.addView(ok,new LinearLayout.LayoutParams(0,-2,1));c.addView(courseLine);''')
sub('        EditText course=field("Nombre del curso",current.course,form,false);',
'''        form.addView(txt("Nombre e ícono del curso",13,INK,true));space(form,5);
        LinearLayout titleRow=row();titleRow.setGravity(Gravity.CENTER_VERTICAL);
        EditText course=new EditText(this);course.setText(current.course);course.setSingleLine(true);
        course.setTextSize(14);course.setTextColor(INK);course.setPadding(dp(13),dp(11),dp(13),dp(11));
        UiDesign.input(course);course.setHint("Nombre del curso");
        final String[] pickedIcon={current.courseIcon};
        ImageView symbol=new ImageView(this);symbol.setPadding(dp(7),dp(7),dp(7),dp(7));
        symbol.setContentDescription("Cambiar ícono del curso");
        symbol.setBackground(UiDesign.tintedBackground(this,BLUE,11,13));symbol.setFocusable(true);
        CourseIconAppearance.bindDraft(symbol,profileId,current.course,pickedIcon[0]);
        symbol.setOnClickListener(v->{
            String name=course.getText().toString().trim();
            CourseIconAppearance.choose(this,profileId,name,pickedIcon[0],choice->{
                pickedIcon[0]=choice;
                CourseIconAppearance.bindDraft(symbol,profileId,name,choice);
            });
        });
        titleRow.addView(symbol,new LinearLayout.LayoutParams(dp(50),dp(50)));
        LinearLayout.LayoutParams courseWidth=new LinearLayout.LayoutParams(0,-2,1);
        courseWidth.setMarginStart(dp(7));titleRow.addView(course,courseWidth);form.addView(titleRow);space(form,11);''')
sub('''            public void onTextChanged(CharSequence s,int st,int before,int count){
                if(manuallyColored[0])return;''',
'''            public void onTextChanged(CharSequence s,int st,int before,int count){
                CourseIconAppearance.bindDraft(symbol,profileId,s.toString(),pickedIcon[0]);
                if(manuallyColored[0])return;''')
sub('                s.course=course.getText().toString().trim();',
'''                s.course=course.getText().toString().trim();s.courseIcon=pickedIcon[0];''')
sub('''                    ScheduleCourseColors.align(detected.candidates,ScheduleDatabase.get(this).all(profileId));
                }else{
                    ScheduleEntry first=additions.get(0);''',
'''                    shareDraftCourseIcon(additions.get(0).course,pickedIcon[0]);
                    ScheduleCourseColors.align(detected.candidates,ScheduleDatabase.get(this).all(profileId));
                }else{
                    ScheduleEntry first=additions.get(0);''')
sub('''                    current.color=first.color;current.reminder=first.reminder;''',
'''                    current.color=first.color;current.reminder=first.reminder;current.courseIcon=first.courseIcon;''')
sub('''                dialog.dismiss();notificationPermission();toast("Horarios del curso guardados");''',
'''                AcademicWidgetSync.request(this);
                dialog.dismiss();notificationPermission();toast("Horarios del curso guardados");''')
sub('''        detected=null;detectedTitle="";
        manualMode=false;photoSaving=false;''',
'''        detected=null;detectedTitle="";
        manualMode=false;photoSaving=false;
        AcademicWidgetSync.request(this);''')
sub('''                    tile.addView(name);
                    if(item.end-item.start>=70&&lanes==1)
                        tile.addView(scheduleCaption(ScheduleEntry.clock(item.start),8,ink,false));''',
'''                    int duration=item.end-item.start;
                    if(duration>=42&&lanes==1){
                        ImageView art=courseMark(item,false,null);
                        tile.addView(art,new LinearLayout.LayoutParams(dp(15),dp(15)));
                    }
                    tile.addView(name);
                    if(duration>=70&&lanes==1)
                        tile.addView(scheduleCaption(ScheduleEntry.clock(item.start),8,ink,false));
                    if(duration>=110&&lanes==1&&!item.room.isEmpty()){
                        TextView where=scheduleCaption(item.room,8,ink,false);
                        where.setSingleLine(true);where.setEllipsize(android.text.TextUtils.TruncateAt.END);tile.addView(where);
                    }''')
sub('''                        ScheduleEntry.clock(item.start)+" a "+ScheduleEntry.clock(item.end));''',
'''                        ScheduleEntry.clock(item.start)+" a "+ScheduleEntry.clock(item.end)+
                        (item.room.isEmpty()?"":" · "+item.room));''')
sub('''            LinearLayout r=row();r.addView(academicArt(R.drawable.agenda_art_book,34));''',
'''            LinearLayout r=row();r.addView(courseMark(item,false,null),new LinearLayout.LayoutParams(dp(34),dp(34)));''')
sub('''r.addView(indicator,new LinearLayout.LayoutParams(dp(5),dp(66)));
            LinearLayout details''',
'''r.addView(indicator,new LinearLayout.LayoutParams(dp(5),dp(66)));
            r.addView(courseMark(s,true,()->show(3)),new LinearLayout.LayoutParams(dp(48),dp(48)));
            LinearLayout details''')
sub('''r.addView(strip,new LinearLayout.LayoutParams(dp(6),dp(76)));LinearLayout content''',
'''r.addView(strip,new LinearLayout.LayoutParams(dp(6),dp(76)));r.addView(courseMark(s,false,null),
            new LinearLayout.LayoutParams(dp(32),dp(32)));LinearLayout content''')
p.write_text(source)
