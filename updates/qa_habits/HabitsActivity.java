package pe.agendaclara.app;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.AlarmManager;
import android.app.TimePickerDialog;
import android.content.Intent;
import android.content.Context;
import android.content.pm.PackageManager;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.net.Uri;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;
import android.widget.Toast;
import java.time.DayOfWeek;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.time.temporal.TemporalAdjusters;
import java.util.List;
import java.util.Locale;

/** Native daily/weekly habit timeline and editable recurring reminders. */
public final class HabitsActivity extends Activity {
    private static final int INK=0xff142344, MUTED=0xff61708a, BLUE=0xff286bc9,
            PALE=0xffecf6ff, EDGE=0xffdbe7f6, BG=0xfff5f8fd, GREEN=0xff159a6b;
    private static final Locale ES=new Locale("es","PE");
    private static final String[] DAYS={"L","M","X","J","V","S","D"};
    private static final String[] DAY_NAMES={"lunes","martes","miércoles","jueves","viernes","sábado","domingo"};
    private LocalDate selected=LocalDate.now();
    private LinearLayout body;
    private ScrollView scroll;
    private boolean editing;
    static void open(Activity a){a.startActivity(new Intent(a,HabitsActivity.class));}
    static String timeLabel(int minutes){
        int h=minutes/60; return String.format(ES,"%d:%02d %s",h%12==0?12:h%12,minutes%60,h<12?"a. m.":"p. m.");
    }
    static String durationLabel(HabitStore.Habit h){return timeLabel(h.start)+(h.end>=0?" – "+timeLabel(h.end):"");}
    @Override protected void onCreate(Bundle saved){
        super.onCreate(saved);
        String date=saved!=null?saved.getString("selected"):getIntent().getStringExtra("date");
        if(date!=null)try{selected=LocalDate.parse(date);}catch(Exception ignored){}
        render();
    }
    @Override protected void onSaveInstanceState(Bundle b){b.putString("selected",selected.toString());super.onSaveInstanceState(b);}
    @Override protected void onResume(){super.onResume();if(!editing)render();}
    @Override public void onConfigurationChanged(android.content.res.Configuration newConfig){super.onConfigurationChanged(newConfig);if(!editing)render();}
    @Override protected void onDestroy(){VoiceQuickTask.closeFor(this);super.onDestroy();}
    private int dp(float n){return Math.round(n*getResources().getDisplayMetrics().density);}
    private LinearLayout column(){LinearLayout v=new LinearLayout(this);v.setOrientation(LinearLayout.VERTICAL);return v;}
    private LinearLayout row(){LinearLayout v=new LinearLayout(this);v.setOrientation(LinearLayout.HORIZONTAL);v.setGravity(Gravity.CENTER_VERTICAL);return v;}
    private TextView text(String value,int size,int color,boolean bold){
        TextView t=new TextView(this);t.setText(value);t.setTextSize(size);t.setTextColor(color);
        if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD);return t;
    }
    private GradientDrawable round(int color,int radius,int stroke){
        GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(radius));if(stroke!=0)d.setStroke(dp(1),stroke);return d;
    }
    private void gap(LinearLayout p,int v){p.addView(new View(this),new LinearLayout.LayoutParams(1,dp(v)));}
    private void wide(LinearLayout p,View v){p.addView(v,new LinearLayout.LayoutParams(-1,-2));}
    private Button action(String label,boolean primary,Runnable click){
        Button b=new Button(this);b.setText(label);b.setAllCaps(false);b.setTextSize(14);
        b.setMinWidth(0);b.setMinimumWidth(0);b.setMinimumHeight(dp(44));
        b.setTextColor(primary?Color.WHITE:BLUE);b.setBackground(round(primary?BLUE:PALE,13,primary?0:EDGE));
        b.setOnClickListener(v->click.run());return b;
    }
    private LinearLayout card(){LinearLayout v=column();v.setPadding(dp(14),dp(12),dp(14),dp(12));v.setBackground(round(Color.WHITE,17,EDGE));return v;}
    private static ImageView icon(Activity a,String title,String key,int size){
        ImageView v=new ImageView(a);
        int res=AgendaSubjectIcons.drawable(a,HabitIconCatalog.resolve(title,key));
        if(res!=0)v.setImageResource(res);
        else v.setImageDrawable(new UiDesign.OutlineIcon("check",BLUE));
        v.setScaleType(ImageView.ScaleType.FIT_CENTER);
        v.setContentDescription(null);
        int d=Math.round(size*a.getResources().getDisplayMetrics().density);
        v.setLayoutParams(new LinearLayout.LayoutParams(d,d));return v;
    }
    /** Dashboard shows just this additional section, not another Acciones rápidas tile. */
    static void addToday(MainActivity a,LinearLayout parent){
        LocalDate today=LocalDate.now();
        List<HabitStore.Habit> habits;
        try{habits=HabitStore.day(a,today);}catch(IllegalStateException e){return;}
        LinearLayout card=a.card(parent);
        card.setBackground(a.rounded(PALE,16));
        LinearLayout line=a.row();line.setGravity(Gravity.CENTER_VERTICAL);
        line.addView(icon(a,"rutina","rutina",38));
        LinearLayout title=a.column();title.setPadding(a.dp(10),0,0,0);
        title.addView(a.text("Hábitos de hoy",16,INK,true));
        int completed=0;HabitStore.Habit next=null,overdue=null;
        int minute=LocalTime.now().getHour()*60+LocalTime.now().getMinute();
        for(HabitStore.Habit h:habits)if(h.complete(today))completed++;
        else if(next==null&&h.start>=minute)next=h;else if(overdue==null&&h.start<minute) overdue=h;
        if(habits.isEmpty())title.addView(a.text("Organiza tu rutina diaria",12,MUTED,false));
        else title.addView(a.text(completed+" de "+habits.size()+" completados",12,MUTED,false));
        line.addView(title,new LinearLayout.LayoutParams(0,-2,1));
        line.addView(a.text("›",25,BLUE,true));card.addView(line);
        if(!habits.isEmpty()){
            ProgressBar bar=new ProgressBar(a,null,android.R.attr.progressBarStyleHorizontal);
            bar.setMax(habits.size());bar.setProgress(completed);bar.setProgressTintList(ColorStateList.valueOf(BLUE));
            card.addView(bar,new LinearLayout.LayoutParams(-1,a.dp(8)));
            if(next!=null)card.addView(a.text("Siguiente · "+timeLabel(next.start)+"  "+next.name,12,INK,false));
            else if(overdue!=null)card.addView(a.text("Pendiente · "+timeLabel(overdue.start)+"  "+overdue.name,12,INK,false));
        }
        card.setOnClickListener(v->open(a));card.setFocusable(true);a.gap(parent,12);
    }
    private void render(){
        if(isFinishing()||isDestroyed())return;
        LinearLayout root=column();root.setBackgroundColor(BG);
        LinearLayout top=row();top.setPadding(dp(12),dp(8),dp(12),dp(8));top.setBackgroundColor(Color.WHITE);
        Button back=action("‹",false,this::finish);back.setContentDescription("Volver");
        top.addView(back,new LinearLayout.LayoutParams(dp(48),dp(44)));
        LinearLayout head=column();head.setPadding(dp(10),0,0,0);
        head.addView(text("Hábitos",23,INK,true));head.addView(text("Tu ritmo, cada día",12,MUTED,false));
        top.addView(head,new LinearLayout.LayoutParams(0,-2,1));
        top.addView(action("+ Nuevo",true,()->editor(null)),new LinearLayout.LayoutParams(dp(101),dp(44)));
        wide(root,top);
        scroll=new ScrollView(this);scroll.setFillViewport(true);body=column();body.setPadding(dp(15),dp(14),dp(15),dp(20));
        scroll.addView(body,new ScrollView.LayoutParams(-1,-2));root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        setContentView(root);WindowLayout.apply(this,root);
        try{drawTimeline();}catch(IllegalStateException e){wide(body,text(e.getMessage(),14,INK,true));}
    }
    private void drawTimeline(){
        LocalDate monday=selected.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY));
        LinearLayout nav=row();
        nav.addView(action("‹",false,()->{selected=selected.minusWeeks(1);render();}),new LinearLayout.LayoutParams(dp(44),dp(44)));
        TextView week=text(selected.format(DateTimeFormatter.ofPattern("MMMM yyyy",ES)),16,INK,true);week.setGravity(Gravity.CENTER);
        nav.addView(week,new LinearLayout.LayoutParams(0,-2,1));
        nav.addView(action("Hoy",false,()->{selected=LocalDate.now();render();}),new LinearLayout.LayoutParams(dp(65),dp(44)));
        nav.addView(action("›",false,()->{selected=selected.plusWeeks(1);render();}),new LinearLayout.LayoutParams(dp(44),dp(44)));
        wide(body,nav);gap(body,8);
        LinearLayout strip=row();strip.setBackground(round(PALE,18,EDGE));strip.setPadding(dp(4),dp(5),dp(4),dp(5));
        for(int day=0;day<7;day++){
            LocalDate date=monday.plusDays(day);boolean active=date.equals(selected);
            TextView chip=text(DAYS[day]+"\n"+date.getDayOfMonth(),13,active?Color.WHITE:INK,active);
            chip.setGravity(Gravity.CENTER);chip.setBackground(round(active?BLUE:Color.TRANSPARENT,12,0));chip.setMinHeight(dp(56));
            chip.setContentDescription(date.format(DateTimeFormatter.ofPattern("EEEE d MMMM",ES)));
            chip.setOnClickListener(v->{selected=date;render();});chip.setFocusable(true);strip.addView(chip,new LinearLayout.LayoutParams(0,-2,1));
        }
        wide(body,strip);gap(body,14);
        List<HabitStore.Habit> day=HabitStore.day(this,selected);
        LinearLayout progress=card();
        progress.addView(text(selected.format(DateTimeFormatter.ofPattern("EEEE d 'de' MMMM",ES)),15,INK,true));
        int done=0;for(HabitStore.Habit h:day)if(h.complete(selected))done++;
        progress.addView(text(done+" de "+day.size()+" hábitos completados",14,BLUE,true));
        ProgressBar bar=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);bar.setMax(Math.max(1,day.size()));
        bar.setProgress(done);bar.setProgressTintList(ColorStateList.valueOf(BLUE));wide(progress,bar);wide(body,progress);gap(body,12);
        if(day.isEmpty()){
            LinearLayout empty=card();empty.addView(text("No tienes hábitos para este día",16,INK,true));
            empty.addView(text("Crea una rutina y elige los días que quieras repetirla.",13,MUTED,false));gap(empty,10);
            wide(empty,action("Crear hábito",true,()->editor(null)));wide(body,empty);
        }
        if(!HabitAlarm.canNotify(this)||!Reminders.exact(this)){
            TextView permission=text(!HabitAlarm.canNotify(this)?"Los avisos requieren permiso de notificaciones. Toca para configurarlo.":
                    "Android puede retrasar los avisos. Toca para permitir alarmas exactas.",12,MUTED,false);
            permission.setPadding(0,dp(8),0,dp(6));permission.setOnClickListener(v->permissions());wide(body,permission);
        }
        String group="";
        for(HabitStore.Habit h:day){
            String now=h.start<720?"Mañana":h.start<1080?"Tarde":"Noche";
            if(!now.equals(group)){gap(body,12);wide(body,text(now,16,INK,true));gap(body,7);group=now;}
            wide(body,timelineRow(h));gap(body,8);
        }
        List<HabitStore.Habit> all=HabitStore.all(this);
        if(!all.isEmpty()){
            gap(body,12);
            wide(body,action("Todos mis hábitos ("+all.size()+")",false,()->manage(all)));
        }
    }
    private View timelineRow(HabitStore.Habit h){
        LinearLayout line=row();line.setGravity(Gravity.CENTER_VERTICAL);
        TextView when=text(timeLabel(h.start).replace(" a. m.","\na. m.").replace(" p. m.","\np. m."),12,BLUE,true);when.setGravity(Gravity.CENTER);
        line.addView(when,new LinearLayout.LayoutParams(dp(69),-2));
        LinearLayout c=row();c.setPadding(dp(10),dp(10),dp(8),dp(10));c.setBackground(round(Color.WHITE,16,EDGE));
        c.addView(icon(this,h.name,h.icon,42));
        LinearLayout details=column();details.setPadding(dp(8),0,dp(3),0);
        details.addView(text(h.name,15,INK,true));details.addView(text(durationLabel(h),11,MUTED,false));
        details.addView(text(h.complete(selected)?"Completado":h.reminder?"Aviso activado":"Sin aviso",11,h.complete(selected)?GREEN:MUTED,false));
        c.addView(details,new LinearLayout.LayoutParams(0,-2,1));details.setOnClickListener(v->editor(h));details.setFocusable(true);
        CheckBox check=new CheckBox(this);check.setButtonTintList(ColorStateList.valueOf(BLUE));
        check.setChecked(h.complete(selected));check.setEnabled(!selected.isAfter(LocalDate.now()));
        check.setContentDescription((h.complete(selected)?"Desmarcar ":"Completar ")+h.name);
        check.setOnCheckedChangeListener((button,value)->{
            HabitStore.toggle(this,h.id,selected);HabitStore.Habit changed=HabitStore.get(this,h.id);
            if(changed!=null)HabitAlarm.schedule(this,changed);
            int old=scroll.getScrollY();render();scroll.post(()->scroll.scrollTo(0,old));
        });
        c.addView(check,new LinearLayout.LayoutParams(dp(48),dp(48)));
        line.addView(c,new LinearLayout.LayoutParams(0,-2,1));return line;
    }
    private void manage(List<HabitStore.Habit> all){
        String[] titles=new String[all.size()];
        for(int i=0;i<all.size();i++)titles[i]=all.get(i).name+" · "+durationLabel(all.get(i));
        new AlertDialog.Builder(this,R.style.DialogTheme).setTitle("Todos mis hábitos").setItems(titles,(d,w)->editor(all.get(w)))
                .setNegativeButton("Cerrar",null).show();
    }
    private void permissions(){
        if(Build.VERSION.SDK_INT>=33&&checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED){
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},414);return;
        }
        if(!HabitAlarm.canNotify(this)){
            startActivity(new Intent(Settings.ACTION_CHANNEL_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE,getPackageName()).putExtra(Settings.EXTRA_CHANNEL_ID,HabitAlarm.CHANNEL));return;
        }
        if(Build.VERSION.SDK_INT>=31&&!getSystemService(AlarmManager.class).canScheduleExactAlarms()){
            try{startActivity(new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM,Uri.parse("package:"+getPackageName())));}
            catch(Exception e){Toast.makeText(this,"Android puede retrasar los avisos.",Toast.LENGTH_LONG).show();}
        }
    }
    private void editor(HabitStore.Habit old){
        if(editing)return;editing=true;
        final HabitStore.Habit draft=old==null?new HabitStore.Habit():HabitStore.get(this,old.id);
        if(draft==null){editing=false;return;}
        final LinearLayout form=column();form.setPadding(dp(16),dp(8),dp(16),dp(12));
        ScrollView sv=new WindowLayout.DialogScroll(this);sv.addView(form);
        TextView explanation=text("Escribe o dicta tu hábito.",13,MUTED,false);wide(form,explanation);gap(form,8);
        Button dictate=action("Dictar por voz",false,()->{});ApprovedPng.button(dictate,"voice_microphone",24);wide(form,dictate);
        gap(form,14);wide(form,text("Nombre",14,INK,true));
        EditText name=new EditText(this);name.setSingleLine(true);name.setHint("Ej. Tender la cama");name.setText(draft.name);wide(form,name);gap(form,10);
        LinearLayout select=row();ImageView image=icon(this,draft.name,draft.icon,50);select.addView(image);
        Button choose=action("Cambiar ícono",false,()->TaskIconSheet.openHabit(this,name.getText().toString(),draft.icon,key->{
            draft.icon=key;int r=AgendaSubjectIcons.drawable(this,HabitIconCatalog.resolve(name.getText().toString(),key));
            if(r!=0)image.setImageResource(r);
        }));select.addView(choose,new LinearLayout.LayoutParams(0,-2,1));wide(form,select);gap(form,14);
        name.addTextChangedListener(new TextWatcher(){
            public void beforeTextChanged(CharSequence s,int st,int c,int a){}
            public void onTextChanged(CharSequence s,int st,int b,int c){if(draft.icon.isEmpty()){
                int res=AgendaSubjectIcons.drawable(HabitsActivity.this,HabitIconCatalog.resolve(s.toString(),""));
                if(res!=0)image.setImageResource(res);}}
            public void afterTextChanged(Editable e){}
        });
        wide(form,text("¿Cuándo?",14,INK,true));gap(form,5);
        LinearLayout kind=row();Button point=action("A una hora",draft.end<0,()->{}),interval=action("Desde / hasta",draft.end>=0,()->{});
        kind.addView(point,new LinearLayout.LayoutParams(0,dp(44),1));kind.addView(interval,new LinearLayout.LayoutParams(0,dp(44),1));wide(form,kind);gap(form,9);
        Button start=action("",false,()->{}),end=action("",false,()->{});
        wide(form,start);gap(form,6);wide(form,end);gap(form,12);
        wide(form,text("Repetir",14,INK,true));LinearLayout repeat=row();
        TextView[] chips=new TextView[7];
        for(int i=0;i<7;i++){final int n=i;TextView t=text(DAYS[i],14,INK,true);t.setGravity(Gravity.CENTER);
            t.setMinimumHeight(dp(46));t.setContentDescription(DAY_NAMES[i]);t.setFocusable(true);
            repeat.addView(t,new LinearLayout.LayoutParams(0,dp(46),1));chips[i]=t;
        }
        wide(form,repeat);gap(form,5);
        Button everyDay=action("Todos los días",false,()->{});wide(form,everyDay);gap(form,12);
        Switch reminder=new Switch(this);reminder.setText("Recordarme al comenzar");reminder.setTextColor(INK);reminder.setChecked(draft.reminder);wide(form,reminder);gap(form,14);
        TextView summary=text("",13,BLUE,true);wide(form,summary);
        final boolean[] ambiguity={false};
        final boolean[] ambiguousDays={false};
        Runnable refresh=()->{
            boolean ranged=draft.end>=0;
            point.setTextColor(!ranged?Color.WHITE:BLUE);point.setBackground(round(!ranged?BLUE:PALE,13,ranged?EDGE:0));
            interval.setTextColor(ranged?Color.WHITE:BLUE);interval.setBackground(round(ranged?BLUE:PALE,13,ranged?0:EDGE));
            start.setText((ranged?"Desde · ":"Hora · ")+timeLabel(draft.start));end.setText("Hasta · "+timeLabel(draft.end<0?draft.start:draft.end));
            end.setVisibility(ranged?View.VISIBLE:View.GONE);
            for(int i=0;i<7;i++){boolean active=(draft.days&(1<<i))!=0;chips[i].setTextColor(active?Color.WHITE:INK);chips[i].setBackground(round(active?BLUE:PALE,10,0));}
            StringBuilder days=new StringBuilder();for(int i=0;i<7;i++)if((draft.days&(1<<i))!=0){if(days.length()>0)days.append(", ");days.append(DAY_NAMES[i]);}
            summary.setText(durationLabel(draft)+" · "+(draft.days==127?"Todos los días":days.toString())+(reminder.isChecked()?" · Aviso al inicio":""));
        };
        point.setOnClickListener(v->{draft.end=-1;refresh.run();});
        interval.setOnClickListener(v->{if(draft.end<0)draft.end=Math.min(1439,draft.start+60);refresh.run();});
        start.setOnClickListener(v->new TimePickerDialog(this,(picker,h,m)->{draft.start=h*60+m;ambiguity[0]=false;refresh.run();},draft.start/60,draft.start%60,false).show());
        end.setOnClickListener(v->{int min=Math.max(0,draft.end);new TimePickerDialog(this,(picker,h,m)->{draft.end=h*60+m;refresh.run();},min/60,min%60,false).show();});
        for(int i=0;i<7;i++){final int day=i;chips[i].setOnClickListener(v->{draft.days^=1<<day;ambiguousDays[0]=false;refresh.run();});}
        everyDay.setOnClickListener(v->{draft.days=127;ambiguousDays[0]=false;refresh.run();});
        reminder.setOnCheckedChangeListener((view,checked)->refresh.run());refresh.run();
        AlertDialog.Builder builder=new AlertDialog.Builder(this,R.style.DialogTheme).setTitle(old==null?"Nuevo hábito":"Editar hábito")
                .setView(sv).setNegativeButton("Cancelar",null).setPositiveButton("Guardar",null);
        if(old!=null)builder.setNeutralButton("Eliminar",null);
        AlertDialog dialog=builder.create();
        dictate.setOnClickListener(v->VoiceQuickTask.captureText(this,"Dictar hábito",
                "Di qué harás, a qué hora o entre qué horas, y qué días.",heard->{
                    if(!dialog.isShowing())return;
                    HabitVoiceDraft spoken=HabitVoiceDraft.parse(heard);
                    name.setText(spoken.name);
                    if(spoken.start!=null){draft.start=spoken.start;draft.end=spoken.end==null?-1:spoken.end;ambiguity[0]=false;}
                    else {ambiguity[0]=true;if(spoken.intervalRequested&&draft.end<0)draft.end=Math.min(1439,draft.start+60);}
                    if(spoken.days!=null){draft.days=spoken.days;ambiguousDays[0]=false;}else ambiguousDays[0]=true;
                    explanation.setText(spoken.note.isEmpty()?"Revisa el hábito antes de guardar.":spoken.note);
                    refresh.run();
                }));
        dialog.setOnDismissListener(v->{editing=false;VoiceQuickTask.closeFor(this);});
        dialog.setOnShowListener(v->{
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(b->{
                draft.name=name.getText().toString().trim();draft.reminder=reminder.isChecked();
                if(draft.name.isEmpty()){name.setError("Escribe el nombre");return;}
                if(ambiguity[0]){explanation.setText("Confirma la hora tocando el botón de hora.");return;}
                if(draft.days==0||ambiguousDays[0]){explanation.setText("Confirma los días tocando las opciones de repetición.");return;}
                if(draft.end>=0&&draft.end<=draft.start){explanation.setText("El fin debe ser posterior al inicio.");return;}
                try{HabitStore.save(this,draft);HabitAlarm.schedule(this,draft);}
                catch(IllegalStateException e){explanation.setText(e.getMessage());return;}
                dialog.dismiss();selected=LocalDate.now();render();
                if(draft.reminder&&!HabitAlarm.canNotify(this))permissions();
            });
            if(old!=null)dialog.getButton(AlertDialog.BUTTON_NEUTRAL).setOnClickListener(b->new AlertDialog.Builder(this,R.style.DialogTheme)
                    .setTitle("Eliminar hábito").setMessage("Se eliminará este hábito, sus avisos y su historial.")
                    .setNegativeButton("Cancelar",null).setPositiveButton("Eliminar",(d,w)->{
                        HabitStore.remove(this,draft.id);HabitAlarm.cancel(this,draft.id);dialog.dismiss();render();}).show());
        });
        dialog.show();WindowLayout.boundDialog(this,dialog);
    }
}
