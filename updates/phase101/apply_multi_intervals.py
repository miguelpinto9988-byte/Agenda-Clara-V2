from pathlib import Path
root=Path('AgendaClara/app/src/main/java/pe/agendaclara/app')
src=Path(__file__).parent
(root/'ScheduleClockRanges.java').write_text((src/'ScheduleClockRanges.java').read_text())
p=root/'SchedulePortableLayouts.java'
s=p.read_text()
old='''        if(out.candidates.size()<3)return new ScheduleParser.Result();
        out.uncertain.add("Cada franja pertenece a una celda de día. Confirma el curso y selecciona solo las secciones que te corresponden.");'''
new='''        for(int i=1;i<rowRules.size();i++){
            int top=rowRules.get(i-1),bottom=rowRules.get(i);
            if(top<header+headTolerance/2||bottom-top<Math.max(9,pitchY*.40)||bottom-top>Math.max(24,pitchY*2.35))continue;
            List<ScheduleGridInterpreter.Line> same=new ArrayList<>();
            for(ScheduleGridInterpreter.Line name:names)
                if(name.y()>top&&name.y()<bottom)same.add(name);
            if(same.isEmpty()||same.size()>3)continue;
            String course=String.join(" ",same.stream().map(n->n.text).toArray(String[]::new));
            for(Anchor day:columns){
                ArrayList<ScheduleGridInterpreter.Line> cell=new ArrayList<>();
                for(ScheduleGridInterpreter.Line line:lines){
                    if(line.y()<=top||line.y()>=bottom||Math.abs(line.x()-day.line.x())>pitch*.43)continue;
                    if(line.text.matches("[0-9: ./–—-]{3,85}"))cell.add(line);
                }
                if(cell.isEmpty()||cell.size()>3)continue;
                cell.sort(Comparator.comparingInt((ScheduleGridInterpreter.Line q)->q.y()).thenComparingInt(q->q.x()));
                String intervals=String.join(" ",cell.stream().map(q->q.text).toArray(String[]::new));
                for(int[] pair:ScheduleClockRanges.readMultiple(intervals))
                    add(out,course,day,new Anchor(cell.get(0),0,pair[0],pair[1]),true);
            }
        }
        if(out.candidates.size()<3)return new ScheduleParser.Result();
        out.uncertain.add("Cada franja pertenece a una celda de día. Confirma el curso y selecciona solo las secciones que te corresponden.");'''
assert s.count(old)==1
p.write_text(s.replace(old,new))
p=root/'ScheduleSplitClock.java'
s=p.read_text()
old='''        // Re-key using names after trimming type/teacher suffixes.
        out.reviewOnlyKeys.clear();'''
new='''        // Different readers may describe the same complete lesson, once
        // with a type/teacher suffix and once without it. Keep it only once.
        java.util.Set<String> distinct=new java.util.HashSet<>();
        out.candidates.removeIf(e->!distinct.add(ScheduleOcrFusion.key(e)));
        for(ScheduleEntry e:out.candidates)e.color=ScheduleCourseColors.deterministic(e.course);
        // Re-key using names after trimming type/teacher suffixes.
        out.reviewOnlyKeys.clear();'''
assert s.count(old)==1
p.write_text(s.replace(old,new))
