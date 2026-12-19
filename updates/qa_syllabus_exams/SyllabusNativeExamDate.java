package pe.agendaclara.app;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/** Links split numeric dates only inside a recognized teaching-plan table. */
final class SyllabusNativeExamDate {
    private SyllabusNativeExamDate(){}
    private static final Pattern EXPLICIT_DAY=Pattern.compile("[0-3]?[0-9]/[01]?[0-9]/(?:20[0-9]{2}|[0-9]{2})");
    private static final Pattern FULL_EXAM=Pattern.compile(
        "(?:[1-9](?:er|ro|do|to|mo|no|vo)?\\.?|primer|segundo|tercer|cuarto|quinto)\\s+examen\\s+parcial(?:\\s+teorico)?");
    private static final Pattern SPLIT_EXAM=Pattern.compile(
        "(?:[1-9](?:er|ro|do|to|mo|no|vo)?\\.?|primer|segundo|tercer|cuarto|quinto)\\s+examen");
    private static final Pattern WEEK=Pattern.compile("semana\\s+(?:0?[1-9]|1[0-9]|2[0-4])");
    private static final Pattern QUALIFIER=Pattern.compile("teorico|parcial(?:\\s+teorico)?");
    static final class Cell {
        final String text, folded;
        final float left,right,y;
        Cell(String t,float l,float r,float y){text=t;folded=SyllabusReviewIntelligence.fold(t);left=l;right=r;this.y=y;}
        float center(){return (left+right)/2;}
    }
    static final class Pair {
        final String label, evidence;
        final LocalDate date;
        Pair(String l,String e,LocalDate d){label=l;evidence=e;date=d;}
    }
    static List<Pair> find(List<Cell> cells){
        List<Pair> out=new ArrayList<>();
        for(int h=0;h+2<cells.size();h++){
            Cell contents=cells.get(h), activities=cells.get(h+1), resources=cells.get(h+2);
            if(!"contenidos".equals(contents.folded)||!"actividades".equals(activities.folded)
                ||!"recursos".equals(resources.folded)||!sameLine(contents,activities)||!sameLine(contents,resources)
                ||activities.left-contents.right<24||resources.left-activities.right<24)continue;
            float margin=activities.left-15, prior=contents.y;
            for(int i=h+3;i<cells.size();i++){
                Cell label=cells.get(i);
                if(label.y-prior>72||"contenidos".equals(label.folded)||label.folded.matches("(?:evaluacion|metodologia|bibliografia).*"))break;
                prior=label.y;
                if(label.center()>=margin||label.left<contents.left-30||label.y-contents.y<8)continue;
                boolean split=SPLIT_EXAM.matcher(label.folded).matches();
                if(!split&&!FULL_EXAM.matcher(label.folded).matches())continue;
                Cell week=null;
                for(int j=Math.max(h+3,i-6);j<Math.min(cells.size(),i+6);j++){
                    Cell c=cells.get(j);
                    if(WEEK.matcher(c.folded).matches()&&sameLine(label,c)&&c.right<label.left-5)week=c;
                }
                Cell continuation=null,pick=null;int candidates=0;
                for(int j=i+1;j<cells.size();j++){
                    Cell c=cells.get(j); float dy=c.y-label.y;
                    if(dy>44)break;
                    if(c.center()>=margin||dy<5||c.left<contents.left-30)continue;
                    if(FULL_EXAM.matcher(c.folded).matches()||SPLIT_EXAM.matcher(c.folded).matches()
                        ||WEEK.matcher(c.folded).matches()||c.folded.matches(".*\\b(?:firma|entrega|exposicion|consolidacion|feriado|ecoe|plazo)\\b.*"))break;
                    if(QUALIFIER.matcher(c.folded).matches()&&Math.abs(c.center()-label.center())<=25&&dy<=19)continuation=c;
                    if(!EXPLICIT_DAY.matcher(c.folded).matches())continue;
                    candidates++;
                    if(week!=null&&dy<=19&&Math.abs(c.center()-week.center())<=18)pick=c;
                    else if(week==null&&dy<=44&&Math.abs(c.center()-label.center())<=19)pick=c;
                }
                if(candidates!=1||pick==null||continuation==null)continue;
                if(week!=null&&!sameLine(pick,continuation))continue;
                if(week==null&&(!split||pick.y-continuation.y<6||!sameExamEcho(cells,i,label,margin,resources.left-15)))continue;
                LocalDate date=SyllabusDateInterpreter.date(pick.text,0);
                if(date==null)continue;
                String exam=label.text+" "+continuation.text;
                String evidence=(week==null?"":week.text+" | ")+exam+" | "+pick.text;
                out.add(new Pair(exam,evidence,date));
            }
        }
        return out;
    }
    private static boolean sameLine(Cell a,Cell b){return Math.abs(a.y-b.y)<=4;}
    private static boolean sameExamEcho(List<Cell> cells,int i,Cell label,float margin,float end){
        for(int j=i+1;j<cells.size();j++){
            Cell c=cells.get(j);
            if(c.y-label.y>19)break;
            if(c.center()>=margin&&c.center()<end&&c.folded.equals("examen parcial"))return true;
        }
        return false;
    }
}
