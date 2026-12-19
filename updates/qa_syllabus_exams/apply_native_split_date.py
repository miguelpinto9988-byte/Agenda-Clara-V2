from pathlib import Path
base=Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
def edit(name,changes):
    p=base/(name+".java")
    s=p.read_text()
    for a,b in changes:
        assert s.count(a)==1,(name,a)
        s=s.replace(a,b,1)
    p.write_text(s)
edit('SyllabusEventParser',[
    ('        final List<Event> scannedWeekEvidence;', '        final List<Event> scannedWeekEvidence;\n        final List<SyllabusNativeExamDate.Cell> nativeDateCells;'),
    ('            this.number=number;this.text=text==null?"":text;', '''            this(number,text,layout,scan,java.util.Collections.emptyList());
        }
        Page(int number,String text,String layout,List<Event> scan,List<SyllabusNativeExamDate.Cell> dateCells){
            this.number=number;this.text=text==null?"":text;
            nativeDateCells=dateCells==null?java.util.Collections.emptyList():dateCells;''')])
edit('SyllabusContextualPartials',[
    ('            String[] lines = page.text.split(', '''            for(SyllabusNativeExamDate.Pair pair:SyllabusNativeExamDate.find(page.nativeDateCells)){
                int n=ordinal(pair.label.replace(".",""));
                if(n>0)all.add(new Evidence(page.number,n,pair.evidence,true,"",pair.date,false));
            }
            String[] lines = page.text.split(''')])
edit('SyllabusPositionStripper',[
    ('    private float previousRight;', '''    private static final int MAX_CELLS=1000;
    private final java.util.ArrayList<SyllabusNativeExamDate.Cell> cells=new java.util.ArrayList<>();
    private final StringBuilder cell=new StringBuilder();
    private float cellLeft,cellRight,cellY;
    private boolean cellCap;
    private float previousRight;
    private void flushCell(){
        String text=cell.toString().trim();
        cell.setLength(0);
        if(!cellCap&&!text.isEmpty()){
            if(cells.size()>=MAX_CELLS){cellCap=true;cells.clear();}
            else cells.add(new SyllabusNativeExamDate.Cell(text,cellLeft,cellRight,cellY));
        }
    }
    List<SyllabusNativeExamDate.Cell> dateCells(){
        if(!capped&&!cellCap){
            for(SyllabusNativeExamDate.Cell c:cells)if("contenidos".equals(c.folded))
                return new java.util.ArrayList<>(cells);
        }
        return java.util.Collections.emptyList();
    }'''),
    ('previousRight=0;capped=false;', 'previousRight=0;capped=false;cells.clear();cell.setLength(0);cellCap=false;'),
    ("                    row.append('\\t');", "                    row.append('\\t');\n                    flushCell();"),
    ("                }else if(gap>space*.55f&&row.charAt(row.length()-1)!=' ')row.append(' ');",
     "                }else if(gap>space*.55f&&row.charAt(row.length()-1)!=' '){row.append(' ');if(cell.length()>0)cell.append(' ');}"),
    ("            row.append(glyph.replace", '''            if(!glyph.trim().isEmpty()||cell.length()>0){
                if(cell.length()==0){cellLeft=x;cellY=position.getYDirAdj();}
                cell.append(glyph.replace('\\t',' ').replace('\\n',' ').replace('\\r',' '));
                if(!glyph.trim().isEmpty())cellRight=x+position.getWidthDirAdj();
            }
            row.append(glyph.replace'''),
    ('if(row.length()>MAX_ROW){row.setLength(MAX_ROW+1);return;}', 'if(row.length()>MAX_ROW){row.setLength(MAX_ROW+1);cellCap=true;cells.clear();return;}'),
    ('    private void flush(){','    private void flush(){\n        flushCell();')])
edit('SyllabusDocumentReader',[
    ('new SyllabusEventParser.Page(i,text,layout,scan)', 'new SyllabusEventParser.Page(i,text,layout,scan,stripper.dateCells())')])

(base/"SyllabusNativeExamDate.java").write_text(Path(__file__).with_name("SyllabusNativeExamDate.java").read_text())
