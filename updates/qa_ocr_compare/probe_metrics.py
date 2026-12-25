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
