from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
def sub(s,old,new):
    assert s.count(old)==1,(old,s.count(old))
    return s.replace(old,new,1)
p=root/'MessageParser.java'
s=p.read_text()
s=sub(s,'    private static final Pattern RX_0=',r'''    private static final Pattern ISO_DATE=Pattern.compile("(?<![\\d/-])\\d{4}-\\d{2}-\\d{2}(?![\\d/-])");
    static LocalDate isoDate(String value){return LocalDate.parse(value);}
    static Pattern isoPattern(){return ISO_DATE;}
    private static final Pattern RX_0=''')
s=sub(s,'''        Matcher explicit=RX_0.matcher(s);''', '''        String numericDates=s;
        Matcher iso=ISO_DATE.matcher(s);
        while(iso.find()){
            dateMatches++;
            try{date=isoDate(iso.group());}
            catch(DateTimeException ex){date=null;p.ambiguous=true;p.reason="Fecha no válida.";}
            // Preserve positions. A local day/month matcher must not see an ISO fragment.
            numericDates=numericDates.substring(0,iso.start())+" ".repeat(iso.end()-iso.start())+numericDates.substring(iso.end());
        }
        Matcher explicit=RX_0.matcher(numericDates);''')
# String.repeat is not necessary for Android API compatibility: the ISO token is always length ten.
s=s.replace('" ".repeat(iso.end()-iso.start())','"          "')
p.write_text(s)
p=root/'AcademicContextInterpreter.java'
s=p.read_text()
s=sub(s,'''        Matcher m=DAY_WEEK.matcher(value);''','''        Matcher m=MessageParser.isoPattern().matcher(value);
        if(m.find()){
            r.hadDate=true;r.dateHint=original.substring(m.start(),m.end());
            try{r.date=MessageParser.isoDate(m.group());}catch(DateTimeException invalid){r.date=null;}
            r.dateUncertain=r.date==null;mark(spans,m);return;
        }
        m=DAY_WEEK.matcher(value);''')
# Maintain the class's existing ability to compile independently, e.g. voice QA.
s=s.replace('Matcher m=MessageParser.isoPattern().matcher(value);','Matcher m=ISO_DATE.matcher(value);').replace('r.date=MessageParser.isoDate(m.group());','r.date=LocalDate.parse(m.group());')
s=sub(s,'    private static final Pattern SLASH=',r'''    private static final Pattern ISO_DATE=Pattern.compile("(?<![\\d/-])\\d{4}-\\d{2}-\\d{2}(?![\\d/-])");
    private static final Pattern SLASH=''')
p.write_text(s)
s=(root/'MessageParser.java').read_text().replace("    static Pattern isoPattern(){return ISO_DATE;}\n","").replace("    static LocalDate isoDate(String value){return LocalDate.parse(value);}\n","").replace("date=isoDate(iso.group())","date=LocalDate.parse(iso.group())")
(root/'MessageParser.java').write_text(s)
