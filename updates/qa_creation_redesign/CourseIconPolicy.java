package pe.agendaclara.app;

import java.text.Normalizer;
import java.util.Locale;

/** Pure course-title matching shared by all screens. Explicit choices never depend on this policy. */
final class CourseIconPolicy {
    static final String AUTO="@auto";
    static final String GENERAL="general";
    static final String[] OPTIONS={
        "administracion","arte","biologia","ciencias","ciencias_salud","comunicacion",
        "contabilidad","deporte","derecho","didactica","diseno","economia","educacion_fisica",
        "educacion_inclusiva","emprendimiento","escritura","estadistica","evaluacion_educativa",
        "filosofia","fisica","fotografia","general","geografia","historia","ingenieria","ingles",
        "investigacion","lectura","literatura","marketing","matematicas","musica","pedagogia",
        "programacion","psicologia","quimica","robotica","sociologia","tecnologia_educativa",
        "tendencias_educativas"};
    static final String[] LABELS={
        "Administración","Arte","Biología","Ciencias","Ciencias de la salud","Comunicación",
        "Contabilidad","Deporte","Derecho","Didáctica","Diseño","Economía","Educación física",
        "Educación inclusiva","Emprendimiento","Escritura","Estadística","Evaluación educativa",
        "Filosofía","Física","Fotografía","General","Geografía","Historia","Ingeniería","Inglés",
        "Investigación","Lectura","Literatura","Marketing","Matemáticas","Música","Pedagogía",
        "Programación","Psicología","Química","Robótica","Sociología","Tecnología educativa",
        "Tendencias educativas"};
    private static final String[][] ALIASES={
        {"ciencias_salud","ciencias de la salud","anatomia","fisiologia","medicina","enfermeria",
            "obstetricia","odontologia","farmacologia"},
        {"programacion","informatica","computacion","desarrollo de software"},
        {"matematicas","matematica","algebra","geometria","calculo","aritmetica"},
        {"investigacion","metodologia de la investigacion","metodos de investigacion"},
        {"ingenieria","ingenierias"},
        {"pedagogia","educacion"},
        {"quimica","bioquimica"},
        {"escritura","redaccion"},
    };
    private CourseIconPolicy(){}
    static boolean valid(String icon){
        for(String key:OPTIONS)if(key.equals(icon))return true;
        return false;
    }
    static boolean draftChoice(String key){return AUTO.equals(key)||valid(key);}
    static String label(String key){
        for(int i=0;i<OPTIONS.length;i++)if(OPTIONS[i].equals(key))return LABELS[i];
        return "General";
    }
    static String normalize(String title){
        return title==null?"":Normalizer.normalize(title,Normalizer.Form.NFD)
            .replaceAll("\\p{M}+","").toLowerCase(Locale.ROOT)
            .replaceAll("[^a-z0-9]+"," ").trim();
    }
    private static int score(String title,String phrase,boolean direct){
        String q=" "+phrase+" ";
        if(title.equals(phrase))return direct?1000:950;
        if(!(" "+title+" ").contains(q))return 0;
        int words=phrase.split(" ").length;
        int start=title.startsWith(phrase+" ")?22:0;
        return words*100+start+(direct?8:0);
    }
    static String suggested(String raw){
        String title=normalize(raw);
        if(title.isEmpty())return GENERAL;
        int best=0;
        boolean tied=false;
        String chosen=GENERAL;
        for(String key:OPTIONS){
            if(GENERAL.equals(key))continue;
            String phrase=key.replace('_',' ');
            // “Arte” in the name of an artistic course is valid. Do not match substrings.
            int points=score(title,phrase,true);
            for(String[] group:ALIASES)if(key.equals(group[0]))
                for(int i=1;i<group.length;i++)points=Math.max(points,score(title,group[i],false));
            if(points>best){best=points;chosen=key;tied=false;}
            else if(points>0&&points==best)tied=true;
        }
        return tied?GENERAL:chosen;
    }
    static String resolve(String course,String saved,String draft){
        if(AUTO.equals(draft))return suggested(course);
        if(valid(draft))return draft;
        return valid(saved)?saved:suggested(course);
    }
}
