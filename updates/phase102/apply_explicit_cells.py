from pathlib import Path
root=Path('AgendaClara/app/src/main/java/pe/agendaclara/app')
src=Path(__file__).parent
for n in ('ScheduleExplicitCells.java','ScheduleExplicitReread.java'):
    (root/n).write_text((src/n).read_text())

def edit(name,old,new):
    p=root/name;s=p.read_text()
    assert s.count(old)==1,(name,old)
    p.write_text(s.replace(old,new))

edit('ScheduleClockRanges.java','    static List<int[]> readMultiple(String text){','''    static int[] readSingle(String text){
        Matcher m=RANGE.matcher(HHMM.matcher(text).replaceAll("$1:$2"));
        if(!m.matches())return null;
        int start=60*Integer.parseInt(m.group(1))+Integer.parseInt(m.group(2));
        int end=60*Integer.parseInt(m.group(3))+Integer.parseInt(m.group(4));
        return end>start&&end-start<=240?new int[]{start,end}:null;
    }
    static List<int[]> readMultiple(String text){''')
edit('SchedulePhotoRecognition.java','            ScheduleSplitClock.markTextUnclear(output);','''            if(output.photoPanels.isEmpty()&&output.candidates.size()==output.reviewOnlyKeys.size()){
                ScheduleParser.Result cells=ScheduleExplicitReread.recover(scanner,p,ScheduleOcr.geometry(text));
                if(!cells.candidates.isEmpty()&&cells.candidates.size()>=output.candidates.size()){
                    // The ruled-cell result was independently read from each bounded region.
                    // Do not add noisy proposals from text outside those cells.
                    output=cells;
                }
            }
            ScheduleSplitClock.markTextUnclear(output);''')
