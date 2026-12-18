from pathlib import Path
from copy import deepcopy
import xml.etree.ElementTree as ET
import sys
here=Path(__file__).parent
main=Path(sys.argv[1] if len(sys.argv)>1 else "AgendaClara")/"app/src/main"
J=main/"java/pe/agendaclara/app"
L=main/"res/layout"
NS="http://schemas.android.com/apk/res/android"
ET.register_namespace("android",NS)
def k(s):return "{"+NS+"}"+s
def find(root,id):return next(e for e in root.iter() if e.get(k("id"))=="@+id/"+id)
def write(root,file):ET.indent(root,space="  ");ET.ElementTree(root).write(file,encoding="utf-8",xml_declaration=True)
def alter(file, changes):
    p=J/file;s=p.read_text()
    for a,b in changes:
        assert s.count(a)==1,(file,a[:200],s.count(a))
        s=s.replace(a,b)
    p.write_text(s)
day_names=["academic_day_card","academic_day_course","academic_day_time","academic_day_room"]
week_names=["ac_week_card","ac_week_course","ac_week_time","ac_week_room","ac_week_status","ac_week_subject"]
for group,names in [("day",day_names),("week",week_names)]:
    f=L/f"widget_academic_{group}.xml"
    root=ET.parse(f).getroot()
    template=find(root,names[0]+"_2")
    col=next(e for e in root.iter() if template in e)
    pos=list(col).index(template)+1
    template.set(k("visibility"),"gone")
    for i in range(3,7):
        copy=deepcopy(template)
        for e in copy.iter():
            ident=e.get(k("id"),"")
            if ident.startswith("@+id/"):e.set(k("id"),ident[:-1]+str(i))
            if group=="day":
                bg=e.get(k("background"),"")
                if i%2 and bg.endswith("_mint"):e.set(k("background"),bg.replace("_mint","_lilac"))
                if i%2 and e.get(k("src"))=="@drawable/agenda_art_cat_estudios":e.set(k("src"),"@drawable/agenda_art_events")
        col.insert(pos+i-3,copy)
    if group=="week":
        col.set(k("padding"),"6dp")
        props={"id":"@+id/ac_week_overflow","layout_width":"match_parent","layout_height":"26dp","gravity":"center","textSize":"12sp","textStyle":"bold","background":"@drawable/agenda_widget_button","textColor":"#243FA6","visibility":"gone","maxLines":"1"}
        col.append(ET.Element("TextView",{k(a):b for a,b in props.items()}))
    write(root,f)
    if group=="day":
        root[0][0].set(k("layout_height"),"53dp")
        find(root,"academic_day_profile").set(k("visibility"),"gone")
        find(root,"academic_day_cap_front").set(k("layout_marginTop"),"9dp")
        find(root,"academic_day_cap_front").set(k("layout_width"),"34dp")
        find(root,"academic_day_cap_front").set(k("layout_height"),"34dp")
        write(root,L/"widget_academic_day_compact.xml")
def arrays(names, day):
    result=""
    for name in names:
        label=name.split("_")[-1].upper()
        ids=[name if x==1 and day and label!="CARD" else name+"_"+str(x) for x in range(1,7)]
        result+="    private static final int[] "+label+"={"+",".join("R.id."+s for s in ids)+"};\n"
    return result

alter("AcademicDayWidget.java",[
 ("    private static final DateTimeFormatter DATE =",arrays(day_names,True)+"    private static final DateTimeFormatter DATE ="),
 ("""        int card=index==0?R.id.academic_day_card_1:R.id.academic_day_card_2;
        int course=index==0?R.id.academic_day_course:R.id.academic_day_course_2;
        int time=index==0?R.id.academic_day_time:R.id.academic_day_time_2;
        int room=index==0?R.id.academic_day_room:R.id.academic_day_room_2;""","        int card=CARD[index],course=COURSE[index],time=TIME[index],room=ROOM[index];"),
 ("""        v.setViewVisibility(R.id.academic_day_card_2,View.GONE);
        v.setTextViewText(R.id.academic_day_course,title);""","""        for(int i=1;i<CARD.length;i++)v.setViewVisibility(CARD[i],View.GONE);
        v.setTextViewText(R.id.academic_day_cta,"Ver horario");
        v.setTextViewText(R.id.academic_day_course,title);"""),
 ("""        RemoteViews v=new RemoteViews(c.getPackageName(),R.layout.widget_academic_day);""","""        Bundle options=m.getAppWidgetOptions(id);
        int height=options==null?250:options.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT,250);
        RemoteViews v=new RemoteViews(c.getPackageName(),
            height<210?R.layout.widget_academic_day_compact:R.layout.widget_academic_day);"""),
 ("""        v.setViewVisibility(R.id.academic_day_card_2,View.GONE);
        v.setTextViewText(R.id.academic_day_tasks_label,"0 clases hoy");""","""        for(int i=1;i<CARD.length;i++)v.setViewVisibility(CARD[i],View.GONE);
        v.setTextViewText(R.id.academic_day_tasks_label,"0 clases hoy");"""),
 ("""        Bundle options=m.getAppWidgetOptions(id);
        int height=options==null?250:options.getInt(
            AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT,250);
        boolean compact=height<210;
""",""),
 ("""                    int count=Math.min(compact?1:2,today.size());""","""                    int count=AcademicWidgetCapacity.day(height,today.size());
                    if(today.size()>count)v.setTextViewText(R.id.academic_day_cta,AcademicWidgetCapacity.more(today.size()-count));"""),
 ('                .putExtra("profile_id",profile.id)','                .putExtra("profile_id",profile.id)\n                .putExtra("widget_schedule_day",date.getDayOfWeek().getValue())'),
 ("""                R.id.academic_day_arrow,R.id.academic_day_card_1,
                R.id.academic_day_card_2})
                v.setOnClickPendingIntent(target,openSchedule);""","""                R.id.academic_day_arrow})
                v.setOnClickPendingIntent(target,openSchedule);
            for(int card:CARD)v.setOnClickPendingIntent(card,openSchedule);"""),
 ("        if(compact)v.setViewVisibility(R.id.academic_day_card_2,View.GONE);\n",""),
])
alter("AcademicWeekWidget.java",[
 ("    private static final String ACTION_PREV",arrays(week_names,False)+"    private static final String ACTION_PREV"),
 ("private static PendingIntent open(Context context, int id, String profileId)","private static PendingIntent open(Context context, int id, String profileId,LocalDate selected)"),
 ('new Intent(context, ScheduleActivity.class).putExtra("profile_id", profileId);','new Intent(context, ScheduleActivity.class).putExtra("profile_id",profileId)\n                    .putExtra("widget_schedule_day",selected.getDayOfWeek().getValue());'),
 ("""        int card = index == 0 ? R.id.ac_week_card_1 : R.id.ac_week_card_2;
        int course = index == 0 ? R.id.ac_week_course_1 : R.id.ac_week_course_2;
        int time = index == 0 ? R.id.ac_week_time_1 : R.id.ac_week_time_2;
        int room = index == 0 ? R.id.ac_week_room_1 : R.id.ac_week_room_2;
        int badge = index == 0 ? R.id.ac_week_status_1 : R.id.ac_week_status_2;
        int subjectIcon = index == 0 ? R.id.ac_week_subject_1 : R.id.ac_week_subject_2;""","""        int card=CARD[index],course=COURSE[index],time=TIME[index],room=ROOM[index];
        int badge=STATUS[index],subjectIcon=SUBJECT[index];"""),
 ("subjectIcon, index == 0 ?","subjectIcon, index % 2 == 0 ?"),
 ("        views.setViewVisibility(R.id.ac_week_card_2, View.GONE);","        for(int i=1;i<CARD.length;i++)views.setViewVisibility(CARD[i],View.GONE);\n        views.setViewVisibility(R.id.ac_week_overflow,View.GONE);"),
 ("        boolean compact = height < 205;\n",""),
 ("        PendingIntent activity = open(context, id, profileId);","        PendingIntent activity = open(context,id,profileId,selected);"),
 ("""        views.setOnClickPendingIntent(R.id.ac_week_card_1, activity);
        views.setOnClickPendingIntent(R.id.ac_week_card_2, activity);""","""        for(int card:CARD)views.setOnClickPendingIntent(card,activity);
        views.setOnClickPendingIntent(R.id.ac_week_overflow,activity);"""),
 ("""                    showCard(views, 0, current.get(0), settings.hidePrivateTitles, selected);
                    if (!compact && current.size() > 1)
                        showCard(views, 1, current.get(1), settings.hidePrivateTitles, selected);""","""                    int count=AcademicWidgetCapacity.week(height,current.size());
                    for(int i=0;i<count;i++)showCard(views,i,current.get(i),settings.hidePrivateTitles,selected);
                    if(current.size()>count){
                        views.setViewVisibility(R.id.ac_week_overflow,View.VISIBLE);
                        views.setTextViewText(R.id.ac_week_overflow,AcademicWidgetCapacity.more(current.size()-count));
                    }"""),
])
extra_theme=""
for i in range(3,7):
    theme="lilac" if i%2 else "mint"
    extra_theme+=f"""        v.setInt(R.id.academic_day_card_{i},"setBackgroundResource",
            dark?R.drawable.ac_day_card_{theme}_dark:R.drawable.ac_day_card_{theme});
        v.setTextColor(R.id.academic_day_course_{i},primary);
        v.setTextColor(R.id.academic_day_time_{i},secondary);
        v.setTextColor(R.id.academic_day_room_{i},secondary);
"""
alter("AcademicWidgetTheme.java",[
 ("        v.setTextColor(R.id.academic_day_heading,0xff101947);",extra_theme+"        v.setTextColor(R.id.academic_day_heading,0xff101947);"),
])
alter("ScheduleActivity.java",[
 ('            show(getIntent().getBooleanExtra("start_photo",false)?1:0);','''            int widgetDay=getIntent().getIntExtra("widget_schedule_day",0);
            if(widgetDay>=1&&widgetDay<=7){
                dayFilter=widgetDay;displayGrid=false;displayList=false;show(2);
            }else show(getIntent().getBooleanExtra("start_photo",false)?1:0);'''),
])
(J/"AcademicWidgetCapacity.java").write_bytes((here/"AcademicWidgetCapacity.java").read_bytes())
print("PASS: both academic widget layouts have height-based rows and a day-specific route")
