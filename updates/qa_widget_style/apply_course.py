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
        LinearLayout list=col();
        list.setPadding(dp(14),dp(10),dp(14),dp(10));
        if(entries.isEmpty())list.addView(txt("Sin pendientes",15,MUTED,false));
        for(Task task:entries){
            TextView title=txt(task.title,15,INK,true);
            title.setPadding(0,dp(9),0,dp(3));
            list.addView(title);
            if(task.due>0)list.addView(txt("Entrega: "+TaskLogic.when(task.due),13,MUTED,false));
            space(list,9);
        }
        scheduleDialog().setTitle((evaluations?"Evaluaciones":"Tareas")+" · "+course)
            .setView(list).setPositiveButton("Cerrar",null).show();
    }

"""+marker)
p.write_text(s)
