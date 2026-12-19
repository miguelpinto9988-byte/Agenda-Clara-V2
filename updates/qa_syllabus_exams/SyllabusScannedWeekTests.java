package pe.agendaclara.app;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

public final class SyllabusScannedWeekTests {
    private static SyllabusScannedWeek.Box box(String text,int x,int y,int width){
        return new SyllabusScannedWeek.Box(text,x,y,x+width,y+18);
    }
    private static List<SyllabusScannedWeek.Box> grid(String start,String end,String title){
        return new ArrayList<>(List.of(box("SEMANA",290,476,64),box("Semana N° 06",278,699,90),
            box("Semana N° 07",277,904,88),box("Semana N° 08",277,1068,91),
            box(start,281,1094,91),box(end,296,1117,60),box(title,401,1089,106)));
    }
    private static List<SyllabusEventParser.Event> scan(List<SyllabusScannedWeek.Box> boxes){
        return SyllabusScannedWeek.find(3,1929,1363,boxes);
    }
    private static void ok(boolean condition,String name){if(!condition)throw new AssertionError(name);}
    public static void main(String[] args){
        var good=grid("(Del 29/09/25 al","04/10/25)","Examen Parcial");
        var events=scan(good);
        ok(events.size()==1,"partial");
        var e=events.get(0);
        ok(e.week==8&&e.date==null&&e.page==3,"week no day");
        ok(LocalDate.of(2025,9,29).equals(e.windowStart)&&LocalDate.of(2025,10,4).equals(e.windowEnd),"verbatim interval");
        var incomplete=scan(grid("(Del 29/09/25 al","","Examen Parcial")).get(0);
        ok(incomplete.windowStart==null&&incomplete.date==null,"one endpoint not a day");
        var inverted=scan(grid("(Del 24/11/25 al","29/07/25)","Examen Parcial")).get(0);
        ok(inverted.windowStart==null&&inverted.date==null,"do not fix an inverted range");
        ok(scan(grid("(Del 24/05/25 al","15/06/25)","Examen Final")).get(0).windowStart==null,"too wide");
        ok(scan(grid("(Del 29/09/25 al","04/10/25)","El Examen Parcial vale 40%")).isEmpty(),"policy");
        ok(scan(grid("(Del 29/09/25 al","04/10/25)","Mención de Examen Parcial")).isEmpty(),"mention");
        ok(scan(grid("(Del 29/09/25 al","04/10/25)","Examen Final; Examen Sustitutorio")).isEmpty(),"multi exam unclear");
        var noHeader=new ArrayList<>(good);noHeader.remove(0);
        ok(scan(noHeader).isEmpty(),"header absent");
        var shifted=new ArrayList<>(good);shifted.set(3,box("Semana N° 08",600,1068,91));
        ok(scan(shifted).isEmpty(),"bad column");
        var nonconsecutive=new ArrayList<>(good);nonconsecutive.set(2,box("Semana N° 04",277,904,88));
        ok(scan(nonconsecutive).isEmpty(),"unreliable chronology");
        var after=new ArrayList<>(good);after.set(6,box("Examen Parcial",401,1189,106));
        ok(scan(after).isEmpty(),"not beside week");
        var explicit=new ArrayList<>(good);explicit.add(box("01/10/2025",540,1090,90));
        ok(scan(explicit).isEmpty(),"explicit dates owned by original parser");
        var work=new ArrayList<>(good);work.set(6,box("Proyecto final",401,1089,106));
        ok(scan(work).isEmpty(),"other kinds untouched");
        var page=new SyllabusEventParser.Page(3,"","",events);
        var dated=new SyllabusEventParser.Event("Examen parcial","Examen",LocalDate.of(2025,10,2),3,"impreso");
        var undated=new SyllabusEventParser.Event("Examen parcial","Examen",null,3,"mención");
        var merged=SyllabusScannedWeek.supplement(List.of(page),List.of(undated));
        ok(merged.size()==1&&merged.get(0).week==8&&merged.get(0).date==null,"keep one confirmed row");
        merged=SyllabusScannedWeek.supplement(List.of(page),List.of(dated));
        ok(merged.size()==1&&merged.get(0).date.equals(dated.date),"explicit date not overwritten");
        System.out.println("SYLLABUS_SCAN_WEEK_PASS");
    }
}
