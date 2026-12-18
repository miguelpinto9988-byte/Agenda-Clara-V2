from pathlib import Path
root=Path('AgendaClara/app/src/main/java/pe/agendaclara/app')

def edit(name,old,new):
    p=root/name;s=p.read_text()
    assert s.count(old)==1,(name,old)
    p.write_text(s.replace(old,new))

edit('ScheduleExplicitCells.java',
'        Layout(List<Column> c,List<int[]> r){cols=c;rows=r;}',
'''        final List<int[]> subjects;
        final int[] subjectByRow;
        Layout(List<Column> c,List<int[]> r,List<int[]> s,int[] m){cols=c;rows=r;subjects=s;subjectByRow=m;}
        boolean hasSpans(){return subjects.size()<rows.size();}''')
edit('ScheduleExplicitCells.java',
'            HashSet<Integer> days=new HashSet<>();int others=0;',
'            HashSet<Integer> days=new HashSet<>();HashSet<String> others=new HashSet<>();')
edit('ScheduleExplicitCells.java','if(OTHER.matcher(t).matches())others++;','if(OTHER.matcher(t).matches())others.add(t);')
edit('ScheduleExplicitCells.java','if(days.size()>=4&&others>=2)return s;','if(days.size()>=4&&others.size()>=2)return s;')
edit('ScheduleExplicitCells.java',
'''        int origin=header.y(),first=-1,previous=-1;
        int start=w/40,end=w-start;''',
'''        Layout strong=layout(lines,header,pixels,w,h,147,154);
        if(strong!=null&&strong.hasSpans())return strong;
        Layout pale=layout(lines,header,pixels,w,h,211,211);
        if(pale!=null&&pale.hasSpans())return pale;
        return strong;
    }
    private static Layout layout(List<ScheduleGridInterpreter.Line> lines,ScheduleGridInterpreter.Line header,int[] pixels,int w,int h,int rowInk,int railInk){
        int origin=header.y(),first=-1,previous=-1;
        int leftDay=w,rightDay=0;
        for(ScheduleGridInterpreter.Line item:lines){
            if(item.x()<=header.x()+w*.15||Math.abs(item.y()-origin)>Math.max(5,header.bottom-header.top)
                    ||!DAY.matcher(fold(item.text)).matches())continue;
            leftDay=Math.min(leftDay,item.x());
            rightDay=Math.max(rightDay,item.x());
        }
        if(rightDay-leftDay<w*.18)return null;
        int start=leftDay,end=rightDay+1;''')
edit('ScheduleExplicitCells.java','if(pixels[y*w+x]<147)dark++;','if(pixels[y*w+x]<rowInk)dark++;')
edit('ScheduleExplicitCells.java',
'if(previous<0&&first-origin<=Math.max(11,header.bottom-header.top+6)){',
'if(previous<0&&first-origin<=Math.max(17,(header.bottom-header.top)*2+4)){')
edit('ScheduleExplicitCells.java','if(pixels[y*w+x]<154)dark++;','if(pixels[y*w+x]<railInk)dark++;')
edit('ScheduleExplicitCells.java',
'            for(Column c:columns)if(c.day==d.day||c.left==d.left)return null;\n            columns.add(d);',
'''            boolean duplicate=false;
            for(Column c:columns){
                if(c.day==d.day&&c.left==d.left){duplicate=true;break;}
                if(c.day==d.day||c.left==d.left)return null;
            }
            if(!duplicate)columns.add(d);''')
edit('ScheduleExplicitCells.java','        return new Layout(columns,rows);',
'''        // A week-row boundary that is absent inside the subject column is a
        // continuation only when the day rule exists and the title-column pixels
        // corroborate the omission. Faint/partial boundaries are not inherited.
        List<int[]> subjects=new ArrayList<>();
        int[] subjectByRow=new int[rows.size()];
        Arrays.fill(subjectByRow,-1);
        int firstRow=0;
        for(int i=1;i<=rows.size();i++){
            boolean uncertain=false;
            if(i<rows.size()){
                int count=inkAcross(pixels,w,h,rows.get(i)[0],title.left+6,title.right-6,railInk);
                int n=title.right-title.left-12;
                if(count<n*.20)continue;
                uncertain=count<n*.62;
            }
            // Do not let a missing closure send a title into an adjacent group.
            if(!uncertain&&i-firstRow<=8){
                int[] span={rows.get(firstRow)[0],rows.get(i-1)[1],firstRow};
                for(int r=firstRow;r<i;r++)subjectByRow[r]=subjects.size();
                subjects.add(span);
            }
            firstRow=i;
        }
        // Distinguish certified merged cells from discarded ambiguous rows.
        if(subjects.isEmpty())return null;
        return new Layout(columns,rows,subjects,subjectByRow);
    }
    private static int inkAcross(int[] pixels,int w,int h,int y,int a,int b,int threshold){
        int max=0;
        for(int r=Math.max(0,y-2);r<=Math.min(h-1,y+2);r++){
            int k=0;
            for(int x=a;x<b;x++)if(pixels[r*w+x]<threshold)k++;
            max=Math.max(max,k);
        }
        return max;''')
# hasSpans must only be true when a title is physically shared by two accepted rows.
edit('ScheduleExplicitCells.java',
'        boolean hasSpans(){return subjects.size()<rows.size();}',
'''        boolean hasSpans(){
            for(int i=1;i<subjectByRow.length;i++)
                if(subjectByRow[i]>=0&&subjectByRow[i]==subjectByRow[i-1])return true;
            return false;
        }''')

edit('ScheduleExplicitReread.java',
'''static ScheduleParser.Result recover(TextRecognizer scanner,Bitmap photo,List<ScheduleGridInterpreter.Line> headings)
            throws InterruptedException {''',
'''static ScheduleParser.Result recover(TextRecognizer scanner,Bitmap photo,Text whole)
            throws InterruptedException {
        List<ScheduleGridInterpreter.Line> base=ScheduleOcr.geometry(whole);
        List<ScheduleGridInterpreter.Line> headings=new ArrayList<>(base);
        for(Text.TextBlock block:whole.getTextBlocks())for(Text.Line line:block.getLines()){
            if(line.getElements().size()<2)continue;
            for(Text.Element part:line.getElements()){
                Rect box=part.getBoundingBox();
                if(box==null)continue;
                String n=ScheduleParser.fold(part.getText()).replaceAll("[:.]+$","");
                if(n.matches("asignatura|materia|curso|ciclo|semestre|docente|profesor|aula|turno|grupo|seccion|codigo|plan|clave|lunes|martes|miercoles|jueves|viernes|sabado|domingo"))
                    headings.add(new ScheduleGridInterpreter.Line(n,box.left,box.top,box.right,box.bottom));
            }
        }''')
edit('ScheduleExplicitReread.java',
'        if(grid==null)return empty;',
'''        // The prior experiment did not improve fully ruled grids. Apply this
        // extra pass only to tables with a physically corroborated merged title.
        if(grid==null||!grid.hasSpans())return empty;''')
edit('ScheduleExplicitReread.java',
'''                int[] row=grid.rows.get(r);
                ScheduleExplicitCells.Column col=grid.cols.get(c);''',
'''                int group=grid.subjectByRow[r];
                if(group<0)continue;
                int[] subject=grid.subjects.get(group);
                if(c==0&&subject[2]!=r)continue;
                int[] row=c==0?subject:grid.rows.get(r);
                ScheduleExplicitCells.Column col=grid.cols.get(c);''')
edit('ScheduleExplicitReread.java',
'                String name=join(seen.get(r*grid.cols.size()));',
'''                int group=grid.subjectByRow[r];
                if(group<0)continue;
                int[] title=grid.subjects.get(group);
                String name=join(seen.get(title[2]*grid.cols.size()));
                if(name.isEmpty())name=readFromBase(base,grid.cols.get(0),title,false);''')
edit('ScheduleExplicitReread.java',
'''                for(int c=1;c<grid.cols.size();c++)for(int[] pair:ScheduleExplicitCells.ranges(join(seen.get(r*grid.cols.size()+c)))){
                    ScheduleEntry e=new ScheduleEntry();
                    e.course=name;e.day=grid.cols.get(c).day;e.start=pair[0];e.end=pair[1];
                    e.color=ScheduleCourseColors.deterministic(name);
                    if(out.reviewOnlyKeys.add(ScheduleOcrFusion.key(e)))out.candidates.add(e);
                    occupiedDays.add(e.day);
                }''',
'''                for(int c=1;c<grid.cols.size();c++){
                    ScheduleExplicitCells.Column day=grid.cols.get(c);
                    List<int[]> full=ScheduleExplicitCells.ranges(readFromBase(base,day,grid.rows.get(r),true));
                    List<int[]> again=ScheduleExplicitCells.ranges(join(seen.get(r*grid.cols.size()+c)));
                    if(!full.isEmpty()&&!again.isEmpty()&&!same(full,again))continue;
                    for(int[] pair:again.isEmpty()?full:again){
                        ScheduleEntry e=new ScheduleEntry();
                        e.course=name;e.day=day.day;e.start=pair[0];e.end=pair[1];
                        e.color=ScheduleCourseColors.deterministic(name);
                        if(out.reviewOnlyKeys.add(ScheduleOcrFusion.key(e)))out.candidates.add(e);
                        occupiedDays.add(e.day);
                    }
                }''')
edit('ScheduleExplicitReread.java',
'    private static String join(List<ScheduleGridInterpreter.Line> lines){',
'''    private static boolean same(List<int[]> a,List<int[]> b){
        if(a.size()!=b.size())return false;
        for(int i=0;i<a.size();i++)if(!Arrays.equals(a.get(i),b.get(i)))return false;
        return true;
    }
    private static String readFromBase(List<ScheduleGridInterpreter.Line> lines,
            ScheduleExplicitCells.Column col,int[] row,boolean clock){
        ArrayList<ScheduleGridInterpreter.Line> inside=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:lines){
            if(l.y()<=row[0]+1||l.y()>=row[1]-1||l.left<col.left-1||l.right>col.right+1)continue;
            if(clock&&!l.text.matches("[0-9: ./–—-]{3,85}"))continue;
            inside.add(l);
        }
        return join(inside);
    }
    private static String join(List<ScheduleGridInterpreter.Line> lines){''')
edit('SchedulePhotoRecognition.java',
'ScheduleExplicitReread.recover(scanner,p,ScheduleOcr.geometry(text));',
'ScheduleExplicitReread.recover(scanner,p,text);')
