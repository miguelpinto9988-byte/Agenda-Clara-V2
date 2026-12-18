from pathlib import Path
root=Path('AgendaClara/app/src/main/java/pe/agendaclara/app')
src=Path(__file__).parent
(root/'SchedulePortableLayouts.java').write_text((src/'SchedulePortableLayouts.java').read_text())
p=root/'ScheduleOcr.java'
s=p.read_text()
old='''        ScheduleParser.Result fallback=ScheduleParser.parse(recognized.getText());
        ScheduleParser.Result combined=ScheduleOcrFusion.reconcile(table,virtual,fallback);'''
new='''        ScheduleParser.Result fallback=ScheduleParser.parse(recognized.getText());
        if(table.candidates.isEmpty()){
            ScheduleParser.Result structured=SchedulePortableLayouts.parse(lines,imageWidth,imageHeight);
            if(!structured.candidates.isEmpty())return corroboration(structured,glance);
        }
        ScheduleParser.Result combined=ScheduleOcrFusion.reconcile(table,virtual,fallback);
        if(table.candidates.isEmpty())
            SchedulePortableLayouts.requireReview(combined,
                "No se confirmó el contorno de las clases. Las sugerencias quedan sin marcar; confirma el curso, día y las horas en tu foto.");'''
assert s.count(old)==1
p.write_text(s.replace(old,new))

(root/'SchedulePhotoRecognition.java').write_text((src/'SchedulePhotoRecognition.java').read_text())
p=root/'ScheduleActivity.java'
s=p.read_text()
a=s.index('                List<ScheduleGridInterpreter.Tile> rectangles=ScheduleImageBlocks.detect(photo.bitmap);')
b=s.index('                runOnUiThread(()->{',a)
s=s[:a]+'''                final android.graphics.Bitmap overlay;
                final ScheduleParser.Result parsed;
                final String title;
                TextRecognizer scanner=TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
                try(SchedulePhotoRecognition.Scan scan=SchedulePhotoRecognition.process(photo.bitmap,scanner)){
                    overlay=buildPhotoPreview(scan.image,scan.tiles);
                    parsed=scan.result;
                    title=ScheduleTitleParser.suggest(scan.recognized.getText());
                }finally{
                    scanner.close();if(!photo.bitmap.isRecycled())photo.bitmap.recycle();
                }
'''+s[b:]
p.write_text(s)
