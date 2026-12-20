package pe.agendaclara.app;
import java.text.Normalizer;
import java.util.Locale;
final class WhatsAppGroupSearch {
    private WhatsAppGroupSearch(){}
    static String normalize(String s){
        return Normalizer.normalize(s==null?"":s,Normalizer.Form.NFD)
            .replaceAll("\\p{M}+","").toLowerCase(Locale.ROOT)
            .replaceAll("[^\\p{L}\\p{N}]+"," ").trim();
    }
    static boolean matches(String title,String parent,String q){
        if(q==null||q.isEmpty())return true;
        String text=normalize((title==null?"":title)+" "+(parent==null?"":parent));
        for(String token:q.split(" "))if(!text.contains(token))return false;
        return true;
    }
    static String summary(int communities,int confirmed,int unconfirmed){
        return "Última lista · "+confirmed+(confirmed==1?" grupo confirmado":" grupos confirmados")
          +(communities>0?" · "+communities+(communities==1?" comunidad":" comunidades"):"")
          +(unconfirmed>0?" · "+unconfirmed+" sin confirmar":"");
    }
}
