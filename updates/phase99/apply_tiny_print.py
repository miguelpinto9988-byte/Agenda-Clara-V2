from pathlib import Path
root=Path('AgendaClara/app/src/main/java/pe/agendaclara/app')
src=Path(__file__).parent
(root/'ScheduleTinyPrint.java').write_text((src/'ScheduleTinyPrint.java').read_text())
p=root/'SchedulePortableLayouts.java'
s=p.read_text()
old='''        Matcher m=RANGE.matcher(normalized);'''
new='''        Matcher m=RANGE.matcher(normalized);
        if(!m.matches()&&normalized.indexOf(':')>=0){
            // ML Kit sometimes reads a minute colon as a hyphen in a tiny cell.
            // Require two complete minute pairs and an actual colon somewhere.
            String repaired=normalized.replaceFirst("^([0-2]?\\\\d)\\\\s*[:.-]\\\\s*([0-5]\\\\d)\\\\s*[-–—]\\\\s*([0-2]?\\\\d)\\\\s*[:.-]\\\\s*([0-5]\\\\d)$","$1:$2 - $3:$4");
            m=RANGE.matcher(repaired);
        }'''
assert s.count(old)==1
p.write_text(s.replace(old,new))

p=root/'ScheduleOcr.java'
s=p.read_text()
old='''        ScheduleCellReread.Result refined=ScheduleCellReread.run(scanner,geometry(recognized,tiles),bitmap);
        return analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),refined.lines,refined.notices);
    }'''
new=old+'''
    static ScheduleParser.Result analyzeStrips(Text whole,List<ScheduleGridInterpreter.Tile> tiles,
            android.graphics.Bitmap bitmap,List<ScheduleGridInterpreter.Line> strips){
        return analyzeGeometry(whole,tiles,bitmap.getWidth(),bitmap.getHeight(),strips,Collections.emptyList());
    }'''
assert s.count(old)==1
p.write_text(s.replace(old,new))

p=root/'SchedulePhotoRecognition.java'
s=p.read_text()
old='''            ScheduleSplitClock.markTextUnclear(output);'''
new='''            if(output.photoPanels.isEmpty()&&output.candidates.size()==output.reviewOnlyKeys.size()){
                List<ScheduleGridInterpreter.Line> strips=ScheduleTinyPrint.wide(scanner,p,ScheduleOcr.geometry(text));
                if(!strips.isEmpty()){
                    ScheduleParser.Result detailed=ScheduleOcr.analyzeStrips(text,tiles,p,strips);
                    if(detailed.photoPanels.isEmpty()&&detailed.candidates.size()>output.candidates.size()
                            &&detailed.uncertain.stream().anyMatch(w->w.startsWith("Cada franja pertenece"))){
                        output=detailed;
                        SchedulePortableLayouts.requireReview(output,
                            "Se ampliaron zonas de la imagen para leer la letra pequeña. Confirma los intervalos que corresponden a tu sección.");
                    }
                }
            }
            ScheduleSplitClock.markTextUnclear(output);'''
assert s.count(old)==1
p.write_text(s.replace(old,new))
