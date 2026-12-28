package pe.agendaclara.app;

import android.content.Context;
import org.json.JSONObject;
import org.json.JSONArray;
import org.json.JSONException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/** A local recurrence and per-date completion store, independent of Task rows. */
final class HabitStore {
    private static final String PREFS = "agenda_habits_v1", KEY = "habits";
    static final class Habit {
        String id = UUID.randomUUID().toString(), name = "", icon = "";
        LocalDate created = LocalDate.now();
        int days = 127, start = 420, end = -1;
        boolean reminder = true;
        final Set<LocalDate> done = new LinkedHashSet<>();
        boolean occurs(LocalDate date) {
            return !date.isBefore(created) && (days & (1 << (date.getDayOfWeek().getValue()-1))) != 0;
        }
        boolean complete(LocalDate date) { return done.contains(date); }
        JSONObject json() throws JSONException {
            JSONArray completed = new JSONArray();
            for (LocalDate date:done) completed.put(date.toString());
            return new JSONObject().put("id",id).put("name",name).put("icon",icon)
                    .put("created",created.toString()).put("days",days).put("start",start)
                    .put("end",end).put("reminder",reminder).put("completed",completed);
        }
        static Habit from(JSONObject o) throws JSONException {
            Habit h = new Habit();
            h.id=o.getString("id"); h.name=o.getString("name"); h.icon=o.optString("icon","");
            h.created=LocalDate.parse(o.getString("created")); h.days=o.getInt("days");
            h.start=o.getInt("start"); h.end=o.getInt("end"); h.reminder=o.getBoolean("reminder");
            if(h.days<=0||h.days>127||h.start<0||h.start>=1440||h.end < -1||h.end>=1440||
                    (h.end>=0&&h.end<=h.start)||h.name.trim().isEmpty()) throw new JSONException("invalid habit");
            JSONArray a=o.optJSONArray("completed");
            if(a!=null) for(int i=0;i<a.length();i++) h.done.add(LocalDate.parse(a.getString(i)));
            return h;
        }
    }
    static synchronized List<Habit> all(Context context) {
        ArrayList<Habit> result=new ArrayList<>();
        String raw=context.getSharedPreferences(PREFS,Context.MODE_PRIVATE).getString(KEY,"[]");
        try {
            JSONArray a=new JSONArray(raw);
            for(int i=0;i<a.length();i++) result.add(Habit.from(a.getJSONObject(i)));
        } catch(Exception e) {
            // Never silently overwrite corrupted data with an empty schedule.
            throw new IllegalStateException("No se pudieron leer los hábitos guardados",e);
        }
        return result;
    }
    static synchronized Habit get(Context c,String id) {
        for(Habit h:all(c)) if(h.id.equals(id))return h;
        return null;
    }
    static synchronized void save(Context c,Habit updated) {
        List<Habit> list=all(c);
        for(int i=0;i<list.size();i++) if(list.get(i).id.equals(updated.id)) {
            list.set(i,updated); write(c,list); return;
        }
        list.add(updated); write(c,list);
    }
    static synchronized void remove(Context c,String id) {
        List<Habit> list=all(c); list.removeIf(h->h.id.equals(id)); write(c,list);
    }
    static synchronized void toggle(Context c,String id,LocalDate date) {
        Habit h=get(c,id);
        if(h==null || (!h.occurs(date)&&!h.complete(date)) || date.isAfter(LocalDate.now())) return;
        if(!h.done.remove(date)) h.done.add(date);
        save(c,h);
    }
    static List<Habit> day(Context c,LocalDate date) {
        List<Habit> list=all(c);
        // Keep a past completion even when its recurrence is subsequently edited.
        list.removeIf(h->!h.occurs(date)&&!h.complete(date));
        Collections.sort(list,Comparator.comparingInt((Habit h)->h.start).thenComparing(h->h.name));
        return list;
    }
    private static void write(Context c,List<Habit> list) {
        JSONArray a=new JSONArray();
        try { for(Habit h:list) a.put(h.json()); }
        catch(JSONException e) { throw new IllegalStateException(e); }
        if(!c.getSharedPreferences(PREFS,Context.MODE_PRIVATE).edit().putString(KEY,a.toString()).commit())
            throw new IllegalStateException("No se pudieron guardar los hábitos");
    }
}
