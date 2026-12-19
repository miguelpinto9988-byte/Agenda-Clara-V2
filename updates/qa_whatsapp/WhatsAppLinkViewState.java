package pe.agendaclara.app;

/** Presentation only. A network interruption does not invalidate a saved WhatsApp link. */
final class WhatsAppLinkViewState {
    enum Mode { UNLINKED, REQUESTING, SHOW_CODE, EXPIRED_CODE, RESUME, ACTIVE, RELINK }
    private WhatsAppLinkViewState(){}
    static Mode choose(boolean linked,boolean authenticated,boolean mustRelink,String code,
                        long expires,long requestedAt,long now){
        if(linked)return authenticated?Mode.ACTIVE:Mode.RESUME;
        if(code!=null&&!code.trim().isEmpty())
            return expires>now?Mode.SHOW_CODE:Mode.EXPIRED_CODE;
        if(requestedAt>0 && requestedAt<=now && now-requestedAt<45_000L)
            return Mode.REQUESTING;
        return mustRelink?Mode.RELINK:Mode.UNLINKED;
    }
    static long secondsLeft(long expires,long now){
        return expires>now?1+(expires-now-1)/1000L:0L;
    }
}
