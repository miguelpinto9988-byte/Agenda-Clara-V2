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
        new InlinePhotoCourseReview(approved,proceed).open();
    }
    private static final class PhotoCourseDraft {
        final int id;
        final ArrayList<ScheduleEntry> entries=new ArrayList<>();
        final LinkedHashSet<String> aliases=new LinkedHashSet<>();
        final HashSet<Integer> members=new HashSet<>();
        String name;
        PhotoCourseDraft(int id,List<ScheduleEntry> sessions){
            this.id=id;entries.addAll(sessions);name=sessions.get(0).course;
            aliases.add(name);members.add(id);
        }
    }
    private final class InlinePhotoCourseReview {
        final ArrayList<ScheduleEntry> approved,all=new ArrayList<>();
        final Runnable proceed;
        final ArrayList<PhotoCourseDraft> groups=new ArrayList<>();
        final Set<String> rejected=new HashSet<>();
        final ArrayList<String[]> decisions=new ArrayList<>();
        final LinearLayout panel=col();
        final ScrollView scroll=new WindowLayout.DialogScroll(ScheduleActivity.this);
        AlertDialog dialog;
        final TextView reviewSummary=txt("",12,MUTED,false);
        InlinePhotoCourseReview(ArrayList<ScheduleEntry> selected,Runnable next){
            approved=selected;proceed=next;
            all.addAll(approved);
            if(detected!=null)for(int i=0;i<detected.candidates.size();i++)
                if(i>=chosen.size()||!chosen.get(i))all.add(detected.candidates.get(i));
            int id=0;
            for(List<ScheduleEntry> course:ScheduleCourseColors.groups(all).values())
                groups.add(new PhotoCourseDraft(id++,course));
            panel.setPadding(dp(12),dp(8),dp(12),dp(8));
            scroll.setFillViewport(true);scroll.addView(panel);
        }
        String pairKey(int a,int b){return Math.min(a,b)+":"+Math.max(a,b);}
        boolean rejected(PhotoCourseDraft a,PhotoCourseDraft b){
            for(int x:a.members)for(int y:b.members)if(rejected.contains(pairKey(x,y)))return true;
            return false;
        }
        void reject(PhotoCourseDraft a,PhotoCourseDraft b){
            for(int x:a.members)for(int y:b.members)rejected.add(pairKey(x,y));
            decisions.add(new String[]{a.name,b.name,"no",""});
            render(true);
        }
        List<int[]> suggestions(){
            ArrayList<String> names=new ArrayList<>();
            for(PhotoCourseDraft g:groups)names.add(g.name);
            List<int[]> out=ScheduleBlockReread.proposeNames(names);
            out.removeIf(p->rejected(groups.get(p[0]),groups.get(p[1])));
            return out;
        }
        void merge(PhotoCourseDraft a,PhotoCourseDraft b,String name){
            if(a==b||!groups.contains(a)||!groups.contains(b))return;
            decisions.add(new String[]{a.name,b.name,"yes",name});
            a.entries.addAll(b.entries);a.aliases.add(a.name);a.aliases.add(b.name);a.aliases.addAll(b.aliases);a.members.addAll(b.members);
            a.name=name;groups.remove(b);
            render(true);
        }
        void open(){
            render(false);
            LinearLayout header=col();header.setPadding(dp(18),dp(16),dp(18),dp(8));
            LinearLayout title=row();title.setGravity(Gravity.CENTER_VERTICAL);
            ImageView badge=new ImageView(ScheduleActivity.this);
            int badgeId=getResources().getIdentifier("ic_agenda_revisar","drawable",getPackageName());
            if(badgeId!=0)badge.setImageResource(badgeId);
            else badge.setImageDrawable(AgendaIconography.dialogIcon(ScheduleActivity.this,"events"));
            badge.setScaleType(ImageView.ScaleType.FIT_CENTER);
            badge.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            title.addView(badge,new LinearLayout.LayoutParams(dp(44),dp(44)));
            LinearLayout caption=col();
            TextView heading=txt("Verificación final de los cursos",19,INK,true);
            caption.addView(heading);caption.addView(reviewSummary);
            LinearLayout.LayoutParams captionWidth=new LinearLayout.LayoutParams(0,-2,1);
            captionWidth.setMarginStart(dp(10));title.addView(caption,captionWidth);
            header.addView(title);space(header,10);
            View divider=new View(ScheduleActivity.this);divider.setBackgroundColor(UiDesign.BORDER);
            header.addView(divider,new LinearLayout.LayoutParams(-1,dp(1)));
            dialog=scheduleDialog().setCustomTitle(header)
                .setView(scroll).setNegativeButton("Volver a la foto",(d,w)->show(5))
                .setPositiveButton("Confirmar todos",null).create();
            dialog.setOnShowListener(v->{
                Button confirm=dialog.getButton(AlertDialog.BUTTON_POSITIVE);
                Button back=dialog.getButton(AlertDialog.BUTTON_NEGATIVE);
                UiDesign.button(confirm,true);UiDesign.button(back,false);
                confirm.setTextSize(13);back.setTextSize(13);
                confirm.setPadding(dp(8),dp(6),dp(8),dp(6));back.setPadding(dp(8),dp(6),dp(8),dp(6));
                if(confirm.getParent()==back.getParent() && confirm.getParent() instanceof LinearLayout){
                    LinearLayout bar=(LinearLayout)confirm.getParent();
                    if(bar.getOrientation()==LinearLayout.HORIZONTAL){
                        for(int i=0;i<bar.getChildCount();i++){
                            View child=bar.getChildAt(i);
                            if(child==confirm||child==back){
                                LinearLayout.LayoutParams size=new LinearLayout.LayoutParams(0,-2,1);
                                size.setMarginStart(dp(4));size.setMarginEnd(dp(4));child.setLayoutParams(size);
                            }else if(child.getVisibility()!=View.VISIBLE){
                                child.setLayoutParams(new LinearLayout.LayoutParams(0,0));
                            }
                        }
                    }
                }
                confirm.setOnClickListener(button->finish());
            });
            dialog.show();
            panel.setFocusableInTouchMode(true);panel.requestFocus();
            if(dialog.getWindow()!=null)dialog.getWindow().setSoftInputMode(
                android.view.WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN);
        }
        void render(boolean keepPosition){
            int oldY=keepPosition?scroll.getScrollY():0;
            panel.removeAllViews();
            List<int[]> proposed=suggestions();
            reviewSummary.setText(groups.size()+(groups.size()==1?" curso":" cursos")+" · "+approved.size()+(approved.size()==1?" sesión seleccionada":" sesiones seleccionadas"));
            for(int i=0;i<groups.size();i++){
                PhotoCourseDraft g=groups.get(i);
                final int courseColor=g.entries.get(0).color;
                LinearLayout item=col();
                item.setBackground(UiDesign.tintedBackground(ScheduleActivity.this,courseColor,18,11));
                item.setPadding(dp(12),dp(10),dp(12),dp(9));
                EditText name=new EditText(ScheduleActivity.this);name.setText(g.name);name.setSingleLine(false);
                name.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
                name.setMaxLines(3);name.setHorizontallyScrolling(false);
                name.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_DONE);
                name.setTextColor(INK);name.setTextSize(15);UiDesign.text(name,true);
                name.setBackgroundColor(android.graphics.Color.TRANSPARENT);
                name.setPadding(0,0,0,0);name.setMinHeight(dp(25));
                name.setContentDescription("Nombre de "+g.name);
                LinearLayout titleRow=row();titleRow.setGravity(Gravity.CENTER_VERTICAL);
                ImageView mark=new ImageView(ScheduleActivity.this);
                CourseIconAppearance.bindDraft(mark,profileId,g.name,g.entries.get(0).courseIcon);
                mark.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
                titleRow.addView(mark,new LinearLayout.LayoutParams(dp(42),dp(42)));
                LinearLayout nameMeta=col();
                nameMeta.addView(name);
                LinearLayout.LayoutParams nameWidth=new LinearLayout.LayoutParams(0,-2,1);
                nameWidth.setMarginStart(dp(9));titleRow.addView(nameMeta,nameWidth);
                android.widget.ImageButton edit=new android.widget.ImageButton(ScheduleActivity.this);
                edit.setImageDrawable(new UiDesign.OutlineIcon("edit",UiDesign.accentInk(courseColor)));
                edit.setBackground(new android.graphics.drawable.RippleDrawable(
                    android.content.res.ColorStateList.valueOf(0x223b5ff1),
                    UiDesign.shape(ScheduleActivity.this,UiDesign.SURFACE,10,UiDesign.blend(UiDesign.BORDER,courseColor,0.34f)),null));
                edit.setPadding(dp(10),dp(10),dp(10),dp(10));edit.setScaleType(ImageView.ScaleType.FIT_CENTER);
                edit.setContentDescription("Editar nombre de "+g.name);
                edit.setOnClickListener(v->{
                    name.requestFocus();name.setSelection(name.length());
                    android.view.inputmethod.InputMethodManager ime=(android.view.inputmethod.InputMethodManager)getSystemService(android.content.Context.INPUT_METHOD_SERVICE);
                    if(ime!=null)name.post(()->ime.showSoftInput(name,android.view.inputmethod.InputMethodManager.SHOW_IMPLICIT));
                });
                LinearLayout.LayoutParams editSize=new LinearLayout.LayoutParams(dp(44),dp(44));editSize.setMarginStart(dp(6));
                titleRow.addView(edit,editSize);
                item.addView(titleRow);
                name.addTextChangedListener(new android.text.TextWatcher(){
                    public void beforeTextChanged(CharSequence v,int a,int b,int c){}
                    public void onTextChanged(CharSequence v,int a,int b,int c){g.name=v.toString().trim();CourseIconAppearance.bindDraft(mark,profileId,g.name,g.entries.get(0).courseIcon);}
                    public void afterTextChanged(android.text.Editable v){}
                });
                int selected=0;for(ScheduleEntry e:g.entries)if(approved.contains(e))selected++;
                nameMeta.addView(txt(g.entries.size()+(g.entries.size()==1?" sesión":" sesiones")+
                    (selected==g.entries.size()?"": " · "+selected+" seleccionadas"),12,MUTED,false));
                for(int[] p:proposed)if(p[0]==i){
                    PhotoCourseDraft other=groups.get(p[1]);
                    LinearLayout suggestion=col();
                    space(item,8);View rule=new View(ScheduleActivity.this);
                    rule.setBackgroundColor(UiDesign.blend(UiDesign.BORDER,courseColor,0.34f));
                    item.addView(rule,new LinearLayout.LayoutParams(-1,dp(1)));space(item,7);
                    suggestion.addView(txt("¿Es el mismo curso que "+other.name+"?",13,INK,true));
                    space(suggestion,6);
                    LinearLayout actions=new LinearLayout(ScheduleActivity.this);actions.setOrientation(LinearLayout.HORIZONTAL);
                    Button yes=btn("Sí",()->merge(g,other,
                        ScheduleCourseRecognition.preferred(g.name,other.name)),true);
                    yes.setContentDescription("Sí, es el mismo curso: "+g.name+" / "+other.name);
                    yes.setTextSize(14);yes.setSingleLine(true);yes.setCompoundDrawablesRelative(null,null,null,null);
                    yes.setPadding(dp(8),0,dp(8),0);yes.setGravity(android.view.Gravity.CENTER);
                    LinearLayout.LayoutParams yesSize=new LinearLayout.LayoutParams(0,dp(48),1);yesSize.setMarginEnd(dp(4));actions.addView(yes,yesSize);
                    Button no=btn("No",()->reject(g,other),false);
                    no.setContentDescription("No, son cursos distintos: "+g.name+" / "+other.name);
                    no.setTextSize(14);no.setSingleLine(true);no.setCompoundDrawablesRelative(null,null,null,null);
                    no.setPadding(dp(8),0,dp(8),0);no.setGravity(android.view.Gravity.CENTER);
                    no.setBackground(new android.graphics.drawable.RippleDrawable(
                        android.content.res.ColorStateList.valueOf(0x183b5ff1),
                        UiDesign.shape(ScheduleActivity.this,UiDesign.SURFACE,14,UiDesign.BORDER),null));
                    LinearLayout.LayoutParams noSize=new LinearLayout.LayoutParams(0,dp(48),1);noSize.setMarginStart(dp(4));actions.addView(no,noSize);
                    suggestion.addView(actions);
                    item.addView(suggestion);space(item,6);
                }
                if(groups.size()>1){
                    LinearLayout selector=col();selector.setVisibility(View.GONE);
                    ArrayList<PhotoCourseDraft> options=new ArrayList<>();
                    ArrayList<String> labels=new ArrayList<>();labels.add("Elegir curso de la lista");
                    for(PhotoCourseDraft other:groups)if(other!=g){options.add(other);labels.add(other.name);}
                    Spinner picker=new Spinner(ScheduleActivity.this,Spinner.MODE_DROPDOWN);
                    picker.setContentDescription("Elegir otro curso para "+g.name);
                    ArrayAdapter<String> adapter=new ArrayAdapter<>(ScheduleActivity.this,android.R.layout.simple_spinner_item,labels);
                    adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);picker.setAdapter(adapter);
                    TextView link=txt("Vincular con otro curso",12,BLUE,true);
                    link.setMinHeight(dp(36));link.setGravity(android.view.Gravity.CENTER_VERTICAL);
                    link.setClickable(true);
                    int linkId=getResources().getIdentifier("ic_agenda_enlace","drawable",getPackageName());
                    android.graphics.drawable.Drawable linkIcon=linkId==0?new UiDesign.OutlineIcon("link",BLUE):getDrawable(linkId);
                    if(linkIcon!=null){
                        linkIcon.setBounds(0,0,dp(18),dp(18));
                        link.setCompoundDrawablesRelative(linkIcon,null,null,null);link.setCompoundDrawablePadding(dp(6));
                    }
                    link.setOnClickListener(v->{
                        if(selector.getVisibility()==View.VISIBLE){selector.setVisibility(View.GONE);return;}
                        labels.clear();labels.add("Elegir curso de la lista");options.clear();
                        for(PhotoCourseDraft other:groups)if(other!=g){options.add(other);labels.add(other.name);}
                        adapter.notifyDataSetChanged();picker.setSelection(0);
                        selector.setVisibility(View.VISIBLE);
                    });
                    link.setContentDescription("Vincular con otro curso: "+g.name);
                    item.addView(link);
                    selector.addView(picker,new LinearLayout.LayoutParams(-1,-2));
                    selector.addView(btn("Confirmar vínculo",()->{
                        int chosenIndex=picker.getSelectedItemPosition()-1;
                        if(chosenIndex<0||chosenIndex>=options.size()){toast("Elige un curso primero.");return;}
                        PhotoCourseDraft other=options.get(chosenIndex);
                        merge(g,other,other.name);
                    },true));
                    selector.addView(btn("Cancelar vínculo",()->selector.setVisibility(View.GONE),false));
                    item.addView(selector);
                }
                panel.addView(item);space(panel,9);
            }
            for(String alert:ScheduleCourseSemanticGuard.audit(approved))panel.addView(txt(alert,12,MUTED,false));
            if(keepPosition)scroll.post(()->scroll.scrollTo(0,oldY));
        }
        void finish(){
            if(!suggestions().isEmpty()){toast("Responde Sí o No a las coincidencias pendientes.");render(true);return;}
            for(int i=0;i<groups.size();i++){
                PhotoCourseDraft g=groups.get(i);
                if(g.name.length()<2||g.name.length()>120){toast("Revisa los nombres de curso.");return;}
                for(int j=0;j<i;j++)if(ScheduleCourseColors.same(g.name,groups.get(j).name)){
                    toast("Hay nombres iguales. Vincula los cursos explícitamente o corrígelos.");return;
                }
            }
            // No academic record changes until explicit global confirmation.
            for(PhotoCourseDraft g:groups)for(ScheduleEntry e:g.entries)e.course=g.name;
            for(String[] d:decisions){
                PhotoCourseDraft together=null;
                for(PhotoCourseDraft g:groups)if(g.aliases.contains(d[0])&&g.aliases.contains(d[1])){together=g;break;}
                if(together!=null&&d[2].equals("yes"))rememberAfterSave(d[0],d[1],true,together.name);
                else if(together==null&&d[2].equals("no"))rememberAfterSave(d[0],d[1],false,"");
            }
            ScheduleCourseColors.align(all,ScheduleDatabase.get(ScheduleActivity.this).all(profileId));
            dialog.dismiss();proceed.run();
        }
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

# Course-name decisions now occur in one inline review window. Keep the
# existing duplicate block, conflict, anomaly and schedule-name checks,
# but run them AFTER the user's global review rather than pair popups.
p=root/"ScheduleActivity.java"; s=p.read_text()
a='''            confirmPhotoPairs(approved,new HashSet<Integer>(),
                new HashSet<String>(),()->{'''
assert s.count(a)==1
s=s.replace(a,'''            confirmPhotoGroupSummary(approved,()->{''')
a='''                    confirmPhotoWarnings(approved,()->
                        confirmPhotoGroupSummary(approved,()->
                            showSchedulePreview(approved)));'''
assert s.count(a)==1
s=s.replace(a,'''                    confirmPhotoWarnings(approved,()->showSchedulePreview(approved));''')
# Explicit cancellation prevents stale callbacks even if OCR completed in
# the same frame as the user's tap.
a="    private AlertDialog individualProgress;"
assert s.count(a)==1
s=s.replace(a,a+"\n    private volatile boolean photoReadCancelled;")
a="recognizing=true;startIndividualProgress();"
assert s.count(a)==1
s=s.replace(a,"recognizing=true;photoReadCancelled=false;startIndividualProgress();")
a='''            .setNegativeButton("Cancelar lectura",(d,w)->{io.shutdownNow();finish();})'''
assert s.count(a)==1
s=s.replace(a,'''            .setNegativeButton("Cancelar lectura",(d,w)->{
                photoReadCancelled=true;recognizing=false;io.shutdownNow();closeIndividualProgress();finish();
            })''')
begin=s.index("    private void recognize(Uri uri)");end=s.index("    private void startIndividualProgress()",begin)
chunk=s[begin:end]
chunk=chunk.replace("if(!recognizing||isFinishing()","if(photoReadCancelled||!recognizing||isFinishing()")
chunk=chunk.replace("if(isFinishing()||isDestroyed())","if(photoReadCancelled||isFinishing()||isDestroyed())")
chunk=chunk.replace("if(!isFinishing()&&!isDestroyed())","if(!photoReadCancelled&&!isFinishing()&&!isDestroyed())")
s=s[:begin]+chunk+s[end:]
p.write_text(s)
