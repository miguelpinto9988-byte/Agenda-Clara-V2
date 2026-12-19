package pe.agendaclara.app;

final class WhatsAppLinkViewStateChecks {
    private static int count;
    private static void state(WhatsAppLinkViewState.Mode want,boolean l,boolean a,boolean r,String c,long expires,long start,long now){
        WhatsAppLinkViewState.Mode got=WhatsAppLinkViewState.choose(l,a,r,c,expires,start,now);
        if(want!=got)throw new AssertionError(want+" != "+got);
        count++;
    }
    public static void main(String[] args){
        long t=100_000L;String code="FICTICIO";
        state(WhatsAppLinkViewState.Mode.UNLINKED,false,false,false,"",0,0,t);
        state(WhatsAppLinkViewState.Mode.REQUESTING,false,false,false,"",0,t-100,t);
        state(WhatsAppLinkViewState.Mode.UNLINKED,false,false,false,"",0,t-45_000,t);
        state(WhatsAppLinkViewState.Mode.SHOW_CODE,false,false,false,code,t+1,0,t);
        state(WhatsAppLinkViewState.Mode.EXPIRED_CODE,false,false,false,code,t,0,t);
        state(WhatsAppLinkViewState.Mode.EXPIRED_CODE,false,false,false,code,t-1,0,t);
        state(WhatsAppLinkViewState.Mode.RESUME,true,false,true,"",0,0,t);
        state(WhatsAppLinkViewState.Mode.ACTIVE,true,true,false,code,t+5_000,0,t);
        state(WhatsAppLinkViewState.Mode.RELINK,false,false,true,"",0,0,t);
        state(WhatsAppLinkViewState.Mode.REQUESTING,false,false,true,"",0,t,t);
        state(WhatsAppLinkViewState.Mode.UNLINKED,false,false,false,"",0,t+5_000,t);
        if(WhatsAppLinkViewState.secondsLeft(t+1001,t)!=2||WhatsAppLinkViewState.secondsLeft(t,t)!=0)
            throw new AssertionError("expiration boundary");
        System.out.println("WHATSAPP_LINK_STATE_PASS "+(count+1));
    }
}
