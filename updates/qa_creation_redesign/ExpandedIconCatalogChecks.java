package pe.agendaclara.app;

import java.util.HashSet;

public final class ExpandedIconCatalogChecks {
    private static void equal(String expected,String actual){
        if(!expected.equals(actual))throw new AssertionError(expected+" != "+actual);
    }
    public static void main(String[] args){
        HashSet<String> keys=new HashSet<>();
        for(String key:CourseIconPolicy.OPTIONS)
            if(!keys.add(key)||!CourseIconPolicy.valid(key))throw new AssertionError(key);
        for(String[] row:AgendaIconCatalogData.ENTRIES){
            if(!keys.add(row[0])||!CourseIconPolicy.valid(row[0]))throw new AssertionError(row[0]);
            equal(row[1],CourseIconPolicy.label(row[0]));
        }
        if(keys.size()<200||keys.size()>300)throw new AssertionError(keys.size());
        equal("literatura",CourseIconPolicy.resolve("Literatura peruana","",""));
        equal("ciencias_salud",CourseIconPolicy.resolve("Anatomía humana","",null));
        equal("investigacion",CourseIconPolicy.resolve("Investigación educativa","",null));
        equal("presupuesto",CourseIconPolicy.resolve("Literatura","presupuesto",null));
        equal("tutoria",CourseIconPolicy.resolve("Literatura","presupuesto","tutoria"));
        equal("literatura",CourseIconPolicy.resolve("Literatura","presupuesto",CourseIconPolicy.AUTO));
        if(CourseIconPolicy.valid("@auto")||CourseIconPolicy.valid("desconocido"))throw new AssertionError();
        System.out.println("EXPANDED_ICON_CATALOG_PASS "+keys.size());
    }
}
