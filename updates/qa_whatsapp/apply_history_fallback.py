from pathlib import Path
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path("AgendaClara")
root=base/"app/src/main/java/pe/agendaclara/app"
def sub(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)
p=root/"MainActivity.java";s=p.read_text()
s=sub(s,'''                details.addView(button("Cambiar periodo para revisar",()->chooseWhatsAppPeriod(chat)));''','''                details.addView(button("Cambiar periodo para revisar",()->chooseWhatsAppPeriod(chat)));
                details.addView(button("Pedir más historial a WhatsApp",()->askWhatsAppForHistory(chat)));''')
s=sub(s,'''    void requestWhatsAppReview(Store.Chat chat){''','''    void askWhatsAppForHistory(Store.Chat chat){
        Store.Chat current=Store.get(this).getChat(chat.key);
        SharedPreferences p=Prefs.get(this);
        if(current==null||current.jid.isEmpty()||
           !WhatsAppHistoryPeriod.canRead(current.selected,current.joined,current.community,p.getBoolean("wa_reading",false))){
            toast("Autoriza este grupo y activa la lectura.");return;
        }
        if(!p.getBoolean("wa_connected",false)||!WhatsAppSessionService.running){
            toast("Reanuda la conexión antes de pedir más historial.");return;
        }
        try{
            WhatsAppSessionService.start(this,"more",current.jid,20);
            toast("Pidiendo el historial. Revisa el estado del grupo.");
        }catch(IllegalStateException|SecurityException error){toast("Abre la app y reanuda la conexión.");}
    }
    void requestWhatsAppReview(Store.Chat chat){''')
p.write_text(s)
p=root/"WhatsAppSessionService.java";s=p.read_text()
s=sub(s,'''                else if("more".equals(action)){if(!HistoryPageOptions.valid(count))throw new IllegalArgumentException("Elige de 10 a 50 mensajes, en pasos de 10.");consents();WhatsAppNative.call(request("more").put("jid",value).put("count",count));}''',
'''                else if("more".equals(action)){
                    Store db=Store.get(this);
                    Store.Chat chat=value==null?null:db.getChat(Store.linkedKey(value));
                    if(chat==null||!WhatsAppHistoryPeriod.canRead(chat.selected,chat.joined,chat.community,Prefs.get(this).getBoolean("wa_reading",false)))return;
                    if(!HistoryPageOptions.valid(count))throw new IllegalArgumentException("Solicitud de historial inválida.");
                    consents();
                    try{
                        WhatsAppNative.call(request("more").put("jid",value).put("count",count));
                        db.scanState(chat.key,"Petición enviada a WhatsApp. No hay confirmación de entrega todavía.");
                    }catch(Exception unavailable){
                        db.scanState(chat.key,"No se pudo pedir más historial. Revisa lo disponible o importa un chat exportado.");
                    }
                }''')
p.write_text(s)
