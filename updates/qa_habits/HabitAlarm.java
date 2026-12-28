package pe.agendaclara.app;

import android.Manifest;
import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import java.time.LocalDate;
import java.time.ZonedDateTime;
import java.time.ZoneId;

/** Schedules the next selected day for one habit; does not replace task reminders. */
public final class HabitAlarm extends BroadcastReceiver {
    static final String CHANNEL="agenda_habits_v1";
    private static final String ACTION="pe.agendaclara.app.HABIT_REMINDER";
    private static PendingIntent pending(Context c,String id, String date, boolean create) {
        Intent i=new Intent(c,HabitAlarm.class).setAction(ACTION)
                .setData(Uri.parse("agenda://habit/"+id)).putExtra("id",id).putExtra("date",date);
        return PendingIntent.getBroadcast(c,0,i,PendingIntent.FLAG_IMMUTABLE |
                (create?PendingIntent.FLAG_UPDATE_CURRENT:PendingIntent.FLAG_NO_CREATE));
    }
    static void cancel(Context c,String id) {
        PendingIntent p=pending(c,id,"",false);
        if(p!=null){c.getSystemService(AlarmManager.class).cancel(p);p.cancel();}
        c.getSystemService(NotificationManager.class).cancel("habit:"+id,1);
    }
    static void schedule(Context c,HabitStore.Habit h) {
        cancel(c,h.id);
        if(!h.reminder) return;
        ZonedDateTime now=ZonedDateTime.now();
        LocalDate first=now.toLocalDate().isBefore(h.created)?h.created:now.toLocalDate();
        for(int d=0;d<=14;d++){
            LocalDate date=first.plusDays(d);
            if(!h.occurs(date)||h.complete(date))continue;
            ZonedDateTime time=date.atTime(h.start/60,h.start%60).atZone(ZoneId.systemDefault());
            if(!time.isAfter(now))continue;
            AlarmManager am=c.getSystemService(AlarmManager.class);
            PendingIntent p=pending(c,h.id,date.toString(),true);
            long millis=time.toInstant().toEpochMilli();
            try {
                if(Build.VERSION.SDK_INT<31 || am.canScheduleExactAlarms())
                    am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,millis,p);
                else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,millis,p);
            } catch(SecurityException e) {
                am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,millis,p);
            }
            return;
        }
    }
    static boolean canNotify(Context c){
        NotificationManager nm=c.getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel(CHANNEL,"Hábitos",NotificationManager.IMPORTANCE_DEFAULT));
        return (Build.VERSION.SDK_INT<33||c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)==PackageManager.PERMISSION_GRANTED)
                &&nm.areNotificationsEnabled()&&nm.getNotificationChannel(CHANNEL).getImportance()!=NotificationManager.IMPORTANCE_NONE;
    }
    static void rebuild(Context c){for(HabitStore.Habit h:HabitStore.all(c))schedule(c,h);}
    @Override public void onReceive(Context c,Intent i){
        if(!ACTION.equals(i.getAction())){try{rebuild(c);}catch(IllegalStateException e){android.util.Log.e("HabitAlarm","Saved habits unavailable",e);}return;}
        String id=i.getStringExtra("id"); HabitStore.Habit h;
        try{h=HabitStore.get(c,id);}catch(IllegalStateException e){android.util.Log.e("HabitAlarm","Saved habit unavailable",e);return;}
        if(h==null)return;
        String raw=i.getStringExtra("date");
        LocalDate date;
        try{date=LocalDate.parse(raw);}catch(Exception e){schedule(c,h);return;}
        // Schedule before displaying; schedule cancels obsolete notifications.
        schedule(c,h);
        if(!h.reminder||!date.equals(LocalDate.now())||!h.occurs(date)||h.complete(date))return;
        if(!canNotify(c))return;
        NotificationManager nm=c.getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel(CHANNEL,"Hábitos",NotificationManager.IMPORTANCE_DEFAULT));
        Intent open=new Intent(c,HabitsActivity.class).setData(Uri.parse("agenda://habit/view/"+id))
                .putExtra("date",date.toString());
        PendingIntent tap=PendingIntent.getActivity(c,0,open,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
        Notification n=new Notification.Builder(c,CHANNEL)
                .setSmallIcon(android.R.drawable.ic_popup_reminder).setContentTitle(h.name)
                .setContentText("Es hora de tu hábito · "+HabitsActivity.timeLabel(h.start))
                .setContentIntent(tap).setAutoCancel(true).build();
        nm.notify("habit:"+id,1,n);
    }
}
