package pe.agendaclara.app;
import java.nio.file.*;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.List;
final class TemporalAgendaBench {
    public static void main(String[] args)throws Exception{
        ZoneId zone=ZoneId.of("America/Lima");long ref=ZonedDateTime.of(2026,12,19,13,0,0,0,zone).toInstant().toEpochMilli();
        DateTimeFormatter format=DateTimeFormatter.ofPattern("uuuu-MM-dd HH:mm");
        for(String row:Files.readAllLines(Path.of(args[0]))){
            String[] x=row.split("\t",2);
            List<MessageParser.Proposal> p=MessageParser.parse(x[1],ref,zone,false);
            String result="REV";
            if(p.size()==1&&p.get(0).hasExplicitSchedule())result=format.format(Instant.ofEpochMilli(p.get(0).due).atZone(zone));
            System.out.println(result);
        }
    }
}
