from pathlib import Path
import sys
from xml.etree import ElementTree as ET
here=Path(__file__).parent
main=Path(sys.argv[1] if len(sys.argv)>1 else "AgendaClara")/"app/src/main"
pkg=main/"java/pe/agendaclara/app"
for n in ("AcademicWeekWidget.java","CourseWidgetSelection.java"):
    (pkg/n).write_bytes((here/n).read_bytes())
n="widget_today_course.xml"
ET.parse(here/n)
(main/"res/layout"/n).write_bytes((here/n).read_bytes())
info=main/"res/xml/widget_academic_week_info.xml"
s=info.read_text()
assert s.count("@layout/widget_academic_week")==2
info.write_text(s.replace("@layout/widget_academic_week","@layout/widget_today_course"))

# Extend the schedule entry point to display the selected course's complete list.
p=pkg/"ScheduleActivity.java"
s=p.read_text()
key="dayFilter=widgetDay;displayGrid=false;displayList=false;show(2);"
assert s.count(key)==1
s=s.replace(key,key+"""
                String pendingCourse=getIntent().getStringExtra("widget_pending_course");
                if(pendingCourse!=null&&!pendingCourse.trim().isEmpty())
                    showWidgetPending(pendingCourse,getIntent().getBooleanExtra("widget_pending_evaluations",false));
""")
marker="    /** A direct launch with zero profiles"
assert s.count(marker)==1
s=s.replace(marker,"""    private void showWidgetPending(String course,boolean evaluations){
        List<Task> entries=AcademicWidgetRepository.linkedTasks(this,profileId,course,evaluations);
        final int tint=evaluations?0xffF1EAFF:0xffEAF0FF;
        final int accent=evaluations?0xff5936AA:0xff2D4DAD;
        ScrollView scroller=new WindowLayout.DialogScroll(this);
        LinearLayout list=col();
        list.setPadding(dp(16),dp(16),dp(16),dp(5));
        scroller.addView(list);
        LinearLayout banner=row();
        banner.setBackground(outline(tint,19));
        banner.setPadding(dp(12),dp(12),dp(12),dp(12));
        ImageView headerIcon=new ImageView(this);
        headerIcon.setImageDrawable(ApprovedPng.drawable(this,evaluations?"exam":"task"));
        headerIcon.setScaleType(ImageView.ScaleType.FIT_CENTER);
        headerIcon.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        banner.addView(headerIcon,new LinearLayout.LayoutParams(dp(42),dp(42)));
        LinearLayout headings=col();
        headings.addView(txt(evaluations?"Evaluaciones":"Tareas",13,accent,true));
        headings.addView(txt(course,19,INK,true));
        int count=entries.size();
        headings.addView(txt(count==0?"Sin pendientes":count==1?"1 pendiente":count+" pendientes",12,MUTED,true));
        LinearLayout.LayoutParams headingSpace=new LinearLayout.LayoutParams(0,-2,1);
        headingSpace.setMarginStart(dp(9));
        banner.addView(headings,headingSpace);
        list.addView(banner,new LinearLayout.LayoutParams(-1,-2));
        if(entries.isEmpty()){
            TextView empty=txt("No hay entregas pendientes para este curso.",14,MUTED,false);
            empty.setPadding(dp(12),dp(12),dp(12),dp(12));
            list.addView(empty);
        }
        int number=0;
        for(Task task:entries){
            LinearLayout card=row();
            card.setGravity(Gravity.TOP);
            card.setPadding(dp(11),dp(11),dp(11),dp(11));
            card.setBackground(outline(0xffFFFFFF,16));
            TextView badge=txt(Integer.toString(++number),12,accent,true);
            badge.setGravity(Gravity.CENTER);
            badge.setBackground(bg(tint,10));
            badge.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            card.addView(badge,new LinearLayout.LayoutParams(dp(28),dp(28)));
            LinearLayout text=col();
            TextView title=txt(task.title,15,INK,true);
            text.addView(title);
            if(task.due>0){
                LinearLayout date=row();
                date.setPadding(0,dp(4),0,0);
                ImageView dateIcon=new ImageView(this);
                dateIcon.setImageDrawable(ApprovedPng.drawable(this,"date"));
                dateIcon.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
                date.addView(dateIcon,new LinearLayout.LayoutParams(dp(16),dp(16)));
                TextView dateText=txt("Entrega: "+TaskLogic.when(task.due),12,accent,true);
                LinearLayout.LayoutParams dateSpace=new LinearLayout.LayoutParams(0,-2,1);
                dateSpace.setMarginStart(dp(5));
                date.addView(dateText,dateSpace);
                text.addView(date,new LinearLayout.LayoutParams(-1,-2));
            }
            LinearLayout.LayoutParams textSpace=new LinearLayout.LayoutParams(0,-2,1);
            textSpace.setMarginStart(dp(8));
            card.addView(text,textSpace);
            LinearLayout.LayoutParams cardSpace=new LinearLayout.LayoutParams(-1,-2);
            cardSpace.topMargin=dp(8);
            list.addView(card,cardSpace);
        }
        AlertDialog dialog=scheduleDialog().setView(scroller).setPositiveButton("Cerrar",null).create();
        dialog.show();
        Button close=dialog.getButton(AlertDialog.BUTTON_POSITIVE);
        close.setAllCaps(false);
        UiDesign.button(close,true);
        close.setTextColor(0xffFFFFFF);
        close.setMinWidth(dp(104));
    }

"""+marker)
p.write_text(s)
