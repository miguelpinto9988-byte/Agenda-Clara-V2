from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/ScheduleActivity.java")
s=p.read_text()
if "private void showSchedulePreview(" not in s:
    old="confirmPhotoName(approved)));"
    assert s.count(old)==1
    s=s.replace(old,"showSchedulePreview(approved)));")
    start=s.index("    private void showWeeklyGrid(List<ScheduleEntry> entries){")
    end=s.index("    private void toast(",start)
    s=s[:start]+r'''    private ImageView academicArt(int res,int size){
        ImageView icon=new ImageView(this);
        icon.setImageResource(res);icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
        icon.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        icon.setLayoutParams(new LinearLayout.LayoutParams(dp(size),dp(size)));
        return icon;
    }

    private TextView scheduleCaption(String value,int size,int color,boolean bold){
        TextView label=txt(value,size,color,bold);
        label.setIncludeFontPadding(false);
        return label;
    }

    private void showWeeklyGrid(List<ScheduleEntry> entries){
        LinearLayout surface=card();surface.setPadding(dp(10),dp(12),dp(10),dp(12));
        appendWeeklyGrid(surface,entries,false);
    }

    private void showSchedulePreview(ArrayList<ScheduleEntry> approved){
        LinearLayout content=col();content.setPadding(dp(12),dp(8),dp(12),dp(8));
        appendWeeklyGrid(content,approved,true);
        scheduleDialog().setTitle("Vista previa del horario")
            .setView(content)
            .setNegativeButton("Volver a revisar",(d,w)->confirmPhotoGroupSummary(approved,
                ()->showSchedulePreview(approved)))
            .setPositiveButton("Continuar para guardar",(d,w)->confirmPhotoName(approved))
            .show();
    }

    private void appendWeeklyGrid(LinearLayout container,List<ScheduleEntry> entries,boolean preview){
        LinearLayout header=row();
        header.setPadding(dp(9),dp(5),dp(9),dp(5));
        header.setBackground(UiDesign.tintedBackground(this,BLUE,13,10));
        header.addView(academicArt(R.drawable.agenda_art_events,29));
        TextView heading=scheduleCaption(preview?"Aún no se guardó":"Semana completa",15,INK,true);
        LinearLayout.LayoutParams h=new LinearLayout.LayoutParams(0,dp(36),1);
        h.leftMargin=dp(7);header.addView(heading,h);
        header.addView(academicArt(R.drawable.agenda_art_cat_estudios,25));
        container.addView(header);space(container,8);

        LinearLayout detail=col();
        detail.setPadding(dp(9),dp(9),dp(9),dp(9));
        UiDesign.card(detail);
        CalendarUpdate selection=new CalendarUpdate(detail,preview);
        LocalDateTime now=LocalDateTime.now();
        int today=now.getDayOfWeek().getValue();
        int minute=now.getHour()*60+now.getMinute();
        int low=24,high=0;
        for(ScheduleEntry e:entries){
            if(e.day<1||e.day>7||e.start<0||e.end>1440||e.end<=e.start)continue;
            low=Math.min(low,e.start/60);high=Math.max(high,(e.end+59)/60);
        }
        if(low==24){low=8;high=17;}
        low=Math.max(0,low);high=Math.min(24,Math.max(low+3,high));
        final int first=low,last=high,hour=dp(49),height=(last-first)*hour;
        final int rowSize=dp(30),rulerWidth=dp(41);
        LinearLayout chart=row();chart.setGravity(Gravity.TOP);
        LinearLayout scale=col();
        scale.addView(new View(this),new LinearLayout.LayoutParams(rulerWidth,rowSize));
        FrameLayout marks=new FrameLayout(this);
        scale.addView(marks,new LinearLayout.LayoutParams(rulerWidth,height));
        for(int j=first;j<last;j++){
            TextView mark=scheduleCaption(String.format(Locale.ROOT,"%02d:00",j),9,MUTED,false);
            FrameLayout.LayoutParams m=new FrameLayout.LayoutParams(-1,dp(15));
            m.topMargin=(j-first)*hour+dp(2);marks.addView(mark,m);
        }
        chart.addView(scale,new LinearLayout.LayoutParams(rulerWidth,-2));

        for(int d=1;d<=7;d++){
            LinearLayout column=col();
            TextView day=scheduleCaption(days[d-1],10,d==today&&!preview?BLUE:INK,true);
            day.setGravity(Gravity.CENTER);
            if(d==today&&!preview)day.setBackground(bg(PALE,9));
            column.addView(day,new LinearLayout.LayoutParams(-1,rowSize));
            FrameLayout canvas=new FrameLayout(this);
            canvas.setBackgroundColor(d==today&&!preview?0xfff4f7ff:0xffffffff);
            column.addView(canvas,new LinearLayout.LayoutParams(-1,height));
            View rule=new View(this);rule.setBackgroundColor(LINE);
            canvas.addView(rule,new FrameLayout.LayoutParams(dp(1),-1));
            for(int j=first;j<last;j++){
                View tick=new View(this);tick.setBackgroundColor(LINE);
                FrameLayout.LayoutParams l=new FrameLayout.LayoutParams(-1,dp(1));
                l.topMargin=(j-first)*hour;canvas.addView(tick,l);
                View half=new View(this);half.setBackgroundColor(0xffedf2fa);
                FrameLayout.LayoutParams halfPos=new FrameLayout.LayoutParams(-1,dp(1));
                halfPos.topMargin=l.topMargin+hour/2;canvas.addView(half,halfPos);
            }
            List<ScheduleEntry> daily=new ArrayList<>();
            for(ScheduleEntry item:entries)if(item.day==d&&item.start>=0&&item.end<=1440&&item.end>item.start)daily.add(item);
            daily.sort(Comparator.comparingInt((ScheduleEntry item)->item.start)
                .thenComparingInt(item->item.end));
            for(int start=0;start<daily.size();){
                int stop=start+1,through=daily.get(start).end;
                while(stop<daily.size()&&daily.get(stop).start<through){
                    through=Math.max(through,daily.get(stop).end);stop++;
                }
                ArrayList<Integer> laneEnds=new ArrayList<>();
                ArrayList<Integer> slots=new ArrayList<>();
                for(int i=start;i<stop;i++){
                    ScheduleEntry item=daily.get(i);int slot=0;
                    while(slot<laneEnds.size()&&laneEnds.get(slot)>item.start)slot++;
                    if(slot==laneEnds.size())laneEnds.add(item.end);else laneEnds.set(slot,item.end);
                    slots.add(slot);
                }
                final int lanes=laneEnds.size();
                for(int i=start;i<stop;i++){
                    ScheduleEntry item=daily.get(i);final int slot=slots.get(i-start);
                    LinearLayout tile=col();tile.setPadding(dp(3),dp(2),dp(1),0);
                    tile.setBackground(UiDesign.tintedBackground(this,item.color,7,16));
                    final int ink=UiDesign.accentInk(item.color);
                    TextView name=scheduleCaption(item.course,9,ink,true);
                    name.setMaxLines(lanes>1?1:2);
                    name.setEllipsize(android.text.TextUtils.TruncateAt.END);
                    tile.addView(name);
                    if(item.end-item.start>=70&&lanes==1)
                        tile.addView(scheduleCaption(ScheduleEntry.clock(item.start),8,ink,false));
                    tile.setContentDescription(item.course+" · "+ScheduleEntry.dayName(item.day)+" · "+
                        ScheduleEntry.clock(item.start)+" a "+ScheduleEntry.clock(item.end));
                    tile.setFocusable(true);tile.setOnClickListener(v->selection.select(tile,item));
                    int top=(item.start-first*60)*hour/60;
                    int bottom=(item.end-first*60)*hour/60;
                    FrameLayout.LayoutParams shape=new FrameLayout.LayoutParams(1,Math.max(1,bottom-top-dp(1)));
                    shape.topMargin=top;canvas.addView(tile,shape);
                    canvas.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
                        if(r-l==or-ol)return;
                        int a=slot*(r-l)/lanes,bound=(slot+1)*(r-l)/lanes;
                        FrameLayout.LayoutParams pos=(FrameLayout.LayoutParams)tile.getLayoutParams();
                        pos.leftMargin=a+dp(1);pos.width=Math.max(1,bound-a-dp(2));tile.setLayoutParams(pos);
                    });
                }
                start=stop;
            }
            if(d==today&&!preview&&minute>=first*60&&minute<last*60){
                View current=new View(this);current.setBackgroundColor(RED);
                FrameLayout.LayoutParams pos=new FrameLayout.LayoutParams(-1,dp(2));
                pos.topMargin=(minute-first*60)*hour/60;canvas.addView(current,pos);
            }
            chart.addView(column,new LinearLayout.LayoutParams(0,-2,1));
        }
        container.addView(chart,new LinearLayout.LayoutParams(-1,-2));
        space(container,8);container.addView(detail,new LinearLayout.LayoutParams(-1,-2));
        selection.select(null,entries.isEmpty()?null:entries.get(0));
    }

    private final class CalendarUpdate{
        final LinearLayout detail;final boolean preview;View prior;ScheduleEntry priorEntry;
        CalendarUpdate(LinearLayout view,boolean readOnly){detail=view;preview=readOnly;}
        void select(View tile,ScheduleEntry item){
            if(prior!=null&&priorEntry!=null){
                prior.setSelected(false);
                prior.setBackground(UiDesign.tintedBackground(ScheduleActivity.this,priorEntry.color,7,16));
            }
            prior=tile;priorEntry=item;
            if(tile!=null){tile.setSelected(true);tile.setBackground(outline(
                UiDesign.blend(0xffffffff,item.color,.24f),7));}
            detail.removeAllViews();
            if(item==null){detail.addView(txt("No hay clases para mostrar.",13,MUTED,false));return;}
            LinearLayout r=row();r.addView(academicArt(R.drawable.agenda_art_book,34));
            LinearLayout info=col();info.setPadding(dp(7),0,dp(6),0);
            info.addView(scheduleCaption(item.course,15,INK,true));
            LinearLayout timing=row();timing.addView(academicArt(R.drawable.agenda_art_clock,14));
            TextView when=scheduleCaption(ScheduleEntry.clock(item.start)+"–"+ScheduleEntry.clock(item.end),11,MUTED,false);
            when.setPadding(dp(3),0,0,0);timing.addView(when);info.addView(timing);
            info.addView(scheduleCaption(ScheduleEntry.dayName(item.day)+(item.room.isEmpty()?"":" · "+item.room),11,MUTED,false));
            r.addView(info,new LinearLayout.LayoutParams(0,-2,1));
            if(!preview){Button edit=btn("Editar",()->editor(item,null),false);
                edit.setCompoundDrawables(null,null,null,null);
                r.addView(edit,new LinearLayout.LayoutParams(dp(74),dp(48)));}
            detail.addView(r);
        }
    }
'''+s[end:]
    p.write_text(s)
else:
    assert "showSchedulePreview(approved)))" in s
assert s.count("private void showSchedulePreview(")==1
assert s.count("private void appendWeeklyGrid(")==1
print("Horario semanal 3D y previsualización instalados en la fuente")
