from pathlib import Path
root=Path('AgendaClara/app/src/main/java/pe/agendaclara/app')
src=Path(__file__).parent
for name in ('ScheduleHorizontalRules.java','ScheduleAxisReread.java'):
    (root/name).write_text((src/name).read_text())

def edit(name,changes):
    p=root/name
    s=p.read_text()
    for old,new in changes:
        if s.count(old)!=1:
            raise SystemExit(f'{name} anchor not unique: {old[:80]}')
        s=s.replace(old,new)
    p.write_text(s)

edit('ScheduleOcr.java',[
('return analyzeGeometry(recognized,tiles,imageWidth,imageHeight,geometry(recognized),Collections.emptyList());',
 'return analyzeGeometry(recognized,tiles,imageWidth,imageHeight,geometry(recognized),Collections.emptyList(),Collections.emptyList());'),
('android.graphics.Bitmap bitmap,com.google.mlkit.vision.text.TextRecognizer scanner){',
 'android.graphics.Bitmap bitmap,com.google.mlkit.vision.text.TextRecognizer scanner)throws InterruptedException{'),
('''        ScheduleCellReread.Result refined=ScheduleCellReread.run(scanner,geometry(recognized,tiles),bitmap);
        return analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),refined.lines,refined.notices);''',
 '''        ScheduleCellReread.Result refined=ScheduleCellReread.run(scanner,geometry(recognized,tiles),bitmap);
        List<ScheduleGridInterpreter.Line> lines=ScheduleAxisReread.recover(scanner,bitmap,refined.lines);
        return analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),lines,refined.notices,ScheduleHorizontalRules.find(bitmap));'''),
('return analyzeGeometry(whole,tiles,bitmap.getWidth(),bitmap.getHeight(),strips,Collections.emptyList());',
 'return analyzeGeometry(whole,tiles,bitmap.getWidth(),bitmap.getHeight(),strips,Collections.emptyList(),ScheduleHorizontalRules.find(bitmap));'),
('int imageWidth,int imageHeight,List<ScheduleGridInterpreter.Line> lines,List<String> textNotices){',
 'int imageWidth,int imageHeight,List<ScheduleGridInterpreter.Line> lines,List<String> textNotices,List<Integer> rowRules){'),
('SchedulePortableLayouts.parse(lines,imageWidth,imageHeight);',
 'SchedulePortableLayouts.parse(lines,imageWidth,imageHeight,rowRules);'),
])
edit('SchedulePortableLayouts.java',[
('''        ScheduleParser.Result empty=new ScheduleParser.Result();
        if(width<150||height<150)return empty;''',
 '''        return parse(lines,width,height,Collections.emptyList());
    }
    static ScheduleParser.Result parse(List<ScheduleGridInterpreter.Line> lines,int width,int height,List<Integer> rowRules){
        ScheduleParser.Result empty=new ScheduleParser.Result();
        if(width<150||height<150)return empty;'''),
('dayColumns(lines,d,t,width,height);','dayColumns(lines,d,t,width,height,rowRules);'),
('List<Anchor> times,int w,int h){','List<Anchor> times,int w,int h,List<Integer> rowRules){'),
('''            ScheduleGridInterpreter.Line name=null;int dy=Integer.MAX_VALUE,second=Integer.MAX_VALUE;''',
 '''            int[] ruled=rowInterval(rowRules,t.line.y(),pitchY);
            if(ruled!=null){
                List<ScheduleGridInterpreter.Line> same=new ArrayList<>();
                for(ScheduleGridInterpreter.Line name:names)
                    if(name.y()>ruled[0]&&name.y()<ruled[1])same.add(name);
                if(!same.isEmpty()&&same.size()<=3){
                    String course=String.join(" ",same.stream().map(n->n.text).toArray(String[]::new));
                    add(out,course,day,t,true);
                }
                continue;
            }
            ScheduleGridInterpreter.Line name=null;int dy=Integer.MAX_VALUE,second=Integer.MAX_VALUE;'''),
('    private static ScheduleParser.Result rows(',
 '''    private static int[] rowInterval(List<Integer> edges,int y,int pitch){
        for(int i=1;i<edges.size();i++){
            int a=edges.get(i-1),b=edges.get(i),span=b-a;
            if(a<y&&y<b&&span>=Math.max(9,pitch*.40)&&span<=Math.max(24,pitch*2.35))return new int[]{a,b};
        }
        return null;
    }
    private static ScheduleParser.Result rows('''),
])
