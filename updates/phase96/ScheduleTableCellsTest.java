package pe.agendaclara.app;
import java.util.*;
public final class ScheduleTableCellsTest {
    static ScheduleGridInterpreter.Line line(String str,int x,int y){
        return new ScheduleGridInterpreter.Line(str,x-30,y-8,x+30,y+8);
    }
    static void table(List<ScheduleGridInterpreter.Line> lines,int y,String title,String course,boolean ambiguous){
        lines.add(line(title,350,y-30));
        String[] headers={"HORA/DÍA","LUNES","MIÉRCOLES","VIERNES","HORA / DÍA","SÁBAD0"};
        int[] x={65,200,330,465,590,700};
        for(int i=0;i<x.length;i++)lines.add(line(headers[i],x[i],y));
        String[] left={"3:00 - 3:45 pm","3:45 - 4:30 pm","4:30 - 5:15 pm","5:15 - 6:00 pm"};
        String[] right={"9:00 - 9:45 am","9:45 - 10:30 am","10:30 - 11:10 am",ambiguous?"11:10 - 12:00 am":"11:10 - 11:50 am"};
        for(int i=0;i<4;i++){
            int r=y+42+31*i;
            lines.add(line(left[i],65,r));lines.add(line(right[i],590,r));
            lines.add(line(course,200,r));
            lines.add(line("RAZONAMIENTO",700,r-5));
            lines.add(line("VERBAL",700,r+5));
        }
    }
    static void check(boolean pass){if(!pass)throw new AssertionError("layout assertion");}
    public static void main(String[] args){
        List<ScheduleGridInterpreter.Line> lines=new ArrayList<>();
        table(lines,82,"3RO - 4TO DE PRIMARIA","MATEMÁTICA",true);
        table(lines,290,"5TO - 6TO DE PRIMARIA","LENGUAJE",false);
        List<ScheduleTableCells.Panel> out=ScheduleTableCells.parse(lines,780,480);
        check(out.size()==2);
        check(out.get(0).label.startsWith("3RO")); check(out.get(1).label.startsWith("5TO"));
        ScheduleParser.Result a=out.get(0).result,b=out.get(1).result;
        check(a.candidates.size()==7 && b.candidates.size()==8);
        check(a.candidates.stream().anyMatch(e->e.day==1&&e.start==900&&e.course.equals("MATEMÁTICA")));
        check(a.candidates.stream().anyMatch(e->e.day==6&&e.start==540&&e.course.equals("RAZONAMIENTO VERBAL")));
        check(a.candidates.stream().noneMatch(e->e.end==0));
        check(a.uncertain.stream().anyMatch(x->x.contains("12:00 am")));
        check(b.candidates.stream().noneMatch(e->e.course.equals("MATEMÁTICA")));
        lines.removeIf(l->l.x()>570&&l.x()<610);
        check(ScheduleTableCells.parse(lines,780,480).isEmpty());
        check(ScheduleTableCells.restoreClockSeparator("18:30 19:20").equals("18:30 - 19:20"));
        check(ScheduleTableCells.restoreClockSeparator("Taller 18:30 19:20").equals("Taller 18:30 19:20"));
        System.out.println("12 layout checks passed");
    }
}
