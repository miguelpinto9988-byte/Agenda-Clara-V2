package pe.agendaclara.app;

final class WhatsAppCycle2Checks {
    private static int link, history;
    private static void check(boolean ok,String name){
        if(!ok)throw new AssertionError(name);
    }
    private static WhatsAppLinkViewState.Mode view(boolean linked,boolean active,boolean relink,
                                                  String code,long end,long start,long now){
        return WhatsAppLinkViewState.choose(linked,active,relink,code,end,start,now);
    }
    private static void incoming(WhatsAppHistoryPeriod.Delivery expected, boolean allowed,boolean all,
                                 boolean match,boolean fresh,boolean hasMap,boolean hasGroup,int texts,String name){
        check(WhatsAppHistoryPeriod.delivery(allowed,all,match,fresh,hasMap,hasGroup,texts)==expected,name);
        history++;
    }
    public static void main(String[] args){
        long t=100000L;
        final WhatsAppLinkViewState.Mode pending=view(false,false,false,"",0,t,t);
        final WhatsAppLinkViewState.Mode linked=view(true,true,false,"",0,0,t);
        final WhatsAppLinkViewState.Mode resume=view(true,false,false,"",0,0,t);
        final WhatsAppLinkViewState.Mode relink=view(false,false,true,"",0,0,t);
        final WhatsAppLinkViewState.Mode show=view(false,false,false,"SINTETICO",t+1,0,t);
        final WhatsAppLinkViewState.Mode expired=view(false,false,false,"SINTETICO",t+1,0,t+1);
        check(!WhatsAppLinkViewState.mayAskForCode(pending),"double submit");link++;
        check(!WhatsAppLinkViewState.mayAskForCode(linked),"linked while dialog open");link++;
        check(!WhatsAppLinkViewState.mayAskForCode(resume),"saved link should resume");link++;
        check(WhatsAppLinkViewState.mayAskForCode(relink),"explicit relink remains possible");link++;
        check(WhatsAppLinkViewState.mayAskForCode(expired),"replacement allowed after expiry");link++;
        check(!WhatsAppLinkViewState.sameAction(show,expired),"expired while screen remains drawn");link++;
        check(!WhatsAppLinkViewState.sameAction(linked,resume),"refresh button after network loss");link++;
        check(!WhatsAppLinkViewState.sameAction(resume,relink),"resume button after invalidation");link++;
        check(WhatsAppLinkViewState.sameAction(resume,resume),"stable resume keeps working");link++;
        final WhatsAppHistoryPeriod.Delivery ignore=WhatsAppHistoryPeriod.Delivery.IGNORE;
        final WhatsAppHistoryPeriod.Delivery unknown=WhatsAppHistoryPeriod.Delivery.UNKNOWN;
        final WhatsAppHistoryPeriod.Delivery reported=WhatsAppHistoryPeriod.Delivery.REPORTED;
        incoming(reported,true,true,true,true,true,true,2,"background batch delivered A");
        incoming(ignore,true,true,true,true,true,false,0,"same batch must not update absent B");
        incoming(ignore,false,true,true,true,true,true,4,"revoked C in batch");
        incoming(ignore,true,true,true,true,false,false,0,"global unknown");
        incoming(ignore,true,true,true,false,true,true,2,"late delivery with old period");
        incoming(unknown,true,false,true,true,false,false,0,"individual unknown");
        incoming(reported,true,false,true,true,true,false,0,"explicit individual, no text delivered");
        incoming(reported,true,true,true,true,true,true,0,"explicit zero from batch");
        incoming(unknown,true,false,true,true,true,true,-1,"invalid individual count");
        incoming(ignore,true,true,true,true,true,true,-1,"invalid count in global batch");
        incoming(ignore,true,false,false,true,true,true,3,"individual B must not modify A");
        check(WhatsAppHistoryPeriod.summary(5,2,1,1,false,true).startsWith("Revisión parcial"),"partial still visible");history++;
        long now=1_800_000_000_000L, day=86_400_000L;
        check(WhatsAppHistoryPeriod.selectedReviewDays(0)==5,"new installation reviews five days");
        check(WhatsAppHistoryPeriod.selectedReviewDays(30)==30,"explicit preference is preserved");
        check(WhatsAppHistoryPeriod.selectedReviewDays(7)==7,"allows other presets");
        check(WhatsAppHistoryPeriod.selectedReviewDays(-1)==5,"invalid preference falls back to five");
        check(WhatsAppHistoryPeriod.inside(now-5*day,WhatsAppHistoryPeriod.selectedReviewDays(0),now),"five day cutoff inclusive");
        check(!WhatsAppHistoryPeriod.inside(now-5*day-1,WhatsAppHistoryPeriod.selectedReviewDays(0),now),"older messages excluded");
        System.out.println("WHATSAPP_FIVE_DAY_DEFAULT_PASS 6");
        System.out.println("WHATSAPP_CYCLE2_LINK_PASS "+link);
        System.out.println("WHATSAPP_CYCLE2_DELIVERY_PASS "+history);
    }
}
