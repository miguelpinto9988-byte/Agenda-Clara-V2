"""An ordinal candidate cannot be the day fragment of a printed date in the same row."""
from pathlib import Path
from sys import argv
folder=Path(argv[1] if len(argv)>1 else "AgendaClara/app/src/main/java/pe/agendaclara/app")
file=folder/"SyllabusContextualPartials.java"
s=file.read_text(encoding="utf-8")
anchor='''            while (m.find()) {
                int value = ordinalValue(m.group(1));'''
new='''            while (m.find()) {
                // "Primera Evaluación Parcial 10-10-2022" has one ordinal, not two.
                // The printed day (or month/year tail) cannot become an exam number.
                if (overlapsDate(s,m.start(1),m.end(1))) continue;
                int value = ordinalValue(m.group(1));'''
method='''    private static int ordinal(String text) {'''
body='''    private static boolean overlapsDate(String text,int start,int end){
        Matcher date=DATE_TOKEN.matcher(text);
        while(date.find()){
            if(date.start()>=end)return false;
            if(start<date.end())return true;
        }
        return false;
    }

'''
assert s.count(anchor)==1 and s.count(method)==1
file.write_text(s.replace(anchor,new).replace(method,body+method),encoding="utf-8")
print("Los dígitos de un día impreso no se interpretan como ordinal de examen")
