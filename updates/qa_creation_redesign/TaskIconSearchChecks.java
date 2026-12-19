package pe.agendaclara.app;
public final class TaskIconSearchChecks{
    private static void yes(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] args){
        yes(TaskIconSearch.normalize(" QÚÍMICA   E-X ").equals("quimica e x"));
        int exact=TaskIconSearch.rank("quimica","Química","Materias","QUIMICA");
        int related=TaskIconSearch.rank("experimento","Experimento","Investigación y proyectos","quimica");
        yes(exact>related&&related>0);
        yes(TaskIconSearch.rank("vencimiento","Vencimiento","Tareas y plazos","fecha limite")>0);
        yes(TaskIconSearch.rank("lectura_activa","Lectura activa","Estudio y aprendizaje","lectura ac")>0);
        yes(TaskIconSearch.rank("biologia","Biología","Materias","quimica") == 0);
        yes(TaskIconSearch.phrase("Entregar informe de Química","quimica"));
        yes(!TaskIconSearch.phrase("Trabajo bioquimica","quimica"));
        System.out.println("TASK_ICON_SEARCH_PASS");
    }
}
