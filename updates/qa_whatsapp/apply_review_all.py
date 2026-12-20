from pathlib import Path
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path("AgendaClara")
root=base/"app/src/main/java/pe/agendaclara/app"
def s1(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)
p=root/"MainActivity.java";s=p.read_text()
s=s1(s,'''            controls.addView(button("Periodo de revisión: "+periodLabel(days),()->chooseWhatsAppPeriod(null)));''','''            controls.addView(button("Periodo de revisión: "+periodLabel(days),()->chooseWhatsAppPeriod(null)));
            controls.addView(button("Revisar grupos autorizados",this::reviewAuthorizedWhatsAppGroups));''')
s=s1(s,'''    void requestWhatsAppReview(Store.Chat chat){''','''    void reviewAuthorizedWhatsAppGroups(){
        SharedPreferences p=Prefs.get(this);
        if(!p.getBoolean("wa_reading",false)){
            toast("Activa la lectura antes de revisar.");return;
        }
        if(!p.getBoolean("wa_connected",false)||!WhatsAppSessionService.running){
            toast("Reanuda la conexión para revisar los grupos.");return;
        }
        int eligible=0;
        for(Store.Chat chat:Store.get(this).chats())
            if(!chat.jid.isEmpty()&&WhatsAppHistoryPeriod.canRead(chat.selected,chat.joined,chat.community,true))eligible++;
        if(eligible==0){toast("No hay grupos con lectura autorizada.");return;}
        dialogBuilder().setTitle("Revisar grupos autorizados")
            .setMessage("Revisar "+eligible+" grupos dentro de los últimos "+periodLabel(whatsAppReviewDays())+
              ". No se activará la lectura de ningún otro grupo.")
            .setNegativeButton("Cancelar",null).setPositiveButton("Revisar",(d,w)->session("history_all",null)).show();
    }
    void requestWhatsAppReview(Store.Chat chat){''')
p.write_text(s)
p=root/"WhatsAppSessionService.java";s=p.read_text()
s=s1(s,'''                else if("history".equals(action)){consents();WhatsAppNative.call(request("history").put("jid",value));}''',
'''                else if("history".equals(action)){consents();WhatsAppNative.call(request("history").put("jid",value));}
                else if("history_all".equals(action)){consents();WhatsAppNative.call(request("history_all"));}''')
p.write_text(s)
p=base/"whatsapp-native/main.go";s=p.read_text()
s=s1(s,'''\tcase "history":
\t\tif !t.allowed(r.JID) {''','''\tcase "history_all":
        t.mu.Lock()
        eligible := false
        if t.enabled {
            for _, selected := range t.selected { if selected { eligible=true; break } }
        }
        t.mu.Unlock()
        if !eligible { return fail("No hay grupos con lectura autorizada") }
        go t.history("")
\tcase "history":
\t\tif !t.allowed(r.JID) {''')
p.write_text(s)
