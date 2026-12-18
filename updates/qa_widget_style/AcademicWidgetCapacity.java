package pe.agendaclara.app;

/** Layout budgets in dp; reserve footer space only when there are hidden rows. */
public final class AcademicWidgetCapacity {
    public static final int MAX_ROWS=6;
    private AcademicWidgetCapacity(){}
    public static int day(int height,int count){
        return visible(height,count,(height<210?53:76)+14+31,69,0);
    }
    public static int week(int height,int count){
        return visible(height,count,(height<175?0:51)+12+42,64,26);
    }
    private static int visible(int height,int count,int chrome,int row,int footer){
        if(count<=0)return 0;
        int slots=Math.max(1,Math.min(MAX_ROWS,(height-chrome)/row));
        if(count>slots) slots=Math.max(1,Math.min(MAX_ROWS,(height-chrome-footer)/row));
        return Math.min(count,slots);
    }
    public static String more(int remaining){return "+"+remaining+(remaining==1?" clase":" clases");}
}
