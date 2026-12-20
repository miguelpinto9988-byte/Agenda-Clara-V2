from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/ScheduleActivity.java")
s=p.read_text()
a='    private void show(int screen){'
assert s.count(a)==1
s=s.replace(a,'''    private android.widget.ImageButton navigation(String label,String key,Runnable action){
        android.widget.ImageButton button=new android.widget.ImageButton(this);
        button.setImageDrawable(ApprovedPng.drawable(this,key));
        button.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        int padding=dp(10);
        button.setPadding(padding,padding,padding,padding);
        button.setBackground(UiDesign.tintedBackground(this,0xff3864f4,14,13));
        android.util.TypedValue selectable=new android.util.TypedValue();
        if(getTheme().resolveAttribute(android.R.attr.selectableItemBackground,selectable,true)
            &&selectable.resourceId!=0)button.setForeground(getDrawable(selectable.resourceId));
        button.setContentDescription(label);
        button.setMinimumWidth(dp(48));button.setMinimumHeight(dp(48));
        button.setFocusable(true);button.setOnClickListener(v->action.run());
        return button;
    }
'''+a)
a=s.index('        LinearLayout bar=row();bar.setPadding(dp(18),dp(14),dp(18),dp(14));bar.setBackgroundColor(BG);Button back=btn("‹"')
b=s.index('        ScrollView scroll=new ScrollView(this);',a)
s=s[:a]+'''        LinearLayout bar=row();bar.setPadding(dp(18),dp(14),dp(18),dp(14));
        bar.setGravity(Gravity.CENTER_VERTICAL);bar.setBackgroundColor(BG);
        android.widget.ImageButton back=navigation("Volver","back",()->{
            if(photoFirst&&profileId.isEmpty()){
                if(page==5&&!manualMode)show(1);else finish();
            }else if(page==0)finish();else show(0);
        });
        bar.addView(back,new LinearLayout.LayoutParams(dp(48),dp(48)));
        String[] titles={"Horario","Crear desde foto","Mi horario","Mis cursos","Recordatorios de clase","Horario detectado"};
        title=txt(screen==5&&manualMode?"Cursos del nuevo horario":
            titles[Math.max(0,Math.min(titles.length-1,screen))],21,INK,true);
        title.setGravity(Gravity.CENTER);title.setMinHeight(dp(50));
        title.setMaxLines(2);
        LinearLayout.LayoutParams titleSpace=new LinearLayout.LayoutParams(0,-2,1);
        titleSpace.setMarginStart(dp(6));titleSpace.setMarginEnd(dp(6));bar.addView(title,titleSpace);
        android.widget.ImageButton help=navigation("Ayuda del horario","help",
            ()->scheduleDialog().setTitle("Horario académico")
                .setMessage("Crea clases manualmente o importa una foto. El reconocimiento se ejecuta en tu dispositivo y siempre revisas los datos antes de guardarlos.")
                .setPositiveButton("Entendido",null).show());
        bar.addView(help,new LinearLayout.LayoutParams(dp(48),dp(48)));root.addView(bar);
'''+s[b:]
p.write_text(s)
