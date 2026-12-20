package pe.agendaclara.app;

public final class CourseIconPolicyTests {
    private static void expect(String name,String expected){
        String got=CourseIconPolicy.suggested(name);
        if(!expected.equals(got))throw new AssertionError(name+": "+got+" vs "+expected);
    }
    public static void main(String[] args){
        if(CourseIconPolicy.OPTIONS.length!=40||CourseIconPolicy.LABELS.length!=40)
            throw new AssertionError("Catálogo incompleto");
        String[][] samples={
            {"Literatura peruana","literatura"},{"Historia del Perú","historia"},
            {"Anatomía humana II","ciencias_salud"},{"Ciencias de la Salud","ciencias_salud"},
            {"Investigación educativa II","investigacion"},{"Metodología de la investigación","investigacion"},
            {"Didáctica de la Literatura","didactica"},{"Diseño y fotografía","diseno"},
            {"Fundamentos de Programación","programacion"},{"Cálculo diferencial","matematicas"},
            {"Educación Física II","educacion_fisica"},{"Química orgánica","quimica"},
            {"Proyecto de Marte","general"},{"Anatomías extrañas","general"},{null,"general"}};
        for(String[] s:samples)expect(s[0],s[1]);
        if(!"musica".equals(CourseIconPolicy.resolve("Literatura","musica",null))||
            !"literatura".equals(CourseIconPolicy.resolve("Literatura","musica",CourseIconPolicy.AUTO))||
            !"lectura".equals(CourseIconPolicy.resolve("Literatura","musica","lectura"))||
            !"literatura".equals(CourseIconPolicy.resolve("Literatura","../../bad","invalid")))
            throw new AssertionError("Prioridad incorrecta");
        System.out.println("COURSE_ICON_POLICY_PASS");
    }
}
