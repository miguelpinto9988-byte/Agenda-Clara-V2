from pathlib import Path
p=Path('AgendaClara/app/src/debug/java/pe/agendaclara/app/ScheduleOcrProbeActivity.java')
s=p.read_text()
a='''                try (SchedulePhotoRecognition.Scan scan=SchedulePhotoRecognition.process(p.bitmap,reader)) {'''
b='''                int tried=ScheduleHybridRecognition.attempts(),finished=ScheduleHybridRecognition.completions();
                try (SchedulePhotoRecognition.Scan scan=SchedulePhotoRecognition.process(this,p.bitmap,reader)) {
                    item.put("both_models",ScheduleHybridRecognition.attempts()==tried+1
                            &&ScheduleHybridRecognition.completions()==finished+1);'''
assert s.count(a)==1
s=s.replace(a,b)
a='''    private void runProbe(boolean independent) {'''
assert s.count(a)==1
s=s.replace(a,a+'\n        System.setProperty("agenda.explicit.qa","true");')
p.write_text(s)
p=Path('updates/qa_schedule_ocr/run_independent.sh')
s=p.read_text()
p.write_text(s.replace('ScheduleHybridQA:I','ScheduleHybrid:I'))
