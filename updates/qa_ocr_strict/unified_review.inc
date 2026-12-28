    // The OCR draft is reviewed in one place. No second course-confirmation dialog.
    private final Set<String> unifiedRejected=new HashSet<>();
    private final Set<ScheduleEntry> unifiedUncertain=Collections.newSetFromMap(new IdentityHashMap<>());
    private boolean unifiedWarningsOpen=false;
    private ScheduleEntry unifiedLastRemoved;private int unifiedLastIndex;private boolean unifiedLastSelected,unifiedLastUncertain;
    private String unifiedKey(ScheduleEntry e){
        return ScheduleCourseColors.identity(e.course)+"|"+e.day+"|"+e.start+"|"+e.end;
    }
    private boolean unifiedDuplicate(int index){
        ScheduleEntry e=detected.candidates.get(index);
        for(int i=0;i<index;i++)if(unifiedKey(e).equals(unifiedKey(detected.candidates.get(i))))return true;
        return false;
    }
    private void refreshUnified(){
        final int y=scheduleScroll==null?0:scheduleScroll.getScrollY();
        show(5);
        if(scheduleScroll!=null)scheduleScroll.post(()->scheduleScroll.scrollTo(0,y));
    }
    private ArrayList<ScheduleEntry> unifiedSelected(){
        ArrayList<ScheduleEntry> out=new ArrayList<>();
        for(int i=0;i<detected.candidates.size();i++)if(i<chosen.size()&&chosen.get(i))out.add(detected.candidates.get(i));
        return out;
    }
    private LinkedHashMap<String,List<ScheduleEntry>> unifiedGroups(){
        LinkedHashMap<String,List<ScheduleEntry>> out=new LinkedHashMap<>();
        for(ScheduleEntry e:detected.candidates)out.computeIfAbsent(ScheduleCourseColors.identity(e.course),x->new ArrayList<>()).add(e);
        return out;
    }
    private List<int[]> unifiedPairs(List<List<ScheduleEntry>> groups){
        List<int[]> out=new ArrayList<>();
        for(int i=0;i<groups.size();i++)for(int j=i+1;j<groups.size();j++){
            String a=groups.get(i).get(0).course,b=groups.get(j).get(0).course;
            String pair=ScheduleAdaptiveRules.pairKey(a,b);
            if(unifiedRejected.contains(pair))continue;
            ScheduleCourseRecognition.Relation relation=ScheduleCourseRecognition.compare(a,b);
            String x=ScheduleCourseColors.key(a),y=ScheduleCourseColors.key(b);
            boolean prefix=Math.min(x.length(),y.length())>=6&&(x.startsWith(y+" ")||y.startsWith(x+" "));
            if(relation==ScheduleCourseRecognition.Relation.TRUNCATED||relation==ScheduleCourseRecognition.Relation.OCR_VARIANT||
                relation==ScheduleCourseRecognition.Relation.LEVEL_UNCERTAIN||
                (relation==ScheduleCourseRecognition.Relation.SHARED_START&&prefix))
                out.add(new int[]{i,j});
        }
        return out;
    }
    private void unifiedLink(List<ScheduleEntry> a,List<ScheduleEntry> b,String canonical,boolean learning){
        String left=a.get(0).course,right=b.get(0).course;
        if(learning)rememberAfterSave(left,right,true,canonical);
        ScheduleEntry appearance=ScheduleCourseColors.same(canonical,b.get(0).course)?b.get(0):a.get(0);
        String icon=appearance.courseIcon;int color=appearance.color;
        for(ScheduleEntry e:a){e.course=canonical;e.courseIcon=icon;e.color=color;}
        for(ScheduleEntry e:b){e.course=canonical;e.courseIcon=icon;e.color=color;}
        // A merge only combines names, never drops a distinct day or hour.
        Set<String> checked=new HashSet<>();
        for(int i=0;i<detected.candidates.size();i++)if(chosen.get(i)&&!checked.add(unifiedKey(detected.candidates.get(i))))chosen.set(i,false);
        refreshUnified();
    }
    private void unifiedRemove(int index){
        unifiedLastRemoved=detected.candidates.remove(index);unifiedLastIndex=index;unifiedLastSelected=chosen.remove(index);
        unifiedLastUncertain=unifiedUncertain.remove(unifiedLastRemoved);
        refreshUnified();
    }
    private ImageButton unifiedIcon(String key,String label,Runnable action,boolean danger){
        ImageButton button=new ImageButton(this);
        button.setImageDrawable(AgendaIconography.dialogIcon(this,key));
        button.setScaleType(ImageView.ScaleType.FIT_CENTER);button.setPadding(dp(9),dp(9),dp(9),dp(9));
        button.setBackground(new android.graphics.drawable.RippleDrawable(ColorStateList.valueOf(0x183b5ff1),
            UiDesign.shape(this,danger?0xfffff3f5:PALE,11,danger?0xffeccbd3:LINE),null));
        button.setContentDescription(label);button.setOnClickListener(v->action.run());return button;
    }
    private LinearLayout unifiedCard(int color){
        LinearLayout outer=row();outer.setGravity(Gravity.TOP);UiDesign.card(outer);
        LinearLayout.LayoutParams size=new LinearLayout.LayoutParams(-1,-2);size.bottomMargin=dp(11);body.addView(outer,size);
        View accent=new View(this);accent.setBackground(bg(color,4));
        LinearLayout.LayoutParams stripe=new LinearLayout.LayoutParams(dp(4),-1);stripe.topMargin=dp(12);stripe.bottomMargin=dp(12);
        outer.addView(accent,stripe);
        LinearLayout content=col();content.setPadding(dp(10),dp(10),dp(10),dp(9));outer.addView(content,new LinearLayout.LayoutParams(0,-2,1));
        return content;
    }
    private void unifiedRule(LinearLayout p){
        View rule=new View(this);rule.setBackgroundColor(LINE);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(1));lp.topMargin=dp(5);lp.bottomMargin=dp(5);p.addView(rule,lp);
    }
    private void unifiedRename(List<ScheduleEntry> group){
        EditText name=new EditText(this);name.setText(group.get(0).course);UiDesign.input(name);
        name.setSingleLine(false);name.setSelectAllOnFocus(true);
        LinearLayout panel=col();panel.setPadding(dp(16),dp(8),dp(16),dp(8));panel.addView(name);
        AlertDialog edit=scheduleDialog().setTitle("Editar nombre del curso").setView(panel)
            .setNegativeButton("Cancelar",null).setPositiveButton("Aplicar",null).create();
        edit.setOnShowListener(v->edit.getButton(-1).setOnClickListener(w->{
            String value=name.getText().toString().trim();
            if(value.length()<2||value.length()>120){name.setError("Revisa el nombre");return;}
            for(ScheduleEntry other:detected.candidates)if(!group.contains(other)&&ScheduleCourseColors.same(other.course,value)){
                name.setError("Ya existe otro curso con ese nombre. Usa Vincular.");return;
            }
            for(ScheduleEntry e:group)e.course=value;
            edit.dismiss();refreshUnified();
        }));edit.show();
    }
    private void unifiedLinkPicker(LinearLayout card,List<ScheduleEntry> group,List<List<ScheduleEntry>> groups){
        LinearLayout choices=col();choices.setVisibility(View.GONE);
        TextView link=txt("Vincular con otro curso",12,BLUE,true);link.setMinHeight(dp(44));
        android.graphics.drawable.Drawable mark=getDrawable(R.drawable.ic_agenda_enlace);
        if(mark!=null){mark.setBounds(0,0,dp(19),dp(19));link.setCompoundDrawablesRelative(mark,null,null,null);link.setCompoundDrawablePadding(dp(6));}
        link.setContentDescription("Vincular con otro curso: "+group.get(0).course);
        link.setOnClickListener(v->choices.setVisibility(choices.getVisibility()==View.GONE?View.VISIBLE:View.GONE));
        card.addView(link);
        ArrayList<List<ScheduleEntry>> others=new ArrayList<>();ArrayList<String> labels=new ArrayList<>();labels.add("Elegir curso");
        for(List<ScheduleEntry> other:groups)if(other!=group){others.add(other);labels.add(other.get(0).course);}
        Spinner spinner=new Spinner(this);spinner.setContentDescription("Elegir otro curso para "+group.get(0).course);
        ArrayAdapter<String> adapter=new ArrayAdapter<>(this,android.R.layout.simple_spinner_item,labels);
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);spinner.setAdapter(adapter);
        choices.addView(spinner,new LinearLayout.LayoutParams(-1,dp(48)));
        choices.addView(btn("Vincular",()->{int pick=spinner.getSelectedItemPosition()-1;
            if(pick<0){toast("Elige un curso");return;}
            List<ScheduleEntry> other=others.get(pick);unifiedLink(group,other,other.get(0).course,true);
        },true));
        card.addView(choices);
    }
    private void unifiedWarnings(LinearLayout parent,List<String> notices){
        if(notices.isEmpty())return;
        TextView toggle=txt("Avisos de la fotografía · "+notices.size()+"  ›",13,0xff986011,true);
        toggle.setMinHeight(dp(44));parent.addView(toggle);
        LinearLayout list=col();list.setVisibility(unifiedWarningsOpen?View.VISIBLE:View.GONE);
        for(String notice:notices){TextView text=txt("• "+notice,12,MUTED,false);text.setPadding(dp(3),dp(3),dp(3),dp(3));list.addView(text);}
        toggle.setOnClickListener(v->{unifiedWarningsOpen=!unifiedWarningsOpen;list.setVisibility(unifiedWarningsOpen?View.VISIBLE:View.GONE);});
        parent.addView(list);
    }
    private List<String> unifiedNotices(){
        ArrayList<String> out=new ArrayList<>();
        for(String line:detected.uncertain){
            if(line==null||line.startsWith("Etapa ")||line.startsWith("Se leyeron ")||line.startsWith("Lectura complementaria")||line.startsWith("Se recuperaron "))continue;
            if(!out.contains(line))out.add(line);
        }
        return out;
    }
    private void reviewUnified(){
        if(detected==null){review();return;}
        if(!detected.photoPanels.isEmpty()){review();return;}
        body.setPadding(dp(16),dp(10),dp(16),dp(12));
        List<List<ScheduleEntry>> groups=new ArrayList<>(unifiedGroups().values());
        List<int[]> pairs=unifiedPairs(groups);
        int duplicates=0;for(int i=0;i<detected.candidates.size();i++)if(unifiedDuplicate(i))duplicates++;
        LinearLayout overview=unifiedCard(0xff89a2ff);
        LinearLayout heading=row();heading.addView(academicArt(R.drawable.ic_agenda_revisar,38));
        LinearLayout caption=col();caption.setPadding(dp(7),0,dp(3),0);
        caption.addView(txt("Revisa tus cursos",17,INK,true));
        caption.addView(txt(pairs.size()+(pairs.size()==1?" coincidencia · ":" coincidencias · ")+duplicates+(duplicates==1?" duplicado":" duplicados"),12,MUTED,false));
        heading.addView(caption,new LinearLayout.LayoutParams(0,-2,1));
        Button photo=btn("Foto",this::showPhotoPreview,false);photo.setCompoundDrawablesRelative(null,null,null,null);
        heading.addView(photo,new LinearLayout.LayoutParams(dp(75),dp(46)));overview.addView(heading);
        unifiedWarnings(overview,unifiedNotices());
        if(groups.isEmpty())overview.addView(txt("No se encontraron bloques completos. Puedes agregar clases manualmente.",13,MUTED,false));
        List<ScheduleAdaptiveRules.Rule> history=Collections.emptyList();
        if(ScheduleAdaptiveMemory.enabled(this)){try{history=ScheduleAdaptiveMemory.all(this);}catch(RuntimeException ignored){}}
        final List<ScheduleAdaptiveRules.Rule> adaptive=history;
        for(int g=0;g<groups.size();g++){
            List<ScheduleEntry> group=groups.get(g);ScheduleEntry first=group.get(0);
            LinearLayout card=unifiedCard(first.color),titleRow=row();
            titleRow.addView(courseMark(first,true,this::refreshUnified),new LinearLayout.LayoutParams(dp(43),dp(43)));
            LinearLayout meta=col();meta.setPadding(dp(7),0,dp(7),0);meta.addView(txt(first.course,15,INK,true));
            int count=0;for(ScheduleEntry e:group)if(unifiedDuplicate(detected.candidates.indexOf(e)))count++;
            meta.addView(txt(group.size()+(group.size()==1?" sesión":" sesiones")+(count>0?" · "+count+" duplicado"+(count>1?"s":""):""),12,MUTED,false));
            titleRow.addView(meta,new LinearLayout.LayoutParams(0,-2,1));
            titleRow.addView(unifiedIcon("edit","Editar nombre de "+first.course,()->unifiedRename(group),false),new LinearLayout.LayoutParams(dp(44),dp(44)));card.addView(titleRow);
            unifiedRule(card);
            for(ScheduleEntry e:group){
                int i=detected.candidates.indexOf(e);boolean duplicate=unifiedDuplicate(i);
                LinearLayout session=row();session.setGravity(Gravity.CENTER_VERTICAL);
                if(duplicate){session.setBackground(UiDesign.shape(this,0xfffff4e1,10,0xffead5b2));}
                CheckBox check=new CheckBox(this);check.setButtonTintList(ColorStateList.valueOf(BLUE));check.setChecked(chosen.get(i));
                check.setContentDescription("Seleccionar "+e.course+" "+ScheduleEntry.dayName(e.day)+" "+ScheduleEntry.clock(e.start));
                session.addView(check,new LinearLayout.LayoutParams(dp(43),dp(48)));
                LinearLayout info=col();info.addView(txt(ScheduleEntry.dayName(e.day),13,INK,true));
                info.addView(txt(ScheduleEntry.clock(e.start)+"–"+ScheduleEntry.clock(e.end)+(e.room.isEmpty()?"":" · "+e.room),12,MUTED,false));
                if(duplicate)info.addView(txt("Duplicado de día y hora",11,0xff986011,true));
                session.addView(info,new LinearLayout.LayoutParams(0,-2,1));
                if(duplicate){
                    Button remove=btn("Quitar",()->unifiedRemove(i),false);remove.setCompoundDrawablesRelative(null,null,null,null);remove.setTextSize(12);
                    session.addView(remove,new LinearLayout.LayoutParams(dp(75),dp(45)));
                }else{
                    session.addView(unifiedIcon("edit","Editar bloque "+e.course+" "+ScheduleEntry.dayName(e.day),()->editor(e,this::refreshUnified),false),new LinearLayout.LayoutParams(dp(44),dp(44)));
                    LinearLayout.LayoutParams removeSize=new LinearLayout.LayoutParams(dp(44),dp(44));removeSize.setMarginStart(dp(4));
                    session.addView(unifiedIcon("trash","Quitar bloque "+e.course+" "+ScheduleEntry.dayName(e.day),()->unifiedRemove(i),true),removeSize);
                }
                check.setOnCheckedChangeListener((view,checked)->{
                    chosen.set(i,checked);
                    if(checked){for(int k=0;k<detected.candidates.size();k++)if(k!=i&&unifiedKey(e).equals(unifiedKey(detected.candidates.get(k))))chosen.set(k,false);unifiedUncertain.remove(e);}
                    refreshUnified();
                });
                card.addView(session);space(card,3);
                if(unifiedUncertain.contains(e)&&!chosen.get(i)&&!duplicate){
                    TextView warning=txt("Revisar nombre y horas en la foto  ›",12,0xff986011,true);
                    warning.setBackground(UiDesign.shape(this,0xfffff4e1,9,0xffead5b2));warning.setPadding(dp(8),dp(6),dp(8),dp(6));
                    warning.setOnClickListener(v->showPhotoPreview());card.addView(warning);
                }
            }
            for(int[] pair:pairs)if(pair[1]==g){
                List<ScheduleEntry> other=groups.get(pair[0]);ScheduleEntry previous=other.get(0);
                LinearLayout suggestion=col();suggestion.setPadding(dp(10),dp(9),dp(10),dp(9));
                suggestion.setBackground(UiDesign.tintedBackground(this,BLUE,14,8));
                suggestion.addView(txt("Posible coincidencia con:",12,INK,true));
                suggestion.addView(txt(previous.course,14,INK,true));
                for(ScheduleEntry e:other)suggestion.addView(txt(ScheduleEntry.dayName(e.day)+" · "+ScheduleEntry.clock(e.start)+"–"+ScheduleEntry.clock(e.end),12,MUTED,false));
                suggestion.addView(txt("¿Vincular como el mismo curso?",12,INK,true));
                LinearLayout actions=row();Button yes=btn("Sí, vincular",()->unifiedLink(group,other,ScheduleCourseRecognition.preferred(first.course,previous.course),true),true);
                Button no=btn("No",()->{unifiedRejected.add(ScheduleAdaptiveRules.pairKey(first.course,previous.course));rememberAfterSave(first.course,previous.course,false,"");refreshUnified();},false);
                for(Button b:new Button[]{yes,no}){b.setCompoundDrawablesRelative(null,null,null,null);LinearLayout.LayoutParams size=new LinearLayout.LayoutParams(0,dp(48),1);size.setMargins(dp(2),0,dp(2),0);actions.addView(b,size);}
                suggestion.addView(actions);card.addView(suggestion);
            }
            ScheduleAdaptiveVariants.Suggestion proposal=ScheduleAdaptiveVariants.suggest(adaptive,first.course);
            if(proposal!=null&&!declinedVariantSuggestions.contains(ScheduleAdaptiveRules.pairKey(first.course,proposal.canonical))){
                TextView learned=txt("Revisar nombre aprendido: "+proposal.canonical+"  ›",12,BLUE,true);
                learned.setOnClickListener(v->reviewLearnedVariant(first,proposal));card.addView(learned);
            }
            if(groups.size()>1)unifiedLinkPicker(card,group,groups);
        }
        body.addView(btn("Agregar clase",()->editor(new ScheduleEntry(),this::refreshUnified),false));
        TextView privacy=txt("Aprendizaje local · reglas y privacidad",12,BLUE,true);privacy.setMinHeight(dp(44));privacy.setOnClickListener(v->showAdaptiveMemorySettings());body.addView(privacy);
        LinearLayout footer=col();footer.setBackgroundColor(UiDesign.SURFACE);footer.setPadding(dp(16),dp(8),dp(16),dp(9));footer.setElevation(dp(5));
        LinearLayout summary=row();summary.addView(txt(unifiedSelected().size()+" bloques seleccionados",12,INK,true),new LinearLayout.LayoutParams(0,-2,1));
        TextView preview=txt("Vista semanal",12,BLUE,true);preview.setMinHeight(dp(32));preview.setOnClickListener(v->{ArrayList<ScheduleEntry> selected=unifiedSelected();if(selected.isEmpty()){toast("Selecciona una clase");return;}LinearLayout content=col();appendWeeklyGrid(content,selected,true);scheduleDialog().setTitle("Vista semanal").setView(content).setPositiveButton("Cerrar",null).show();});summary.addView(preview);
        footer.addView(summary);
        if(unifiedLastRemoved!=null){
            TextView undo=txt("Bloque quitado · Deshacer",12,BLUE,true);undo.setMinHeight(dp(36));
            undo.setOnClickListener(v->{int pos=Math.min(unifiedLastIndex,detected.candidates.size());detected.candidates.add(pos,unifiedLastRemoved);chosen.add(pos,unifiedLastSelected);if(unifiedLastUncertain)unifiedUncertain.add(unifiedLastRemoved);unifiedLastRemoved=null;refreshUnified();});footer.addView(undo);
        }
        Button confirm=btn("Confirmar horario",()->{
            ArrayList<ScheduleEntry> selected=unifiedSelected();
            if(selected.isEmpty()){toast("Selecciona alguna clase o añade una manualmente.");return;}
            Set<String> selectedNames=new HashSet<>();for(ScheduleEntry e:selected)selectedNames.add(ScheduleCourseColors.identity(e.course));
            for(int[] pair:unifiedPairs(groups))if(selectedNames.contains(ScheduleCourseColors.identity(groups.get(pair[0]).get(0).course))&&selectedNames.contains(ScheduleCourseColors.identity(groups.get(pair[1]).get(0).course))){
                toast("Resuelve las coincidencias entre cursos seleccionados.");return;
            }
            ArrayList<ScheduleEntry> approved=new ArrayList<>();
            for(ScheduleEntry e:SchedulePhotoReview.uniqueBlocks(selected))approved.add(e.copy());
            ScheduleCourseColors.align(approved,ScheduleDatabase.get(this).all(profileId));
            // Only an actual overlapping schedule requires the existing safety prompt.
            // No repeated block verification or second review of course names.
            confirmConflicts(approved,()->confirmPhotoName(approved));
        },true);confirm.setCompoundDrawablesRelative(null,null,null,null);confirm.setGravity(Gravity.CENTER);footer.addView(confirm,new LinearLayout.LayoutParams(-1,dp(50)));root.addView(footer);
    }
