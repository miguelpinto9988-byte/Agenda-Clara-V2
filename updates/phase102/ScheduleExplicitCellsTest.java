package pe.agendaclara.app;

import java.util.*;
public final class ScheduleExplicitCellsTest {
    private static void check(boolean ok){if(!ok)throw new AssertionError("ruled weekday cells");}
    private static ScheduleGridInterpreter.Line line(String title,int x,int y){
        return new ScheduleGridInterpreter.Line(title,x-20,y-5,x+20,y+5);
    }
    public static void main(String[] args){
        int w=1000,h=240;
        int[] ink=new int[w*h];Arrays.fill(ink,255);
        for(int y=19;y<=43;y++)Arrays.fill(ink,w*y+15,w*y+982,0);
        for(int y:new int[]{75,111,138,171,202})Arrays.fill(ink,w*y+15,w*y+982,0);
        for(int y=44;y<=202;y++)for(int x:new int[]{15,70,115,345,475,560,645,730,815,900,982})ink[y*w+x]=0;
        List<ScheduleGridInterpreter.Line> lines=new ArrayList<>(Arrays.asList(
            line("CÓDIGO",91,29),line("ASIGNATURA",227,30),line("DOCENTE",408,30),line("AULA",514,31),
            line("Lunes",602,30),line("Martes",692,30),line("Miércoles",774,30),line("Jueves",850,30),line("Viernes",941,30)
        ));
        ScheduleGridInterpreter.Line head=ScheduleExplicitCells.header(lines,w);
        check(head!=null);
        ScheduleExplicitCells.Layout g=ScheduleExplicitCells.layout(lines,head,ink,w,h);
        check(g!=null&&g.rows.size()==5&&g.rows.get(0)[0]==43&&g.rows.get(0)[1]==75);
        check(g.cols.size()==6&&g.cols.get(0).left==115&&g.cols.get(0).right==345);
        check(g.cols.get(1).day==1&&g.cols.get(1).left==560&&g.cols.get(1).right==645);
        lines.add(line("Docente",290,30));
        check(ScheduleExplicitCells.layout(lines,head,ink,w,h)==null);
        check(ScheduleExplicitCells.ranges("21:00 - 22-30").get(0)[1]==1350);
        check(ScheduleExplicitCells.ranges("19-30 - 21:00").get(0)[0]==1170);
        check(ScheduleExplicitCells.ranges("18:00–19:30 / 1930–21:00").size()==2);
        check(ScheduleExplicitCells.ranges("19:30-21:0").isEmpty());
        check(ScheduleExplicitCells.ranges("22:00–01:00").isEmpty());
        System.out.println("10 checks of physical cell geometry and strict clock evidence passed");
    }
}
