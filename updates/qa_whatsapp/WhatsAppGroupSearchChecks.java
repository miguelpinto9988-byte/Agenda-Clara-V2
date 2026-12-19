package pe.agendaclara.app;
final class WhatsAppGroupSearchChecks {
    static int count;
    static void check(boolean condition,String s){
        count++;if(!condition)throw new AssertionError(s);
    }
    static void match(String query,String group,String parent,boolean found){
        check(WhatsAppGroupSearch.matches(group,parent,WhatsAppGroupSearch.normalize(query))==found,query);
    }
    public static void main(String[] args){
        match("fisica 2026","Física · 2026",null,true);
        match("2026 FÍSICA","Física · 2026",null,true);
        match("2025 fisica","Física · 2026",null,false);
        match("unsa física","Física 2026","Comunidad UNSA",true);
        match("física andina","Física 2026","Comunidad UNSA",false);
        match("niños","Grupo Nin\u0303os",null,true);
        match("   a    12 ","A-12",null,true);
        match("Biología","BIOLOGÍA",null,true);
        match("",null,null,true);
        match("2026",null,null,false);
        check(WhatsAppGroupSearch.summary(2,3,4).equals("Última lista · 3 grupos confirmados · 2 comunidades · 4 sin confirmar"),"split status");
        check(WhatsAppGroupSearch.summary(0,1,0).equals("Última lista · 1 grupo confirmado"),"singular");
        System.out.println("WHATSAPP_GROUP_SEARCH_PASS "+count);
    }
}
