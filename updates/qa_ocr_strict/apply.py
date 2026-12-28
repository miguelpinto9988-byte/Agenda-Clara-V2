from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
src=Path(__file__).parent
(p/"ScheduleStrictBlockRecognition.java").write_text((src/"ScheduleStrictBlockRecognition.java").read_text())
(p/"ScheduleMultiAxisCrops.java").write_text((src/"ScheduleMultiAxisCrops.java").read_text())
(p/"ScheduleClockAxisCrops.java").write_text((src/"ScheduleClockAxisCrops.java").read_text())
# Production import entry point: remove all legacy extra-reading sources.
f=p/"SchedulePhotoRecognition.java"
s=f.read_text()
a=s.index("            ScheduleParser.Result output=ScheduleOcr.analyzePhoto(")
b=s.index("            if(p!=source){",a)
s=s[:a]+'''            ScheduleParser.Result output=ScheduleStrictBlockRecognition.run(context,scanner,p,text,tiles);
'''+s[b:]
f.write_text(s)
# A separate parser path has no access to the global Text object. All
# substantive text must be crop-derived; do not reconcile legacy word scans.
f=p/"ScheduleOcr.java";s=f.read_text()
a=s.index("    static ScheduleParser.Result analyzeStrips(")
s=s[:a]+'''    static ScheduleParser.Result parseStrictGeometry(List<ScheduleGridInterpreter.Line> lines,
            List<ScheduleGridInterpreter.Tile> tiles,int w,int h,List<Integer> rules){
        List<ScheduleTableCells.Panel> panels=ScheduleTableCells.parse(lines,w,h);
        if(panels.size()==1)return panels.get(0).result;
        if(panels.size()>1){
            ScheduleParser.Result out=new ScheduleParser.Result();
            out.photoPanels.addAll(panels);return out;
        }
        ScheduleSplitClock.Axes axes=ScheduleSplitClock.merge(lines,w,h);
        ScheduleParser.Result out=ScheduleGridInterpreter.parse(axes.lines,tiles,w,h,true);
        if(out.candidates.isEmpty()){
            ScheduleParser.Result structured=SchedulePortableLayouts.parse(axes.lines,w,h,rules);
            if(!structured.candidates.isEmpty())out=structured;
            else{
                ScheduleParser.Result positional=ScheduleVirtualGrid.parse(axes.lines,w,h);
                if(!positional.candidates.isEmpty()){
                    out=positional;
                    SchedulePortableLayouts.requireReview(out,"Revisa día y horas de los recuadros cuyos contornos son aproximados.");
                }
            }
        }
        if(axes.reconstructed)ScheduleSplitClock.separateCourseType(out);
        if(out.candidates.isEmpty())out.uncertain.add("No se reconocieron clases completas dentro de los recuadros. Revisa la foto o añade una clase.");
        return out;
    }
'''+s[a:]
f.write_text(s)
# The single review shows repeated records rather than silently discarding them.
f=p/"ScheduleGridInterpreter.java";s=f.read_text()
a="    public static ScheduleParser.Result parse(List<Line> lines,List<Tile> rectangles,int imageWidth,int imageHeight){"
assert s.count(a)==1
s=s.replace(a,a+"""
        return parse(lines,rectangles,imageWidth,imageHeight,false);
    }
    static ScheduleParser.Result parse(List<Line> lines,List<Tile> rectangles,int imageWidth,int imageHeight,boolean preserveDuplicates){""")
a="            }else{\n                result.uncertain.add(\"Posible OCR duplicado:"
assert s.count(a)==1
s=s.replace(a,"""            }else{
                if(preserveDuplicates){entry.color=ScheduleCourseColors.deterministic(entry.course);result.candidates.add(entry);}
                result.uncertain.add("Posible OCR duplicado:""")
f.write_text(s)
# Table Transformer only supplies geometric bounds. Merged cells take
# precedence over row/column intersections, without prior OCR course text.
f=p/"ScheduleHybridRecognition.java";s=f.read_text()
a=s.index("    static ScheduleParser.Result run(Context")
s=s[:a]+'''    static List<Rect> strictRegions(Context c,Bitmap image)throws InterruptedException{
        try{
            attempts.incrementAndGet();
            List<Box> boxes=detect(c,image);completions.incrementAndGet();
            List<Rect> rows=new ArrayList<>(),cols=new ArrayList<>(),spans=new ArrayList<>(),out=new ArrayList<>();
            for(Box b:boxes){
                if(b.id==1&&b.score>=.78)cols.add(b.r);
                else if(b.id==2&&b.score>=.78)rows.add(b.r);
                else if(b.id==5&&b.score>=.65)spans.add(b.r);
            }
            if(rows.size()<2||cols.size()<2)return out;
            for(Rect span:spans){
                int rowCount=0;
                for(Rect row:rows)if(row.centerY()>=span.top&&row.centerY()<=span.bottom)rowCount++;
                if(rowCount>1)out.add(span);
            }
            for(Rect row:rows)for(Rect col:cols){
                Rect cell=new Rect(row);
                if(cell.intersect(col)&&cell.width()>=19&&cell.height()>=14&&
                    out.stream().noneMatch(r->ScheduleStrictBlockRecognition.overlaps(r,cell)))out.add(cell);
            }
            return out;
        }catch(Exception|LinkageError failed){
            if(Thread.currentThread().isInterrupted())throw new InterruptedException("photo cancelled");
            return Collections.emptyList();
        }
    }
'''+s[a:]
f.write_text(s)
# Independent read per explicit table cell. Remove the tiled composite OCR
# request and global fallbacks. Each letter/number comes from its own crop.
f=p/"ScheduleExplicitReread.java";s=f.read_text()
a=s.index("        int slotH=ScheduleExplicitCells.SLOT_H")
b=s.index("            ScheduleParser.Result out=new ScheduleParser.Result();",a)
s=s[:a]+'''        try{
            Map<Integer,List<ScheduleGridInterpreter.Line>> seen=new HashMap<>();
            int planned=0,readCount=0,requests=0;
            List<String> pending=new ArrayList<>();
            List<List<String>> pendingEvidence=new ArrayList<>();
            for(int r=0;r<grid.rows.size();r++)for(int c=0;c<grid.cols.size();c++){
                int group=grid.subjectByRow[r];if(group<0)continue;
                int[] subject=grid.subjects.get(group);if(c==0&&subject[2]!=r)continue;
                int[] row=c==0?subject:grid.rows.get(r);
                ScheduleExplicitCells.Column col=grid.cols.get(c);
                Rect src=new Rect(col.left+3,row[0]+3,col.right-3,row[1]-2);
                if(src.width()<12||src.height()<8)continue;
                ScheduleBlockReread.Result read=ScheduleBlockReread.runRegions(scanner,photo,Collections.emptyList(),Collections.singletonList(src));
                planned+=read.planned;readCount+=read.read;requests+=read.requests;
                pending.addAll(read.pending);pendingEvidence.addAll(read.pendingEvidence);
                if(!read.lines.isEmpty())seen.put(r*grid.cols.size()+c,read.lines);
            }
'''+s[b:]
s=s.replace("            ScheduleParser.Result out=new ScheduleParser.Result();\n            Set<Integer> occupiedDays",
"""            ScheduleParser.Result out=new ScheduleParser.Result();
            out.individualRectsPlanned=planned;out.individualRectsRead=readCount;out.individualRectRequests=requests;
            out.individualRectPending.addAll(pending);out.individualRectEvidence.addAll(pendingEvidence);
            Set<Integer> occupiedDays""")
s=s.replace("                if(name.isEmpty())name=readFromBase(base,grid.cols.get(0),title,false);\n","")
s=s.replace("                    List<int[]> full=ScheduleExplicitCells.ranges(readFromBase(base,day,grid.rows.get(r),true));\n","")
s=s.replace("                    if(!full.isEmpty()&&!again.isEmpty()&&!same(full,again))continue;\n","")
s=s.replace("for(int[] pair:again.isEmpty()?full:again)","for(int[] pair:again)")
a=s.index("        finally{\n            if(task!=null&&!task.isComplete())task.addOnCompleteListener(Runnable::run,done->sheet.recycle());")
b=s.index("    private static void diagnostic(",a)
s=s[:a]+"    }\n"+s[b:]
f.write_text(s)
print("STRICT_OCR: production import only isolated cells; no whole-image/fallback course input")
f=p/"ScheduleBlockReread.java";s=f.read_text()
s=s.replace('" recuadros individualmente y se contrastaron con la foto completa."',
            '" recuadros individualmente. Los cursos proceden de los recuadros, no de la lectura global."')
f.write_text(s)

f=p/"ScheduleSplitClock.java";s=f.read_text()
a='(tail.matches("[Il1]{1,4}") && (tail.contains("l")||tail.contains("1")))){'
assert s.count(a)==1
s=s.replace(a,'''(tail.matches("[IlL1]{1,4}") && (tail.contains("l")||tail.contains("L")||tail.contains("1"))) ||
                    ((e.course.chars().filter(ch->ch=='(').count()!=e.course.chars().filter(ch->ch==')').count()))){''')
f.write_text(s)
