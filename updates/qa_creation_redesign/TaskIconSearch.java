package pe.agendaclara.app;

import java.text.Normalizer;
import java.util.Locale;

final class TaskIconSearch {
    private TaskIconSearch(){}
    static String normalize(CharSequence text){
        if(text==null)return "";
        return Normalizer.normalize(text.toString(),Normalizer.Form.NFD)
            .replaceAll("\\p{M}+","").toLowerCase(Locale.ROOT)
            .replaceAll("[^a-z0-9]+"," ").trim();
    }
    static String tags(String key){
        switch(key){
            case "experimento": return "quimica laboratorio ensayo prueba";
            case "laboratorio": return "ciencias practica analisis";
            case "entrega": return "entregar enviar informe presentar";
            case "vencimiento": return "plazo vence fecha limite vencida";
            case "prioridad": return "importante urgente";
            case "recordatorio": return "recordar aviso alerta";
            case "anotacion": return "nota anotar escribir comentario";
            case "recorte": return "recortar tijeras";
            case "lectura_activa": return "leer estudio subrayar";
            case "pendientes": return "por hacer pendiente";
            default: return "";
        }
    }
    static int rank(String key,String label,String category,String query){
        final String q=normalize(query), title=normalize(label), id=normalize(key);
        if(q.isEmpty())return 0;
        if(title.equals(q)||id.equals(q))return 4;
        if(title.startsWith(q)||id.startsWith(q))return 3;
        if(all(title+" "+id,q))return 2;
        return all(title+" "+id+" "+normalize(category)+" "+tags(key),q)?1:0;
    }
    static boolean phrase(String title,String value){
        String needle=normalize(value);
        return !needle.isEmpty() && (" "+normalize(title)+" ").contains(" "+needle+" ");
    }
    private static boolean all(String candidate,String query){
        for(String token:query.split(" "))if(!candidate.contains(token))return false;
        return true;
    }
}
