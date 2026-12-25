from pathlib import Path
root=Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
src=Path(__file__).parent
(root/"ScheduleBlockReread.java").write_text((src/"ScheduleBlockReread.java").read_text())
p=root/"ScheduleOcr.java"; s=p.read_text()
a="        return analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),lines,refined.notices,ScheduleHorizontalRules.find(bitmap));"
assert s.count(a)==1
s=s.replace(a,'''        List<Integer> rules=ScheduleHorizontalRules.find(bitmap);
        ScheduleParser.Result normal=analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),lines,refined.notices,rules);
        ScheduleBlockReread.Result blocks=ScheduleBlockReread.run(scanner,bitmap,lines,tiles);
        if(blocks.read>0){
            ScheduleParser.Result local=analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),blocks.lines,
                java.util.Collections.emptyList(),rules);
            normal=ScheduleBlockReread.compare(normal,local);
        }
        ScheduleBlockReread.record(normal,blocks);
        return normal;''')
p.write_text(s)
p=root/"ScheduleActivity.java"; s=p.read_text()
a=s.index("    private void confirmPhotoGroupSummary(")
b=s.index("    /** Old incorrectly separated course groups",a)
s=s[:a]+r'''    private void confirmPhotoGroupSummary(ArrayList<ScheduleEntry> approved,Runnable proceed){
        // Include every detected name, not just selected or uncertain sessions.
        ArrayList<ScheduleEntry> all=new ArrayList<>();
        all.addAll(approved);
        if(detected!=null)for(int i=0;i<detected.candidates.size();i++){
            // Approved entries are copies already reconciled by the earlier pair
            // review. Do not display the original selected entries a second time.
            if(i>=chosen.size()||!chosen.get(i))all.add(detected.candidates.get(i));
        }
        Map<String,List<ScheduleEntry>> groups=ScheduleCourseColors.groups(all);
        LinearLayout panel=col();panel.setPadding(dp(16),dp(10),dp(16),dp(12));
        ArrayList<String> originalNames=new ArrayList<>();
        for(List<ScheduleEntry> course:groups.values())originalNames.add(course.get(0).course);
        List<int[]> proposed=ScheduleBlockReread.proposeNames(originalNames);
        panel.addView(txt(groups.size()+" nombres detectados · "+approved.size()+" sesiones seleccionadas",15,INK,true));
        if(!proposed.isEmpty())panel.addView(txt((groups.size()-proposed.size())+
            " cursos posibles tras revisar "+proposed.size()+" coincidencias",13,BLUE,true));
         panel.addView(txt("Comprueba TODOS los nombres. Corrige el nombre de cada curso; para unir dos lecturas, escribe el mismo nombre en ambas. No cambia el horario ni selecciona clases adicionales.",12,MUTED,false));space(panel,12);
        ArrayList<LinearLayout> cards=new ArrayList<>();
        ArrayList<EditText> fields=new ArrayList<>();
        ArrayList<CheckBox> confirmations=new ArrayList<>();
        ArrayList<List<ScheduleEntry>> entries=new ArrayList<>();
        for(List<ScheduleEntry> course:groups.values()){
            ScheduleEntry first=course.get(0);
            LinearLayout item=col();UiDesign.card(item);item.setPadding(dp(12),dp(8),dp(12),dp(8));
            EditText name=new EditText(this);name.setText(first.course);name.setSingleLine(true);
            name.setTextColor(INK);name.setTextSize(14);UiDesign.input(name);
            name.setContentDescription("Nombre de "+first.course);item.addView(name);
            CheckBox confirmed=new CheckBox(this);confirmed.setText("Nombre y agrupación correctos");
            confirmed.setTextColor(INK);confirmed.setChecked(false);
            name.addTextChangedListener(new android.text.TextWatcher(){
                public void beforeTextChanged(CharSequence v,int a,int b,int c){}
                public void onTextChanged(CharSequence v,int a,int b,int c){confirmed.setChecked(false);}
                public void afterTextChanged(android.text.Editable v){}
            });
            item.addView(confirmed);confirmations.add(confirmed);
            int selected=0;
            for(ScheduleEntry e:course)if(approved.contains(e))selected++;
            item.addView(txt(course.size()+(course.size()==1?" sesión detectada":" sesiones detectadas")+
                " · "+selected+(selected==1?" seleccionada":" seleccionadas"),12,MUTED,false));
            for(ScheduleEntry e:course)item.addView(txt(ScheduleEntry.dayName(e.day)+" · "+ScheduleEntry.clock(e.start)+"–"+ScheduleEntry.clock(e.end)+(e.room.isEmpty()?"":" · "+e.room),12,MUTED,false));
            panel.addView(item);space(panel,8);fields.add(name);entries.add(course);cards.add(item);
        }
        for(int[] pair:proposed){
            int a=pair[0],b=pair[1];
            String left=originalNames.get(a),right=originalNames.get(b);
            String canonical=ScheduleCourseRecognition.preferred(left,right);
            LinearLayout suggestion=col();UiDesign.card(suggestion);suggestion.setPadding(dp(12),dp(8),dp(12),dp(8));
            suggestion.addView(txt("Posible mismo curso",13,BLUE,true));
            suggestion.addView(txt(left+" / "+right,13,INK,false));
            suggestion.addView(btn("Revisar coincidencia",()->scheduleDialog().setTitle("¿Son el mismo curso?")
                .setMessage("La foto contiene «"+left+"» y «"+right+"». ¿Deseas utilizar el nombre «"+canonical+"»? No cambia días, horas ni aulas.")
                .setNegativeButton("Mantener separados",null)
                .setPositiveButton("Usar mismo nombre",(d,w)->{
                    fields.get(a).setText(canonical);fields.get(b).setText(canonical);
                    toast("Comprueba los dos nombres; confirma las casillas.");
                }).show(),false));
            cards.get(a).addView(suggestion);space(cards.get(a),6);
        }
        for(String alert:ScheduleCourseSemanticGuard.audit(approved))panel.addView(txt(alert,12,MUTED,false));
        ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);scroll.addView(panel);
        AlertDialog dialog=scheduleDialog().setTitle("Verificación final de los cursos")
            .setView(scroll).setNegativeButton("Volver a la foto",(d,w)->show(5))
            .setPositiveButton("Confirmar todos",null).create();
        dialog.setOnShowListener(v->dialog.getButton(-1).setOnClickListener(button->{
            ArrayList<String> names=new ArrayList<>();
            for(int i=0;i<fields.size();i++){
                EditText field=fields.get(i);
                String value=field.getText().toString().trim();
                if(!confirmations.get(i).isChecked()){
                    confirmations.get(i).requestFocus();toast("Confirma primero cada nombre y agrupación.");return;
                }
                if(value.length()<2||value.length()>120){field.setError("Nombre inválido");return;}
                names.add(value);
            }
            Runnable apply=()->{
                // Apply all explicit edits atomically after validation.
                for(int i=0;i<entries.size();i++)for(ScheduleEntry e:entries.get(i))e.course=names.get(i);
                ScheduleCourseColors.align(all,ScheduleDatabase.get(this).all(profileId));
                dialog.dismiss();proceed.run();
            };
            ArrayList<String> joins=new ArrayList<>();
            for(int i=0;i<names.size();i++)for(int j=0;j<i;j++)
                if(ScheduleCourseColors.same(names.get(i),names.get(j)))
                    joins.add(entries.get(j).get(0).course+" + "+entries.get(i).get(0).course+" → "+names.get(i));
            if(joins.isEmpty()){apply.run();return;}
            scheduleDialog().setTitle("¿Unir estos cursos?")
                .setMessage(android.text.TextUtils.join("\n",joins)+"\nSolo se unirá el nombre de curso; las sesiones conservarán días, horas y aulas.")
                .setNegativeButton("Volver a corregir",null)
                .setPositiveButton("Sí, unir explícitamente",(d,w)->apply.run()).show();
        }));
        dialog.show();
    }
''' + s[b:]
p.write_text(s)

# Preserve independent-read status across existing tiny-print, merged-cell and
# Table Transformer recovery paths. The final review must never hide pending crops.
p=root/"ScheduleParser.java"; s=p.read_text()
a="public final ArrayList<ScheduleTableCells.Panel> photoPanels=new ArrayList<>();"
assert s.count(a)==1
s=s.replace(a,a+''' public int individualRectsPlanned,individualRectsRead,individualRectRequests;
    public final ArrayList<String> individualRectPending=new ArrayList<>();
    public final ArrayList<java.util.List<String>> individualRectEvidence=new ArrayList<>();''')
p.write_text(s)
p=root/"SchedulePhotoRecognition.java";s=p.read_text()
a="            ScheduleParser.Result output=ScheduleOcr.analyzePhoto(text,tiles,p,scanner);"
assert s.count(a)==1
s=s.replace(a,a+"\n            ScheduleParser.Result individualStatus=output;")
a='''            ScheduleParser.Result hybrid=ScheduleHybridRecognition.run(context,scanner,p,text);
            output=ScheduleHybridRecognition.combine(output,hybrid);
            ScheduleSplitClock.markTextUnclear(output);'''
b='''            ScheduleBlockReread.transfer(individualStatus,output);
            ScheduleParser.Result sourceOfStatus=output;
            ScheduleParser.Result hybrid=ScheduleHybridRecognition.run(context,scanner,p,text,output);
            output=ScheduleHybridRecognition.combine(output,hybrid);
            ScheduleBlockReread.transfer(sourceOfStatus,output);
            ScheduleSplitClock.markTextUnclear(output);
            ScheduleBlockReread.finishReview(output);'''
assert s.count(a)==1
p.write_text(s.replace(a,b))
p=root/"ScheduleActivity.java";s=p.read_text()
a="    private final ArrayList<Boolean> chosen=new ArrayList<>();"
assert s.count(a)==1
s=s.replace(a,a+"\n    private AlertDialog individualProgress;")
begin=s.index("    private void recognize(Uri uri)")
end=s.index("    private void applyDetectedPhoto(",begin)
chunk=s[begin:end]
a="recognizing=true;"
assert chunk.count(a)==1
chunk=chunk.replace(a,a+"startIndividualProgress();")
a="                try(SchedulePhotoRecognition.Scan scan=SchedulePhotoRecognition.process(getApplicationContext(),photo.bitmap,scanner)){"
assert chunk.count(a)==1
chunk=chunk.replace(a,'''                ScheduleBlockReread.setProgress((done,total,pending)->runOnUiThread(()->{
                    if(!recognizing||isFinishing()||isDestroyed()||individualProgress==null)return;
                    individualProgress.setMessage(total==0?"Comprobando la estructura de la tabla…":
                        "Recuadros revisados: "+done+" / "+total+
                        (pending>0?" · Pendientes: "+pending:"")+
                        "\\nCada recuadro se lee por separado. Puedes cancelar sin guardar.");
                }));
'''+a)
a="                    scanner.close();"
assert chunk.count(a)==1
chunk=chunk.replace(a,"                    ScheduleBlockReread.clearProgress();scanner.close();")
assert chunk.count("recognizing=false;")>=1
chunk=chunk.replace("recognizing=false;","recognizing=false;closeIndividualProgress();")
s=s[:begin]+chunk+s[end:]
helper='''    private void startIndividualProgress(){
        closeIndividualProgress();
        individualProgress=scheduleDialog().setTitle("Reconociendo el horario")
            .setMessage("Analizando la fotografía y su estructura…")
            .setNegativeButton("Cancelar lectura",(d,w)->{io.shutdownNow();finish();})
            .setCancelable(false).create();
        individualProgress.show();
    }
    private void closeIndividualProgress(){
        if(individualProgress!=null){individualProgress.dismiss();individualProgress=null;}
    }
'''
anchor="    private void applyDetectedPhoto("
assert s.count(anchor)==1
s=s.replace(anchor,helper+anchor)
a="        io.shutdownNow();"
# The existing lifecycle handler interrupts the worker when the user leaves.
assert s.count(a)==1
s=s.replace(a,"        closeIndividualProgress();\n"+a)
p.write_text(s)

# The legacy color detector's fixed maximum can silently omit actual rectangles
# before the independent reader sees them. Preserve dimensional/overlap filters
# and bounded bitmap sizes; remove only the fixed result-count stops.
p=root/"ScheduleColorTileDetector.java";s=p.read_text()
a="            if(result.size()>=100)break;"
assert s.count(a)==1
p.write_text(s.replace(a,""))
p=root/"ScheduleImageBlocks.java";s=p.read_text()
a="            if(output.size()<100)\n                for(ScheduleGridInterpreter.Tile candidate:"
assert s.count(a)==1
s=s.replace(a,"            for(ScheduleGridInterpreter.Tile candidate:")
a="                    if(!represented&&output.size()<100)"
assert s.count(a)==1
s=s.replace(a,"                    if(!represented)")
# The white detector may have its own cap; remove exact fixed output guards
# without changing any geometric acceptance predicates.
import re
s=re.sub(r'if\s*\(\s*output\.size\(\)\s*>=\s*\d+\s*\)\s*break\s*;', '', s)
p.write_text(s)
