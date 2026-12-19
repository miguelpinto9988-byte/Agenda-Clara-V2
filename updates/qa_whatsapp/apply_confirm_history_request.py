from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else "AgendaClara")/"app/src/main/java/pe/agendaclara/app"
def edit(name,*pairs):
    p=root/(name+".java");s=p.read_text()
    for a,b in pairs:
        assert s.count(a)==1,(name,s.count(a),a[:140]);s=s.replace(a,b,1)
    p.write_text(s)
edit("WhatsAppHistoryPeriod",('    static String summary', '''    @FunctionalInterface interface MoreRequest { void send() throws Exception; }
    enum RequestState { NOT_ALLOWED, DISCONNECTED, FAILED, AWAITING_DELIVERY }
    static RequestState requestMore(boolean allowed,boolean connected,MoreRequest request){
        if(!allowed)return RequestState.NOT_ALLOWED;
        if(!connected)return RequestState.DISCONNECTED;
        try{request.send();return RequestState.AWAITING_DELIVERY;}
        catch(Exception error){return RequestState.FAILED;}
    }
    static String requestMessage(RequestState state){
        switch(state){
            case DISCONNECTED:return "No se envió la solicitud: reanuda la conexión e inténtalo de nuevo.";
            case FAILED:return "No se pudo enviar la solicitud a WhatsApp. Puedes revisar los textos disponibles.";
            case AWAITING_DELIVERY:return "Petición enviada a WhatsApp. La entrega y la cobertura del periodo aún no están confirmadas.";
            default:return "";
        }
    }
    static String summary'''),
('''        if(repeated)return "Últimos "+period+" · no hay lotes nuevos por revisar; ya se revisaron los disponibles.";
        if(failures>0)return "Revisión parcial de "+period+" · "+received+" textos entregados · "+proposals+" propuestas nuevas.";
        if(!available||received==0)return "Últimos "+period+" · WhatsApp no entregó textos para esta revisión; no significa que el grupo esté vacío.";
        return "Últimos "+period+" · "+received+" textos entregados · "+proposals+" propuestas nuevas.";''',
'''        String scope="Periodo elegido: "+period;
        String coverage=" No se confirmó que llegara todo el historial del periodo.";
        if(repeated)return scope+" · no hay lotes nuevos; ya se revisaron los lotes conocidos."+coverage;
        if(!available||received==0)return scope+(failures>0?" · revisión parcial;":" ·")+
            " WhatsApp no entregó textos para esta revisión; no significa que el grupo esté vacío."+coverage;
        return (failures>0?"Revisión parcial · ":"")+scope+" · "+received+
            (received==1?" texto recibido dentro del periodo":" textos recibidos dentro del periodo")+
            " · "+proposals+(proposals==1?" propuesta nueva.":" propuestas nuevas.")+coverage;'''))
edit("WhatsAppSessionService",('''                    if(chat==null||!WhatsAppHistoryPeriod.canRead(chat.selected,chat.joined,chat.community,Prefs.get(this).getBoolean("wa_reading",false)))return;
                    if(!HistoryPageOptions.valid(count))throw new IllegalArgumentException("Solicitud de historial inválida.");
                    consents();
                    try{
                        WhatsAppNative.call(request("more").put("jid",value).put("count",count));
                        db.scanState(chat.key,"Petición enviada a WhatsApp. Aún no se confirmó la entrega ni la cobertura del periodo.");
                    }catch(Exception unavailable){
                        db.scanState(chat.key,"No se pudo pedir más historial. Revisa lo disponible o importa un chat exportado.");
                    }''','''                    if(chat==null)return;
                    SharedPreferences p=Prefs.get(this);
                    boolean allowed=WhatsAppHistoryPeriod.canRead(chat.selected,chat.joined,chat.community,p.getBoolean("wa_reading",false));
                    if(!HistoryPageOptions.valid(count))throw new IllegalArgumentException("Solicitud de historial inválida.");
                    WhatsAppHistoryPeriod.RequestState state=WhatsAppHistoryPeriod.requestMore(allowed,
                        p.getBoolean("wa_connected",false),()->{
                            consents();
                            WhatsAppNative.call(request("more").put("jid",value).put("count",count));
                        });
                    if(state==WhatsAppHistoryPeriod.RequestState.NOT_ALLOWED)return;
                    db.scanState(chat.key,WhatsAppHistoryPeriod.requestMessage(state));'''))
edit("MainActivity",
('Agenda Clara solo puede revisar el historial que WhatsApp entregue.','La revisión usa el periodo elegido. WhatsApp decide qué historial entrega; la solicitud no garantiza que llegue completo.'),
('            toast("Solicitud en curso. La revisión solo usará textos de los últimos "+periodLabel(whatsAppReviewDays())+".");','            toast("Solicitando historial. Revisa el estado del grupo para ver el resultado.");'))
