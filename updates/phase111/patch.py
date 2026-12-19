from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text()
start=s.index("        Matcher changes=Pattern.compile(")
end=s.index("        if(!pieces.isEmpty())",start)
s=s[:start]+r'''        Matcher changes=Pattern.compile(
            "(?iu)(?:[,;.]\\s*|\\s+)(?:(?:mejor|digo|perd[oó]n|quise decir)\\s*[,;:]?\\s+|no\\s*[,;:]\\s*)"
        ).matcher(source);
        ArrayList<String> pieces=new ArrayList<>();
        ArrayList<Boolean> directNegations=new ArrayList<>();
        int begin=0;
        while(changes.find()){
            String head=source.substring(begin,changes.start());
            String separator=fold(changes.group()).trim();
            if(separator.matches(".*perdon[,;:]?")&&fold(head).trim().matches("(?s).*(?:\\bel|\\bdel)$"))
                continue;
            directNegations.add(separator.matches("(?s).*\\bno\\s*[,;:]"));
            pieces.add(head);begin=changes.end();
        }
'''+s[end:]
old='''                    ||!correction.title.trim().isEmpty()
                    ||(correction.hadTime'''
new='''                    ||!correction.title.trim().isEmpty()
                    ||(directNegations.get(i-1)&&!((correction.hadDate&&result.hadDate)
                        ||(correction.hadTime&&result.hadTime)||(correction.hadReminder&&result.hadReminder)))
                    ||(correction.hadTime'''
assert s.count(old)==1
s=s.replace(old,new,1);p.write_text(s)
# Without the comma, a correction and an excluded alternative have the
# same transcript. Preserve both possibilities and require a choice.
old=r'"\\s+o\\s+(?:(?:a\\s+)?las?\\s+)?"+duration+part'
new=r'"\\s+(?:o\\s+(?:(?:a\\s+)?las?\\s+)?|no\\s+a\\s+las?\\s+)"+duration+part'
s=p.read_text()
assert s.count(old)==1
p.write_text(s.replace(old,new))
v=p.with_name("VoiceQuickTask.java")
if v.exists():
    s=v.read_text()
    old=r'(?is).*\\s+o\\s+.*'
    new=r'(?is).*\\s+(?:o|no)\\s+.*'
    assert s.count(old)==1
    v.write_text(s.replace(old,new))
