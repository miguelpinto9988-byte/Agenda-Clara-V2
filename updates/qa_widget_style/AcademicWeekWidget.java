package pe.agendaclara.app;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.widget.RemoteViews;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Locale;

/** Focus on the current class, and browse only this day's scheduled classes. */
public final class AcademicWeekWidget extends AppWidgetProvider {
    private static final String PREV="pe.agendaclara.app.WEEK_PREVIOUS";
    private static final String NEXT="pe.agendaclara.app.WEEK_NEXT";
    private static final String RESET="pe.agendaclara.app.COURSE_RESET";
    private static final String REFRESH="pe.agendaclara.app.COURSE_REFRESH";
    private static final String PREFS="academic_course_selection";
    private static final DateTimeFormatter DAY=DateTimeFormatter.ofPattern("EEEE",new Locale("es","PE"));

    public static void refresh(Context c){
        AppWidgetManager m=AppWidgetManager.getInstance(c);
        for(int id:m.getAppWidgetIds(new ComponentName(c,AcademicWeekWidget.class)))update(c,m,id);
    }
    private static final int[] TASKS_ITEM={R.id.today_course_tasks_item_1,R.id.today_course_tasks_item_2,R.id.today_course_tasks_item_3};
    private static final int[] TASKS_TITLE={R.id.today_course_tasks_title_1,R.id.today_course_tasks_title_2,R.id.today_course_tasks_title_3};
    private static final int[] TASKS_DATE={R.id.today_course_tasks_date_1,R.id.today_course_tasks_date_2,R.id.today_course_tasks_date_3};
    private static final int[] EXAMS_ITEM={R.id.today_course_exams_item_1,R.id.today_course_exams_item_2,R.id.today_course_exams_item_3};
    private static final int[] EXAMS_TITLE={R.id.today_course_exams_title_1,R.id.today_course_exams_title_2,R.id.today_course_exams_title_3};
    private static final int[] EXAMS_DATE={R.id.today_course_exams_date_1,R.id.today_course_exams_date_2,R.id.today_course_exams_date_3};
    private static SharedPreferences prefs(Context c){return c.getSharedPreferences(PREFS,Context.MODE_PRIVATE);}
    private static PendingIntent action(Context c,int id,String action){
        Intent i=new Intent(c,AcademicWeekWidget.class).setAction(action)
            .setData(Uri.parse("agenda://academic/course/"+id+"/"+action))
            .putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,id);
        return PendingIntent.getBroadcast(c,id,i,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
    }
    private static PendingIntent open(Context c,int id,String profile,LocalDate date){
        Intent i=profile==null?new Intent(c,AcademicWidgetSettingsActivity.class):
            new Intent(c,ScheduleActivity.class).putExtra("profile_id",profile)
                .putExtra("widget_schedule_day",date.getDayOfWeek().getValue());
        i.putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,id)
            .setData(Uri.parse("agenda://academic/course/schedule/"+id));
        return PendingIntent.getActivity(c,17000+id,i,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
    }
    private static long epoch(LocalDate date,int minute){
        return date.atStartOfDay().plusMinutes(minute).atZone(ZoneId.systemDefault()).toInstant().toEpochMilli();
    }
    private static int selection(Context c,int id,List<ScheduleEntry> sessions,int minute,long now){
        SharedPreferences p=prefs(c);
        if(p.getLong("until_"+id,0)>now){
            long saved=p.getLong("session_"+id,-1);
            for(int i=0;i<sessions.size();i++)if(sessions.get(i).id==saved)return i;
        }
        return CourseWidgetSelection.automatic(sessions,minute);
    }
    private static void scheduleRefresh(Context c,int id,long when){
        AlarmManager manager=c.getSystemService(AlarmManager.class);
        if(manager==null)return;
        try{
            PendingIntent refresh=action(c,id,REFRESH);
            if(android.os.Build.VERSION.SDK_INT<31||manager.canScheduleExactAlarms())manager.setExact(AlarmManager.RTC,when,refresh);
            else manager.set(AlarmManager.RTC,when,refresh);
        }catch(SecurityException ignored){/* periodic launcher refresh remains available */}
    }
    public static void update(Context c,AppWidgetManager m,int id){
        RemoteViews v=new RemoteViews(c.getPackageName(),R.layout.widget_today_course);
        LocalDate date=LocalDate.now();
        int minute=LocalTime.now().toSecondOfDay()/60;
        Bundle size=m.getAppWidgetOptions(id);
        int height=size==null?235:size.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT,235);
        v.setViewVisibility(R.id.today_course_heading,height<178?View.GONE:View.VISIBLE);
        v.setViewVisibility(R.id.today_course_nav,View.GONE);
        v.setViewVisibility(R.id.today_course_pending,View.GONE);
        v.setTextViewText(R.id.today_course_state,"Hoy · "+DAY.format(date));
        AcademicSchedules.Profile profile=null;
        try{profile=AcademicWidgetRepository.profile(c,id);}catch(RuntimeException ignored){}
        PendingIntent schedule=open(c,id,profile==null?null:profile.id,date);
        for(int target:new int[]{R.id.today_course_heading,R.id.today_course_card,R.id.today_course_pending})
            v.setOnClickPendingIntent(target,schedule);
        if(profile!=null){
            try{
                List<ScheduleEntry> today=AcademicDayWidgetData.today(AcademicWidgetRepository.classes(c,profile.id),date);
                int index=selection(c,id,today,minute,System.currentTimeMillis());
                scheduleRefresh(c,id,epoch(date,CourseWidgetSelection.nextBoundary(today,minute)));
                if(index<0){
                    v.setTextViewText(R.id.today_course_name,"Sin clases hoy");
                    v.setTextViewText(R.id.today_course_time,"Toca para abrir tu horario");
                }else{
                    ScheduleEntry entry=today.get(index);
                    boolean privacy=WidgetAppearance.read(c,id).hidePrivateTitles;
                    v.setTextViewText(R.id.today_course_state,CourseWidgetSelection.status(entry,minute));
                    v.setTextViewText(R.id.today_course_name,privacy?"Clase programada":entry.course);
                    String hours=AcademicWidgetRepository.timeLabel(entry.start)+"–"+AcademicWidgetRepository.timeLabel(entry.end);
                    v.setTextViewText(R.id.today_course_time,hours+(privacy||entry.room.trim().isEmpty()?"":" · "+AcademicDayWidgetData.roomLabel(entry.room)));
                    v.setViewVisibility(R.id.today_course_nav,today.size()>1?View.VISIBLE:View.GONE);
                    v.setViewVisibility(R.id.today_course_prev,index>0?View.VISIBLE:View.INVISIBLE);
                    v.setViewVisibility(R.id.today_course_next,index+1<today.size()?View.VISIBLE:View.INVISIBLE);
                    v.setTextViewText(R.id.today_course_position,"Clase "+(index+1)+" de "+today.size()+" · Hoy");
                    v.setContentDescription(R.id.today_course_position,"Clase "+(index+1)+" de "+today.size()+". Volver a la clase actual o próxima.");
                    v.setOnClickPendingIntent(R.id.today_course_position,action(c,id,RESET));
                    v.setOnClickPendingIntent(R.id.today_course_prev,action(c,id,PREV));
                    v.setOnClickPendingIntent(R.id.today_course_next,action(c,id,NEXT));
                    List<Task> tasks=AcademicWidgetRepository.linkedTasks(c,profile.id,entry.course,false);
                    List<Task> exams=AcademicWidgetRepository.linkedTasks(c,profile.id,entry.course,true);
                    v.setViewVisibility(R.id.today_course_pending,View.VISIBLE);
                    int slots=height>=330?3:height>=275?2:height>=231?1:0;
                    showPending(v,R.id.today_course_tasks,R.id.today_course_tasks_more,TASKS_ITEM,TASKS_TITLE,TASKS_DATE,tasks,slots,privacy,date);
                    showPending(v,R.id.today_course_exams,R.id.today_course_exams_more,EXAMS_ITEM,EXAMS_TITLE,EXAMS_DATE,exams,slots,privacy,date);
                    v.setOnClickPendingIntent(R.id.today_course_tasks_card,pending(c,id,profile.id,date,entry.course,false));
                    v.setOnClickPendingIntent(R.id.today_course_exams_card,pending(c,id,profile.id,date,entry.course,true));
                }
            }catch(RuntimeException ignored){
                v.setTextViewText(R.id.today_course_name,"No se pudo leer el horario");
                v.setTextViewText(R.id.today_course_time,"Toca para revisar en Agenda Clara");
                v.setViewVisibility(R.id.today_course_nav,View.GONE);
                v.setViewVisibility(R.id.today_course_pending,View.GONE);
            }
        }
        m.updateAppWidget(id,v);
    }
    private static PendingIntent pending(Context c,int id,String profile,LocalDate date,String course,boolean exams){
        Intent open=new Intent(c,ScheduleActivity.class).putExtra("profile_id",profile)
            .putExtra("widget_schedule_day",date.getDayOfWeek().getValue())
            .putExtra("widget_pending_course",course)
            .putExtra("widget_pending_evaluations",exams)
            .setData(Uri.parse("agenda://academic/course/pending/"+id+"/"+exams));
        return PendingIntent.getActivity(c,17500+id,open,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
    }
    private static String dueLabel(Task task,LocalDate today){
        if(task.due<=0)return "";
        LocalDate due=java.time.Instant.ofEpochMilli(task.due).atZone(ZoneId.systemDefault()).toLocalDate();
        return due.format(DateTimeFormatter.ofPattern(due.getYear()==today.getYear()?"d MMM":"d MMM yy",new Locale("es","PE")));
    }
    private static void showPending(RemoteViews v,int summary,int more,int[] rows,int[] titles,int[] dates,
                                     List<Task> items,int slots,boolean privacy,LocalDate today){
        int count=items.size(),visible=privacy?0:Math.min(count,slots);
        String report=count==0?"Sin pendientes":count==1?"1 pendiente":count+" pendientes";
        if(slots==0&&!privacy&&count>0){
            String date=dueLabel(items.get(0),today);
            if(!date.isEmpty())report=count+" · "+date;
        }
        v.setTextViewText(summary,report);
        for(int i=0;i<rows.length;i++){
            v.setViewVisibility(rows[i],i<visible?View.VISIBLE:View.GONE);
            if(i>=visible)continue;
            Task task=items.get(i);
            String title=task.title;
            v.setTextViewText(titles[i],title.length()>120?title.substring(0,117)+"…":title);
            String due=dueLabel(task,today);
            v.setViewVisibility(dates[i],due.isEmpty()?View.GONE:View.VISIBLE);
            if(!due.isEmpty())v.setTextViewText(dates[i],"Entrega: "+due);
        }
        int hidden=count-visible;
        v.setViewVisibility(more,visible>0&&hidden>0?View.VISIBLE:View.GONE);
        if(visible>0&&hidden>0)v.setTextViewText(more,"+"+hidden+(hidden==1?" pendiente":" pendientes"));
    }
    @Override public void onReceive(Context c,Intent i){
        super.onReceive(c,i);
        String action=i==null?null:i.getAction();
        if(!PREV.equals(action)&&!NEXT.equals(action)&&!RESET.equals(action)&&!REFRESH.equals(action))return;
        int id=i.getIntExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,AppWidgetManager.INVALID_APPWIDGET_ID);
        AppWidgetManager m=AppWidgetManager.getInstance(c);
        if(id==AppWidgetManager.INVALID_APPWIDGET_ID||m.getAppWidgetInfo(id)==null)return;
        if(RESET.equals(action)){
            prefs(c).edit().remove("session_"+id).remove("until_"+id).apply();
        }else if(PREV.equals(action)||NEXT.equals(action)){
            try{
                LocalDate now=LocalDate.now();
                int minute=LocalTime.now().toSecondOfDay()/60;
                AcademicSchedules.Profile profile=AcademicWidgetRepository.profile(c,id);
                if(profile!=null){
                    List<ScheduleEntry> today=AcademicDayWidgetData.today(AcademicWidgetRepository.classes(c,profile.id),now);
                    int index=selection(c,id,today,minute,System.currentTimeMillis());
                    int next=CourseWidgetSelection.shift(index,PREV.equals(action)?-1:1,today.size());
                    if(next>=0)prefs(c).edit().putLong("session_"+id,today.get(next).id)
                        .putLong("until_"+id,epoch(now,CourseWidgetSelection.nextBoundary(today,minute))).apply();
                }
            }catch(RuntimeException ignored){}
        }
        update(c,m,id);
    }
    @Override public void onUpdate(Context c,AppWidgetManager m,int[] ids){for(int id:ids)update(c,m,id);}
    @Override public void onAppWidgetOptionsChanged(Context c,AppWidgetManager m,int id,Bundle options){update(c,m,id);}
    @Override public void onDeleted(Context c,int[] ids){
        AlarmManager manager=c.getSystemService(AlarmManager.class);
        for(int id:ids){
            if(manager!=null)manager.cancel(action(c,id,REFRESH));
            prefs(c).edit().remove("session_"+id).remove("until_"+id).apply();
            WidgetAppearance.remove(c,id);
        }
    }
}
