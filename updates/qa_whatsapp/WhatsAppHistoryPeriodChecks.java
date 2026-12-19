package pe.agendaclara.app;

final class WhatsAppHistoryPeriodChecks {
    static int count;
    static void c(boolean got){if(!got)throw new AssertionError("check "+(count+1));count++;}
    public static void main(String[] args){
        for(int v:new int[]{1,5,7,30,90,365})c(WhatsAppHistoryPeriod.parseCustom(""+v)==v);
        for(String bad:new String[]{"",null,"0","-1","366","1.5","2147483648","abc"})c(WhatsAppHistoryPeriod.parseCustom(bad)==0);
        for(int bad:new int[]{0,366,-1})c(WhatsAppHistoryPeriod.validOrDefault(bad)==30);
        long now=1_700_000_000_000L;
        c(WhatsAppHistoryPeriod.inside(now-86400000L,1,now));
        c(!WhatsAppHistoryPeriod.inside(now-86400001L,1,now));
        c(!WhatsAppHistoryPeriod.inside(now+60001L,7,now));
        c(WhatsAppHistoryPeriod.canRead(true,true,false,true));
        c(!WhatsAppHistoryPeriod.canRead(false,true,false,true));
        c(!WhatsAppHistoryPeriod.canRead(true,false,false,true));
        c(!WhatsAppHistoryPeriod.canRead(true,true,true,true));
        c(!WhatsAppHistoryPeriod.canRead(true,true,false,false));
        c(WhatsAppHistoryPeriod.summary(5,0,0,0,false,false).contains("no significa"));
        c(WhatsAppHistoryPeriod.summary(7,0,0,0,true,true).contains("ya se revisaron"));
        c(WhatsAppHistoryPeriod.summary(7,2,1,1,false,true).contains("parcial"));
        c(WhatsAppHistoryPeriod.summary(1,2,1,0,false,true).contains("1 día"));
        System.out.println("WHATSAPP_HISTORY_PERIOD_PASS "+count);
    }
}
