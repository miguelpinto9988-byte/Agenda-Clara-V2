package pe.agendaclara.app;
import android.content.Context;
import android.media.AudioFormat;
import android.media.AudioRecord;
import android.media.MediaRecorder;
import ai.moonshine.voice.Transcriber;
import java.io.*;
import java.util.Arrays;

/** Speech stays in one bounded PCM buffer in memory. Model is bundled, never fetched at runtime. */
final class MoonTaskAudio {
    interface Listener {
        void ready();
        void level(float rms);
        void result(String text);
        void unavailable(Throwable reason);
        void failed();
    }
    static final int RATE=16000;
    private static final int SMALL_STREAMING=4,MAX_SAMPLES=90*RATE;
    private static final String ASSET="moonshine_small_es_20260824";
    private static final String[] FILES={"adapter.ort","cross_kv.ort","decoder_kv.ort","encoder.ort",
        "frontend.model.ort","frontend.weights.ort","streaming_config.json","tokenizer.bin"};
    private static final long[] SIZES={2869296,5358752,61314512,44358376,26776,7769280,512,102888};
    private final Context context;
    private final Listener listener;
    private volatile boolean finish,cancel;
    MoonTaskAudio(Context context,Listener listener){
        this.context=context.getApplicationContext();this.listener=listener;
    }
    void begin(){new Thread(this::capture,"agenda-moonshine").start();}
    void finish(){finish=true;}
    void cancel(){cancel=true;finish=true;}

    static synchronized File prepare(Context c)throws IOException{
        File dir=new File(c.getNoBackupFilesDir(),ASSET);
        if(!dir.isDirectory()&&!dir.mkdirs())throw new IOException("No se pudo preparar Moonshine");
        byte[] block=new byte[65536];
        try{
            for(int i=0;i<FILES.length;i++){
                File file=new File(dir,FILES[i]);if(file.isFile()&&file.length()==SIZES[i])continue;
                File temp=new File(dir,FILES[i]+".partial");
                try(InputStream in=c.getAssets().open(ASSET+"/"+FILES[i]); OutputStream out=new FileOutputStream(temp)){
                    for(int n;(n=in.read(block))!=-1;)out.write(block,0,n);
                }
                if(temp.length()!=SIZES[i]||!temp.renameTo(file)){
                    temp.delete();throw new IOException("Modelo incompleto");
                }
            }
            return dir;
        }finally{Arrays.fill(block,(byte)0);}
    }
    static Transcriber load(Context c)throws IOException{
        File folder=prepare(c);Transcriber model=new Transcriber();
        try{model.loadFromFiles(folder.getAbsolutePath(),SMALL_STREAMING);return model;}
        catch(RuntimeException|LinkageError ex){try{model.close();}catch(RuntimeException|LinkageError ignored){}throw ex;}
    }
    static String recognize(Transcriber model,short[] samples,int count){
        if(count<RATE/5)return "";
        float[] audio=new float[count];
        try {
            double energy=0;
            for(int i=0;i<count;i++){float sample=samples[i]/32768f;audio[i]=sample;energy+=sample*sample;}
            if(Math.sqrt(energy/count)<.0015)return "";
            String text=model.transcribeWithoutStreaming(audio,RATE).text();
            return text==null?"":text.replaceAll("\\s+"," ").trim();
        }finally{Arrays.fill(audio,0);}
    }
    private void capture(){
        Transcriber model;
        try{model=load(context);}catch(IOException|RuntimeException|LinkageError ex){
            if(!cancel)listener.unavailable(ex);return;
        }
        AudioRecord mic=null;
        short[] samples=null,chunk=null;
        try {
            if(cancel)return;
            int min=AudioRecord.getMinBufferSize(RATE,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT);
            if(min<=0)throw new IllegalStateException("Falta entrada de audio");
            mic=new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION,RATE,
                AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT,Math.max(min,6400));
            if(mic.getState()!=AudioRecord.STATE_INITIALIZED)throw new IllegalStateException("Audio no disponible");
            samples=new short[MAX_SAMPLES];chunk=new short[320];
            mic.startRecording();
            if(mic.getRecordingState()!=AudioRecord.RECORDSTATE_RECORDING)throw new IllegalStateException("Micrófono ocupado");
            if(!cancel)listener.ready();
            int count=0,updates=0;
            while(!finish&&count<MAX_SAMPLES){
                int n=mic.read(chunk,0,Math.min(chunk.length,MAX_SAMPLES-count),AudioRecord.READ_BLOCKING);
                if(n<0)throw new IllegalStateException("Error del micrófono "+n);
                if(n==0)continue;
                System.arraycopy(chunk,0,samples,count,n);count+=n;
                if(++updates%5==0){
                    double energy=0;for(int j=0;j<n;j++){float f=chunk[j]/32768f;energy+=f*f;}
                    if(!cancel)listener.level((float)Math.min(1.0,Math.sqrt(energy/n)*8));
                }
            }
            if(mic.getRecordingState()==AudioRecord.RECORDSTATE_RECORDING)mic.stop();
            mic.release();mic=null;
            if(!cancel){String heard=recognize(model,samples,count);if(!cancel)listener.result(heard);}
        }catch(RuntimeException|LinkageError ex){if(!cancel)listener.failed();}
        finally{
            if(mic!=null){try{mic.stop();}catch(RuntimeException ignored){}mic.release();}
            try{model.close();}catch(RuntimeException|LinkageError ignored){}
            if(samples!=null)Arrays.fill(samples,(short)0);
            if(chunk!=null)Arrays.fill(chunk,(short)0);
        }
    }
}
