from pathlib import Path
p=Path('AgendaClara/app/src/debug/java/pe/agendaclara/app/ScheduleOcrProbeActivity.java')
s=p.read_text()
a='''                try (SchedulePhotoRecognition.Scan scan=SchedulePhotoRecognition.process(p.bitmap,reader)) {'''
b='''                int tried=ScheduleHybridRecognition.attempts(),finished=ScheduleHybridRecognition.completions();
                try (SchedulePhotoRecognition.Scan scan=SchedulePhotoRecognition.process(this,p.bitmap,reader)) {
                    item.put("both_models",ScheduleHybridRecognition.attempts()==tried+1
                            &&ScheduleHybridRecognition.completions()==finished+1);'''
assert s.count(a)==1
p.write_text(s.replace(a,b))

reader=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/ScheduleBlockReread.java")
if "finishReview(ScheduleParser.Result result)" in reader.read_text():
    s=p.read_text()
    a="                    ScheduleParser.Result output=scan.result;"
    assert s.count(a)==1
    s=s.replace(a,a+'''
                    item.put("blocks_planned",output.individualRectsPlanned)
                        .put("blocks_read",output.individualRectsRead)
                        .put("block_requests",output.individualRectRequests)
                        .put("blocks_pending",output.individualRectPending.size())
                        .put("block_fallbacks",0);''')
    p.write_text(s)
    raise SystemExit(0)
# Instrument only the QA reconstruction (never stored in production APK).
reader=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/ScheduleBlockReread.java")
v=reader.read_text()
assert v.count("final class ScheduleBlockReread {")==1
v=v.replace("final class ScheduleBlockReread {","final class ScheduleBlockReread {\n    static int qaPlanned,qaRead,qaRequests,qaFallbacks;")
if "int read,planned,requests,fallbacks;" in v:
    old="        if(out.read<out.planned)out.incomplete=true;\n        return out;"
    assert v.count(old)==1
    v=v.replace(old,"        if(out.read<out.planned)out.incomplete=true;\n        qaPlanned=out.planned;qaRead=out.read;qaRequests=out.requests;qaFallbacks=out.fallbacks;\n        return out;")
else:
    old="        for(Rect tile:regions){"
    assert v.count(old)==1
    v=v.replace(old,'''        qaPlanned=0;qaRead=0;qaRequests=0;qaFallbacks=0;
        for(Rect tile:regions){
            Rect bounds=new Rect(Math.max(0,tile.left+2),Math.max(0,tile.top+2),
                    Math.min(w,tile.right-2),Math.min(h,tile.bottom-2));
            if(bounds.width()<15||bounds.height()<10||bounds.width()>w*.85||bounds.height()>h*.85)continue;
            boolean unique=true;
            for(Rect other:regions)if(other!=tile){
                Rect r=new Rect(other);
                if(r.intersect(bounds)&&r.width()*r.height()>bounds.width()*bounds.height()*.12){unique=false;break;}
            }
            if(unique)qaPlanned++;
        }
        for(Rect tile:regions){''')
    old="                task=scanner.process(InputImage.fromBitmap(crop,0));"
    assert v.count(old)==1
    v=v.replace(old,"                qaRequests++;\n"+old)
    old="        return out;\n    }\n    // Infer rectangles"
    assert v.count(old)==1
    v=v.replace(old,"        qaRead=out.read;\n"+old)
reader.write_text(v)
s=p.read_text()
a="                int tried=ScheduleHybridRecognition.attempts(),finished=ScheduleHybridRecognition.completions();"
assert s.count(a)==1
s=s.replace(a,a+"\n                ScheduleBlockReread.qaPlanned=ScheduleBlockReread.qaRead=ScheduleBlockReread.qaRequests=ScheduleBlockReread.qaFallbacks=0;")
a="                    java.util.List<ScheduleGridInterpreter.Tile> tiles=scan.tiles;"
assert s.count(a)==1
s=s.replace(a,'''                    item.put("blocks_planned",ScheduleBlockReread.qaPlanned)
                        .put("blocks_read",ScheduleBlockReread.qaRead).put("block_requests",ScheduleBlockReread.qaRequests)
                        .put("block_fallbacks",ScheduleBlockReread.qaFallbacks);
'''+a)
p.write_text(s)
