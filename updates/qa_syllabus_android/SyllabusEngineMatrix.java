package pe.agendaclara.app;

import android.app.Activity;
import android.graphics.RectF;
import android.graphics.pdf.PdfRenderer;
import android.graphics.pdf.content.PdfPageTextContent;
import android.net.Uri;
import android.os.Bundle;
import android.os.ParcelFileDescriptor;
import android.util.Log;
import java.io.*;
import java.util.*;

public final class SyllabusEngineMatrix extends Activity {
    private static final String TAG="AgendaSyllabusQA";
    private static final String[][] SPECS={
        {"metod","4","primer=2023-09-28","segundo=2023-11-09","tercer=2023-12-14"},
        {"economia","6","primer=2023-10-02","segundo=2023-11-13","tercer=2023-12-18"},
        {"salud","6","primer=2025-09-22","segundo=2025-10-27","tercer=2025-12-15"},
        {"anest","5","primer=2025-11-14","segundo=2025-11-28","tercer=2025-12-15","cuarto=2025-12-29","final=2025-10-30"},
        {"ingles","4","primer=2024-10-03","segundo=2024-11-14","tercer=2024-12-19"},
        {"estadistica","5","primer=2022-05-24","segundo=2022-07-12","tercer=2022-08-23"},
        {"economiapolitica","4","primer=2020-05-28","segundo=2020-07-02","tercer=2020-08-06"},
        {"sinfechas","5"},
        {"usmpmetodo","6"},
        {"tesis2025","6","primer=2025-05-05","segundo=2025-06-09","tercer=2025-07-14"},
        {"problemas2025","6","primer=2025-09-29","segundo=2025-11-03","tercer=2025-12-15"},
        {"trabajo2025","4","primer=2025-10-02","segundo=2025-11-09","tercer=2025-12-16"},
        {"matematicas2025","5","primer=2025-05-20","segundo=2025-07-01","tercer=2025-08-12"},
        {"comercio2025","5","primer=2025-05-12","segundo=2025-06-23","tercer=2025-07-31"},
        {"tesis","4","primer=2022-10-10","segundo=2022-11-21","tercer=2022-12-26"},
        {"mixed","1","primer=2026-10-09","segundo=2026-11-13","tercer=2026-12-11"},
        {"pure","1","primer=2026-10-09","segundo=2026-11-13","tercer=2026-12-11"},
        {"digital","1","primer=2026-10-09","segundo=2026-11-13","tercer=2026-12-11"},
        {"cover","1"},
        {"small_logo","1"}
    };
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        new Thread(this::runMatrix,"agenda-syllabus-matrix").start();
    }
    private void runMatrix(){
        try {
            int gold=0,baselineCorrect=0,baselineFalse=0,nativeCorrect=0,nativeFalse=0;
            for(String[] spec:SPECS){
                String name=spec[0];File f=new File(getCacheDir(),name+".pdf");
                try(InputStream in=getAssets().open("qa_syllabus/"+name+".pdf");OutputStream out=new FileOutputStream(f)){
                    byte[] b=new byte[32768];for(int n;(n=in.read(b))!=-1;)out.write(b,0,n);
                }
                int page=Integer.parseInt(spec[1]); Set<String> expected=new HashSet<>();
                for(int i=2;i<spec.length;i++)expected.add(page+"|"+spec[i]);
                gold+=expected.size();
                long before=System.nanoTime();
                List<SyllabusEventParser.Page> p=SyllabusDocumentReader.read(this,Uri.fromFile(f),f.getName());
                List<SyllabusEventParser.Event> extracted=SyllabusImportPipeline.extract(p);
                if(name.equals("tesis2025")){
                    if(extracted.stream().anyMatch(e->"Examen".equals(e.type) &&
                        SyllabusReviewIntelligence.fold(e.title).startsWith("cuarto examen parcial")))
                        throw new AssertionError("Week 4 is not a fourth exam in Tesis I");
                    Log.i(TAG,"SYLLABUS_WEEK_ORDINAL_UNSA_PASS");
                }
                if(name.equals("usmpmetodo")){
                    long exams=extracted.stream().filter(ev->"Examen".equals(ev.type)).count();
                    if(exams!=1)throw new AssertionError("Expected one USMP exam entry and no administrative duplicates");
                    Log.i(TAG,"SYLLABUS_USMP_MENTION_PASS");
                }
                int[] a=score(extracted,expected);
                long baseMs=(System.nanoTime()-before)/1000000;
                // Debug-only diagnostics for public synthetic pages. Keep the production gate.
                if ((name.equals("mixed")||name.equals("pure")) && a[0] != expected.size()) {
                    showSyntheticDiagnostics(name, p, expected);
                    try { compareSyntheticDpi(name, f, expected); }
                    catch (Exception testError) { Log.w(TAG, "DPI_DIAGNOSTIC_FAILED", testError); }
                }
                baselineCorrect+=a[0];baselineFalse+=a[1];
                before=System.nanoTime();
                int[] b;
                try {b=score(SyllabusImportPipeline.extract(nativeText(f)),expected);}
                catch(Exception candidateError){Log.w(TAG,"NATIVE_UNAVAILABLE="+candidateError.getClass().getSimpleName());b=new int[]{0,0,0};}
                long nativeMs=(System.nanoTime()-before)/1000000;
                nativeCorrect+=b[0];nativeFalse+=b[1];
                Log.i(TAG,"CASE "+name+" GOLD="+expected.size()+" PDFBOX="+a[0]+" FALSE="+a[1]+" UNDATED="+a[2]+" MS="+baseMs+
                    " NATIVE="+b[0]+" FALSE="+b[1]+" UNDATED="+b[2]+" MS="+nativeMs);
            }
            Log.i(TAG,"TOTAL GOLD="+gold+" PDFBOX="+baselineCorrect+" FALSE="+baselineFalse+" NATIVE="+nativeCorrect+" FALSE="+nativeFalse);
            // The native alternative is an experiment. The gate is the existing
            // production Android reader on the pinned public-document corpus.
            if(baselineCorrect!=gold||baselineFalse!=0)throw new AssertionError("Production table/date regression");
            verifyNativeWeeks();
            runHeldOut();
            scanWeekListReserve();
            Log.i(TAG,"SYLLABUS_MATRIX_PASS");
        } catch(Throwable e){Log.e(TAG,"SYLLABUS_MATRIX_FAILED",e);}
        runOnUiThread(this::finish);
    }

    private void verifyNativeWeeks() throws Exception {
        File f=new File(getCacheDir(),"transporte.pdf");
        try(InputStream in=getAssets().open("qa_syllabus/transporte.pdf");OutputStream out=new FileOutputStream(f)){
            byte[] b=new byte[32768];for(int n;(n=in.read(b))!=-1;)out.write(b,0,n);
        }
        long start=System.nanoTime();
        List<SyllabusEventParser.Page> pages=SyllabusDocumentReader.read(this,Uri.fromFile(f),f.getName());
        List<SyllabusEventParser.Page> plain=new java.util.ArrayList<>();
        for(SyllabusEventParser.Page p:pages)plain.add(new SyllabusEventParser.Page(p.number,p.text));
        Set<String> before=new HashSet<>(),after=new HashSet<>();
        for(SyllabusEventParser.Event e:SyllabusImportPipeline.extract(plain))
            if(e.page==8 && "Examen".equals(e.type) && e.week>0)
                before.add(e.title.toLowerCase(java.util.Locale.ROOT)+"|"+e.week);
        for(SyllabusEventParser.Event e:SyllabusImportPipeline.extract(pages)) {
            if(e.page!=8||!"Examen".equals(e.type))continue;
            if(e.date!=null||e.windowStart!=null||e.windowEnd!=null)throw new AssertionError("Week converted into an exam date");
            if(e.week>0)after.add(e.title.toLowerCase(java.util.Locale.ROOT)+"|"+e.week);
        }
        Set<String> expected=new HashSet<>(java.util.Arrays.asList("examen parcial|8","examen final|16"));
        if(!before.isEmpty()||!after.equals(expected))throw new AssertionError("Unexpected UNAC evidence: "+before+" -> "+after);
        Log.i(TAG,"SYLLABUS_WEEK_GEOMETRY_PASS UNAC_P8 BASE="+before.size()+" NEW="+after.size()
            +" MS="+((System.nanoTime()-start)/1000000));
    }
    // Independent challenge set, scored separately from the 32 pinned exact dates.
    private void runHeldOut() throws Exception {
        for (String name : new String[]{"unfv","lasalle6746","lasalle6814","lasalle8016"}) {
            File f = new File(getCacheDir(), name + ".pdf");
            try(InputStream in=getAssets().open("qa_syllabus/"+name+".pdf");OutputStream out=new FileOutputStream(f)){
                byte[] b=new byte[32768];for(int n;(n=in.read(b))!=-1;)out.write(b,0,n);
            }
            long start=System.nanoTime();
            List<SyllabusEventParser.Page> pages=SyllabusDocumentReader.read(this,Uri.fromFile(f),f.getName());
            List<SyllabusEventParser.Event> scanned=SyllabusImportPipeline.extract(pages);
            reportHeldOut(name,"PDFBOX",scanned,start);
            if(name.equals("unfv")){
                List<SyllabusEventParser.Page> old=new java.util.ArrayList<>();
                for(SyllabusEventParser.Page p:pages)old.add(new SyllabusEventParser.Page(p.number,p.text,p.nativeWeekLayout));
                long base=SyllabusImportPipeline.extract(old).stream().filter(SyllabusEngineMatrix::isUnfvWeekEight).count();
                long now=scanned.stream().filter(SyllabusEngineMatrix::isUnfvWeekEight).count();
                if(base!=0||now!=1||scanned.stream().anyMatch(e->e.date!=null))
                    throw new AssertionError("Expected one printed week range and no exact exam day for UNFV");
                Log.i(TAG,"SYLLABUS_SCAN_UNFV_PASS BASE="+base+" NEW="+now);
                Set<String> finals=weekSixteenExams(scanned,5);
                if(!finals.equals(new HashSet<>(Arrays.asList("examen final","examen sustitutorio","examen de aplazados"))))
                    throw new AssertionError("Missing week-16 exams: "+finals);
                Log.i(TAG,"SYLLABUS_SCAN_LIST_UNFV_PASS COSTOS_P5="+finals.size());
            }
            start=System.nanoTime();
            try { reportHeldOut(name,"NATIVE",SyllabusImportPipeline.extract(nativeText(f)),start); }
            catch(Exception ex){Log.w(TAG,"HOLDOUT_NATIVE_UNAVAILABLE "+name,ex);}
            if (name.equals("unfv")) geometryExperiment(f);
        }
    }

    private static Set<String> weekSixteenExams(List<SyllabusEventParser.Event> events,int page){
        Set<String> result=new HashSet<>();
        for(SyllabusEventParser.Event e:events){
            if(e.page==page&&e.week==16&&"Examen".equals(e.type)){
                if(e.date!=null||e.windowStart!=null||e.windowEnd!=null)
                    throw new AssertionError("A shared week list has no assigned date");
                result.add(SyllabusReviewIntelligence.fold(e.title));
            }
        }
        return result;
    }
    private void scanWeekListReserve() throws Exception {
        String name="unfv_transito";
        File f=new File(getCacheDir(),name+".pdf");
        try(InputStream in=getAssets().open("qa_syllabus/"+name+".pdf");OutputStream out=new FileOutputStream(f)){
            byte[] b=new byte[32768];for(int n;(n=in.read(b))!=-1;)out.write(b,0,n);
        }
        try(com.tom_roush.pdfbox.pdmodel.PDDocument doc=com.tom_roush.pdfbox.pdmodel.PDDocument.load(f);
            com.google.mlkit.vision.text.TextRecognizer reader=com.google.mlkit.vision.text.TextRecognition.getClient(
                com.google.mlkit.vision.text.latin.TextRecognizerOptions.DEFAULT_OPTIONS)){
            com.tom_roush.pdfbox.rendering.PDFRenderer renderer=new com.tom_roush.pdfbox.rendering.PDFRenderer(doc);
            android.graphics.Bitmap bitmap=renderer.renderImageWithDPI(3,165);
            try{
                com.google.mlkit.vision.text.Text recognized=com.google.android.gms.tasks.Tasks.await(reader.process(
                    com.google.mlkit.vision.common.InputImage.fromBitmap(bitmap,0)));
                List<SyllabusScannedWeek.Box> lines=new ArrayList<>();
                for(com.google.mlkit.vision.text.Text.TextBlock block:recognized.getTextBlocks())
                    for(com.google.mlkit.vision.text.Text.Line line:block.getLines()){
                    android.graphics.Rect b=line.getBoundingBox();
                    if(b!=null)lines.add(new SyllabusScannedWeek.Box(line.getText(),b.left,b.top,b.right,b.bottom));
                }
                List<SyllabusEventParser.Event> events=SyllabusScannedWeek.find(4,bitmap.getWidth(),bitmap.getHeight(),lines);
                Set<String> verified=weekSixteenExams(events,4);
                Set<String> allowed=new HashSet<>(Arrays.asList("examen final","examen sustitutorio","examen de aplazados"));
                if(!allowed.containsAll(verified)||verified.size()!=events.size())
                    throw new AssertionError("Unexpected reserve exam rows: "+verified);
                Log.i(TAG,"SYLLABUS_SCAN_LIST_RESERVE TRANSITO_P4="+verified.size());
            }finally{bitmap.recycle();}
        }
    }
    private static boolean isUnfvWeekEight(SyllabusEventParser.Event e){
        return "Examen".equals(e.type)&&SyllabusReviewIntelligence.fold(e.title).equals("examen parcial")
            &&e.page==3&&e.week==8&&e.date==null
            &&java.time.LocalDate.of(2025,9,29).equals(e.windowStart)&&java.time.LocalDate.of(2025,10,4).equals(e.windowEnd);
    }
    private void geometryExperiment(File file) throws Exception {
        // Diagnostics on two pages of one official, public test PDF; production reader unchanged.
        try (com.tom_roush.pdfbox.pdmodel.PDDocument doc = com.tom_roush.pdfbox.pdmodel.PDDocument.load(file);
             com.google.mlkit.vision.text.TextRecognizer reader = com.google.mlkit.vision.text.TextRecognition.getClient(
                     com.google.mlkit.vision.text.latin.TextRecognizerOptions.DEFAULT_OPTIONS)) {
            com.tom_roush.pdfbox.rendering.PDFRenderer renderer = new com.tom_roush.pdfbox.rendering.PDFRenderer(doc);
            for (int page : new int[]{3,5}) for (int dpi : new int[]{135,165}) {
                long start=System.nanoTime();
                android.graphics.Bitmap bitmap=renderer.renderImageWithDPI(page-1,dpi);
                try {
                    com.google.mlkit.vision.text.Text recognized=com.google.android.gms.tasks.Tasks.await(reader.process(
                        com.google.mlkit.vision.common.InputImage.fromBitmap(bitmap,0)));
                    List<SyllabusEventParser.Page> one=Collections.singletonList(new SyllabusEventParser.Page(page,recognized.getText()));
                    reportHeldOut("unfv_p"+page,"OCR"+dpi,SyllabusImportPipeline.extract(one),start);
                    String tag="GEOMETRY UNFV P="+page+" DPI="+dpi+" WIDTH="+bitmap.getWidth()+" HEIGHT="+bitmap.getHeight();
                    for(com.google.mlkit.vision.text.Text.TextBlock block : recognized.getTextBlocks())
                        for(com.google.mlkit.vision.text.Text.Line line : block.getLines()){
                            android.graphics.Rect r=line.getBoundingBox();
                            String t=line.getText();
                            if(r==null||!t.matches("(?iu).*(?:seman|parc|ex[aá]|sustit|aplaz|consol|\\d{1,2}[/.-]\\d{1,2}[/.-]\\d{2,4}).*"))continue;
                            Log.i(TAG,tag+" BOX="+r.left+","+r.top+","+r.right+","+r.bottom+" TXT="+t.substring(0,Math.min(120,t.length())));
                        }
                } finally {bitmap.recycle();}
            }
        } catch (Exception ex) { Log.w(TAG,"HOLDOUT_GEOMETRY_UNAVAILABLE",ex); }
    }
    private static void reportHeldOut(String name, String engine, List<SyllabusEventParser.Event> events, long start) {
        int exact=0,undated=0,range=0;
        Set<String> anchors=new TreeSet<>();
        for(SyllabusEventParser.Event e:events){
            if(!"Examen".equals(e.type))continue;
            if(e.date!=null)exact++;else undated++;
            if(e.windowStart!=null && e.windowEnd!=null && !e.windowStart.equals(e.windowEnd))range++;
            String t=e.title.toLowerCase(Locale.ROOT);
            String kind=t.contains("sustit")?"sustitutorio":t.contains("aplaza")?"aplazados":
                        t.contains("final")?"final":t.contains("parcial")?"parcial":"otro";
            anchors.add(e.page+"|"+kind+"|"+e.week);
            Log.i(TAG,"HOLDOUT_EVENT "+name+" "+engine+" P="+e.page+" W="+e.week+
                " KIND="+kind+" DATE="+e.date+" START="+e.windowStart+" END="+e.windowEnd);
        }
        Log.i(TAG,"HOLDOUT "+name+" "+engine+" EXACT="+exact+" UNDATED="+undated+" RANGE="+range+
                  " MS="+(System.nanoTime()-start)/1000000+" ANCHORS="+anchors);
    }
    private static void showSyntheticDiagnostics(String label, List<SyllabusEventParser.Page> pages, Set<String> expected) {
        for (SyllabusEventParser.Page p : pages)
            Log.i(TAG, "FIXTURE_TEXT " + label + ": " + p.text.replace("\n", " ⏎ "));
        for (SyllabusEventParser.Event e : SyllabusImportPipeline.extract(pages))
            Log.i(TAG, "FIXTURE_RESULT " + label + ": " + e.type + " | " + e.title + " | " + e.date + " | " + e.dateEvidence);
        Log.i(TAG, "FIXTURE_EXPECTED " + label + ": " + expected);
    }
    private void compareSyntheticDpi(String label, File file, Set<String> expected) throws Exception {
        try (com.tom_roush.pdfbox.pdmodel.PDDocument doc = com.tom_roush.pdfbox.pdmodel.PDDocument.load(file);
             com.google.mlkit.vision.text.TextRecognizer reader = com.google.mlkit.vision.text.TextRecognition.getClient(
                     com.google.mlkit.vision.text.latin.TextRecognizerOptions.DEFAULT_OPTIONS)) {
            com.tom_roush.pdfbox.rendering.PDFRenderer renderer = new com.tom_roush.pdfbox.rendering.PDFRenderer(doc);
            for (int resolution : new int[]{165,210,240}) {
                long before = System.nanoTime();
                android.graphics.Bitmap bitmap = renderer.renderImageWithDPI(0, resolution);
                try {
                    String text = com.google.android.gms.tasks.Tasks.await(reader.process(
                        com.google.mlkit.vision.common.InputImage.fromBitmap(bitmap, 0))).getText();
                    List<SyllabusEventParser.Page> pages = Collections.singletonList(new SyllabusEventParser.Page(1, text));
                    int[] stats = score(SyllabusImportPipeline.extract(pages), expected);
                    Log.i(TAG, "FIXTURE_DPI " + label + ": " + resolution + " hit=" + stats[0] + " false=" + stats[1]
                        + " ms=" + (System.nanoTime() - before) / 1000000);
                    showSyntheticDiagnostics(label + "-" + resolution, pages, expected);
                } finally { bitmap.recycle(); }
            }
        }
    }
    private static int[] score(List<SyllabusEventParser.Event> events,Set<String> expected){
        Set<String> hit=new HashSet<>();
        int wrong=0,undated=0;
        for(SyllabusEventParser.Event e:events){
            if(!"Examen".equals(e.type))continue;
            if(e.date==null){undated++;continue;}
            String t=e.title.toLowerCase(Locale.ROOT);
            String kind="";
            for(String candidate:new String[]{"primer","segundo","tercer","cuarto","final"})
                if(t.contains(candidate)){kind=candidate;break;}
            String key=datePage(e)+"|"+kind+"="+e.date;
            if(expected.contains(key)&&hit.add(key))continue;
            wrong++;
        }
        return new int[]{hit.size(),wrong,undated};
    }
    private static int datePage(SyllabusEventParser.Event e){
        // The event card may lead with the syllabus topic page; the row
        // containing the actual date is in the provenance of dateEvidence.
        String digits="0?"+e.date.getDayOfMonth()+"\\s*[/.-]\\s*0?"+e.date.getMonthValue()+
            "\\s*[/.-]\\s*(?:"+e.date.getYear()+"|"+(e.date.getYear()%100)+")";
        java.util.regex.Pattern literal=java.util.regex.Pattern.compile("(?<!\\d)"+digits+"(?!\\d)");
        java.util.regex.Pattern label=java.util.regex.Pattern.compile("(?iu)p[áa]g\\.\\s*(\\d+)\\s*:");
        for(String part:e.dateEvidence.split("\\|")){
            java.util.regex.Matcher m=label.matcher(part);
            if(m.find()&&literal.matcher(part.substring(m.end())).find())return Integer.parseInt(m.group(1));
        }
        return e.page;
    }
    static List<SyllabusEventParser.Page> nativeText(File f)throws IOException{
        ArrayList<SyllabusEventParser.Page> out=new ArrayList<>();
        try(ParcelFileDescriptor fd=ParcelFileDescriptor.open(f,ParcelFileDescriptor.MODE_READ_ONLY);
            PdfRenderer renderer=new PdfRenderer(fd)){
            for(int i=0;i<renderer.getPageCount();i++)
                try(PdfRenderer.Page page=renderer.openPage(i)){
                    StringBuilder b=new StringBuilder();RectF prev=null;
                    for(PdfPageTextContent c:page.getTextContents()){
                        if(c.getText().trim().isEmpty())continue;
                        List<RectF> boxes=c.getBounds();
                        RectF cur=boxes.isEmpty()?null:boxes.get(0);
                        if(b.length()>0)b.append(prev!=null&&cur!=null&&Math.abs(cur.centerY()-prev.centerY())<=3.0f
                            &&cur.left>=prev.right-2f?"   ":"\n");
                        b.append(c.getText());
                        prev=boxes.isEmpty()?null:boxes.get(boxes.size()-1);
                    }
                    out.add(new SyllabusEventParser.Page(i+1,b.toString()));
                }
        }
        return out;
    }
}
