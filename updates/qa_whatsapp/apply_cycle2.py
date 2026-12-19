from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else "AgendaClara")/"app/src/main/java/pe/agendaclara/app"

def edit(name, *edits):
    p=root/(name+".java")
    src=p.read_text()
    for old,new in edits:
        assert src.count(old)==1, (name, src.count(old), old[:180])
        src=src.replace(old,new,1)
    p.write_text(src)

edit("WhatsAppLinkViewState",('    static long secondsLeft', '''    static boolean sameAction(Mode shown,Mode current){
        return shown == current;
    }
    static boolean mayAskForCode(Mode current){
        return current == Mode.UNLINKED || current == Mode.RELINK ||
               current == Mode.SHOW_CODE || current == Mode.EXPIRED_CODE;
    }
    static long secondsLeft'''))

edit("MainActivity",
('    void linkWhatsapp(){\n        dialogBuilder()', '''    WhatsAppLinkViewState.Mode currentWhatsAppLinkMode(){
        SharedPreferences p=Prefs.get(this);
        return WhatsAppLinkViewState.choose(p.getBoolean("wa_linked",false),
            p.getBoolean("wa_connected",false)&&WhatsAppSessionService.running,
            p.getBoolean("wa_relink_required",false),p.getString("wa_pair_code",""),
            p.getLong("wa_pair_expires",0),p.getLong("wa_pair_requested",0),System.currentTimeMillis());
    }
    void linkWhatsapp(){
        if(!WhatsAppLinkViewState.mayAskForCode(currentWhatsAppLinkMode())){render();return;}
        dialogBuilder()'''),
('x->dialog.getButton(-1).setOnClickListener(v->{String number=phone.getText()', '''x->dialog.getButton(-1).setOnClickListener(v->{
                    if(!WhatsAppLinkViewState.mayAskForCode(currentWhatsAppLinkMode())){
                        dialog.dismiss();render();toast("La conexión cambió. Revisa su estado antes de continuar.");return;
                    }
                    String number=phone.getText()'''),
('                if(linked)session(connected?"groups":"resume",null);else linkWhatsapp();', '''                WhatsAppLinkViewState.Mode current=currentWhatsAppLinkMode();
                if(!WhatsAppLinkViewState.sameAction(linking,current)){render();return;}
                if(current==WhatsAppLinkViewState.Mode.ACTIVE)session("groups",null);
                else if(current==WhatsAppLinkViewState.Mode.RESUME)session("resume",null);
                else linkWhatsapp();'''),
('pair.addView(button("Abrir WhatsApp",this::openWhatsapp));refreshPairingAt(expires);', '''pair.addView(button("Abrir WhatsApp",()->{
                    SharedPreferences latest=Prefs.get(this);
                    if(currentWhatsAppLinkMode()!=WhatsAppLinkViewState.Mode.SHOW_CODE ||
                       expires!=latest.getLong("wa_pair_expires",0)||!code.equals(latest.getString("wa_pair_code",""))){
                        render();return;
                    }
                    openWhatsapp();
                }));refreshPairingAt(expires);'''),
('". No se activará la lectura de ningún otro grupo.")','". El estado de cada grupo se actualiza al recibir sus resultados. No se activará la lectura de otros grupos.")'))

edit("WhatsAppHistoryPeriod",
('    static String summary', '''    enum Delivery { IGNORE, UNKNOWN, REPORTED }
    static Delivery delivery(boolean eligible,boolean allGroups,boolean targetMatches,
                             boolean currentPeriod,boolean hasCounts,boolean containsGroup,int count){
        if(!eligible||!currentPeriod||!targetMatches)return Delivery.IGNORE;
        // An unsolicited batch can cover only some groups; no entry is not a zero.
        if(allGroups&&(!hasCounts||!containsGroup||count<0))return Delivery.IGNORE;
        return !hasCounts||(containsGroup&&count<0)?Delivery.UNKNOWN:Delivery.REPORTED;
    }
    static String summary'''))

edit("WhatsAppSessionService",
('if(chat.selected&&chat.joined&&!chat.community&&!chat.jid.isEmpty()&&(jid.isEmpty()||jid.equals(chat.jid)))', '''if(!jid.isEmpty()&&jid.equals(chat.jid)&&WhatsAppHistoryPeriod.canRead(chat.selected,chat.joined,chat.community,Prefs.get(this).getBoolean("wa_reading",false)))'''),
('''            String jid=e.optString("jid");int days=WhatsAppHistoryPeriod.validOrDefault(e.optInt("period_days",reviewDays()));
            JSONObject by=e.optJSONObject("texts_by_group");
            for(Store.Chat chat:db.chats())if(WhatsAppHistoryPeriod.canRead(chat.selected,chat.joined,chat.community,Prefs.get(this).getBoolean("wa_reading",false))&&!chat.jid.isEmpty()&&(jid.isEmpty()||jid.equals(chat.jid))){
                int delivered=by==null?0:Math.max(0,by.optInt(chat.jid,0));''','''            String jid=e.optString("jid");int activeDays=reviewDays();
            int rawDays=e.has("period_days")?e.optInt("period_days",-1):activeDays;
            if(rawDays!=activeDays)return;
            boolean all=jid.isEmpty(),reading=Prefs.get(this).getBoolean("wa_reading",false);
            JSONObject by=e.optJSONObject("texts_by_group");
            for(Store.Chat chat:db.chats()){
                if(chat.jid.isEmpty())continue;
                boolean hasCount=by!=null&&by.has(chat.jid);
                int delivered=hasCount?by.optInt(chat.jid,-1):0;
                boolean eligible=WhatsAppHistoryPeriod.canRead(chat.selected,chat.joined,chat.community,reading);
                WhatsAppHistoryPeriod.Delivery result=WhatsAppHistoryPeriod.delivery(eligible,all,
                    all||jid.equals(chat.jid),rawDays==activeDays,by!=null,hasCount,delivered);
                if(result==WhatsAppHistoryPeriod.Delivery.IGNORE)continue;
                if(result==WhatsAppHistoryPeriod.Delivery.UNKNOWN){
                    db.scanState(chat.key,"WhatsApp no confirmó cuántos textos entregó en esta revisión.");
                    continue;
                }
                int days=activeDays;'''))
