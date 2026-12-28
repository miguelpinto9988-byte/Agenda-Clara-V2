package pe.agendaclara.app;
import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.Pattern;
import java.util.regex.Matcher;

/** Conservative interpretation of Moonshine's editable transcript. No auto-save. */
final class HabitVoiceDraft {
    String name, note = "";
    Integer start, end, days;
    boolean intervalRequested;
    private static final String NUMBER="(\\d{1,2}|doce|once|diez|nueve|ocho|siete|seis|cinco|cuatro|tres|dos|una|uno)";
    private static final String HOUR=NUMBER+"(?::(\\d{2})|\\s+y\\s+(media|cuarto))?\\s*(a\\s*\\.?\\s*m\\.?|p\\s*\\.?\\s*m\\.?|de la manana|de la tarde|de la noche)?";
    static HabitVoiceDraft parse(String spoken) {
        HabitVoiceDraft draft=new HabitVoiceDraft();
        draft.name=spoken.trim();
        String text=Normalizer.normalize(spoken,Normalizer.Form.NFD).replaceAll("\\p{M}","").toLowerCase(new Locale("es","PE"));
        String[] dayNames={"lunes","martes","miercoles","jueves","viernes","sabado","domingo"};
        int mask=0;
        if(Pattern.compile("\\b(todos los dias|cada dia|diariamente|a diario)\\b").matcher(text).find())mask=127;
        else if(Pattern.compile("\\b(lunes a viernes|lunes hasta viernes|dias de semana|entre semana)\\b").matcher(text).find())mask=31;
        else if(Pattern.compile("\\b(fin de semana|fines de semana)\\b").matcher(text).find())mask=96;
        else for(int i=0;i<7;i++)if(Pattern.compile("\\b"+dayNames[i]+"s?\\b").matcher(text).find())mask|=1<<i;
        if(mask!=0)draft.days=mask;
        Matcher range=Pattern.compile("\\b(?:desde|de)\\s+(?:las?\\s+)?"+HOUR+"\\s+(?:hasta|a)\\s+(?:las?\\s+)?"+HOUR).matcher(text);
        Matcher point=Pattern.compile("\\b(?:a las|a la|avisame a las|avisame a la)\\s+"+HOUR).matcher(text);
        int cut=-1;
        if(range.find()){
            draft.intervalRequested=true;
            draft.start=minutes(range,1); draft.end=minutes(range,5);cut=range.start();
            if(draft.start==null||draft.end==null||draft.end<=draft.start) {
                draft.start=null; draft.end=null; draft.note="Confirma las horas de inicio y fin (a. m. o p. m.).";
            }
        }else if(point.find()){
            draft.start=minutes(point,1);cut=point.start();
            if(draft.start==null)draft.note="Confirma si la hora es de la mañana o de la tarde.";
        }else draft.note="Selecciona la hora del hábito.";
        Matcher recurrence=Pattern.compile("\\b(?:todos los dias|cada dia|diariamente|a diario|los lunes|los martes|los miercoles|los jueves|los viernes|los sabados|los domingos|de lunes a viernes|fines? de semana)\\b").matcher(text);
        if(recurrence.find())cut=cut<0?recurrence.start():Math.min(cut,recurrence.start());
        if(cut>0 && cut<=spoken.length())draft.name=spoken.substring(0,cut).replaceAll("[,;:.\\s]+$","").trim();
        draft.name=draft.name.replaceFirst("(?i)^(?:recu[ée]rdame|avisame|avísame|agrega|crear|programa)\\s+","").trim();
        if(draft.name.isEmpty())draft.name=spoken;
        if(draft.days==null)draft.note+=(draft.note.isEmpty()?"":" ")+"Confirma los días de repetición.";
        return draft;
    }
    private static Integer minutes(Matcher m,int base) {
        String raw=m.group(base);
        int h;
        try{h=Integer.parseInt(raw);}catch(NumberFormatException e){
            switch(raw) {
                case "una": case "uno":h=1;break;case "dos":h=2;break;case "tres":h=3;break;case "cuatro":h=4;break;
                case "cinco":h=5;break;case "seis":h=6;break;case "siete":h=7;break;case "ocho":h=8;break;
                case "nueve":h=9;break;case "diez":h=10;break;case "once":h=11;break;case "doce":h=12;break;
                default:return null;
            }
        }
        int minute=m.group(base+1)!=null?Integer.parseInt(m.group(base+1)):
                "media".equals(m.group(base+2))?30:"cuarto".equals(m.group(base+2))?15:0;
        if(h>23||minute>59)return null;
        String period=m.group(base+3);
        if(period==null)return h==0||h>12?h*60+minute:null;
        if(h<1||h>12)return null;
        boolean pm=period.startsWith("p")||period.contains("tarde")||period.contains("noche");
        return (h%12+(pm?12:0))*60+minute;
    }
}
