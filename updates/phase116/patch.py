from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text()
anchor='''    private static String normalizeMoonshineCorrection(String value){'''
insert=r'''    private static final Pattern INDEPENDENT_CANCEL=Pattern.compile(
        "(?s)(?:[.;!?]\\s*(?:mejor\\s+)?|[,;]\\s*mejor\\s+|\\s+mejor\\s+)"+
        "no\\s+(?:guardes|anotes|agendes|crees|registres|apuntes)\\s+"+
        "(?:esta|la)\\s+tarea\\s*(?:,?\\s+por\\s+favor)?\\s*[.!?]*$");
    private static boolean independentCancellation(String source){
        Matcher command=INDEPENDENT_CANCEL.matcher(source);
        if(!command.find())return false;
        String lead=source.substring(0,command.start()).trim();
        // A quoted title was masked before this check. Also protect explicit
        // prose introductions when dictation turned a colon into a period.
        return !lead.matches("(?s).*(?:\\b(?:frase|texto|mensaje|leyenda|letrero|cita)(?:\\s+(?:que\\s+)?dice)?|\\bdijo|\\bescribio)\\s*[:,]?$");
    }
'''
old=r'''|no la guardes)(?:\\s*[,;]?\\s+por favor)?\\s*[.!]?$");'''
new=old[:-1]+''' || independentCancellation(normalized);'''
if 'private static final Pattern INDEPENDENT_CANCEL' not in s:
    assert s.count(anchor)==1 and s.count(old)==1
    p.write_text(s.replace(anchor,insert+anchor).replace(old,new))
print("Las cancelaciones terminales explícitas impiden proponer una tarea")
