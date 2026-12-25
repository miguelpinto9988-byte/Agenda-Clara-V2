package pe.agendaclara.app;
public class BlockCompareTest {
    static ScheduleEntry entry(String name,int day,int start,int end,String room){
        ScheduleEntry e=new ScheduleEntry();e.course=name;e.day=day;e.start=start;e.end=end;e.room=room;return e;
    }
    static void check(boolean value,String name){if(!value)throw new AssertionError(name);}
    public static void main(String[] args){
        ScheduleParser.Result baseline=new ScheduleParser.Result(),block=new ScheduleParser.Result();
        ScheduleEntry a=entry("Literatura Hispanoamericana",1,480,540,"A101");
        ScheduleEntry b=entry("Literatura Hispanoamericana II",2,480,540,"A102");
        baseline.candidates.add(a);baseline.candidates.add(b);
        block.candidates.add(entry("Literatura Hispanoamericana II",1,480,540,"X"));
        block.candidates.add(entry("Curso incompatible",2,500,570,"X"));
        block.candidates.add(entry("Historia del Perú",3,480,540,"A103"));
        ScheduleBlockReread.compare(baseline,block);
        check(baseline.candidates.size()==3,"No overlap or level merge");
        check(a.course.equals("Literatura Hispanoamericana"),"Do not invent level");
        check(a.room.equals("A101")&&b.room.equals("A102"),"Retain rooms");
        check(baseline.reviewOnlyKeys.contains(ScheduleOcrFusion.key(baseline.candidates.get(2))),"New proposal unselected");
        ScheduleParser.Result longer=new ScheduleParser.Result();
        longer.candidates.add(entry("Literatura Hispanoamericana Contemporánea",1,480,540,"X"));
        ScheduleBlockReread.compare(baseline,longer);
        check(a.course.equals("Literatura Hispanoamericana Contemporánea"),"recover fuller wording");
        check(a.room.equals("A101"),"original room remains");
        check(baseline.reviewOnlyKeys.contains(ScheduleOcrFusion.key(a)),"renamed proposal unselected");
        ScheduleEntry wed=entry("Literatvra Hispanoamericana II",3,600,660,"B201");
        baseline.candidates.add(wed);
        check(ScheduleCourseRecognition.compare(b.course,wed.course)!=ScheduleCourseRecognition.Relation.DIFFERENT,
            "Global course matcher recognizes spelling variant on another day");
        check(!b.course.equals(wed.course),"Never merge spelling variant without explicit user");
        check(ScheduleCourseRecognition.compare("Literatura Hispanoamericana I","Literatura Hispanoamericana II")
            ==ScheduleCourseRecognition.Relation.DIFFERENT,"Protect distinct levels");
        int[] pixels=new int[100*120];java.util.Arrays.fill(pixels,255);
        for(int y=0;y<120;y++)for(int x=0;x<100;x++)if(x==10||x==50||x==90||y==10||y==55||y==100)pixels[y*100+x]=0;
        check(ScheduleBlockReread.rails(pixels,100,120,true).size()==3,"monochrome row rails");
        check(ScheduleBlockReread.rails(pixels,100,120,false).size()==3,"monochrome column rails");
        java.util.List<int[]> proposals=ScheduleBlockReread.proposeNames(java.util.Arrays.asList(
            "Tendencias educativas","Tendencias","Historia","Historia de la educación",
            "Investigación","Investigación educativa","Literatura I","Literatura II"));
        check(proposals.size()==3,"Global photo name suggestions, without distinct levels");
        check(ScheduleBlockReread.proposeNames(java.util.Arrays.asList("Tendencias","Tendencias educativas",
            "Tendencias pedagógicas")).isEmpty(),"Ambiguous prefix must not propose unique merge");
        System.out.println("PASS: block name reconciliation, boundaries, levels and room preservation");
    }
}