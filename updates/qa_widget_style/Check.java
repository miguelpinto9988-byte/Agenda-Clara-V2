import pe.agendaclara.app.AcademicWidgetCapacity;
class Check {public static void main(String[] ignored){
   for(int size:new int[]{170,235,300,355,425}){
     for(int count=0;count<=12;count++){
       int d=AcademicWidgetCapacity.day(size,count), w=AcademicWidgetCapacity.week(size,count);
       if(d>count||w>count||d>6||w>6||(count>0&&(d==0||w==0)))throw new AssertionError();
     }
   }
   if(AcademicWidgetCapacity.day(300,5)!=2||AcademicWidgetCapacity.week(300,5)!=2||
       AcademicWidgetCapacity.day(410,5)!=4||AcademicWidgetCapacity.week(410,5)!=4||
       AcademicWidgetCapacity.day(355,3)!=3||AcademicWidgetCapacity.week(355,3)!=3||
       AcademicWidgetCapacity.day(235,1)!=1||AcademicWidgetCapacity.week(235,1)!=1)
       throw new AssertionError("wrong adaptive thresholds");
   System.out.println("PASS: both widgets handle 0–12 classes and expected height thresholds");
}}
