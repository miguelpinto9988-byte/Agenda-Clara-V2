"""Repair a single OCR glyph confusion only inside an explicitly dated exam row."""
from pathlib import Path
from sys import argv

folder = Path(argv[1] if len(argv) > 1 else "AgendaClara/app/src/main/java/pe/agendaclara/app")
reader = folder / "SyllabusDocumentReader.java"
source = reader.read_text(encoding="utf-8")
needle = "InputImage.fromBitmap(bitmap,0))).getText();"
if source.count(needle) != 1:
    raise SystemExit("Expected the current ML Kit syllabus PDF reader.")
reader.write_text(source.replace(needle, needle + "\n                        recognized=SyllabusOcrOrdinalGuard.repair(recognized);"), encoding="utf-8")
(folder / "SyllabusOcrOrdinalGuard.java").write_text(r'''
package pe.agendaclara.app;
import java.util.*;
import java.util.regex.*;

/** OCR-only normalization of constrained labels. Never changes dates, native PDF text or Word. */
final class SyllabusOcrOrdinalGuard {
    private static final String WORD="([a-z0158]{4,10})";
    private static final String LABEL="(?:examen(?:[ \\t]+parcial)?|parcial)";
    private static final String SEPARATOR="[ \\t:|]+";
    private static final String START="^([ \\t]*(?:[0-9]{1,2}[ \\t]*[|:][ \\t]*)?)";
    private static final String DATE="(?<![0-9])(?:0?[1-9]|[12][0-9]|3[01])[/.-](?:0?[1-9]|1[0-2])[/.-](?:[0-9]{4}|[0-9]{2})(?![0-9])";
    private static final String REST=SEPARATOR+"("+DATE+"(?:[ \\t]*[|]?[ \\t]+[0-9]{1,2}:[0-5][0-9])?[ \\t]*)$";
    private static final Pattern ORDINAL_FIRST=Pattern.compile(START+WORD+SEPARATOR+LABEL+REST,Pattern.CASE_INSENSITIVE);
    private static final Pattern EXAM_FIRST=Pattern.compile(START+LABEL+SEPARATOR+WORD+REST,Pattern.CASE_INSENSITIVE);
    private static final Set<String> ORDINALS=new HashSet<>(Arrays.asList("primer","primero","segundo",
        "tercer","tercero","cuarto","quinto","sexto","septimo","octavo","noveno","decimo"));
    static String repair(String text) {
        // Preserve line boundaries and all non-label evidence, including formatting and digits.
        Matcher lines=Pattern.compile("[^\\r\\n]+").matcher(text);
        StringBuffer out=new StringBuffer();
        while(lines.find())lines.appendReplacement(out,Matcher.quoteReplacement(repairRow(lines.group())));
        return lines.appendTail(out).toString();
    }
    private static String repairRow(String row) {
        Matcher m=ORDINAL_FIRST.matcher(row);
        if(!m.matches()){m=EXAM_FIRST.matcher(row);if(!m.matches())return row;}
        String token=m.group(2);
        int digitAt=-1;
        char replacement=0;
        for(int i=0;i<token.length();i++){
            char c=token.charAt(i);
            if(!Character.isDigit(c))continue;
            if(digitAt>=0)return row;
            digitAt=i;
            switch(c){
                case '0': replacement='o';break;
                case '1': replacement='i';break;
                case '5': replacement='s';break;
                case '8': replacement='b';break;
                default: return row;
            }
        }
        if(digitAt<0)return row;
        String fixed=token.substring(0,digitAt)+replacement+token.substring(digitAt+1);
        if(!ORDINALS.contains(fixed.toLowerCase(Locale.ROOT)))return row;
        if(token.equals(token.toUpperCase(Locale.ROOT)))fixed=fixed.toUpperCase(Locale.ROOT);
        return row.substring(0,m.start(2))+fixed+row.substring(m.end(2));
    }
}
'''.lstrip(), encoding="utf-8")
