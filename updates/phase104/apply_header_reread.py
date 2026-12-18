from pathlib import Path
root=Path('AgendaClara/app/src/main/java/pe/agendaclara/app')
p=root/'ScheduleExplicitReread.java';s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
replace('''        ScheduleGridInterpreter.Line header=ScheduleExplicitCells.header(headings,iw);
        if(header==null)return empty;''','''        ScheduleGridInterpreter.Line header=ScheduleExplicitCells.header(headings,iw);
        if(header==null){
            headings.addAll(recoverHeadings(scanner,photo,base));
            header=ScheduleExplicitCells.header(headings,iw);
        }
        if(header==null){
            diagnostic(iw,ih,"no_heading",0,0);
            return empty;
        }''')
replace('        if(grid==null||!grid.hasSpans())return empty;','''        if(grid==null||!grid.hasSpans()){
            diagnostic(iw,ih,grid==null?"no_grid":"no_merge",0,0);
            return empty;
        }
        diagnostic(iw,ih,"merged",grid.rows.size(),grid.subjects.size());''')
replace('            if(out.candidates.size()<3||occupiedDays.size()<2)return empty;', '''            diagnostic(iw,ih,"candidates",out.candidates.size(),occupiedDays.size());
            if(out.candidates.size()<3||occupiedDays.size()<2)return empty;''')
replace('        catch(Exception failed){return empty;}','''        catch(Exception failed){diagnostic(iw,ih,"read_failed",0,0);return empty;}''')
replace('    private static boolean same(List<int[]> a,List<int[]> b){','''    private static void diagnostic(int w,int h,String stage,int a,int b){
        if(!BuildConfig.DEBUG)return;
        android.util.Log.d("ScheduleCellQA",w+"x"+h+" "+stage+" "+a+" "+b);
    }
    private static List<ScheduleGridInterpreter.Line> recoverHeadings(TextRecognizer scanner,
            Bitmap photo,List<ScheduleGridInterpreter.Line> lines) throws InterruptedException {
        int w=photo.getWidth(),h=photo.getHeight();
        ArrayList<ScheduleGridInterpreter.Line> weekday=new ArrayList<>();
        for(ScheduleGridInterpreter.Line l:lines)
            if(l.x()>w*.48&&ScheduleParser.fold(l.text).matches("lunes|martes|miercoles|jueves|viernes|sabado|domingo")
                && l.bottom-l.top<=30)weekday.add(l);
        int left=0,middle=0,top=0,bottom=0;
        for(ScheduleGridInterpreter.Line anchor:weekday){
            HashSet<String> names=new HashSet<>();
            int first=w,last=0,y0=h,y1=0;
            for(ScheduleGridInterpreter.Line l:weekday){
                if(Math.abs(l.y()-anchor.y())>Math.max(6,(anchor.bottom-anchor.top)/2))continue;
                names.add(ScheduleParser.fold(l.text));
                first=Math.min(first,l.left);last=Math.max(last,l.right);y0=Math.min(y0,l.top);y1=Math.max(y1,l.bottom);
            }
            if(names.size()>=4&&last-first>w*.19&&first>w*.50&&y1-y0<32){
                left=first-7;top=y0;bottom=y1;middle=anchor.y();break;
            }
        }
        if(left<=0)return Collections.emptyList();
        Rect cut=new Rect(0,Math.max(0,top-4),left,Math.min(h,bottom+4));
        int scale=Math.min(4,2300/Math.max(1,cut.width()));
        if(scale<2||cut.height()<5)return Collections.emptyList();
        Bitmap strip=Bitmap.createBitmap(cut.width()*scale,cut.height()*scale+20,Bitmap.Config.ARGB_8888);
        com.google.android.gms.tasks.Task<Text> task=null;
        try{
            Canvas canvas=new Canvas(strip);canvas.drawColor(Color.WHITE);
            canvas.drawBitmap(photo,cut,new Rect(0,10,strip.getWidth(),strip.getHeight()-10),new Paint(Paint.FILTER_BITMAP_FLAG));
            task=scanner.process(InputImage.fromBitmap(strip,0));
            Text result=Tasks.await(task,3000,TimeUnit.MILLISECONDS);
            ArrayList<ScheduleGridInterpreter.Line> out=new ArrayList<>();
            for(Text.TextBlock block:result.getTextBlocks())for(Text.Line line:block.getLines()){
                for(Text.Element item:line.getElements()){
                    Rect box=item.getBoundingBox();
                    if(box==null)continue;
                    String n=ScheduleParser.fold(item.getText()).replaceAll("[:.]+$","");
                    if(!n.matches("asignatura|materia|curso|ciclo|semestre|docente|profesor|aula|turno|grupo|seccion|codigo|plan|clave"))continue;
                    int y=cut.top+(box.centerY()-10)/scale;
                    if(Math.abs(y-middle)>9)continue;
                    out.add(new ScheduleGridInterpreter.Line(n,box.left/scale,cut.top+(box.top-10)/scale,
                        box.right/scale,cut.top+(box.bottom-10)/scale));
                }
            }
            diagnostic(w,h,"header_reread",out.size(),0);
            return out;
        }catch(InterruptedException e){throw e;}
        catch(Exception e){return Collections.emptyList();}
        finally{
            if(task!=null&&!task.isComplete())task.addOnCompleteListener(Runnable::run,done->strip.recycle());
            else strip.recycle();
        }
    }
    private static boolean same(List<int[]> a,List<int[]> b){''')
# Some release reconstructions do not generate BuildConfig. The QA diagnostic
# is injected only in the dense workflow, not in the reusable phase itself.
s=s.replace('        if(!BuildConfig.DEBUG)return;','        if(!Boolean.getBoolean("agenda.explicit.qa"))return;')
p.write_text(s)
