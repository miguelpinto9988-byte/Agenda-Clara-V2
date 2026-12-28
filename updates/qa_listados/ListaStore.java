package pe.agendaclara.app;

import android.content.Context;
import org.json.JSONArray;
import org.json.JSONObject;
import org.json.JSONException;
import java.util.ArrayList;
import java.util.UUID;

/** Private offline collections; only the checklist is changed by toggling. */
final class ListaStore {
    private static final String PREF="agenda_listados_v1", KEY="collections";
    static final class Item {
        String id=UUID.randomUUID().toString(), name="", icon="";
        boolean done;
        JSONObject json() throws JSONException {
            return new JSONObject().put("id",id).put("name",name).put("icon",icon).put("done",done);
        }
        static Item read(JSONObject o) throws JSONException {
            Item i=new Item();i.id=o.getString("id");i.name=o.getString("name");
            i.icon=o.optString("icon","");i.done=o.optBoolean("done",false);return i;
        }
    }
    static final class Collection {
        String id=UUID.randomUUID().toString(), name="", icon="";
        int accent=0;
        final ArrayList<Item> items=new ArrayList<>();
        int count(){int n=0;for(Item i:items)if(i.done)n++;return n;}
        JSONObject json() throws JSONException {
            JSONArray a=new JSONArray();for(Item i:items)a.put(i.json());
            return new JSONObject().put("id",id).put("name",name).put("icon",icon).put("accent",accent).put("items",a);
        }
        static Collection read(JSONObject o) throws JSONException {
            Collection c=new Collection();c.id=o.getString("id");c.name=o.getString("name");
            c.icon=o.optString("icon","");c.accent=o.optInt("accent",0);
            JSONArray a=o.getJSONArray("items");for(int j=0;j<a.length();j++)c.items.add(Item.read(a.getJSONObject(j)));return c;
        }
        Collection copy(){
            try{return read(json());}catch(JSONException e){throw new IllegalStateException("No se pudo copiar el listado.",e);}
        }
    }
    static synchronized ArrayList<Collection> all(Context c){
        ArrayList<Collection> out=new ArrayList<>();
        String raw=c.getSharedPreferences(PREF,Context.MODE_PRIVATE).getString(KEY,"[]");
        try{JSONArray a=new JSONArray(raw);for(int j=0;j<a.length();j++)out.add(Collection.read(a.getJSONObject(j)));return out;}
        catch(JSONException e){throw new IllegalStateException("No se pudieron leer los listados guardados. No se modificaron.",e);}
    }
    static synchronized Collection get(Context c,String id){for(Collection x:all(c))if(x.id.equals(id))return x;return null;}
    static synchronized void save(Context c,Collection updated){
        ArrayList<Collection> data=all(c);boolean found=false;
        for(int j=0;j<data.size();j++)if(data.get(j).id.equals(updated.id)){data.set(j,updated);found=true;break;}
        if(!found)data.add(updated);write(c,data);
    }
    static synchronized void remove(Context c,String id){
        ArrayList<Collection> data=all(c);data.removeIf(x->x.id.equals(id));write(c,data);
    }
    private static void write(Context c,ArrayList<Collection> data){
        try{JSONArray a=new JSONArray();for(Collection x:data)a.put(x.json());
            if(!c.getSharedPreferences(PREF,Context.MODE_PRIVATE).edit().putString(KEY,a.toString()).commit())
                throw new IllegalStateException("No se pudo guardar. Intenta de nuevo.");
        }catch(JSONException e){throw new IllegalStateException("No se pudo guardar el listado.",e);}
    }
}
