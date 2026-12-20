from pathlib import Path
import sys
d=Path(sys.argv[1]) if len(sys.argv)>1 else Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
def sub(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)
p=d/'ActivityClassifier.java';s=p.read_text()
s=sub(s,'|contesten|llevar|lleven|lleva)";','|contesten|llevar|lleven|lleva|comparar|comparen|corregir|corrijan)";')
s=sub(s,'|me pregunto|seria bueno)\\\\b");','|me pregunto|seria bueno|sabremos si|nos diran si|se confirmara si|se decidira si)\\\\b");')
where='    private static final Pattern DIRECTIVE='
s=sub(s,where,r'''    private static final Pattern EXPLICIT_PENDING=p("^(?:falta|faltan|queda pendiente|quedan pendientes|nos toca|les toca|me toca|te toca)\\s+"+VERBS+"\\b\\s+\\S+");
    private static final Pattern CONCRETE_REQUEST=p("^pasame\\s+(?:el|la|los|las|un|una)\\s+(?:informe|resumen|entrega|borrador|ensayo|formulario|ficha|archivo|ejercicios?)\\b.*\\b(?:hoy|manana|antes de las|hasta las|a las)\\b");
'''+where)
s=sub(s,'if(DIRECTIVE.matcher(s).find()||OBLIGATION.matcher(s).find()||ASSIGNED.matcher(s).find()){',
'''if(DIRECTIVE.matcher(s).find()||OBLIGATION.matcher(s).find()||ASSIGNED.matcher(s).find()
            ||EXPLICIT_PENDING.matcher(s).find()||CONCRETE_REQUEST.matcher(s).find()){''')
p.write_text(s)
p=d/'MessageParser.java';s=p.read_text()
s=sub(s,'    public static final class Proposal {',r'''    private static final Pattern EXPLICIT_REASSIGNMENT=Pattern.compile("(?iu)^\\s*(?:ya no es|no va) para (?:hoy|ma[ñn]ana)\\s*:\\s*(.+)$");
    public static final class Proposal {''')
s=sub(s,'''        String bounded=text.length()>12000?text.substring(0,12000):text;
''','''        String bounded=text.length()>12000?text.substring(0,12000):text;
        if(!manual){
            Matcher correction=EXPLICIT_REASSIGNMENT.matcher(bounded);
            if(correction.matches()){
                Proposal revised=parseOne(correction.group(1).trim(),now,zone,false);
                if(revised.action&&revised.dateKnown){
                    revised.original=bounded;
                    revised.ambiguous=true;
                    revised.reason="El mensaje corrige un plazo anterior. Confirma la nueva fecha.";
                    out.add(revised);return out;
                }
            }
        }
''')
s=sub(s,'else if(hour>=1&&hour<=12&&!suffix.startsWith("h")){',
      'else if(hour>=1&&hour<=12&&!suffix.startsWith("h")&&!(hasColon&&time.group(1).startsWith("0"))){')
p.write_text(s)
