from pathlib import Path
base=Path("updates/qa_syllabus_android")
fetch=base/"fetch.sh"
s=fetch.read_text()
assert "file unmsmobst " not in s
fetch.write_text(s.rstrip()+"\nfile unmsmobst 6fbabd131abcbd2343d3b45d6b2308928f805bcd2fa25956d09b2cc99120b304 'https://medicina.unmsm.edu.pe/wp-content/uploads/2024/07/SILABO-OBSTETRICIA-I-I-SEM-2024-F.pdf'\n")
p=base/"SyllabusEngineMatrix.java"
s=p.read_text()
a='            verifyNativeWeeks();'
assert s.count(a)==1
s=s.replace(a,a+'\n            verifyNativeSplitDates();')
b='    private void verifyNativeWeeks() throws Exception {'
assert s.count(b)==1
s=s.replace(b,'''    private void verifyNativeSplitDates() throws Exception {
        String name="unmsmobst";
        File f=new File(getCacheDir(),name+".pdf");
        try(InputStream in=getAssets().open("qa_syllabus/"+name+".pdf");OutputStream out=new FileOutputStream(f)){
            byte[] buf=new byte[32768];for(int n;(n=in.read(buf))!=-1;)out.write(buf,0,n);
        }
        List<SyllabusEventParser.Page> pages=SyllabusDocumentReader.read(this,Uri.fromFile(f),f.getName());
        List<SyllabusEventParser.Page> without=new java.util.ArrayList<>();
        for(SyllabusEventParser.Page p:pages)
            without.add(new SyllabusEventParser.Page(p.number,p.text,p.nativeWeekLayout,p.scannedWeekEvidence));
        Set<String> expected=new HashSet<>(java.util.Arrays.asList("15|primer=2024-05-14","23|segundo=2024-07-09"));
        int[] before=score(SyllabusImportPipeline.extract(without),expected);
        int[] after=score(SyllabusImportPipeline.extract(pages),expected);
        if(before[0]!=0||before[1]!=0||after[0]!=2||after[1]!=0)
            throw new AssertionError("Split date comparison "+java.util.Arrays.toString(before)+" -> "+java.util.Arrays.toString(after));
        Log.i(TAG,"SYLLABUS_UNMSM_SPLIT_DATE_PASS BASE=0 NEW=2 FALSE=0");
    }

'''+b)
p.write_text(s)
