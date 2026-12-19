package pe.agendaclara.app;

final class WhatsAppHistoryRequestChecks {
    static int count;
    static void check(boolean x){if(!x)throw new AssertionError("Request case "+(count+1));count++;}
    public static void main(String[] args){
        int[] sends={0};
        var blocked=WhatsAppHistoryPeriod.requestMore(false,true,()->sends[0]++);
        check(blocked==WhatsAppHistoryPeriod.RequestState.NOT_ALLOWED&&sends[0]==0);
        var disconnected=WhatsAppHistoryPeriod.requestMore(true,false,()->sends[0]++);
        check(disconnected==WhatsAppHistoryPeriod.RequestState.DISCONNECTED&&sends[0]==0);
        check(WhatsAppHistoryPeriod.requestMessage(disconnected).contains("No se envió"));
        var failure=WhatsAppHistoryPeriod.requestMore(true,true,()->{sends[0]++;throw new IllegalStateException("fixture");});
        check(failure==WhatsAppHistoryPeriod.RequestState.FAILED&&sends[0]==1);
        check(!WhatsAppHistoryPeriod.requestMessage(failure).contains("Petición enviada"));
        var sent=WhatsAppHistoryPeriod.requestMore(true,true,()->sends[0]++);
        check(sent==WhatsAppHistoryPeriod.RequestState.AWAITING_DELIVERY&&sends[0]==2);
        check(WhatsAppHistoryPeriod.requestMessage(sent).contains("aún no están confirmadas"));
        String positive=WhatsAppHistoryPeriod.summary(5,1,1,0,false,true);
        check(positive.contains("1 texto recibido dentro del periodo")&&positive.contains("1 propuesta nueva")&&positive.contains("No se confirmó"));
        check(WhatsAppHistoryPeriod.summary(7,3,1,0,false,true).contains("7 días"));
        check(WhatsAppHistoryPeriod.summary(5,0,0,1,false,false).contains("revisión parcial"));
        check(WhatsAppHistoryPeriod.summary(5,0,0,0,false,false).contains("no significa que el grupo esté vacío"));
        check(WhatsAppHistoryPeriod.summary(5,0,0,0,true,true).contains("lotes conocidos"));
        System.out.println("WHATSAPP_HISTORY_REQUEST_PASS "+count);
    }
}
