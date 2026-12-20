package pe.agendaclara.app;

final class WhatsAppHistoryPeriod {
    private static final long DAY=86_400_000L;
    static final int[] PRESETS={1,5,7,30};
    private WhatsAppHistoryPeriod(){}
    static int validOrDefault(int days){return days>=1&&days<=365?days:30;}
    static int parseCustom(String raw){
        if(raw==null||!raw.trim().matches("[0-9]{1,3}"))return 0;
        int days=Integer.parseInt(raw.trim());return days>=1&&days<=365?days:0;
    }
    static boolean inside(long stamp,int days,long reference){
        return stamp>0&&stamp>=reference-validOrDefault(days)*DAY&&stamp<=reference+60_000L;
    }
    static boolean canRead(boolean selected,boolean joined,boolean community,boolean enabled){
        return selected&&joined&&!community&&enabled;
    }
    static String summary(int days,int received,int proposals,int failures,boolean repeated,boolean available){
        String period=days==1?"1 día":validOrDefault(days)+" días";
        if(repeated)return "Últimos "+period+" · no hay lotes nuevos por revisar; ya se revisaron los disponibles.";
        if(failures>0)return "Revisión parcial de "+period+" · "+received+" textos entregados · "+proposals+" propuestas nuevas.";
        if(!available||received==0)return "Últimos "+period+" · WhatsApp no entregó textos para esta revisión; no significa que el grupo esté vacío.";
        return "Últimos "+period+" · "+received+" textos entregados · "+proposals+" propuestas nuevas.";
    }
}
