from pathlib import Path
root=Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
p=root/"CalendarStudyPanel.java"
s=p.read_text()
def sub(s,a,b):
    assert s.count(a)==1, a
    return s.replace(a,b,1)
s=sub(s,'        options.addView(manual);','''        options.addView(manual);
        a.gap(options,10);
        android.widget.Button voice=action(a,"Dictar horario","voice_microphone",()->{});
        options.addView(voice);''')
s=sub(s,'Primero importa la imagen o registra tus cursos. ','Primero importa la imagen, registra tus cursos o dicta una clase. ')
s=sub(s,'        manual.setOnClickListener(v->{picker.dismiss();startManual(a);});','''        manual.setOnClickListener(v->{picker.dismiss();startManual(a,false);});
        voice.setOnClickListener(v->{picker.dismiss();startManual(a,true);});''')
s=sub(s,'private static void startManual(MainActivity a){','private static void startManual(MainActivity a,boolean voice){')
s=sub(s,'        intent.putExtra("new_manual",true);','''        intent.putExtra("new_manual",true);
        intent.putExtra("new_schedule_voice",voice);''')
p.write_text(s)
p=root/"ScheduleActivity.java"
s=p.read_text()
s=sub(s,'    private boolean photoFirst=false,photoSaving=false,manualMode=false;',
'''    private boolean photoFirst=false,photoSaving=false,manualMode=false;
    private boolean scheduleVoiceMode, fullDraftDay;
    private ScrollView scheduleScroll;''')
s=sub(s,'        manualMode=getIntent().getBooleanExtra("new_manual",false);',
'''        manualMode=getIntent().getBooleanExtra("new_manual",false);
        scheduleVoiceMode=getIntent().getBooleanExtra("new_schedule_voice",false);
        if(state!=null && state.getBoolean("schedule_draft")){
            manualMode=true;
            scheduleVoiceMode=state.getBoolean("schedule_voice");
            fullDraftDay=state.getBoolean("schedule_full_day");
        }''')
s=sub(s,'            show(5); // Courses are edited IN MEMORY; name comes only after review.',
'''            if(state!=null)restoreWeeklyDraft(state);
            show(5); // Courses are edited IN MEMORY; name comes only after review.
            if(scheduleVoiceMode&&state==null)root.post(this::captureScheduleClass);''')
s=sub(s,'        actions.addView(photo);space(actions,10);actions.addView(manual);',
'''        Button voice=btn("Dictar horario",()->{},false);
        ApprovedPng.button(voice,"voice_microphone",24);
        actions.addView(photo);space(actions,10);actions.addView(manual);
        space(actions,10);actions.addView(voice);''')
s=sub(s,'        picker.setOnCancelListener(d->finish());',
'''        voice.setOnClickListener(v->{
            picker.dismiss();photoFirst=true;manualMode=true;scheduleVoiceMode=true;profileId="";
            detected=new ScheduleParser.Result();chosen.clear();show(5);
            root.post(this::captureScheduleClass);
        });
        picker.setOnCancelListener(d->finish());''')
s=sub(s,'    @Override protected void onDestroy(){\n        io.shutdownNow();',
'''    @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] grants){
        super.onRequestPermissionsResult(request,permissions,grants);
        VoiceQuickTask.permissionResult(this,request,permissions,grants);
    }
    @Override protected void onDestroy(){
        VoiceQuickTask.closeFor(this);
        io.shutdownNow();''')
s=sub(s,'ScrollView scroll=new ScrollView(this);scroll.setFillViewport(false);',
'''ScrollView scroll=new ScrollView(this);scheduleScroll=scroll;scroll.setFillViewport(false);''')
s=sub(s,'else if(screen==5)review();','else if(screen==5){if(manualMode)reviewWeeklyDraft();else review();}')
s=sub(s,'        manualMode=false;photoSaving=false;',
'''        if(manualMode){displayGrid=true;displayList=false;}
        manualMode=false;scheduleVoiceMode=false;photoSaving=false;
        if(!profileId.isEmpty()){
            Intent route=getIntent();route.removeExtra("new_manual");route.removeExtra("new_schedule_voice");
            route.removeExtra("new_from_photo");route.putExtra("profile_id",profileId);
        }''')
s=sub(s,'''    private void editor(ScheduleEntry previous,Runnable onDone){
        boolean importing=previous!=null&&previous.id==0;
        ScheduleEntry current=importing?previous:previous==null?new ScheduleEntry():previous.copy();''',
'''    private void editor(ScheduleEntry previous,Runnable onDone){
        editor(previous,onDone,null);
    }
    private void editor(ScheduleEntry previous,Runnable onDone,ScheduleEntry seed){
        boolean importing=previous!=null&&previous.id==0;
        ScheduleEntry current=seed!=null?seed.copy():importing?previous:previous==null?new ScheduleEntry():previous.copy();''')
s=sub(s,'''            .setNegativeButton("Volver a revisar",(d,w)->confirmPhotoGroupSummary(approved,
                ()->showSchedulePreview(approved)))''',
'''            .setNegativeButton("Volver a revisar",(d,w)->{
                if(!manualMode)confirmPhotoGroupSummary(approved,()->showSchedulePreview(approved));
            })''')
s=sub(s,'''    private void appendWeeklyGrid(LinearLayout container,List<ScheduleEntry> entries,boolean preview){
        LinearLayout header=row();''',
'''    private void appendWeeklyGrid(LinearLayout container,List<ScheduleEntry> entries,boolean preview){
        appendWeeklyGrid(container,entries,preview,false);
    }
    private void appendWeeklyGrid(LinearLayout container,List<ScheduleEntry> entries,boolean preview,boolean draftEditable){
        LinearLayout header=row();''')
s=sub(s,'        CalendarUpdate selection=new CalendarUpdate(detail,preview);',
'''        CalendarUpdate selection=new CalendarUpdate(detail,preview,draftEditable);''')
s=sub(s,'        if(low==24){low=8;high=17;}',
'''        if(low==24){low=8;high=17;}
        if(draftEditable){
            low=fullDraftDay?0:Math.min(low,7);high=fullDraftDay?24:Math.max(high,21);
        }''')
s=sub(s,'            canvas.setBackgroundColor(d==today&&!preview?0xfff4f7ff:0xffffffff);',
'''            canvas.setBackgroundColor(d==today&&!preview?0xfff4f7ff:0xffffffff);
            if(draftEditable){
                final int dayNumber=d;
                final int[] tapped={first*60};
                canvas.setContentDescription("Agregar clase el "+ScheduleEntry.dayName(d));
                canvas.setFocusable(true);
                canvas.setOnTouchListener((v,event)->{
                    if(event.getActionMasked()==android.view.MotionEvent.ACTION_DOWN)
                        tapped[0]=ScheduleVoiceDraft.gridStart(first,hour,event.getY());
                    return false;
                });
                canvas.setOnClickListener(v->{
                    int start=tapped[0];
                    quickScheduleDraft(null,"",dayNumber,start,Math.min(1440,start+60));
                });
            }''')
s=sub(s,'                    tile.setFocusable(true);tile.setOnClickListener(v->selection.select(tile,item));',
'''                    tile.setFocusable(true);tile.setOnClickListener(v->{
                        if(draftEditable)quickScheduleDraft(item,item.course,item.day,item.start,item.end);
                        else selection.select(tile,item);
                    });''')
s=sub(s,'''                    FrameLayout.LayoutParams shape=new FrameLayout.LayoutParams(1,Math.max(1,bottom-top-dp(1)));
                    shape.topMargin=top;canvas.addView(tile,shape);
                    canvas.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
                        if(r-l==or-ol)return;
                        int a=slot*(r-l)/lanes,bound=(slot+1)*(r-l)/lanes;
                        FrameLayout.LayoutParams pos=(FrameLayout.LayoutParams)tile.getLayoutParams();
                        pos.leftMargin=a+dp(1);pos.width=Math.max(1,bound-a-dp(2));tile.setLayoutParams(pos);
                    });''',
'''                    FrameLayout block=new FrameLayout(this);
                    block.addView(tile,new FrameLayout.LayoutParams(-1,-1));
                    FrameLayout.LayoutParams shape=new FrameLayout.LayoutParams(1,Math.max(1,bottom-top-dp(1)));
                    shape.topMargin=top;canvas.addView(block,shape);
                    if(draftEditable&&bottom-top>=dp(40)&&lanes==1){
                        resizeClassHandle(block,item,first,last,hour,true);
                        resizeClassHandle(block,item,first,last,hour,false);
                    }
                    canvas.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
                        if(r-l==or-ol)return;
                        int a=slot*(r-l)/lanes,bound=(slot+1)*(r-l)/lanes;
                        FrameLayout.LayoutParams pos=(FrameLayout.LayoutParams)block.getLayoutParams();
                        pos.leftMargin=a+dp(1);pos.width=Math.max(1,bound-a-dp(2));block.setLayoutParams(pos);
                    });''')
s=sub(s,'''        final LinearLayout detail;final boolean preview;View prior;ScheduleEntry priorEntry;
        CalendarUpdate(LinearLayout view,boolean readOnly){detail=view;preview=readOnly;}''',
'''        final LinearLayout detail;final boolean preview,draftEditable;View prior;ScheduleEntry priorEntry;
        CalendarUpdate(LinearLayout view,boolean readOnly,boolean editable){detail=view;preview=readOnly;draftEditable=editable;}''')
s=sub(s,'''            if(!preview){Button edit=btn("Editar",()->editor(item,null),false);''',
'''            if(draftEditable||!preview){Button edit=btn("Editar",()->{
                    if(draftEditable)quickScheduleDraft(item,item.course,item.day,item.start,item.end);
                    else editor(item,null);
                },false);''')
s=sub(s,'    private void toast(String message){',r'''    private void reviewWeeklyDraft(){
        if(detected==null){detected=new ScheduleParser.Result();chosen.clear();}
        LinearLayout options=card();
        head(options,scheduleVoiceMode?"Horario por voz":"Agregar cursos manualmente",
            "Toca un espacio para añadir una clase. Puedes ajustar el horario antes de guardarlo.");
        if(scheduleVoiceMode){
            Button speak=btn("Dictar otra clase",this::captureScheduleClass,true);
            ApprovedPng.button(speak,"voice_microphone",24);
            options.addView(speak);
        }
        options.addView(btn("Elegir día y hora",()->quickScheduleDraft(null,"",0,-1,-1),false));
        options.addView(btn(fullDraftDay?"Mostrar horario habitual":"Mostrar las 24 horas",()->{
            fullDraftDay=!fullDraftDay;show(5);
        },false));
        Button continuation=btn("Revisar y guardar horario",()->{
            if(detected.candidates.isEmpty()){toast("Añade al menos una clase.");return;}
            ArrayList<ScheduleEntry> approved=new ArrayList<>();
            for(ScheduleEntry entry:detected.candidates)approved.add(entry.copy());
            // Existing photo workflow remains authoritative for common validation.
            List<String> overlaps=ScheduleConflict.describe(approved,java.util.Collections.emptyList());
            if(overlaps.isEmpty())showSchedulePreview(approved);
            else scheduleDialog().setTitle("Las clases se superponen")
                .setMessage(android.text.TextUtils.join("\n",overlaps.subList(0,Math.min(6,overlaps.size()))))
                .setNegativeButton("Revisar",null)
                .setPositiveButton("Continuar igualmente",(d,w)->showSchedulePreview(approved)).show();
        },true);
        ApprovedPng.button(continuation,"save",24);
        options.addView(continuation);
        LinearLayout surface=card();
        appendWeeklyGrid(surface,detected.candidates,true,true);
    }
    private void redrawWeeklyDraft(){
        int scroll=scheduleScroll==null?0:scheduleScroll.getScrollY();
        show(5);
        ScrollView target=scheduleScroll;
        if(target!=null)target.post(()->target.scrollTo(0,scroll));
    }
    private void captureScheduleClass(){
        if(isFinishing()||isDestroyed()||!manualMode)return;
        VoiceQuickTask.captureText(this,"Dictar horario",
            "Di una clase: curso, día y hora de inicio y fin. El aula es opcional.",
            heard->{
                if(isFinishing()||isDestroyed()||!manualMode)return;
                ScheduleVoiceDraft.Fields parsed=ScheduleVoiceDraft.parse(heard);
                quickScheduleDraft(null,parsed.course,parsed.day,parsed.start,parsed.end,parsed.room,heard);
            });
    }
    private void quickScheduleDraft(ScheduleEntry previous,String name,int day,int start,int end){
        quickScheduleDraft(previous,name,day,start,end,previous==null?"":previous.room,"");
    }
    private void quickScheduleDraft(ScheduleEntry previous,String name,int day,int start,int end,String place,String transcribed){
        final ScheduleEntry seed=previous==null?new ScheduleEntry():previous.copy();
        seed.scheduleId=profileId;
        final int[] dates={day,start,end};
        LinearLayout content=col();content.setPadding(dp(18),dp(6),dp(18),dp(10));
        if(!transcribed.isEmpty()){
            TextView heard=txt("Lo que dijiste: "+transcribed,12,MUTED,false);
            heard.setMaxLines(5);content.addView(heard);space(content,8);
        }
        LinearLayout nameRow=row();nameRow.setGravity(Gravity.CENTER_VERTICAL);
        ImageButton icon=new ImageButton(this);
        icon.setPadding(dp(8),dp(8),dp(8),dp(8));icon.setBackgroundColor(android.graphics.Color.TRANSPARENT);
        icon.setContentDescription("Cambiar icono del curso");
        icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
        nameRow.addView(icon,new LinearLayout.LayoutParams(dp(48),dp(48)));
        LinearLayout titleBox=col();
        LinearLayout.LayoutParams titleLayout=new LinearLayout.LayoutParams(0,-2,1);
        titleLayout.setMarginStart(dp(9));nameRow.addView(titleBox,titleLayout);
        EditText course=field("Nombre del curso",name,titleBox,false);
        content.addView(nameRow);
        final boolean[] iconChanged={false};
        java.util.function.Supplier<String> currentIcon=()->{
            if(iconChanged[0]||!seed.courseIcon.isEmpty())return seed.courseIcon;
            String courseName=course.getText().toString().trim();
            if(!courseName.isEmpty())for(ScheduleEntry item:detected.candidates)
                if(ScheduleCourseColors.same(item.course,courseName)&&!item.courseIcon.isEmpty())return item.courseIcon;
            return "";
        };
        Runnable updateIcon=()->CourseIconAppearance.bindDraft(icon,profileId,
            course.getText().toString().trim(),currentIcon.get());
        icon.setOnClickListener(v->CourseIconAppearance.choose(this,profileId,
            course.getText().toString().trim(),currentIcon.get(),key->{
                seed.courseIcon=key;iconChanged[0]=true;updateIcon.run();
            }));
        course.addTextChangedListener(new android.text.TextWatcher(){
            public void beforeTextChanged(CharSequence s,int st,int count,int after){}
            public void onTextChanged(CharSequence s,int st,int before,int count){updateIcon.run();}
            public void afterTextChanged(android.text.Editable e){}
        });
        updateIcon.run();
        Button weekday=btn("",()->{},false);
        Button begin=btn("",()->{},false),finish=btn("",()->{},false);
        Runnable labels=()->{
            weekday.setText(dates[0]>0?ScheduleEntry.dayName(dates[0]):"Elegir día");
            begin.setText(dates[1]>=0?"Desde "+ScheduleEntry.clock(dates[1]):"Elegir inicio");
            finish.setText(dates[2]>=0?"Hasta "+ScheduleEntry.clock(dates[2]):"Elegir fin");
        };
        weekday.setOnClickListener(v->scheduleDialog().setTitle("Día de clase")
            .setItems(new String[]{"Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"},
                (d,w)->{dates[0]=w+1;labels.run();}).show());
        begin.setOnClickListener(v->chooseDraftTime(dates,1,labels));
        finish.setOnClickListener(v->chooseDraftTime(dates,2,labels));
        content.addView(weekday);
        LinearLayout times=row();
        for(Button button:new Button[]{begin,finish})times.addView(button,new LinearLayout.LayoutParams(0,-2,1));
        content.addView(times);space(content,8);
        EditText room=field("Lugar o aula (opcional)",place,content,false);
        labels.run();
        final AlertDialog[] editorSheet={null};
        if(previous!=null){
            Button remove=btn("Quitar del borrador",()->scheduleDialog()
                .setTitle("Quitar esta clase del borrador")
                .setMessage("El horario guardado no cambiará.")
                .setNegativeButton("Cancelar",null).setPositiveButton("Quitar",(dialog,which)->{
                    int index=detected.candidates.indexOf(previous);
                    if(index>=0){detected.candidates.remove(index);if(index<chosen.size())chosen.remove(index);}
                    if(editorSheet[0]!=null)editorSheet[0].dismiss();redrawWeeklyDraft();
                }).show(),false);
            ApprovedPng.button(remove,"trash",22);content.addView(remove);
        }
        ScrollView scroll=new WindowLayout.DialogScroll(this);scroll.addView(content);
        AlertDialog sheet=scheduleDialog().setTitle(previous==null?"Agregar clase":"Editar clase")
            .setView(scroll).setNegativeButton("Cancelar",null)
            .setNeutralButton("Más detalles",null)
            .setPositiveButton(previous==null?"Añadir clase":"Aplicar",null).create();
        editorSheet[0]=sheet;
        Runnable read=()->{
            seed.course=course.getText().toString().trim();seed.room=room.getText().toString().trim();
            seed.day=dates[0];seed.start=dates[1];seed.end=dates[2];seed.courseIcon=currentIcon.get();
            Integer same=ScheduleCourseColors.existingColor(seed.course,detected.candidates);
            if(previous==null)
                seed.color=same==null?ScheduleCourseColors.deterministic(seed.course):same;
        };
        sheet.setOnShowListener(d->{
            WindowLayout.boundDialog(this,sheet);
            sheet.getButton(AlertDialog.BUTTON_NEUTRAL).setOnClickListener(v->{
                read.run();
                if(!ScheduleDayClock.validInterval(seed.start,seed.end)||seed.day<1||seed.day>7){
                    toast("Elige el día y un intervalo válido antes de abrir más detalles.");return;
                }
                sheet.dismiss();
                editor(previous==null?new ScheduleEntry():previous,this::redrawWeeklyDraft,seed);
            });
            sheet.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{
                read.run();
                if(seed.course.isEmpty()){course.setError("Escribe el curso.");return;}
                if(!ScheduleEntry.valid(seed)){toast("Revisa el día, el inicio, el fin y los datos de la clase.");return;}
                int replace=previous==null?-1:detected.candidates.indexOf(previous);
                for(ScheduleEntry entry:detected.candidates){
                    if(entry!=previous&&entry.day==seed.day&&entry.start==seed.start&&entry.end==seed.end
                        &&ScheduleCourseColors.same(entry.course,seed.course)){
                        toast("Este curso ya ocupa ese bloque.");return;
                    }
                }
                if(replace>=0)detected.candidates.set(replace,seed);
                else{detected.candidates.add(seed);chosen.add(true);}
                // One draft icon per course, including its other days.
                if(iconChanged[0]||!seed.courseIcon.isEmpty())for(ScheduleEntry entry:detected.candidates)
                    if(ScheduleCourseColors.same(entry.course,seed.course))entry.courseIcon=seed.courseIcon;
                sheet.dismiss();redrawWeeklyDraft();
            });
        });
        sheet.show();
    }
    private void chooseDraftTime(int[] dates,int index,Runnable changed){
        int value=dates[index]>=0?Math.min(1439,dates[index]):index==1?480:540;
        ModernPickers.showTime(this,java.time.LocalTime.of(value/60,value%60),time->{
            int minute=time.getHour()*60+time.getMinute();
            dates[index]=index==2&&minute==0?1440:minute;changed.run();
        });
    }
    private void resizeClassHandle(FrameLayout block,ScheduleEntry item,int first,int last,int hour,boolean beginning){
        FrameLayout grip=new FrameLayout(this);
        grip.setContentDescription(beginning?"Ajustar hora de inicio":"Ajustar hora de fin");
        grip.setFocusable(true);grip.setClickable(true);
        View stripe=new View(this);stripe.setBackground(bg(BLUE,3));
        grip.addView(stripe,new FrameLayout.LayoutParams(dp(16),dp(3),Gravity.CENTER));
        block.addView(grip,new FrameLayout.LayoutParams(-1,dp(16),beginning?Gravity.TOP:Gravity.BOTTOM));
        grip.setOnClickListener(v->quickScheduleDraft(item,item.course,item.day,item.start,item.end));
        final float[] origin={0};final int[] old={0,0};final boolean[] moved={false};
        final android.widget.PopupWindow[] popup={null};final TextView[] label={null};
        grip.setOnTouchListener((v,e)->{
            int action=e.getActionMasked();
            if(action==android.view.MotionEvent.ACTION_DOWN){
                origin[0]=e.getRawY();moved[0]=false;old[0]=item.start;old[1]=item.end;
                v.getParent().requestDisallowInterceptTouchEvent(true);return true;
            }
            if(action==android.view.MotionEvent.ACTION_MOVE){
                float delta=e.getRawY()-origin[0];
                if(!moved[0]&&Math.abs(delta)<dp(4))return true;
                moved[0]=true;
                int[] adjusted=ScheduleVoiceDraft.resize(old[0],old[1],beginning,first,last,hour,delta);
                item.start=adjusted[0];item.end=adjusted[1];
                // Raw coordinates remain stable as the preview block changes size.
                FrameLayout.LayoutParams shape=(FrameLayout.LayoutParams)block.getLayoutParams();
                int top=(item.start-first*60)*hour/60;
                int bottom=(item.end-first*60)*hour/60;
                shape.topMargin=top;shape.height=Math.max(1,bottom-top-dp(1));
                block.setLayoutParams(shape);
                String times=ScheduleEntry.clock(item.start)+" – "+ScheduleEntry.clock(item.end);
                if(popup[0]==null){
                    label[0]=txt(times,15,0xffffffff,true);label[0].setBackground(bg(BLUE,12));
                    label[0].setPadding(dp(13),dp(8),dp(13),dp(8));
                    popup[0]=new android.widget.PopupWindow(label[0],-2,-2,false);
                    popup[0].setTouchable(false);popup[0].setClippingEnabled(true);
                    popup[0].showAtLocation(root,Gravity.TOP|Gravity.CENTER_HORIZONTAL,0,dp(92));
                }else label[0].setText(times);
                return true;
            }
            if(action==android.view.MotionEvent.ACTION_UP||action==android.view.MotionEvent.ACTION_CANCEL){
                v.getParent().requestDisallowInterceptTouchEvent(false);
                if(popup[0]!=null){popup[0].dismiss();popup[0]=null;}
                if(action==android.view.MotionEvent.ACTION_CANCEL){item.start=old[0];item.end=old[1];if(moved[0])redrawWeeklyDraft();return true;}
                if(moved[0]){
                    for(ScheduleEntry other:detected.candidates){
                        if(other!=item&&other.day==item.day&&other.start==item.start&&other.end==item.end
                            &&ScheduleCourseColors.same(other.course,item.course)){
                            item.start=old[0];item.end=old[1];toast("Este curso ya ocupa ese bloque.");break;
                        }
                    }
                    redrawWeeklyDraft();
                }else v.performClick();
                return true;
            }
            return true;
        });
    }
    @Override protected void onSaveInstanceState(Bundle state){
        super.onSaveInstanceState(state);
        if(!manualMode||detected==null)return;
        state.putBoolean("schedule_draft",true);state.putBoolean("schedule_voice",scheduleVoiceMode);
        state.putBoolean("schedule_full_day",fullDraftDay);
        ArrayList<Bundle> rows=new ArrayList<>();
        for(ScheduleEntry item:detected.candidates){
            Bundle data=new Bundle();data.putString("c",item.course);data.putString("i",item.courseIcon);
            data.putString("r",item.room);data.putString("t",item.teacher);data.putString("n",item.notes);
            data.putIntArray("v",new int[]{item.day,item.start,item.end,item.color,item.reminder,item.enabled?1:0});
            rows.add(data);
        }
        state.putParcelableArrayList("schedule_classes",rows);
    }
    private void restoreWeeklyDraft(Bundle state){
        ArrayList<Bundle> rows=state.getParcelableArrayList("schedule_classes");
        if(rows==null)return;
        for(Bundle data:rows){
            if(data==null)continue;
            int[] v=data.getIntArray("v");if(v==null||v.length!=6)continue;
            ScheduleEntry item=new ScheduleEntry();
            item.course=data.getString("c","");item.courseIcon=data.getString("i","");
            item.room=data.getString("r","");item.teacher=data.getString("t","");item.notes=data.getString("n","");
            item.day=v[0];item.start=v[1];item.end=v[2];item.color=v[3];item.reminder=v[4];item.enabled=v[5]!=0;
            if(ScheduleEntry.valid(item)){detected.candidates.add(item);chosen.add(true);}
        }
    }
    private void toast(String message){''')
p.write_text(s)
(root/"ScheduleVoiceDraft.java").write_text(r'''package pe.agendaclara.app;

import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Conservative offline draft only: ambiguity is represented by a missing field. */
final class ScheduleVoiceDraft {
    static final class Fields {
        final String course,room;final int day,start,end;
        Fields(String c,String r,int d,int from,int to){course=c;room=r;day=d;start=from;end=to;}
    }
    private static final String DAYS="lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bados?|domingos?";
    private static final String H="(?:\\d{1,2}(?::[0-5]\\d)?|veinte|diecinueve|dieciocho|diecisiete|diecis[eé]is|quince|catorce|trece|doce|once|diez|nueve|ocho|siete|seis|cinco|cuatro|tres|dos|una|uno|medianoche|mediod[ií]a)";
    private static final String A="(?:a\\.?\\s*m\\.?|p\\.?\\s*m\\.?|de la ma[nñ]ana|de la tarde|de la noche|de la madrugada)";
    private static final String CLOCK=H+"(?:\\s+y\\s+(?:media|cuarto))?(?:\\s*"+A+")?";
    private static final Pattern DAY=Pattern.compile("(?iu)\\b(?:"+DAYS+")\\b");
    private static final Pattern RANGE=Pattern.compile("(?iu)\\b(?:de(?:sde)?\\s+)(?:las?\\s+)?("+CLOCK+")\\s+(?:a|hasta)\\s+(?:las?\\s+)?("+CLOCK+")(?![\\p{L}\\d])");
    private static final Pattern PLACE=Pattern.compile("(?iu)(?:[,.;]\\s*|\\s+(?:en\\s+(?:el\\s+)?)?)(?:(?:aula|sal[oó]n|laboratorio|pabell[oó]n)\\s+)([\\p{L}\\d][\\p{L}\\d ._-]{0,55})$");
    private static final Pattern PART=Pattern.compile("(?iu)^("+H+")(?:\\s+y\\s+(media|cuarto))?(?:\\s*("+A+"))?$");
    private static String fold(String s){
        return Normalizer.normalize(s,Normalizer.Form.NFD).replaceAll("\\p{M}+","").toLowerCase(Locale.ROOT);
    }
    static Fields parse(String spoken){
        String s=spoken==null?"":spoken.trim();
        Matcher dayMatch=DAY.matcher(s);
        String course="";int day=0,start=-1,end=-1,after=0;
        if(dayMatch.find()){
            String dayName=fold(dayMatch.group()).replaceFirst("(?<=o)s$","");
            String[] names={"lunes","martes","miercoles","jueves","viernes","sabado","domingo"};
            for(int i=0;i<names.length;i++)if(names[i].equals(dayName))day=i+1;
            course=s.substring(0,dayMatch.start()).trim().replaceFirst(
                "(?iu)^(?:(?:tengo|llevo|agrega|a[nñ]ade|anota)\\s+)?(?:(?:una\\s+)?clase\\s+de\\s+|curso\\s+de\\s+)?","");
            course=course.replaceFirst("(?iu)\\s+(?:los|el|para el|cada)\\s*$","").replaceFirst("[\\s,;:.]+$","").trim();
            after=dayMatch.end();
            if(dayMatch.find())return new Fields(course,"",0,-1,-1);
        }else{
            Matcher sample=RANGE.matcher(s);
            if(sample.find())course=s.substring(0,sample.start()).trim().replaceFirst("(?iu)^(?:tengo|llevo|agrega|a[nñ]ade|anota)\\s+","");
            else if(!s.matches(".*[0-9].*"))course=s.replaceFirst("(?iu)^(?:tengo|llevo|agrega|a[nñ]ade|anota)\\s+","");
        }
        if(course.length()>120||course.matches("(?iu).*(?:\\by (?:tengo|llevo|agrega|a[nñ]ade)\\b|\\bpero\\b).*"))course="";
        String suffix=s.substring(after);
        Matcher time=RANGE.matcher(suffix);
        if(time.find()){
            String leading=suffix.substring(0,time.start()).trim();
            String tail=suffix.substring(time.end()).trim();
            boolean conditional=fold(suffix).matches("(?s).*\\b(?:o|aproximadamente|quizas|tal vez|si|mejor|perdon)\\b.*");
            if(!conditional&&((day==0)||leading.matches("[,;.: ]*"))
                &&(tail.matches("[,.;! ]*")||PLACE.matcher(" "+tail.replaceAll("[.! ]+$","")).find())){
                String first=time.group(1),second=time.group(2);
                if(!time.find()){
                    int[] a=clock(first),b=clock(second);
                    if(a[1]==0&&b[1]>0&&a[0]>0&&a[0]<=12&&a[3]==0)a[1]=b[1];
                    start=minutes(a);end=minutes(b);
                    if(start>=0&&end>=0&&(end<=start||end-start>720)){start=-1;end=-1;}
                }
            }
        }
        String room="";
        Matcher loc=PLACE.matcher(s.replaceFirst("[.! ]+$",""));
        if(loc.find())room=loc.group(1).trim();
        return new Fields(course,room,day,start,end);
    }
    // hour, explicit or inherited period, minutes, explicit 24-hour indicator
    private static int[] clock(String text){
        Matcher m=PART.matcher(text.trim());
        if(!m.matches())return new int[]{-1,0,0,0};
        String raw=fold(m.group(1));
        if(raw.equals("mediodia"))return new int[]{12,0,0,1};
        if(raw.equals("medianoche"))return new int[]{0,0,0,1};
        int h=-1,min=0,explicit=0;
        if(raw.matches("\\d+(?::\\d+)?")){
            String[] parts=raw.split(":");h=Integer.parseInt(parts[0]);
            if(parts.length==2){min=Integer.parseInt(parts[1]);if(parts[0].startsWith("0"))explicit=1;}
            if(h==0||h>12)explicit=1;
        }else{
            String[] numbers={"","uno","dos","tres","cuatro","cinco","seis","siete","ocho","nueve",
                "diez","once","doce","trece","catorce","quince","dieciseis","diecisiete","dieciocho","diecinueve","veinte"};
            if(raw.equals("una"))h=1;
            for(int i=1;i<numbers.length;i++)if(numbers[i].equals(raw))h=i;
            if(h>12)explicit=1;
        }
        if(m.group(2)!=null)min=m.group(2).equalsIgnoreCase("media")?30:15;
        String period=m.group(3)==null?"":fold(m.group(3));
        int regime=period.isEmpty()?0:period.contains("manana")||period.contains("madrugada")||period.startsWith("a")?1:2;
        return new int[]{h,regime,min,explicit};
    }
    private static int minutes(int[] t){
        if(t[0]==24&&t[1]==0&&t[2]==0&&t[3]!=0)return 1440;
        if(t[0]<0||t[0]>23||(t[1]==0&&t[3]==0))return -1;
        if(t[1]==0)return t[0]*60+t[2];
        if(t[0]<1||t[0]>12)return -1;
        return (t[0]%12+(t[1]==2?12:0))*60+t[2];
    }
    static int gridStart(int first,int pixelsPerHour,float y){
        int minute=first*60+(int)Math.max(0,y*60/Math.max(1,pixelsPerHour));
        return Math.min(1410,minute/30*30);
    }
    static int[] resize(int start,int end,boolean beginning,int first,int last,int pixelsPerHour,float y){
        int delta=Math.round(y*12/Math.max(1,pixelsPerHour))*5;
        if(beginning){
            int min=Math.max(first*60,end-720);
            start=Math.max(min,Math.min(end-5,start+delta));
        }else{
            int max=Math.min(last*60,start+720);
            end=Math.max(start+5,Math.min(max,end+delta));
        }
        return new int[]{start,end};
    }
}
''')
