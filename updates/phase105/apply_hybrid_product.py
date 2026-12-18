from pathlib import Path
from shutil import copyfile
root=Path('AgendaClara/app/src')
src=Path(__file__).parent
product=root/'main/java/pe/agendaclara/app'
copyfile(src/'ScheduleHybridRecognition.java',product/'ScheduleHybridRecognition.java')
p=Path('AgendaClara/app/build.gradle')
s=p.read_text();assert s.count('dependencies {')==1
p.write_text(s.replace('dependencies {',"dependencies {\n    implementation 'com.microsoft.onnxruntime:onnxruntime-android:1.22.0'"))
# Expose geometry and the existing ML Kit per-cell reader to the debug-only benchmark.
p=root/'main/java/pe/agendaclara/app/ScheduleExplicitReread.java';s=p.read_text()
a=s.index("        int[] ink=new int[iw*ih];")
b=s.index("        // The prior experiment",a)
pixel=s[a:b]
part='''        ScheduleExplicitCells.Layout grid=modelLayout(photo,headings,header);
        return modelRead(scanner,photo,base,grid);
    }
    static ScheduleExplicitCells.Layout modelLayout(Bitmap photo,List<ScheduleGridInterpreter.Line> headings,
            ScheduleGridInterpreter.Line header){
        final int iw=photo.getWidth(),ih=photo.getHeight();
        return ScheduleExplicitCells.layout(headings,header,luminance(photo),iw,ih);
    }
    private static int[] luminance(Bitmap photo){
        final int iw=photo.getWidth(),ih=photo.getHeight();
'''+pixel[:pixel.index('        ScheduleExplicitCells.Layout grid=')]+'''        return ink;
    }
    static ScheduleParser.Result modelRead(TextRecognizer scanner,Bitmap photo,List<ScheduleGridInterpreter.Line> base,
            ScheduleExplicitCells.Layout grid) throws InterruptedException{
        int iw=photo.getWidth(),ih=photo.getHeight();
        ScheduleParser.Result empty=new ScheduleParser.Result();
'''
s=s[:a]+part+s[b:]
anchor='''        diagnostic(iw,ih,"merged",grid.rows.size(),grid.subjects.size());'''
assert s.count(anchor)==1
p.write_text(s.replace(anchor,anchor+'\n        int[] ink=luminance(photo);'))

p=product/'SchedulePhotoRecognition.java'
s=p.read_text()
a='static Scan process(Bitmap source,TextRecognizer scanner)throws Exception{'
b='static Scan process(android.content.Context context,Bitmap source,TextRecognizer scanner)throws Exception{'
assert s.count(a)==1
s=s.replace(a,b)
a='            ScheduleSplitClock.markTextUnclear(output);'
b='            ScheduleParser.Result hybrid=ScheduleHybridRecognition.run(context,scanner,p,text);\n            output=ScheduleHybridRecognition.combine(output,hybrid);\n            ScheduleSplitClock.markTextUnclear(output);'
assert s.count(a)==1
p.write_text(s.replace(a,b))
p=product/'ScheduleActivity.java'
s=p.read_text()
a='SchedulePhotoRecognition.process(photo.bitmap,scanner)'
assert s.count(a)==1
p.write_text(s.replace(a,'SchedulePhotoRecognition.process(getApplicationContext(),photo.bitmap,scanner)'))
