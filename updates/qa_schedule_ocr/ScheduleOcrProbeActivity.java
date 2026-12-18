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
    private static final int[][] SAME_TEXT_CROPS = {
        {1,65,415,283,463}, {1,558,445,788,503}, {2,50,115,162,131},
        {2,736,115,848,131}, {3,1095,330,1278,375}, {3,873,325,990,375},
        {4,47,387,280,432}, {4,587,1058,1025,1110}, {5,43,415,263,458},
        {5,805,645,1025,690}, {6,55,498,277,547}, {6,307,793,523,847},
        {7,70,918,280,967}, {7,327,425,527,468},
        {1,567,700,780,740}, {1,1073,825,1295,863}, {3,1087,657,1267,700},
        {5,308,648,512,690}, {5,565,648,760,690}, {5,1357,433,1498,477},
        {5,293,475,523,518}, {5,1055,475,1277,518}
    };
    private void sameTextCrops(int id, File source, com.google.mlkit.vision.text.TextRecognizer reader, JSONObject item) throws org.json.JSONException {
        JSONArray results = new JSONArray();
        item.put("same_text_crops", results);
        android.graphics.Bitmap original = android.graphics.BitmapFactory.decodeFile(source.getAbsolutePath());
        if (original == null) return;
        try {
            for (int j=0; j<SAME_TEXT_CROPS.length; j++) {
                int[] r = SAME_TEXT_CROPS[j];
                if (r[0] != id) continue;
                JSONObject out = new JSONObject();
                results.put(out); out.put("index", j);
                if (r[3]>original.getWidth() || r[4]>original.getHeight()) {
                    out.put("error", "Crop outside original");
                    continue;
                }
                android.graphics.Bitmap crop = android.graphics.Bitmap.createBitmap(original,r[1],r[2],r[3]-r[1],r[4]-r[2]);
                try {
                    long start = android.os.SystemClock.elapsedRealtime();
                    com.google.mlkit.vision.text.Text read = Tasks.await(reader.process(com.google.mlkit.vision.common.InputImage.fromBitmap(crop,0)),20,TimeUnit.SECONDS);
                    out.put("text", read.getText()).put("ms",android.os.SystemClock.elapsedRealtime()-start);
                } catch (Exception ex) { out.put("error",ex.toString()); }
                finally { crop.recycle(); }
            }
        } finally { original.recycle(); }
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
                    sameTextCrops(i,target,reader,item);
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
