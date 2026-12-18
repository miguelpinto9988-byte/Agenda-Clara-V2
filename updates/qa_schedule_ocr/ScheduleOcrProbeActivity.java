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
        String fixture=getIntent().getStringExtra("preview_fixture");
        if(fixture!=null&&fixture.matches("[1-7]")){
            String name="qa-ocr-fixture-"+fixture+".jpg";
            try(java.io.InputStream source=getAssets().open("schedule_ocr/"+fixture+".jpg")){
                Files.copy(source,new File(getCacheDir(),name).toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                startActivity(new android.content.Intent(this,ScheduleActivity.class)
                    .putExtra("new_from_photo",true).putExtra("qa_cache_fixture",name));
            }catch(Exception error){Log.e("ScheduleOcrProbe","Cannot test fixture preview",error);}
            finish();
            return;
        }
        final boolean independent=getIntent().getBooleanExtra("independent",false);
        new Thread(()->runProbe(independent)).start();
    }
    private static JSONArray entries(ScheduleParser.Result output)throws Exception{
        JSONArray sessions=new JSONArray();
        for(ScheduleEntry e:output.candidates){
            JSONObject s=new JSONObject();
            s.put("course",ScheduleCourseSemanticGuard.cleanOcrName(e.course)).put("raw_course",e.course);
            s.put("day",e.day).put("start",e.start).put("end",e.end).put("room",e.room);
            s.put("selected",!output.reviewOnlyKeys.contains(ScheduleOcrFusion.key(e)));
            sessions.put(s);
        }
        return sessions;
    }
    private void runProbe(boolean independent) {
        JSONArray reports = new JSONArray();
        try {
            String suite=independent?"schedule_ocr_independent":"schedule_ocr";
            int count=getAssets().list(suite).length;
            for (int i=1; i<=count; i++) {
                JSONObject item = new JSONObject();
                item.put("id", i);
                reports.put(item);
                File target = new File(getCacheDir(), "fixture-"+i+".jpg");
                try (java.io.InputStream src = getAssets().open(suite+"/"+i+".jpg")) {
                    Files.copy(src,target.toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                }
                SchedulePhotoLoader.Photo p = SchedulePhotoLoader.readForLayout(this,Uri.fromFile(target));
                com.google.mlkit.vision.text.TextRecognizer reader = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
                long start = android.os.SystemClock.elapsedRealtime();
                try (SchedulePhotoRecognition.Scan scan=SchedulePhotoRecognition.process(p.bitmap,reader)) {
                    java.util.List<ScheduleGridInterpreter.Tile> tiles=scan.tiles;
                    com.google.mlkit.vision.text.Text recognized=scan.recognized;
                    ScheduleParser.Result output=scan.result;
                    JSONArray panels=new JSONArray();
                    for(ScheduleTableCells.Panel panel:output.photoPanels){
                        panels.put(new JSONObject().put("label",panel.label).put("sessions",entries(panel.result))
                            .put("warnings",new JSONArray(panel.result.uncertain)));
                    }
                    JSONArray boxes=new JSONArray();
                    JSONArray tileBoxes=new JSONArray();
                    if(!independent||i<=7){
                        for(ScheduleGridInterpreter.Line line:ScheduleOcr.geometry(recognized)){
                            boxes.put(new JSONObject().put("text",line.text).put("x",line.x()).put("y",line.y())
                                .put("left",line.left).put("right",line.right).put("top",line.top).put("bottom",line.bottom));
                        }
                        for(ScheduleGridInterpreter.Tile tile:tiles)
                            tileBoxes.put(new JSONArray().put(tile.left).put(tile.top).put(tile.right).put(tile.bottom));
                    }else{
                        JSONArray anchors=new JSONArray();
                        for(ScheduleGridInterpreter.Line line:ScheduleOcr.geometry(recognized)){
                            String raw=ScheduleParser.fold(line.text);
                            if(raw.matches("[0-9: .–—/-]{3,30}")||raw.matches("lunes|martes|miercoles|jueves|viernes|sabado|domingo|horario|asignatura|curso|codigo|aula")){
                                anchors.put(new JSONArray().put(raw).put(line.x()).put(line.y()));
                            }
                        }
                        item.put("public_document",true).put("public_axes",anchors);
                    }
                    item.put("sessions",entries(output)).put("panels",panels).put("boxes",boxes).put("tile_boxes",tileBoxes)
                        .put("warnings",new JSONArray(output.uncertain)).put("tiles",tiles.size())
                        .put("w",scan.image.getWidth()).put("h",scan.image.getHeight()).put("normalized",scan.image!=p.bitmap)
                        .put("elapsed_ms",android.os.SystemClock.elapsedRealtime()-start).put("raw_text",independent&&i>7?"":recognized.getText());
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
