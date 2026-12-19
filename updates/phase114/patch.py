from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text()
anchor='''        Matcher timeChoice=Pattern.compile'''
insert=r'''        // Missing conjunctions can leave two contiguous calendar expressions.
        // Compare only like forms; weekday + absolute date is ordinary apposition.
        if(!undecidedDate){
            String named="el\\s+(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)";
            String relative="(?:pasado\\s+mañana|mañana|hoy)";
            String absolute="\\d{1,2}\\s+(?:de\\s+)?"+month+"(?:\\s+del?\\s+\\d{4})?";
            String sep="(?:\\s+|\\s*[,;.]\\s*)";
            String boundary="\\b(?=\\s*(?:[.!?,;]|$)|\\s+(?:a\\s+la[s]?|para\\s+la[s]?|por\\s+la|av[ií]same|recu[eé]rdame)\\b)";
            String[][] pairs={{named,named},{relative,relative},
                {"(?:(?:el|del)\\s+)"+absolute,"(?:el\\s+)?"+absolute}};
            for(String[] shapes:pairs){
                Matcher nextTo=Pattern.compile("(?iu)\\b("+shapes[0]+")"+sep+"("+shapes[1]+")"+boundary).matcher(spoken);
                if(!nextTo.find())continue;
                String lead=fold(spoken.substring(0,nextTo.start()));
                if(lead.matches("(?s).*(?:de|por|en)\\s+la\\s+$"))continue;
                LocalDate first=parseDate(nextTo.group(1),today),second=parseDate(nextTo.group(2),today);
                if(first==null||second==null)continue;
                if(!first.equals(second)){undecidedDate=true;dateAlternatives=nextTo.group();}
                String keep=undecidedDate?" ":nextTo.group(1);
                spoken=spoken.substring(0,nextTo.start())+keep+spoken.substring(nextTo.end());
                break;
            }
        }
'''
if 'String[][] pairs={{named,named}' not in s:
    assert s.count(anchor)==1
    p.write_text(s.replace(anchor,insert+anchor))
print("Fechas contiguas: repeticiones iguales y conflictos explícitos")
