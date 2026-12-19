from pathlib import Path
from shutil import copyfile
import argparse
ap=argparse.ArgumentParser()
ap.add_argument('source',nargs='?',default='AgendaClara/app/src/main/java/pe/agendaclara/app')
args=ap.parse_args()
target=Path(args.source)
p=target/'MainActivity.java'
s=p.read_text()
def once(text,old,new):
    assert text.count(old)==1,(old,text.count(old))
    return text.replace(old,new,1)
a=s.index('        Button connect=button(linked?')
b=s.index('        if(linked){',a)
s=s[:a]+'''        String code=prefs.getString("wa_pair_code","");
        long expires=prefs.getLong("wa_pair_expires",0),requested=prefs.getLong("wa_pair_requested",0);
        boolean relink=prefs.getBoolean("wa_relink_required",false);
        WhatsAppLinkViewState.Mode linking=WhatsAppLinkViewState.choose(linked,connected,relink,code,expires,requested,System.currentTimeMillis());
        if(linking==WhatsAppLinkViewState.Mode.REQUESTING){
            hero.addView(text("Solicitando código…",15,0xffffffff,true));
            refreshPairingAt(requested+45000L);
        }else if(linking!=WhatsAppLinkViewState.Mode.SHOW_CODE&&linking!=WhatsAppLinkViewState.Mode.EXPIRED_CODE){
            String actionLabel=linking==WhatsAppLinkViewState.Mode.ACTIVE?"Actualizar grupos":
                linking==WhatsAppLinkViewState.Mode.RESUME?"Reanudar conexión":
                linking==WhatsAppLinkViewState.Mode.RELINK?"Vincular de nuevo":"Vincular WhatsApp";
            Button connect=button(actionLabel,()->{
                if(linked)session(connected?"groups":"resume",null);else linkWhatsapp();
            });hero.addView(connect);
            if(linking==WhatsAppLinkViewState.Mode.RESUME)
                hero.addView(text("No necesitas otro código mientras el vínculo siga guardado.",12,0xffedf5ee,false));
            if(linking==WhatsAppLinkViewState.Mode.RELINK)
                hero.addView(text("WhatsApp cerró este vínculo. Para volver a usarlo, solicita un código nuevo.",12,0xffedf5ee,false));
        }
        if(linking==WhatsAppLinkViewState.Mode.SHOW_CODE||linking==WhatsAppLinkViewState.Mode.EXPIRED_CODE){
            LinearLayout pair=card(body);
            boolean valid=linking==WhatsAppLinkViewState.Mode.SHOW_CODE;
            pair.addView(text(valid?"Introduce el código en WhatsApp":"El código caducó",17,INK,true));
            if(valid){
                TextView number=text(code,30,GREEN,true);number.setGravity(Gravity.CENTER);
                number.setTextIsSelectable(true);number.setPadding(0,dp(12),0,dp(12));pair.addView(number);
                pair.addView(text("WhatsApp → Dispositivos vinculados → Vincular con número de teléfono. No es un código SMS.",14,MUTED,false));
                pair.addView(button("Abrir WhatsApp",this::openWhatsapp));refreshPairingAt(expires);
            }else pair.addView(text("El código anterior ya no sirve. Solicita uno nuevo.",14,MUTED,false));
            pair.addView(button("Solicitar otro código",this::linkWhatsapp));
        }
'''+s[b:]
s=once(s,'    void whatsappSettings(){','''    final Runnable pairingRefresh=()->{
        if(resumed&&page==3&&connectionTab==0){forceRefresh=true;requestRefresh();}
    };
    void refreshPairingAt(long windowEnds){
        handler.removeCallbacks(pairingRefresh);
        if(windowEnds>0)handler.postDelayed(pairingRefresh,Math.max(50L,windowEnds-System.currentTimeMillis()+50L));
    }
    void whatsappSettings(){
        handler.removeCallbacks(pairingRefresh);''')
s=once(s,'handler.removeCallbacks(tick);handler.removeCallbacks(refreshData);refreshPosted=false;super.onPause();','handler.removeCallbacks(tick);handler.removeCallbacks(pairingRefresh);handler.removeCallbacks(refreshData);refreshPosted=false;super.onPause();')
s=once(s,'.putBoolean("wa_link_consent_v1",true).putBoolean("capture",false).putBoolean("discover",false).putBoolean("wa_reading",true).remove("wa_pair_code")','.putBoolean("wa_link_consent_v1",true).putBoolean("capture",false).putBoolean("discover",false).putBoolean("wa_reading",true).putLong("wa_pair_requested",System.currentTimeMillis()).remove("wa_pair_code").remove("wa_pair_expires")')
s=once(s,'else if(page==3&&connectionTab==0){Map<String,?> prefs=Prefs.get(this).getAll();for(String k:new String[]{"wa_status",','else if(page==3&&connectionTab==0){Map<String,?> prefs=Prefs.get(this).getAll();for(String k:new String[]{"wa_pair_requested","wa_relink_required","wa_status",')
s=once(s,'''        if(q.isEmpty())return true;
        String name=chat.title==null?"":chat.title.toLowerCase(Locale.ROOT);
        Store.Chat parent=parents.get(chat.parent);
        return name.contains(q)||(parent!=null&&parent.title.toLowerCase(Locale.ROOT).contains(q));''','''        Store.Chat parent=parents.get(chat.parent);
        return WhatsAppGroupSearch.matches(chat.title,parent==null?null:parent.title,q);''')
s=once(s,'String q=query==null?"":query.trim().toLowerCase(Locale.ROOT);','String q=WhatsAppGroupSearch.normalize(query);')
s=once(s,'matchesConnectionSearch(child,q,Collections.emptyMap())','matchesConnectionSearch(child,q,parents)')
p.write_text(s)
p=target/'WhatsAppSessionService.java'
s=p.read_text()
s=once(s,'.putBoolean("wa_connected",true).remove("wa_pair_code").remove("wa_pair_expires")','.putBoolean("wa_connected",true).remove("wa_pair_code").remove("wa_pair_expires").remove("wa_pair_requested").remove("wa_relink_required")')
s=once(s,'.putBoolean("wa_connected",true).remove("wa_pair_code").putString("wa_status","Conectado · cargando tus grupos")','.putBoolean("wa_connected",true).remove("wa_pair_code").remove("wa_pair_expires").remove("wa_pair_requested").remove("wa_relink_required").putString("wa_status","Conectado · cargando tus grupos")')
s=once(s,'.putBoolean("wa_connected",false).remove("wa_pair_code").putString("wa_status","Sesión desvinculada")','.putBoolean("wa_connected",false).remove("wa_pair_code").remove("wa_pair_expires").remove("wa_pair_requested").remove("wa_relink_required").putString("wa_status","Sesión desvinculada")')
s=once(s,'.putString("wa_pair_code",e.optString("code")).putLong("wa_pair_expires",e.optLong("expires"))','.putString("wa_pair_code",e.optString("code")).putLong("wa_pair_expires",e.optLong("expires")).remove("wa_pair_requested")')
s=once(s,'.putBoolean("wa_connected",false).putBoolean("wa_reading",false).putString("wa_status",e.optString("message"))','.putBoolean("wa_connected",false).putBoolean("wa_reading",false).putBoolean("wa_relink_required",true).remove("wa_pair_requested").remove("wa_pair_code").remove("wa_pair_expires").putString("wa_status",e.optString("message"))')
s=once(s,'.remove("wa_pair_code").remove("wa_pair_expires").apply();\n            }','.remove("wa_pair_code").remove("wa_pair_expires").remove("wa_pair_requested").apply();\n            }')
s=once(s,'catch(Exception e){error(e.getMessage()==null?"No se completó la conexión.":e.getMessage());}', '''catch(Exception e){
                if("pair".equals(action))Prefs.get(this).edit().remove("wa_pair_requested").apply();
                error(e.getMessage()==null?"No se completó la conexión.":e.getMessage());
            }''')
start=s.index('            JSONArray groups=e.getJSONArray("groups");')
end=s.index('        }else if("message".equals(type))',start)
s=s[:start]+'''            JSONArray groups=e.getJSONArray("groups");long now=System.currentTimeMillis();
            int communities=0,confirmed=0,unconfirmed=0;
            for(int j=0;j<groups.length();j++){
                JSONObject g=groups.getJSONObject(j);
                boolean community=g.optBoolean("community"),joined=g.optBoolean("joined");
                db.linkedGroup(g.getString("jid"),g.optString("name","Grupo"),g.optString("parent"),community,joined,now);
                if(community)communities++;else if(joined)confirmed++;else unconfirmed++;
            }
            Prefs.get(this).edit().putLong("wa_catalog_updated",now)
                .putString("wa_status",WhatsAppGroupSearch.summary(communities,confirmed,unconfirmed)).apply();
'''+s[end:]
p.write_text(s)
for stem in ('WhatsAppLinkViewState.java','WhatsAppGroupSearch.java'):
    copyfile(Path(__file__).with_name(stem),target/stem)
