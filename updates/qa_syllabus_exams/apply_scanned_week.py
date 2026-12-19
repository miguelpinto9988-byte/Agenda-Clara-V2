from pathlib import Path
from sys import argv
root=Path(argv[1] if len(argv)>1 else "AgendaClara/app/src/main/java/pe/agendaclara/app")
def edit(name,old,new):
    path=root/(name+".java")
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(name,old)
    path.write_text(s.replace(old,new),encoding="utf-8")
edit("SyllabusEventParser",
'''        final String nativeWeekLayout;
        public Page(int number,String text){this(number,text,"");}
        Page(int number,String text,String layout){
            this.number=number;this.text=text==null?"":text;
            nativeWeekLayout=layout==null?"":layout;
        }''',
'''        final String nativeWeekLayout;
        final List<Event> scannedWeekEvidence;
        public Page(int number,String text){this(number,text,"");}
        Page(int number,String text,String layout){
            this(number,text,layout,java.util.Collections.emptyList());
        }
        Page(int number,String text,String layout,List<Event> scan){
            this.number=number;this.text=text==null?"":text;
            nativeWeekLayout=layout==null?"":layout;
            scannedWeekEvidence=scan==null?java.util.Collections.emptyList():scan;
        }''')
edit("SyllabusImportPipeline",
    '        return SyllabusWeekLayout.supplement(pages,SyllabusContextualPartials.resolve(pages,merged));',
'''        List<SyllabusEventParser.Event> resolved=
            SyllabusWeekLayout.supplement(pages,SyllabusContextualPartials.resolve(pages,merged));
        return SyllabusScannedWeek.supplement(pages,resolved);''')
edit("SyllabusDocumentReader","                String layout=stripper.layout();",
'''                String layout=stripper.layout();
                List<SyllabusEventParser.Event> scan=java.util.Collections.emptyList();''')
edit("SyllabusDocumentReader",
'''                        String recognized=Tasks.await(ocr.process(
                            InputImage.fromBitmap(bitmap,0))).getText();''',
'''                        com.google.mlkit.vision.text.Text recognizedPage=Tasks.await(ocr.process(
                            InputImage.fromBitmap(bitmap,0)));
                        String recognized=recognizedPage.getText();
                        ArrayList<SyllabusScannedWeek.Box> lines=new ArrayList<>();
                        for(com.google.mlkit.vision.text.Text.TextBlock block:recognizedPage.getTextBlocks()){
                            for(com.google.mlkit.vision.text.Text.Line line:block.getLines()){
                                android.graphics.Rect box=line.getBoundingBox();
                                if(box!=null)lines.add(new SyllabusScannedWeek.Box(line.getText(),
                                    box.left,box.top,box.right,box.bottom));
                            }
                        }
                        scan=SyllabusScannedWeek.find(i,bitmap.getWidth(),bitmap.getHeight(),lines);''')
edit("SyllabusDocumentReader",
    "pages.add(new SyllabusEventParser.Page(i,text,layout));",
    "pages.add(new SyllabusEventParser.Page(i,text,layout,scan));")
