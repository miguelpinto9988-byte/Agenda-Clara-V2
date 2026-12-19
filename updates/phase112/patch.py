from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/QuickTaskVoiceParser.java")
s=p.read_text()
if "timeWindow.matcher" not in s:
    old=r'"\\s+(?:o\\s+(?:(?:a\\s+)?las?\\s+)?|no\\s+a\\s+las?\\s+)"+duration+part'
    new=r'"(?:\\s+o\\s+(?:(?:a\\s+)?las?\\s+)?|\\s*(?:[.;,:]\\s*)?\\bno\\s+a\\s+las?\\s+)"+duration+part'
    assert s.count(old)==1
    s=s.replace(old,new)
    old='''        if(undecidedTime)spoken=timeChoice.replaceFirst(" ");
        Result out=new Result();'''
    new=r'''        if(undecidedTime)spoken=timeChoice.replaceFirst(" ");
        // A range is useful evidence but cannot set a single task deadline.
        // Both alternatives require explicit clock articles, not just numbers.
        if(!undecidedTime){
            Pattern timeWindow=Pattern.compile("(?iu)\\b(?:entre\\s+las?\\s+"+duration+part+
                "\\s+y\\s+las?\\s+|(?:desde|de)\\s+las?\\s+"+duration+part+
                "\\s+(?:hasta|a)\\s+las?\\s+)"+duration+part+
                "\\b(?=\\s*(?:[,;.!?]|$)|\\s+(?:mañana|hoy|el\\s|para\\s|av[ií]same|recu[eé]rdame))");
            Matcher range=timeWindow.matcher(spoken);
            if(range.find()){undecidedTime=true;hours=range.group();spoken=range.replaceFirst(" ");}
        }
        Result out=new Result();'''
    assert s.count(old)==1
    s=s.replace(old,new)
    p.write_text(s)
p=p.with_name("VoiceQuickTask.java")
s=p.read_text()
old=r'&&!parsed.timeText.matches("(?is).*\\s+(?:o|no)\\s+.*")){'
new=r'&&!parsed.timeText.matches("(?is).*(?:\\b(?:o|no)\\s+|^\\s*(?:entre|de|desde)\\b).*")){'
if old in s:
    assert s.count(old)==1
    p.write_text(s.replace(old,new))
else:
    assert new in s
print("Horarios ambiguos: no se convierten en una hora exacta")
