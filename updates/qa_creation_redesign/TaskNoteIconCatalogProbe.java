package pe.agendaclara.app;

import android.app.Activity;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.os.Bundle;
import android.util.Log;
import android.view.View;
import android.widget.RemoteViews;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import org.json.JSONArray;
import org.json.JSONObject;

/** Debug-only incident-free QA: test isolated migrations, old import, trash and both widget renderers. */
public final class TaskNoteIconCatalogProbe extends Activity {
    private static final String TAG="AgendaItemIconQA";
    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        new Thread(()->{
            try{run();Log.i(TAG,"TASK_NOTE_ICON_CATALOG_PASS");}
            catch(Throwable t){Log.e(TAG,"TASK_NOTE_ICON_CATALOG_FAIL",t);}
            finally{runOnUiThread(this::finish);}
        },"item-catalog-probe").start();
    }
    private static void require(boolean yes,String text){
        if(!yes)throw new AssertionError(text);
    }
    private void verifyMigration(String table,boolean task){
        try(SQLiteDatabase db=SQLiteDatabase.create(null)){
            db.execSQL("CREATE TABLE "+table+" (id INTEGER PRIMARY KEY,title TEXT)");
            db.execSQL("INSERT INTO "+table+" VALUES(7,'Already there')");
            if(task)Store.get(this).onUpgrade(db,7,8);
            else StickyNotesStore.get(this).onUpgrade(db,1,2);
            try(Cursor c=db.rawQuery("SELECT id,title,icon_key FROM "+table,null)){
                require(c.moveToFirst()&&c.getInt(0)==7&&"Already there".equals(c.getString(1))
                    &&"".equals(c.getString(2)),"migration preserved existing "+table);
            }
        }
    }
    private void visible(RemoteViews rows,int id,int expected){
        boolean wanted=expected!=0;
        View root=rows.apply(this,null);
        View image=root.findViewById(id);
        require(image!=null&&image.getVisibility()==(wanted?View.VISIBLE:View.GONE),"optional widget icon");
        if(wanted){
            android.graphics.drawable.Drawable got=((android.widget.ImageView)image).getDrawable(), need=getDrawable(expected);
            require(got instanceof android.graphics.drawable.BitmapDrawable&&need instanceof android.graphics.drawable.BitmapDrawable,
                    "widget PNG rendered");
            require(((android.graphics.drawable.BitmapDrawable)got).getBitmap().sameAs(
                    ((android.graphics.drawable.BitmapDrawable)need).getBitmap()),"widget rendered the saved icon");
        }
    }
    private void academic(Task saved,String token){
        RemoteViews rows=new RemoteViews(getPackageName(),R.layout.widget_today_course);
        int task=R.id.today_course_tasks_icon_1, exam=R.id.today_course_exams_icon_1;
        java.time.LocalDate day=java.time.LocalDate.now();
        java.util.List<Task> entries=java.util.Collections.singletonList(saved);
        AcademicWeekWidget.showPending(this,rows,R.id.today_course_tasks,R.id.today_course_tasks_more,
            new int[]{R.id.today_course_tasks_item_1},new int[]{R.id.today_course_tasks_title_1},
            new int[]{R.id.today_course_tasks_date_1},new int[]{task},entries,1,false,day);
        visible(rows,task,ItemCatalogIcon.drawable(this,saved.iconKey));
        Task other=new Task();other.title=token;other.iconKey="compras";
        require(ItemCatalogIcon.drawable(this,other.iconKey)!=0,"distinct exam icon");
        java.util.List<Task> exams=java.util.Collections.singletonList(other);
        AcademicWeekWidget.showPending(this,rows,R.id.today_course_exams,R.id.today_course_exams_more,
            new int[]{R.id.today_course_exams_item_1},new int[]{R.id.today_course_exams_title_1},
            new int[]{R.id.today_course_exams_date_1},new int[]{exam},exams,1,false,day);
        visible(rows,exam,ItemCatalogIcon.drawable(this,other.iconKey));
        AcademicWeekWidget.showPending(this,rows,R.id.today_course_exams,R.id.today_course_exams_more,
            new int[]{R.id.today_course_exams_item_1},new int[]{R.id.today_course_exams_title_1},
            new int[]{R.id.today_course_exams_date_1},new int[]{exam},exams,1,true,day);
        visible(rows,exam,0);
        ScheduleEntry entry=new ScheduleEntry();entry.scheduleId=token;entry.course="Literatura";entry.courseIcon="musica";
        ScheduleDatabase db=ScheduleDatabase.get(this);
        try{
            require(db.save(entry),"save synthetic course");
            CourseIconAppearance.renderWidget(rows,this,R.id.today_course_icon,entry,false);
            visible(rows,R.id.today_course_icon,R.drawable.ic_subject_musica);
            for(int layout:new int[]{R.layout.widget_academic_day,R.layout.widget_academic_day_compact}){
                RemoteViews card=new RemoteViews(getPackageName(),layout);
                CourseIconAppearance.renderWidget(card,this,R.id.academic_day_course_icon_1,entry,false);
                visible(card,R.id.academic_day_course_icon_1,R.drawable.ic_subject_musica);
                CourseIconAppearance.renderWidget(card,this,R.id.academic_day_course_icon_1,entry,true);
                visible(card,R.id.academic_day_course_icon_1,R.drawable.ic_subject_general);
            }
        }finally{db.deleteProfile(token);}
        Log.i(TAG,"ACADEMIC_WIDGET_SAVED_ICONS_PASS");
    }
    private void run() throws Exception {
        verifyMigration("tasks",true);verifyMigration("sticky_notes",false);
        final String token="Catálogo QA "+UUID.randomUUID();
        final String key="lectura_activa";
        require(ItemCatalogIcon.drawable(this,"literatura")!=0,"subject selectable outside courses");
        require(ItemCatalogIcon.drawable(this,key)!=0,"stable packaged icon");
        require(ItemCatalogIcon.valid("not_a_catalog_key").isEmpty(),"reject unknown icon");
        Store tasks=Store.get(this);
        StickyNotesStore notes=StickyNotesStore.get(this);
        Task t=new Task();t.title=token;t.iconKey=key;t.offsets="";
        StickyNotesStore.Note n=new StickyNotesStore.Note();n.title=token;n.iconKey=key;
        long restored=-1;
        try{
            tasks.save(t);notes.save(n);
            require(key.equals(tasks.find(t.id).iconKey),"task icon persisted");
            require(key.equals(notes.find(n.id).iconKey),"note icon persisted");
            visible(TaskWidget.row(this,tasks.find(t.id)),R.id.row_catalog_icon,ItemCatalogIcon.drawable(this,key));
            visible(StickyNotesWidget.row(this,notes.find(n.id),false),R.id.sticky_catalog_icon,ItemCatalogIcon.drawable(this,key));
            visible(StickyNotesWidget.row(this,notes.find(n.id),true),R.id.sticky_catalog_icon,ItemCatalogIcon.drawable(this,key));
            academic(tasks.find(t.id),token);
            n.iconKey="";notes.save(n);
            visible(StickyNotesWidget.row(this,notes.find(n.id),true),R.id.sticky_catalog_icon,0);
            byte[] exported=TaskBackup.exportBytes(this);
            JSONArray rows=new JSONObject(new String(exported,StandardCharsets.UTF_8)).getJSONArray("tasks");
            boolean found=false;
            for(int i=0;i<rows.length();i++){
                JSONObject row=rows.getJSONObject(i);
                if(token.equals(row.optString("title")))found=key.equals(row.optString("iconKey"));
            }
            require(found,"explicit icon preserved in task export");
            tasks.delete(t.id);
            for(TaskRecycleBin.Entry item:tasks.trash())if(token.equals(item.title)){
                restored=tasks.restoreDeleted(item.id);break;
            }
            require(restored>0&&key.equals(tasks.find(restored).iconKey),"icon survives recycle-bin restore");
            JSONArray imports=new JSONArray().put(new JSONObject().put("title",token+" legacy"))
                .put(new JSONObject().put("title",token+" new").put("iconKey",key));
            JSONObject oldBackup=new JSONObject().put("format","agenda-clara-tasks").put("schema",2).put("tasks",imports);
            require(TaskBackup.importBytes(this,oldBackup.toString().getBytes(StandardCharsets.UTF_8))==2,"mixed old/new icon fields import");
            boolean legacy=false, modern=false;
            for(Task item:tasks.all()){
                if((token+" legacy").equals(item.title)){
                    legacy=item.iconKey.isEmpty();
                    visible(TaskWidget.row(this,item),R.id.row_catalog_icon,0);
                }
                if((token+" new").equals(item.title))modern=key.equals(item.iconKey);
            }
            require(legacy&&modern,"legacy default and new explicit restored");
        }finally{
            if(n.id>0)notes.delete(n.id);
            // Only remove synthetic records created by this probe, not other emulator data.
            for(Task item:tasks.all())if(item.title.startsWith(token))tasks.delete(item.id);
            for(TaskRecycleBin.Entry item:tasks.trash())
                if(item.title.startsWith(token))tasks.permanentlyDelete(item.id);
        }
    }
}
