from pathlib import Path
root=Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
here=Path(__file__).resolve().parent
def exact(txt,a,b):
    assert txt.count(a)==1,a
    return txt.replace(a,b,1)
p=root/"QuickTaskVoiceParser.java";s=p.read_text()
if "normalizeMoonshineCorrection" not in s:
    s=exact(s,'        String source=spoken.trim();',r'''        String source=normalizeMoonshineCorrection(spoken.trim());''')
    s=exact(s,'                    ||!correction.title.trim().isEmpty())','''                    ||!correction.title.trim().isEmpty()
                    ||(correction.hadTime&&!result.hadTime&&!correction.hadDate&&!correction.hadReminder))''')
    old="        while(changes.find()){pieces.add(source.substring(begin,changes.start()));begin=changes.end();}"
    s=exact(s,old,r"""        while(changes.find()){
            String head=source.substring(begin,changes.start());
            String separator=fold(changes.group()).trim();
            if(separator.matches(".*perdon[,;:]?")&&fold(head).trim().matches("(?s).*(?:\\bel|\\bdel)$"))
                continue; // “sobre el perdón” is part of a title, not an edit.
            pieces.add(head);begin=changes.end();
        }""")
    s=exact(s,'        String normalized=fold(source);',r'''        String normalized=fold(source);
        String day="(?:lunes|martes|miercoles|jueves|viernes|sabado|domingo)";
        if(normalized.matches("(?s).*\\b"+day+"\\s+o\\s+(?:el\\s+)?"+day+"\\b.*")){
            result.hadDate=true;result.validDate=false;result.date=null;
            result.title=result.title.replaceFirst("(?iu)\\s+o\\s+(?:el\\s+)?(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)\\s*[.!]?$","").trim();
        }''')
    at=s.index('    private static Result parseNaturalTask')
    s=s[:at]+r'''    private static String normalizeMoonshineCorrection(String value){
        String day="(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)";
        String clock="(?:\\d{1,2}|una?|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce)";
        value=value.replaceAll("(?iu)\\bmejor\\s+es\\s+(?:el\\s+)?(?="+day+"\\b)","mejor el ");
        // “perdona las molestias” and subject names containing “perdón”
        // are not correction commands. The caller also requires a previous hour.
        value=value.replaceAll("(?iu)\\bperdon(?:a|an)?\\s+(?:a\\s+)?las\\s+(?="+clock+
            "\\b(?=\\s*(?:[:,.!?;]|$)|\\s+(?:(?:de|en|por)\\s+la\\b|y\\s+(?:media|cuarto)\\b|[ap]\\.?\\s*m\\.?\\b)))","perdón a las ");
        String months=String.join("|",MONTHS);
        Matcher words=Pattern.compile("(?iu)\\b("+NUM+")(?=\\s+de\\s+(?:"+months+")\\b)").matcher(value);
        StringBuffer dated=new StringBuffer();
        while(words.find()){
            int number=number(words.group(1));
            words.appendReplacement(dated,Matcher.quoteReplacement(number>0?Integer.toString(number):words.group()));
        }
        words.appendTail(dated);
        return dated.toString();
    }
'''+s[at:]
    marker='        out.title=stripSpokenLead(out.title);'
    s=exact(s,marker,r'''        out.title=stripSpokenLead(out.title)
            .replaceFirst("(?iu)^(?:la\\s+)?tarea\\s+(?:es|consiste en)\\s+","")
            .trim();
        if(out.hadTime&&MIDDAY.matcher(fold(out.timeText)).find()){
            out.title=out.title.replaceFirst("(?iu)\\s+(?:a\\s+|al\\s+)?(?:medianoche|mediod[ií]a)\\s*[.!]?$","").trim();
        }''')
    # Extend accepted reminder units to the same number words, with exact boundaries.
    line=next(l for l in s.splitlines() if "Matcher matcher=Pattern.compile" in l and "minutos?" in l)
    s=exact(s,line,r'''        Matcher matcher=Pattern.compile("\\b(?:cada\\s+)?("+NUM+")\\s*(minutos?|horas?|dias?)\\b").matcher(s);''')
    line='        long n=(long)count*factor;if(n<=0||n>5256000){out.validReminder=false;return;}'
    s=exact(s,line,'''        long n=num.equals("media")&&factor==60?30:(long)count*factor;
        if(n<=0||n>5256000){out.validReminder=false;return;}''')
    p.write_text(s)

p=root/"VoiceQuickTask.java";s=p.read_text()
if 'private MoonTaskAudio moonAudio' not in s:
    s=exact(s,'        Model model; Recognizer recognizer;SpeechService service;','        Model model; Recognizer recognizer;SpeechService service;\n        private MoonTaskAudio moonAudio;')
    s=exact(s,'        void loadModel(){\n            if(closed)return;','''        void loadModel(){
            if(closed)return;
            final int token=++generation;
            status("Preparando el dictado sin conexión…");
            MoonTaskAudio audio=new MoonTaskAudio(activity,new MoonTaskAudio.Listener(){
                @Override public void ready(){main.post(()->{
                    if(closed||generation!=token)return;
                    recording=true;stopping=false;status("Escuchando…");finish.setEnabled(true);
                });}
                @Override public void level(float rms){main.post(()->{
                    if(!closed&&recording&&generation==token)voiceActivity=Math.max(.12f,rms);
                });}
                @Override public void result(String text){main.post(()->{
                    if(closed||generation!=token)return;
                    moonAudio=null;recording=false;stopping=false;finish.setEnabled(false);
                    if(text.isEmpty()){status("No se detectó voz. Cierra y vuelve a grabar.");return;}
                    openReview(text);
                });}
                @Override public void unavailable(Throwable reason){main.post(()->{
                    if(closed||generation!=token)return;moonAudio=null;loadVosk();
                });}
                @Override public void failed(){main.post(()->{
                    if(closed||generation!=token)return;moonAudio=null;recording=false;stopping=false;
                    status("No se pudo procesar el audio. Cierra y vuelve a grabar.");
                    finish.setEnabled(false);
                });}
            });
            moonAudio=audio;audio.begin();
        }
        void loadVosk(){
            if(closed)return;''')
    s=exact(s,'status("Cargando el modelo de español…");','status("Moonshine no disponible. Cargando Vosk sin conexión…");')
    s=exact(s,'        void releaseAudio(){','''        void releaseAudio(){
            MoonTaskAudio moon=moonAudio;moonAudio=null;
            if(moon!=null)moon.cancel();''')
    s=exact(s,'            SpeechService current=service;','''            if(moonAudio!=null){moonAudio.finish();return;}
            SpeechService current=service;
            if(current==null)return;''')
    p.write_text(s)
(root/"MoonTaskAudio.java").write_text((here/"MoonTaskAudio.java").read_text())
g=Path("AgendaClara/app/build.gradle")
s=g.read_text()
if "moonshine-local.aar" not in s:
    s=exact(s,"implementation 'com.microsoft.onnxruntime:onnxruntime-android:1.22.0'",
        "implementation 'com.microsoft.onnxruntime:onnxruntime-android:1.23.2'\n    implementation files('libs/moonshine-local.aar')\n    implementation 'androidx.appcompat:appcompat:1.6.1'")
    g.write_text(s)
print("Moonshine Small español, revisión de voz existente y Vosk de respaldo")
