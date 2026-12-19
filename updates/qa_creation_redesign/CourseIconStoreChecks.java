package pe.agendaclara.app;

import android.content.Context;
import android.util.Log;
import java.util.Arrays;
import java.util.UUID;

/** DEBUG ONLY: confirms scoped persistence, resetting to suggestion and draft isolation. */
final class CourseIconStoreChecks {
    private CourseIconStoreChecks(){}
    static void run(Context c){
        ScheduleDatabase db=ScheduleDatabase.get(c);
        String first="qa-icon-"+UUID.randomUUID(),second="qa-icon-"+UUID.randomUUID();
        String name="Literatura peruana";
        try{
            // An unconfirmed draft can render its selected icon but cannot create a persisted choice.
            if(CourseIconAppearance.drawableDraft(c,first,name,"musica")!=R.drawable.ic_subject_musica||
                db.saveCourseIcon(first,name,"musica")||!db.courseIcon(first,name).isEmpty())
                throw new AssertionError("Se guardó la selección de un borrador");

            ScheduleEntry a=new ScheduleEntry();a.scheduleId=first;a.course=name;a.courseIcon="musica";
            ScheduleEntry b=new ScheduleEntry();b.scheduleId=second;b.course=name;b.courseIcon="lectura";
            if(!db.save(a)||!db.save(b))throw new AssertionError("No se pudieron preparar los horarios QA");
            if(CourseIconAppearance.drawable(c,first,name)!=R.drawable.ic_subject_musica||
                CourseIconAppearance.drawable(c,second,name)!=R.drawable.ic_subject_lectura)
                throw new AssertionError("Se mezclaron los íconos entre perfiles");

            // Reimporting an identical session must not duplicate it. A reviewed style still applies.
            ScheduleEntry repeated=a.copy();repeated.courseIcon="lectura_activa";
            if(db.importReviewed(Arrays.asList(repeated),first)!=0||db.all(first).size()!=1||
                CourseIconAppearance.drawable(c,first,name)!=R.drawable.ic_agenda_lectura_activa)
                throw new AssertionError("La revisión duplicó la clase o ignoró el ícono confirmado");

            a.courseIcon=CourseIconPolicy.AUTO;
            if(!db.save(a)||CourseIconAppearance.drawable(c,first,name)!=R.drawable.ic_subject_literatura||
                CourseIconAppearance.drawable(c,second,name)!=R.drawable.ic_subject_lectura)
                throw new AssertionError("El modo automático no respetó el perfil");

            db.deleteProfile(first);
            if(!db.courseIcon(first,name).isEmpty()||db.all(first).size()!=0)
                throw new AssertionError("El perfil eliminado dejó íconos asociados");
            Log.i("AgendaInsetsQA","COURSE_ICON_STORE_PASS");
        }finally{
            db.deleteProfile(first);db.deleteProfile(second);
        }
    }
}
