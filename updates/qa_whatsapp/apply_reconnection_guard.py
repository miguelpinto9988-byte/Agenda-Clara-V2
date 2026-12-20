from pathlib import Path
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path("AgendaClara")
f=base/"app/src/main/java/pe/agendaclara/app/WhatsAppSessionService.java"
s=f.read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a))
    s=s.replace(a,b,1)
sub('''        Prefs.get(this).edit().putBoolean("wa_linked",r.optBoolean("linked")).apply();consents();''','''        SharedPreferences p=Prefs.get(this);
        boolean localLink=r.optBoolean("linked",false);
        SharedPreferences.Editor state=p.edit().putBoolean("wa_linked",localLink);
        if(p.getBoolean("wa_linked",false)&&!localLink){
            state.putBoolean("wa_relink_required",true).putBoolean("wa_connected",false)
                .putString("wa_status","El vínculo ya no está guardado. Vincula WhatsApp de nuevo.");
        }
        state.apply();consents();''')
sub('''                if("pair".equals(action)||"resume".equals(action)){
                    Prefs.get(this).edit().putBoolean("wa_reading",true)''','''                if("pair".equals(action)||"resume".equals(action)){
                    if("resume".equals(action)){
                        JSONObject current=WhatsAppNative.call(request("status"));
                        if(!current.optBoolean("linked",false)){
                            Prefs.get(this).edit().putBoolean("wa_relink_required",true).putBoolean("wa_linked",false)
                                .putBoolean("wa_reading",false).putBoolean("wa_connected",false)
                                .remove("wa_pair_requested").putString("wa_status","Vuelve a vincular WhatsApp desde Conexiones.").apply();
                            ReviewFlow.changed(this);stopping=true;stopSelf();return;
                        }
                        if(current.optBoolean("connected",false)){
                            Prefs.get(this).edit().putBoolean("wa_reading",true).apply();
                            consents();reconcile(current);ReviewFlow.changed(this);return;
                        }
                    }
                    Prefs.get(this).edit().putBoolean("wa_reading",true)''')
f.write_text(s)
