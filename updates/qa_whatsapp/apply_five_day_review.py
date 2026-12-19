from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else "AgendaClara")/"app/src/main/java/pe/agendaclara/app"
def change(name,*pairs):
    p=root/(name+".java");s=p.read_text()
    for a,b in pairs:
        assert s.count(a)==1,(name,s.count(a),a[:120]);s=s.replace(a,b,1)
    p.write_text(s)
change("WhatsAppHistoryPeriod",
('    static final int[] PRESETS','    static final int DEFAULT_REVIEW_DAYS=5;\n    static final int[] PRESETS'),
('    static int parseCustom','''    static int selectedReviewDays(int explicitDays){
        return explicitDays>=1&&explicitDays<=365?explicitDays:DEFAULT_REVIEW_DAYS;
    }
    static int parseCustom'''))
fallback='return WhatsAppHistoryPeriod.validOrDefault(p.getInt("wa_review_days",p.getInt("wa_history_days",30)));'
new='return WhatsAppHistoryPeriod.selectedReviewDays(p.getInt("wa_review_days",0));'
change("MainActivity",(fallback,new),
('        int days=WhatsAppHistoryPeriod.validOrDefault(value);','        int days=WhatsAppHistoryPeriod.selectedReviewDays(value);'),
('            toast("Pidiendo el historial. Revisa el estado del grupo.");','            toast("Solicitud en curso. La revisión solo usará textos de los últimos "+periodLabel(whatsAppReviewDays())+".");'))
change("WhatsAppSessionService",(fallback,new),
('db.scanState(chat.key,"Petición enviada a WhatsApp. No hay confirmación de entrega todavía.");','db.scanState(chat.key,"Petición enviada a WhatsApp. Aún no se confirmó la entrega ni la cobertura del periodo.");'))
