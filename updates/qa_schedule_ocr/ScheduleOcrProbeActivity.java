package pe.agendaclara.app;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;
import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;
import java.io.File;
import java.nio.file.Files;
import java.util.concurrent.TimeUnit;
import org.json.JSONArray;
import org.json.JSONObject;

public final class ScheduleOcrProbeActivity extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        new Thread(this::runProbe).start();
    }
    private void runProbe() {
        JSONArray reports = new JSONArray();
        try {
            for (int i=1; i<=7; i++) {
                JSONObject item = new JSONObject();
                item.put("id", i);
                reports.put(item);
                File target = new File(getCacheDir(), "fixture-"+i+".jpg");
                try (java.io.InputStream src = getAssets().open("schedule_ocr/"+i+".jpg")) {
                    Files.copy(src,target.toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                }
                SchedulePhotoLoader.Photo p = SchedulePhotoLoader.readForLayout(this,Uri.fromFile(target));
                com.google.mlkit.vision.text.TextRecognizer reader = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
                try {
                    long start = android.os.SystemClock.elapsedRealtime();
                    java.util.List<ScheduleGridInterpreter.Tile> tiles = ScheduleImageBlocks.detect(p.bitmap);
                    com.google.mlkit.vision.text.Text recognized = Tasks.await(reader.process(p.image),45,TimeUnit.SECONDS);
                    ScheduleParser.Result output = ScheduleOcr.analyze(recognized,tiles,p.bitmap.getWidth(),p.bitmap.getHeight());
                    JSONArray sessions = new JSONArray();
                    for (ScheduleEntry e: output.candidates) {
                        JSONObject s = new JSONObject();
                        s.put("course", ScheduleCourseSemanticGuard.cleanOcrName(e.course));
                        s.put("raw_course", e.course);
                        s.put("day",e.day).put("start",e.start).put("end",e.end).put("room",e.room);
                        s.put("selected",!output.reviewOnlyKeys.contains(ScheduleOcrFusion.key(e)));
                        sessions.put(s);
                    }
                    item.put("sessions", sessions).put("warnings",new JSONArray(output.uncertain))
                        .put("tiles",tiles.size()).put("elapsed_ms",android.os.SystemClock.elapsedRealtime()-start)
                        .put("raw_text",recognized.getText());
                } catch(Exception ex) {
                    item.put("error",ex.toString());
                } finally { reader.close(); p.bitmap.recycle(); target.delete(); }
            }
            File out = new File(getFilesDir(),"baseline.json");
            File temp = new File(getFilesDir(),"baseline.tmp");
            Files.write(temp.toPath(),reports.toString(2).getBytes(java.nio.charset.StandardCharsets.UTF_8));
            if(!temp.renameTo(out)) throw new java.io.IOException("could not write results");
            Log.i("ScheduleOcrProbe","Completed "+reports.length()+" image cases");
        } catch(Exception error) { Log.e("ScheduleOcrProbe","Baseline failed",error); }
        runOnUiThread(this::finish);
    }
}
