from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
def sub(s,old,new):
    assert s.count(old)==1,(old,s.count(old))
    return s.replace(old,new,1)
a=root/'ActivityClassifier.java'
s=a.read_text()
done=r'''    private static final Pattern DONE_WITH_SUBJECT=p("(?:^|[;.!?]\\s*)(?:(?:el|la|los|las)\\s+)?(?:tarea|trabajo|informe|archivo|formulario|ejercicios?|entrega|exposicion|proyecto|pago)\\b[^;.!?]{0,45}\\b(?:(?:ya\\s+(?:(?:lo|la|los|las)\\s+)?(?:subi|subieron|mande|mandaron|envie|enviaron|presente|presentaron|complete|completaron))|(?:(?:ya\\s+)?(?:se\\s+(?:hizo|subio|envio|presento|completo|entrego)|quedo\\s+(?:subid[oa]|hech[oa]|entregad[oa]|presentad[oa]|enviad[oa]|completad[oa]))))\\b");
    private static boolean closed(String normalized){return CLOSED.matcher(normalized).find()||DONE_WITH_SUBJECT.matcher(normalized).find();}
'''
s=sub(s,'    public static boolean isClosed(String text){return CLOSED.matcher(MessageParser.normalize(text)).find();}',done+'    public static boolean isClosed(String text){return closed(MessageParser.normalize(text));}')
s=sub(s,'if(CLOSED.matcher(s).find()){r.closed=true;', 'if(closed(s)){r.closed=true;')
a.write_text(s)
p=root/'MessageParser.java'
s=p.read_text()
s=sub(s,'            int validCount=0;','            int validCount=0;boolean explicitClosed=false;')
s=sub(s,'                if(!candidate.action)continue;','                if(!candidate.action){explicitClosed|=ActivityClassifier.isClosed(piece);continue;}')
s=sub(s,'            if(validCount>1)return independent;','            if(validCount>1||(!manual&&validCount==1&&explicitClosed))return independent;')
p.write_text(s)
