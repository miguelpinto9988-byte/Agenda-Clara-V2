from pathlib import Path
from sys import argv
root=Path(argv[1] if len(argv)>1 else "AgendaClara/app/src/main/java/pe/agendaclara/app")
def replace(name,old,new):
    p=root/(name+".java")
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(name,old)
    p.write_text(s.replace(old,new),encoding="utf-8")
replace("SyllabusEventParser",
    'public Page(int number,String text){this.number=number;this.text=text==null?"":text;}',
    '''final String nativeWeekLayout;
        public Page(int number,String text){this(number,text,"");}
        Page(int number,String text,String layout){
            this.number=number;this.text=text==null?"":text;
            nativeWeekLayout=layout==null?"":layout;
        }''')
replace("SyllabusImportPipeline",
    "return SyllabusContextualPartials.resolve(pages,merged);",
    "return SyllabusWeekLayout.supplement(pages,SyllabusContextualPartials.resolve(pages,merged));")
replace("SyllabusDocumentReader","import com.tom_roush.pdfbox.text.PDFTextStripper;\n","")
replace("SyllabusDocumentReader","PDFTextStripper stripper=new PDFTextStripper();",
    "SyllabusPositionStripper stripper=new SyllabusPositionStripper();")
replace("SyllabusDocumentReader","String text=stripper.getText(document);",
    "stripper.resetLayout();\n                String text=stripper.getText(document);\n                String layout=stripper.layout();")
replace("SyllabusDocumentReader","pages.add(new SyllabusEventParser.Page(i,text));",
    "pages.add(new SyllabusEventParser.Page(i,text,layout));")
(root/"SyllabusPositionStripper.java").write_text(r'''package pe.agendaclara.app;

import com.tom_roush.pdfbox.pdmodel.PDPage;
import com.tom_roush.pdfbox.text.PDFTextStripper;
import com.tom_roush.pdfbox.text.TextPosition;
import java.io.IOException;
import java.util.List;

/** Keep PDFTextStripper text intact and preserve clearly separated native cells alongside it. */
final class SyllabusPositionStripper extends PDFTextStripper {
    private static final int MAX_LAYOUT=20000,MAX_ROW=500;
    private final StringBuilder rows=new StringBuilder(),row=new StringBuilder();
    private float previousRight;
    private boolean capped;
    SyllabusPositionStripper() throws IOException {}
    void resetLayout(){rows.setLength(0);row.setLength(0);previousRight=0;capped=false;}
    String layout(){return capped?"":rows.toString();}
    @Override protected void writeString(String s,List<TextPosition> positions) throws IOException {
        super.writeString(s,positions);
        if(capped||s.trim().isEmpty())return;
        for(TextPosition position:positions){
            String glyph=position.getUnicode();
            if(glyph==null||glyph.isEmpty())continue;
            float x=position.getXDirAdj();
            float space=Math.max(position.getWidthOfSpace(),position.getFontSizeInPt()*.22f);
            if(row.length()>0&&!glyph.trim().isEmpty()){
                float gap=x-previousRight;
                if(gap>=Math.max(9f,space*2.7f)){
                    while(row.length()>0&&row.charAt(row.length()-1)==' ')row.setLength(row.length()-1);
                    row.append('\t');
                }else if(gap>space*.55f&&row.charAt(row.length()-1)!=' ')row.append(' ');
            }
            row.append(glyph.replace('\t',' ').replace('\n',' ').replace('\r',' '));
            if(row.length()>MAX_ROW){row.setLength(MAX_ROW+1);return;}
            previousRight=x+position.getWidthDirAdj();
        }
    }
    private void flush(){
        if(row.length()>MAX_ROW)rows.append('\n');
        else if(row.length()>0)rows.append(row).append('\n');
        row.setLength(0);previousRight=0;
        if(rows.length()>MAX_LAYOUT){capped=true;rows.setLength(0);}
    }
    @Override protected void writeLineSeparator() throws IOException {flush();super.writeLineSeparator();}
    @Override protected void endPage(PDPage page) throws IOException {flush();super.endPage(page);}
}
''',encoding="utf-8")
(root/"SyllabusWeekLayout.java").write_text(r'''package pe.agendaclara.app;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/** Only add week evidence from a native exam column and its own verified Semana cell. */
final class SyllabusWeekLayout {
    private SyllabusWeekLayout(){}
    private static final Pattern EXAM=Pattern.compile(
        "examen (?:parcial|final|sustitutorio|de aplazados|extraordinario)|evaluacion (?:parcial|final|sustitutoria)");
    private static final Pattern WEEK=Pattern.compile("0?[1-9]|[1-4][0-9]|5[0-3]");
    private static final Pattern WEIGHT=Pattern.compile("(?:100|[0-9]{1,2})(?:[.,][0-9]{1,2})?\\s*%?");
    private static String fold(String text){return SyllabusReviewIntelligence.fold(text);}
    static List<SyllabusEventParser.Event> supplement(List<SyllabusEventParser.Page> pages,List<SyllabusEventParser.Event> base){
        ArrayList<SyllabusEventParser.Event> result=new ArrayList<>(base);
        for(SyllabusEventParser.Page page:pages){
            if(page==null||page.nativeWeekLayout.isEmpty())continue;
            int count=0,kindAt=-1,weekAt=-1,weightAt=-1, rowCount=0;
            for(String raw:page.nativeWeekLayout.split("\\r?\\n",-1)){
                String[] cells=raw.trim().split("\\t+",-1);
                int w=-1,k=-1,weight=-1;
                for(int col=0;col<cells.length;col++){
                    String label=fold(cells[col]);
                    if(label.matches("sem(?:ana)?\\.?"))w=w==-1?col:-2;
                    if(label.matches("tipo de evaluacion|evaluacion|tipo de examen|examen"))k=k==-1?col:-2;
                    if(label.matches("(?:peso|ponderacion|porcentaje)(?:\\s*\\(%\\))?|%"))weight=weight==-1?col:-2;
                }
                if(w>=0&&k>=0&&weight>=0&&cells.length>=3&&cells.length<=8){
                    count=cells.length;kindAt=k;weekAt=w;weightAt=weight;rowCount=0;continue;
                }
                if(weekAt<0)continue;
                if(count!=cells.length||++rowCount>30
                    ||!WEEK.matcher(cells[weekAt].trim()).matches()
                    ||!WEIGHT.matcher(cells[weightAt].trim()).matches()){
                    weekAt=-1;continue;
                }
                String title=cells[kindAt].trim();
                if(!EXAM.matcher(fold(title)).matches())continue;
                // A row with actual date evidence is owned by the existing date parser.
                if(SyllabusEventParser.explicitDate(raw)!=null||SyllabusDateInterpreter.nonExactDateEvidence(raw))continue;
                int week=Integer.parseInt(cells[weekAt].trim());
                if(week>24)continue;
                int replacement=-1;
                boolean keepExisting=false;
                for(int i=0;i<result.size();i++){
                    SyllabusEventParser.Event existing=result.get(i);
                    if(existing.page!=page.number||!"Examen".equals(existing.type)
                        ||!fold(existing.title).equals(fold(title)))continue;
                    if(existing.date!=null||existing.windowStart!=null||existing.windowEnd!=null
                        ||existing.week==week){keepExisting=true;break;}
                    if(existing.week==0)replacement=i;
                }
                if(keepExisting)continue;
                String evidence="Semana "+week+" | "+String.join(" | ",cells);
                SyllabusEventParser.Event event=new SyllabusEventParser.Event(title,"Examen",null,null,null,
                    week,week,page.number,evidence,"Pág. "+page.number+" · "+evidence);
                if(replacement>=0)result.set(replacement,event);
                else if(result.size()<150)result.add(event);
            }
        }
        return result;
    }
}
''',encoding="utf-8")
