package pe.agendaclara.app;

import android.app.Activity;
import android.appwidget.AppWidgetHost;
import android.appwidget.AppWidgetHostView;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.os.Bundle;
import android.util.Log;
import android.view.Gravity;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.io.FileOutputStream;

/** Captures real provider views in a test-only host; never packaged in release. */
public final class AgendaWidgetPreviewActivity extends Activity {
    private AppWidgetHost host;
    private int widgetId;
    private int index, width, height;
    private final String[] titles={"Tareas","Notas adhesivas","Mi día académico","Horario y evaluaciones","Foto"};
    private int dp(float d) { return (int)(d*getResources().getDisplayMetrics().density+.5f); }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        index=getIntent().getIntExtra("preview",0);
        Class<?>[] providers={TaskWidget.class,StickyNotesWidget.class,AcademicDayWidget.class,
                              AcademicWeekWidget.class,PhotoWidget.class};
        Class<?> provider=providers[index];
        width=index==4?170:Math.min(330,getResources().getConfiguration().screenWidthDp-30);
        height=getIntent().getIntExtra("widget_height",index==4?170:index<2?220:300);

        if(index==0 && Store.get(this).all().isEmpty()){
            for(String title:new String[]{"Preparar exposición","Revisar lecturas"}){
                Task task=new Task();task.title=title;task.created=System.currentTimeMillis();
                Store.get(this).save(task);
            }
        }
        if(index==1 && StickyNotesStore.get(this).all().isEmpty()){
            StickyNotesStore.Note note=new StickyNotesStore.Note();
            note.title="Ideas de clase";note.body="Llevar ejemplos para el taller.";
            StickyNotesStore.get(this).save(note);
            StickyNotesStore.Note second=new StickyNotesStore.Note();
            second.title="Recordatorio";second.body="Revisar la rúbrica antes del viernes.";second.color=2;
            StickyNotesStore.get(this).save(second);
        }
        if((index==2||index==3)&&AcademicSchedules.activeId(this).isEmpty()){
            String[] courses={"Didáctica de la literatura","Taller de escritura","Seminario de lectura","Lingüística aplicada","Práctica docente"};
            AcademicSchedules.Profile profile=AcademicSchedules.create(this,"Horario de ejemplo",java.util.Arrays.asList(courses));
            int day=java.time.LocalDate.now().getDayOfWeek().getValue();
            int now=java.time.LocalTime.now().toSecondOfDay()/60;
            int anchor=Math.max(140,Math.min(1140,now));
            int[] starts={anchor-120,anchor-15,anchor+65,anchor+140,anchor+215};
            int[] durations={50,65,50,50,50};
            for(int i=0;i<courses.length;i++){
                ScheduleEntry entry=new ScheduleEntry();
                entry.scheduleId=profile.id;entry.day=day;entry.course=courses[i];
                entry.room="Aula "+(201+i);entry.start=starts[i];entry.end=entry.start+durations[i];
                if(!ScheduleDatabase.get(this).save(entry))throw new IllegalStateException("Could not seed sample class");
            }
            ScheduleEntry tomorrow=new ScheduleEntry();
            tomorrow.scheduleId=profile.id;tomorrow.day=(day%7)+1;tomorrow.course="Curso de mañana";
            tomorrow.start=480;tomorrow.end=540;
            if(!ScheduleDatabase.get(this).save(tomorrow))throw new IllegalStateException("Missing next-day fixture");
            String[] pending={"Entregar el borrador","Leer capítulo 3","Subir la versión final","Ensayo de unidad","Exposición oral","Tarea ya terminada"};
            int[] offsets={1,3,6,2,5,0};
            for(int i=0;i<pending.length;i++){
                Task task=new Task();task.title=pending[i];
                task.source=i==3||i==4?"Sílabo · Evaluación":"Manual";
                task.done=i==5;
                if(i<5)task.due=java.time.LocalDate.now().plusDays(offsets[i]).atTime(18,0)
                    .atZone(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli();
                long taskId=Store.get(this).save(task);
                AcademicTaskLinks.get(this).assign(taskId,profile.id,courses[i==5?0:1]);
            }
        }
        host=new AppWidgetHost(this,527);
        widgetId=host.allocateAppWidgetId();
        AppWidgetManager manager=AppWidgetManager.getInstance(this);
        Bundle options=new Bundle();
        options.putInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH,width);
        options.putInt(AppWidgetManager.OPTION_APPWIDGET_MAX_WIDTH,width);
        options.putInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT,height);
        options.putInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT,height);
        options.putInt(AppWidgetManager.OPTION_APPWIDGET_HOST_CATEGORY,1);
        ComponentName component=new ComponentName(this,provider);
        if(manager.bindAppWidgetIdIfAllowed(widgetId,component,options)) {
            showWidget();
        } else {
            Intent bind=new Intent(AppWidgetManager.ACTION_APPWIDGET_BIND);
            bind.putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,widgetId);
            bind.putExtra(AppWidgetManager.EXTRA_APPWIDGET_PROVIDER,component);
            bind.putExtra(AppWidgetManager.EXTRA_APPWIDGET_OPTIONS,options);
            startActivityForResult(bind,77);
        }
    }

    @Override protected void onActivityResult(int request,int result,Intent data){
        super.onActivityResult(request,result,data);
        if(request!=77)return;
        if(result!=RESULT_OK)throw new IllegalStateException("Widget confirmation was not accepted");
        showWidget();
    }

    private void showWidget(){
        AppWidgetManager manager=AppWidgetManager.getInstance(this);
        AppWidgetHostView widget=host.createView(this,widgetId,manager.getAppWidgetInfo(widgetId));
        host.startListening();
        LinearLayout root=new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);root.setGravity(Gravity.CENTER);
        root.setBackgroundColor(0xffe8edf6);
        TextView label=new TextView(this);label.setText(titles[index]);
        label.setTextSize(22);label.setTextColor(0xff172744);label.setGravity(Gravity.CENTER);
        root.addView(label,new LinearLayout.LayoutParams(-1,dp(48)));
        root.addView(widget,new LinearLayout.LayoutParams(dp(width),dp(height)));
        setContentView(root);
        if(index==0)TaskWidget.refresh(this);
        if(index==1)StickyNotesWidget.refresh(this);
        if(index==2)AcademicDayWidget.update(this,manager,widgetId);
        if(index==3)AcademicWeekWidget.update(this,manager,widgetId);
        if(index==4){
            try(FileOutputStream out=openFileOutput(PhotoWidget.filename(widgetId),MODE_PRIVATE)){
                Bitmap image=BitmapFactory.decodeResource(getResources(),R.drawable.ac_week_landscape);
                image.compress(Bitmap.CompressFormat.JPEG,90,out);image.recycle();
            }catch(java.io.IOException e){throw new IllegalStateException(e);}
            PhotoWidget.update(this,widgetId);
        }
        Log.i("AgendaWidgetCapture","BOUND "+index+" id="+widgetId);
    }

    @Override public void onDestroy(){
        if(host!=null){host.stopListening();host.deleteAppWidgetId(widgetId);}
        super.onDestroy();
    }
}
