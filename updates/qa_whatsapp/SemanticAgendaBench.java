package pe.agendaclara.app;
import java.nio.file.*;
import java.time.*;
final class SemanticAgendaBench {
 public static void main(String[] args)throws Exception{
  ZoneId z=ZoneId.of("America/Lima");
  long t=ZonedDateTime.of(2026,12,19,13,0,0,0,z).toInstant().toEpochMilli();
  for(String line:Files.readAllLines(Path.of(args[0])))if(!line.isBlank()){
   String s=line.split("\\t",2)[1];
   System.out.println(MessageParser.parse(s,t,z,false).stream().anyMatch(p->p.action)?1:0);
  }
 }
}
