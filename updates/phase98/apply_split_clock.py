from pathlib import Path
root=Path('AgendaClara/app/src/main/java/pe/agendaclara/app')
src=Path(__file__).parent
(root/'ScheduleSplitClock.java').write_text((src/'ScheduleSplitClock.java').read_text())
p=root/'ScheduleOcr.java'
s=p.read_text()
old='''        // 1. Vistazo general: contabilizar encabezados, horas y texto reconocible.'''
new='''        ScheduleSplitClock.Axes axes=ScheduleSplitClock.merge(lines,imageWidth,imageHeight);
        lines=axes.lines;
        // 1. Vistazo general: contabilizar encabezados, horas y texto reconocible.'''
assert s.count(old)==1
s=s.replace(old,new)
old='''        combined.uncertain.addAll(0,textNotices);
        return corroboration(combined,glance);'''
new='''        if(axes.reconstructed)ScheduleSplitClock.separateCourseType(combined);
        combined.uncertain.addAll(0,textNotices);
        return corroboration(combined,glance);'''
assert s.count(old)==1
p.write_text(s.replace(old,new))
p=root/'SchedulePhotoRecognition.java'
s=p.read_text();old='''            ScheduleParser.Result output=ScheduleOcr.analyzePhoto(text,tiles,p,scanner);'''
assert s.count(old)==1
p.write_text(s.replace(old,old+'\n            ScheduleSplitClock.markTextUnclear(output);'))
