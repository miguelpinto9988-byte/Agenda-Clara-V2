from pathlib import Path
from shutil import copyfile
root=Path('AgendaClara/app/src')
debug=root/'debug/java/pe/agendaclara/app'
copyfile(Path(__file__).with_name('ScheduleTransformerProbe.java'),debug/'ScheduleTransformerProbe.java')
p=Path('AgendaClara/app/build.gradle')
s=p.read_text();assert s.count('dependencies {')==1
p.write_text(s.replace('dependencies {',"dependencies {\n    debugImplementation 'com.microsoft.onnxruntime:onnxruntime-android:1.22.0'"))
p=debug/'ScheduleOcrProbeActivity.java';s=p.read_text()
old='''                    ScheduleParser.Result output=scan.result;'''
new='''                    ScheduleParser.Result output=scan.result;
                    if(output.photoPanels.isEmpty()&&output.candidates.isEmpty()){
                        ScheduleParser.Result hybrid=ScheduleTransformerProbe.run(this,reader,scan.image,recognized,i);
                        if(!hybrid.candidates.isEmpty()){
                            output=hybrid;
                            item.put("hybrid_used",true);
                        }
                    }'''
assert s.count(old)==1;p.write_text(s.replace(old,new))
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
