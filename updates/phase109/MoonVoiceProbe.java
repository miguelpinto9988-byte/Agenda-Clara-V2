package pe.agendaclara.app;
import android.app.Activity;
import android.os.Bundle;
import android.util.Log;
import ai.moonshine.voice.Transcriber;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtSession;
import java.io.*;
import java.time.LocalDate;
import java.time.LocalTime;
public final class MoonVoiceProbe extends Activity {
    static byte[] bytes(InputStream input)throws IOException{
        try(InputStream in=input;ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)out.write(b,0,n);return out.toByteArray();
        }
    }
    @Override protected void onCreate(Bundle b){
        super.onCreate(b);
        new Thread(()->{
            String tag="AgendaMoonQA";
            try {
                Transcriber m=MoonTaskAudio.load(this);
                try{
                    short[] quiet=new short[16000];
                    if(!MoonTaskAudio.recognize(m,quiet,quiet.length).isEmpty())throw new AssertionError("silence");
                    byte[] pcm=bytes(getAssets().open("qa_voice.pcm"));
                    short[] samples=new short[pcm.length/2];
                    for(int i=0;i<samples.length;i++)samples[i]=(short)((pcm[i*2]&255)|(pcm[i*2+1]<<8));
                    String text=MoonTaskAudio.recognize(m,samples,samples.length);
                    QuickTaskVoiceParser.Result result=QuickTaskVoiceParser.parse(text,LocalDate.of(2026,12,18));
                    if(!LocalDate.of(2026,12,19).equals(result.date)||!LocalTime.of(16,0).equals(result.time))
                        throw new AssertionError("Unexpected task fields from synthetic PCM: "+text);
                }finally{m.close();}
                byte[] table=bytes(getAssets().open("schedule_table_transformer_c11f4033.onnx"));
                try(OrtSession.SessionOptions options=new OrtSession.SessionOptions();
                    OrtSession session=OrtEnvironment.getEnvironment().createSession(table,options)){
                    if(session.getInputNames().isEmpty()||session.getOutputNames().isEmpty())
                        throw new AssertionError("Empty OCR graph");
                }
                Log.i(tag,"VOICE_SWITCH_PASS");
            }catch(Throwable e){Log.e(tag,"VOICE_SWITCH_FAILED",e);}
            runOnUiThread(this::finish);
        },"moonshine-qa").start();
    }
}
