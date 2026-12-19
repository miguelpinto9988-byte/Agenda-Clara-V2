from pathlib import Path
from shutil import copyfile
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path("AgendaClara")
root=base/"app/src/main/java/pe/agendaclara/app"
def sub(s,old,new):
    assert s.count(old)==1,(old,s.count(old))
    return s.replace(old,new,1)
p=root/"MainActivity.java";s=p.read_text()
s=sub(s,'new String[]{"wa_pair_requested","wa_relink_required","wa_status"','new String[]{"wa_review_days","wa_pair_requested","wa_relink_required","wa_status"')
a=s.index('            int days=prefs.getInt("wa_history_days",30);controls.addView(')
b=s.index('\n            controls.addView(text("Se interpreta',a)
s=s[:a]+'''            int days=whatsAppReviewDays();
            controls.addView(button("Periodo de revisión: "+periodLabel(days),()->chooseWhatsAppPeriod(null)));
            controls.addView(text("Se aplica solo a grupos con lectura autorizada. WhatsApp puede entregar solo parte del periodo.",12,MUTED,false));'''+s[b:]
s=sub(s,'    void chooseHistoryCount(Store.Chat chat){','''    int whatsAppReviewDays(){
        SharedPreferences p=Prefs.get(this);
        return WhatsAppHistoryPeriod.validOrDefault(p.getInt("wa_review_days",p.getInt("wa_history_days",30)));
    }
    String periodLabel(int days){return days==1?"1 día":days+" días";}
    void chooseWhatsAppPeriod(Store.Chat chat){
        String[] labels={"1 día","5 días","7 días","30 días","Personalizado"};
        dialogBuilder().setTitle("Periodo para revisar").setItems(labels,(d,n)->{
            if(n<WhatsAppHistoryPeriod.PRESETS.length){
                setWhatsAppPeriod(WhatsAppHistoryPeriod.PRESETS[n],chat);
                return;
            }
            EditText field=input("Días (1 a 365)",""+whatsAppReviewDays(),android.text.InputType.TYPE_CLASS_NUMBER);
            AlertDialog dialog=dialogBuilder().setTitle("Periodo personalizado").setView(field)
                .setNegativeButton("Cancelar",null).setPositiveButton("Aplicar",null).create();
            dialog.setOnShowListener(v->dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(b->{
                int value=WhatsAppHistoryPeriod.parseCustom(field.getText().toString());
                if(value==0){field.setError("Escribe un número entre 1 y 365.");return;}
                dialog.dismiss();setWhatsAppPeriod(value,chat);
            }));dialog.show();
        }).setNegativeButton("Cancelar",null).show();
    }
    void setWhatsAppPeriod(int value,Store.Chat chat){
        int days=WhatsAppHistoryPeriod.validOrDefault(value);
        SharedPreferences p=Prefs.get(this);
        SharedPreferences.Editor edit=p.edit().putInt("wa_review_days",days);
        // A review window does not silently erase previously retained data.
        int retention=WhatsAppHistoryPeriod.validOrDefault(p.getInt("wa_history_days",30));
        if(days>retention)edit.putInt("wa_history_days",days);
        edit.apply();session("consent",null);
        if(chat!=null)requestWhatsAppReview(chat);
        render();
    }
    void requestWhatsAppReview(Store.Chat chat){
        Store.Chat current=Store.get(this).getChat(chat.key);
        SharedPreferences p=Prefs.get(this);
        if(current==null||current.jid.isEmpty()||
           !WhatsAppHistoryPeriod.canRead(current.selected,current.joined,current.community,p.getBoolean("wa_reading",false))){
            toast("Autoriza este grupo y activa la lectura.");return;
        }
        if(!p.getBoolean("wa_connected",false)||!WhatsAppSessionService.running){
            toast("Reanuda la conexión antes de revisar el historial.");return;
        }
        session("history",current.jid);
    }
    void chooseHistoryCount(Store.Chat chat){''')
s=sub(s,'''                details.addView(button("Revisar historial sincronizado",()->session("history",chat.jid)));
                details.addView(button("Mensajes anteriores · "+HistoryPageOptions.saved(Prefs.get(this).getInt("wa_history_count",50)),()->chooseHistoryCount(chat)));''',
'''                details.addView(button("Revisar últimos "+periodLabel(whatsAppReviewDays()),()->requestWhatsAppReview(chat)));
                details.addView(button("Cambiar periodo para revisar",()->chooseWhatsAppPeriod(chat)));
                details.addView(text("Agenda Clara solo puede revisar el historial que WhatsApp entregue.",11,MUTED,false));''')
p.write_text(s)
p=root/"WhatsAppSessionService.java";s=p.read_text()
s=sub(s,'if(chat.selected&&!chat.jid.isEmpty()&&chat.joined)ids.put(chat.jid);','if(chat.selected&&!chat.jid.isEmpty()&&chat.joined&&!chat.community)ids.put(chat.jid);')
s=sub(s,'.put("days",Prefs.get(this).getInt("wa_history_days",30))','.put("days",reviewDays())')
s=sub(s,'    /** Reconcile native login state;', '''    private int reviewDays(){
        SharedPreferences p=Prefs.get(this);
        return WhatsAppHistoryPeriod.validOrDefault(p.getInt("wa_review_days",p.getInt("wa_history_days",30)));
    }
    /** Reconcile native login state;''')
s=sub(s,'if(chat==null||!chat.selected||!Prefs.get(this).getBoolean("wa_reading",false))return;', '''if(chat==null||!WhatsAppHistoryPeriod.canRead(chat.selected,chat.joined,chat.community,Prefs.get(this).getBoolean("wa_reading",false)))return;''')
s=sub(s,'            db.recordMessage(key,m);','''            if(e.optBoolean("historical")&&!WhatsAppHistoryPeriod.inside(m.time,reviewDays(),System.currentTimeMillis()))return;
            if(!db.recordMessage(key,m))return;''')
a=s.index('        }else if("history_start".equals(type)){');b=s.index('        }else if("logged_out".equals(type)){',a)
s=s[:a]+'''        }else if("history_start".equals(type)){
            String jid=e.optString("jid");
            for(Store.Chat chat:db.chats())if(chat.selected&&chat.joined&&!chat.community&&!chat.jid.isEmpty()&&(jid.isEmpty()||jid.equals(chat.jid)))
                db.scanState(chat.key,"Revisando el historial que WhatsApp ponga disponible…");
        }else if("history_done".equals(type)){
            String jid=e.optString("jid");int days=WhatsAppHistoryPeriod.validOrDefault(e.optInt("period_days",reviewDays()));
            JSONObject by=e.optJSONObject("texts_by_group");
            for(Store.Chat chat:db.chats())if(WhatsAppHistoryPeriod.canRead(chat.selected,chat.joined,chat.community,Prefs.get(this).getBoolean("wa_reading",false))&&!chat.jid.isEmpty()&&(jid.isEmpty()||jid.equals(chat.jid))){
                int delivered=by==null?0:Math.max(0,by.optInt(chat.jid,0));
                boolean repeated=e.optBoolean("already_processed");
                int proposals=repeated||delivered==0?0:ReviewFlow.analyzeLinked(this,chat.key,true,"",days);
                db.scanState(chat.key,WhatsAppHistoryPeriod.summary(days,delivered,proposals,e.optInt("failed_chunks"),repeated,e.optBoolean("has_pointers")));
            }
'''+s[b:]
p.write_text(s)
p=root/"ReviewFlow.java";s=p.read_text()
s=sub(s,'''    public static int analyzeLinked(Context c,String chatKey,boolean historical,String liveMessageId){
        Store db=Store.get(c);''','''    public static int analyzeLinked(Context c,String chatKey,boolean historical,String liveMessageId){
        SharedPreferences p=Prefs.get(c);
        int days=WhatsAppHistoryPeriod.validOrDefault(p.getInt("wa_review_days",p.getInt("wa_history_days",30)));
        return analyzeLinked(c,chatKey,historical,liveMessageId,days);
    }
    public static int analyzeLinked(Context c,String chatKey,boolean historical,String liveMessageId,int days){
        Store db=Store.get(c);''')
s=sub(s,'''        List<ConversationAnalyzer.Message> messages=db.messages(chatKey,historical?4000:120);''','''        List<ConversationAnalyzer.Message> messages=db.messages(chatKey,historical?4000:120);
        if(historical){long now=System.currentTimeMillis();messages.removeIf(m->!WhatsAppHistoryPeriod.inside(m.time,days,now));}''')
p.write_text(s)
copyfile(Path(__file__).with_name("WhatsAppHistoryPeriod.java"),root/"WhatsAppHistoryPeriod.java")
