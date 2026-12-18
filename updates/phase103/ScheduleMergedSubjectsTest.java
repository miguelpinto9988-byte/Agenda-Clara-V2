package pe.agendaclara.app;
import java.util.*;
public class ScheduleMergedSubjectsTest {
    private static void check(boolean v){if(!v)throw new AssertionError("subject span misidentified");}
    private static ScheduleGridInterpreter.Line L(String n,int x){
        return new ScheduleGridInterpreter.Line(n,x-15,21,x+15,31);
    }
    public static void main(String[] args){
        int w=1000,h=278;int[] p=new int[w*h];Arrays.fill(p,255);
        for(int y:new int[]{39,72,104,137,168,199,231})
            Arrays.fill(p,y*w+(y==72||y==104||y==168?345:15),y*w+983,177);
        for(int y=39;y<=231;y++)for(int x:new int[]{15,115,345,475,560,645,730,815,900,982})
            p[y*w+x]=175;
        List<ScheduleGridInterpreter.Line> a=new ArrayList<>(Arrays.asList(
            L("Ciclo",70),L("Asignatura",189),L("Sección",391),L("Aula",515),
            L("Lunes",600),L("Martes",685),L("Miércoles",770),L("Jueves",850),L("Viernes",940)
        ));
        var head=ScheduleExplicitCells.header(a,w);
        var layout=ScheduleExplicitCells.layout(a,head,p,w,h);
        check(layout!=null);check(layout.hasSpans());check(layout.rows.size()==6);
        check(Arrays.equals(layout.subjectByRow,new int[]{0,0,0,1,1,2}));
        check(Arrays.equals(layout.subjects.get(0),new int[]{39,137,0}));
        check(Arrays.equals(layout.subjects.get(1),new int[]{137,199,3}));
        Arrays.fill(p,104*w+117,104*w+250,177);
        layout=ScheduleExplicitCells.layout(a,head,p,w,h);
        check(layout!=null&&layout.hasSpans());
        check(layout.subjectByRow[0]<0&&layout.subjectByRow[1]<0);
        check(layout.subjectByRow[2]!=layout.subjectByRow[3]);
        a.add(L("Martes",770));
        check(ScheduleExplicitCells.layout(a,head,p,w,h)==null);
        System.out.println("10 merged-subject and ambiguity checks passed");
    }
}
