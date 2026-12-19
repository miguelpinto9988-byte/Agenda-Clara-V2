package pe.agendaclara.app;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

final class SyllabusScannedWeek {
    private SyllabusScannedWeek(){}
    private static final Pattern WEEK=Pattern.compile("[\\[‘“]?semana\\s*(?:n[°ºo.*]?\\s*)?(0?[1-9]|1[0-9]|2[0-4])\\s*[:.]?");
    private static final Pattern TITLE=Pattern.compile("examen (?:parcial|final|sustitutorio|de aplazados)\\.?");
    private static final String DATE="\\d{1,2}/\\d{1,2}/\\d{2,4}";
    private static final Pattern FROM=Pattern.compile("^\\(?\\s*del?\\s+("+DATE+")\\s+a[l]?\\s*$");
    private static final Pattern UNTIL=Pattern.compile("^("+DATE+")\\s*\\)?[.]?$");
    static final class Box {
        final String text,fold; final int left,top,right,bottom;
        Box(String text,int left,int top,int right,int bottom){
            this.text=text.trim();fold=SyllabusReviewIntelligence.fold(text);
            this.left=left;this.top=top;this.right=right;this.bottom=bottom;
        }
        int x(){return (left+right)/2;} int y(){return (top+bottom)/2;}
        int h(){return Math.max(1,bottom-top);}
    }
    static List<SyllabusEventParser.Event> find(int page,int imageWidth,int imageHeight,List<Box> input){
        List<SyllabusEventParser.Event> out=new ArrayList<>();
        if(input==null||input.size()>600||imageWidth<100||imageHeight<100)return out;
        List<Box> lines=new ArrayList<>(input);
        lines.sort(Comparator.comparingInt(Box::y));
        int lane=Math.max(10,imageWidth/35);
        for(Box title:lines){
            if(!TITLE.matcher(title.fold).matches())continue;
            Box header=null;
            for(Box b:lines){
                if(b.y()>=title.y())break;
                if(b.fold.equals("semana")&&b.right<title.left)header=b;
            }
            if(header==null)continue;
            List<Box> weekBoxes=new ArrayList<>();
            for(Box b:lines) {
                if(b.y()<=header.y())continue;
                if(b.y()>title.y()+imageHeight/10)break;
                if(b.fold.equals("semana"))break;
                if(Math.abs(b.x()-header.x())<=lane&&WEEK.matcher(b.fold).matches())weekBoxes.add(b);
            }
            Box weekBox=null, previous=null;
            int week=0,best=Integer.MAX_VALUE;
            for(int i=1;i<weekBoxes.size();i++){
                Box p=weekBoxes.get(i-1),q=weekBoxes.get(i);
                int index=weekNo(q),dy=title.y()-q.y();
                // Trust a row only when its predecessor is in the same explicit
                // week column, with consecutive numbering and a clear vertical gap.
                if(weekNo(p)+1!=index||q.y()-p.y()<Math.max(p.h(),q.h())*2)continue;
                if(dy< -q.h()/2||dy>Math.min(q.h()*3,(q.y()-p.y())*2/3))continue;
                if(i+1<weekBoxes.size()&&title.y()>=weekBoxes.get(i+1).y()-q.h()/2)continue;
                int dx=title.left-q.right;
                if(dx< -lane/4||dx>imageWidth/6)continue;
                if(Math.abs(dy)<best){best=Math.abs(dy);weekBox=q;week=index;previous=p;}
            }
            if(weekBox==null)continue;
            boolean datedRight=false;
            for(Box b:lines) {
                if(b.left<=weekBox.right||Math.abs(b.y()-title.y())>title.h())continue;
                if(SyllabusEventParser.explicitDate(b.text)!=null){datedRight=true;break;}
            }
            if(datedRight)continue;
            Box first=null,last=null;
            for(Box b:lines){
                if(b.y()<=weekBox.y()||b.y()>weekBox.y()+Math.min((weekBox.y()-previous.y())*2/3,weekBox.h()*4))continue;
                if(Math.abs(b.x()-header.x())>lane||b.right>=title.left)continue;
                if(first==null&&FROM.matcher(b.fold).matches())first=b;
                else if(first!=null&&last==null&&b.y()>first.y()&&UNTIL.matcher(b.fold).matches())last=b;
            }
            LocalDate start=null,end=null;
            if(first!=null&&last!=null) {
                Matcher a=FROM.matcher(first.fold),b=UNTIL.matcher(last.fold);
                if(a.matches()&&b.matches()) {
                    LocalDate low=SyllabusDateInterpreter.date(a.group(1),0),high=SyllabusDateInterpreter.date(b.group(1),0);
                    if(low!=null&&high!=null&&ChronoUnit.DAYS.between(low,high)>=1&&ChronoUnit.DAYS.between(low,high)<=7){
                        start=low;end=high;
                    }
                }
            }
            String label=title.text.replaceFirst("\\.$","");
            String evidence="Semana "+week+" | "+label;
            if(start!=null)evidence+=" | Del "+start+" al "+end;
            out.add(new SyllabusEventParser.Event(label,"Examen",null,start,end,week,week,page,evidence,
                "Pág. "+page+" · "+evidence));
        }
        return out;
    }
    static List<SyllabusEventParser.Event> supplement(List<SyllabusEventParser.Page> pages,List<SyllabusEventParser.Event> events){
        ArrayList<SyllabusEventParser.Event> out=new ArrayList<>(events);
        for(SyllabusEventParser.Page page:pages){
            if(page==null)continue;
            for(SyllabusEventParser.Event item:page.scannedWeekEvidence){
                boolean existingStrong=false;int weaker=-1;
                for(int i=0;i<out.size();i++){
                    SyllabusEventParser.Event prior=out.get(i);
                    if(prior.page!=page.number||!"Examen".equals(prior.type)
                        ||!SyllabusReviewIntelligence.fold(prior.title).equals(SyllabusReviewIntelligence.fold(item.title)))continue;
                    if(prior.date!=null||prior.windowStart!=null||prior.windowEnd!=null
                        ||(prior.week==item.week&&item.windowStart==null)){existingStrong=true;break;}
                    if(prior.week==0||prior.week==item.week)weaker=i;
                }
                if(!existingStrong){
                    if(weaker>=0)out.set(weaker,item);
                    else if(out.size()<150)out.add(item);
                }
            }
        }
        return out;
    }
    private static int weekNo(Box b){
        Matcher m=WEEK.matcher(b.fold);
        return m.matches()?Integer.parseInt(m.group(1)):0;
    }
}
