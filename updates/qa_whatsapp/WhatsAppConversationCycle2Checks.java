package pe.agendaclara.app;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.*;
import java.util.List;

/** Synthetic messages only, exercising the same analyzer used on a selected chat. */
final class WhatsAppConversationCycle2Checks {
    public static void main(String[] args) throws Exception {
        ZoneId zone=ZoneId.of("America/Lima");
        long now=ZonedDateTime.of(2026,12,19,13,0,0,0,zone).toInstant().toEpochMilli();
        boolean baseline=args[0].equals("baseline");
        int failures=0;
        for(int i=1;i<args.length;i++){
            int total=0,correct=0,first20=0;
            for(String row:Files.readAllLines(Path.of(args[i]))){
                if(row.isBlank())continue;
                String[] parts=row.split("\t",2);
                ConversationAnalyzer.Message m=new ConversationAnalyzer.Message();
                m.id="synthetic-"+total;m.sender="qa";m.body=parts[1];m.time=now;
                List<ConversationAnalyzer.Finding> findings=ConversationAnalyzer.analyze(List.of(m),zone,now);
                total++;
                if(findings.size()==Integer.parseInt(parts[0])){
                    correct++;if(total<=20)first20++;
                }else{
                    System.out.println("WHATSAPP_CONVERSATION_MISS "+Path.of(args[i]).getFileName()+":"+total);
                }
                if(!baseline && m.body.startsWith("No dejen pendiente entregar el resumen mañana") &&
                  (findings.size()!=1||!findings.get(0).proposal.ambiguous))
                    throw new AssertionError("No adivinar seis de la mañana o de la tarde");
            }
            failures+=total-correct;
            System.out.println("WHATSAPP_CONVERSATION_"+(baseline?"BASE":"PASS")+" "+Path.of(args[i]).getFileName()+" "+correct+"/"+total+" primeros20="+first20);
        }
        if(!baseline&&failures>0)throw new AssertionError(failures+" wrong cases");
    }
}
