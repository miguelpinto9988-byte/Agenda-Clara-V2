package pe.agendaclara.app;

public final class ScheduleVoiceDraftChecks {
  static void same(String phrase,String course,int day,int start,int end,String room){
    ScheduleVoiceDraft.Fields f=ScheduleVoiceDraft.parse(phrase);
    if(!course.equals(f.course)||day!=f.day||start!=f.start||end!=f.end||!room.equals(f.room))
      throw new AssertionError(phrase+" -> "+f.course+" | "+f.day+" | "+f.start+" | "+f.end+" | "+f.room);
  }
  public static void main(String[] args){
    same("Literatura los lunes de ocho a diez de la mañana, aula 204.","Literatura",1,480,600,"204");
    same("Tengo Anatomía el miércoles de las 7 p.m. a las 9 p.m. en el aula A-12","Anatomía",3,1140,1260,"A-12");
    same("Investigación los jueves de 14:30 a 16:15, laboratorio 9","Investigación",4,870,975,"9");
    same("Matemática cada martes de ocho a diez","Matemática",2,-1,-1,"");
    same("Física el martes o el jueves de ocho a diez","Física",0,-1,-1,"");
    same("Francés los sábados de 09:00 a 11:00","Francés",6,540,-1,"");
    same("Seminario el domingo de 22:00 a 24:00","Seminario",7,1320,1440,"");
    same("Literatura el lunes de ocho a diez de la mañana, aula 204","Literatura",1,480,600,"204");
    same("Curso especial el jueves de ocho y media de la mañana a nueve y cuarto de la mañana","Curso especial",4,510,555,"");
    same("Pintura el jueves de ocho a diez de la tarde si se confirma","Pintura",4,-1,-1,"");
    if(ScheduleVoiceDraft.gridStart(8,60,34)!=510)throw new AssertionError("Grid start");
    int[] row=ScheduleVoiceDraft.resize(480,540,false,7,20,60,35);
    if(row[0]!=480||row[1]!=575)throw new AssertionError("Resize end");
    int[] bounded=ScheduleVoiceDraft.resize(480,540,true,7,20,60,300);
    if(bounded[0]!=535||bounded[1]!=540)throw new AssertionError("Resize bound");
    System.out.println("SCHEDULE_VOICE_DRAFT_PASS");
  }
}
