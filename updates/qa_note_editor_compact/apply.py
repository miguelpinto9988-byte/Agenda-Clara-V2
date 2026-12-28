#!/usr/bin/env python3
"""Compact only the existing StickyNotesUi editor; run after the shared gallery."""
from pathlib import Path
import sys

p = Path("AgendaClara/app/src/main/java/pe/agendaclara/app/StickyNotesUi.java")
source = p.read_text(encoding="utf-8")

def one(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(f"Note compact editor expected one anchor ({text.count(old)}): {old[:110]!r}")
    return text.replace(old, new, 1)

def segment(text, first, following, replacement):
    if text.count(first) != 1 or text.count(following) != 1:
        raise RuntimeError("Note editor segment anchors changed")
    start = text.index(first)
    end = text.index(following, start)
    return text[:start] + replacement + text[end:]

out = source
out = segment(out, '        LinearLayout form=a.column();form.setPadding', 
    '        Button dictate=a.button("Dictar por voz",()->{});',
    '''        LinearLayout form=a.column();form.setPadding(dp(a,12),dp(a,2),dp(a,12),dp(a,8));
        LinearLayout heading=editorHeading(a,original==null?"Nueva nota":"Editar nota");
''')
out = one(out, '''        form.addView(dictate);a.gap(form,8);
        form.addView(text(a,"O escribe la nota debajo",12,UiDesign.MUTED));a.gap(form,12);''',
    '''        dictate.setText("Dictar por voz   ›");
        UiDesign.button(dictate,false);ApprovedPng.button(dictate,"voice_microphone",26);
        form.addView(dictate,new LinearLayout.LayoutParams(-1,dp(a,48)));a.gap(form,10);''')
out = one(out, '''        UiDesign.text(title,true);form.addView(title);a.gap(form,8);
        Button iconButton=a.button("",()->{});
        iconButton.setTag("note_catalog_icon");
        ItemCatalogIcon.bind(iconButton,note.iconKey,"sticky_note");
        form.addView(iconButton);a.gap(form,14);''',
    '''        UiDesign.text(title,true);title.setBackground(UiDesign.shape(a,UiDesign.BG,14,UiDesign.BORDER));
        form.addView(title);a.gap(form,10);''')
out = one(out, '        UiDesign.text(body,true);form.addView(body);a.gap(form,14);',
    '''        UiDesign.text(body,true);body.setBackground(UiDesign.shape(a,UiDesign.BG,14,UiDesign.BORDER));
        body.setGravity(Gravity.TOP|Gravity.START);form.addView(body);a.gap(form,10);''')
out = segment(out, '        form.addView(text(a,"Fecha de la nota · sin hora límite"', 
    '        ScrollView sc=new WindowLayout.DialogScroll(a);',
    '''        final LocalDate[] day={note.day};
        final String[] category={note.category};
        final int[] color={Math.max(0,Math.min(COLORS.length-1,note.color))};
        final String[] noteIcon={ItemCatalogIcon.valid(note.iconKey)};

        LinearLayout general=a.column();
        general.setBackground(UiDesign.shape(a,UiDesign.BG,18,UiDesign.BORDER));
        general.setPadding(dp(a,10),0,dp(a,10),0);
        TextView dateDetail=editorDetail(a,"");
        View chooseDate=editorRow(a,"date","Fecha de la nota",dateDetail,()->{});
        chooseDate.setContentDescription("Elegir fecha de la nota adhesiva");
        Runnable showDate=()->dateDetail.setText(
            (LocalDate.now().equals(day[0])?"Hoy":day[0].format(DateTimeFormatter.ofPattern("EEE d MMM yyyy",ES)))
            +" · Sin hora límite");
        chooseDate.setOnClickListener(v->ModernPickers.showDateForNote(a,day[0],picked->{day[0]=picked;showDate.run();}));
        general.addView(chooseDate);
        View divider=new View(a);divider.setBackgroundColor(UiDesign.BORDER);
        general.addView(divider,new LinearLayout.LayoutParams(-1,dp(a,1)));

        TextView categoryDetail=editorDetail(a,category[0]);
        View chooseCategory=editorRow(a,"folder","Categoría",categoryDetail,()->{});
        chooseCategory.setOnClickListener(v->chooseNoteCategory(a,category[0],chosen->{
            category[0]=chosen;categoryDetail.setText(chosen);
        }));
        general.addView(chooseCategory);
        form.addView(general);showDate.run();a.gap(form,12);

        TextView appearanceDetail=editorDetail(a,"");
        View appearanceRow=editorRow(a,"sticky_note","Apariencia de la nota",appearanceDetail,()->{});
        appearanceRow.setTag("note_appearance");
        appearanceRow.setBackground(UiDesign.shape(a,0xfffff5d8,16,0xffe8d7a0));
        appearanceRow.setPadding(dp(a,12),dp(a,4),dp(a,12),dp(a,4));
        Runnable showAppearance=()->{
            appearanceDetail.setText(COLOR_LABELS[color[0]]+" · "+
                (noteIcon[0].isEmpty()?"Icono automático":CourseIconPolicy.label(noteIcon[0])));
            ImageView image=(ImageView)((LinearLayout)appearanceRow).getChildAt(0);
            setNoteIcon(a,image,noteIcon[0]);
        };
        appearanceRow.setOnClickListener(v->personalize(a,title.getText().toString(),body.getText().toString(),
            day[0],category[0],color,noteIcon,showAppearance));
        form.addView(appearanceRow);showAppearance.run();a.gap(form,4);
''')
out = one(out, 
    '''        AlertDialog dialog=a.dialogBuilder().setTitle(original==null?"Crear nota":"Editar nota").setIcon(AgendaIconography.dialogIcon(a,"sticky"))
            .setView(sc).setNegativeButton("Cancelar",null).setPositiveButton("Guardar",null)''',
    '''        AlertDialog dialog=a.dialogBuilder().setCustomTitle(heading)
            .setView(sc).setNegativeButton("Cancelar",null).setPositiveButton("Guardar",null)''')
out = one(out, '''        dictate.setOnClickListener(v->VoiceQuickTask.captureText(a,"Dictar nota",''',
    '''        heading.getChildAt(2).setOnClickListener(v->dialog.dismiss());
        dictate.setOnClickListener(v->VoiceQuickTask.captureText(a,"Dictar nota",''')
out = one(out, '''        dialog.setOnShowListener(d->{
            if(original!=null)''',
    '''        dialog.setOnShowListener(d->{
            UiDesign.button(dialog.getButton(DialogInterface.BUTTON_POSITIVE),true);
            UiDesign.button(dialog.getButton(DialogInterface.BUTTON_NEGATIVE),false);
            if(original==null)editorActions(dialog);
            dialog.getButton(DialogInterface.BUTTON_NEGATIVE).setBackground(UiDesign.shape(a,UiDesign.SURFACE,16,UiDesign.BORDER));
            dialog.getButton(DialogInterface.BUTTON_NEGATIVE).setTextColor(UiDesign.MUTED);
            if(original!=null)''')

helpers = '''
    /** Native, compact title; only the single dialog header is displayed. */
    private static LinearLayout editorHeading(MainActivity a,String title){
        LinearLayout heading=a.row();heading.setGravity(Gravity.CENTER_VERTICAL);
        heading.setPadding(dp(a,20),dp(a,16),dp(a,16),dp(a,6));
        heading.addView(ApprovedPng.view(a,"sticky_note",30),new LinearLayout.LayoutParams(dp(a,34),dp(a,34)));
        TextView name=text(a,title,21,UiDesign.INK);
        LinearLayout.LayoutParams nameSpace=new LinearLayout.LayoutParams(0,-2,1);nameSpace.leftMargin=dp(a,12);
        heading.addView(name,nameSpace);
        TextView close=text(a,"×",25,UiDesign.MUTED);close.setGravity(Gravity.CENTER);
        close.setBackground(UiDesign.shape(a,UiDesign.PALE,24,0));
        close.setContentDescription("Cerrar");close.setFocusable(true);close.setClickable(true);
        heading.addView(close,new LinearLayout.LayoutParams(dp(a,44),dp(a,44)));
        return heading;
    }

    /** Keep native action accessibility/cancellation, while sharing the V2 button widths. */
    private static void editorActions(AlertDialog dialog){
        Button cancel=dialog.getButton(DialogInterface.BUTTON_NEGATIVE),save=dialog.getButton(DialogInterface.BUTTON_POSITIVE);
        if(cancel.getParent()!=save.getParent()||!(save.getParent() instanceof LinearLayout))return;
        LinearLayout bar=(LinearLayout)save.getParent();
        if(bar.getOrientation()!=LinearLayout.HORIZONTAL)return;
        for(int i=0;i<bar.getChildCount();i++){
            View child=bar.getChildAt(i);
            if(child instanceof android.widget.Space)child.setVisibility(View.GONE);
        }
        if(cancel.getLayoutParams() instanceof LinearLayout.LayoutParams && save.getLayoutParams() instanceof LinearLayout.LayoutParams){
            LinearLayout.LayoutParams left=(LinearLayout.LayoutParams)cancel.getLayoutParams();
            LinearLayout.LayoutParams right=(LinearLayout.LayoutParams)save.getLayoutParams();
            left.width=0;left.weight=1f;right.width=0;right.weight=2f;cancel.setLayoutParams(left);save.setLayoutParams(right);
        }
    }

    private static TextView editorDetail(MainActivity a,String value){
        TextView detail=a.text(value,13,UiDesign.MUTED,false);
        detail.setMaxLines(2);detail.setEllipsize(android.text.TextUtils.TruncateAt.END);
        return detail;
    }

    private static LinearLayout editorRow(MainActivity a,String icon,String name,TextView detail,Runnable action){
        LinearLayout row=a.row();row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(dp(a,2),dp(a,7),dp(a,2),dp(a,7));
        row.setMinimumHeight(dp(a,58));
        ImageView image=ApprovedPng.view(a,icon,28);image.setContentDescription(null);
        row.addView(image,new LinearLayout.LayoutParams(dp(a,34),dp(a,34)));
        LinearLayout copy=a.column();
        copy.addView(text(a,name,15,UiDesign.INK));copy.addView(detail);
        LinearLayout.LayoutParams copySpace=new LinearLayout.LayoutParams(0,-2,1);copySpace.leftMargin=dp(a,10);
        row.addView(copy,copySpace);
        TextView arrow=text(a,"›",23,UiDesign.BLUE);arrow.setGravity(Gravity.CENTER);
        row.addView(arrow,new LinearLayout.LayoutParams(dp(a,24),-2));
        row.setFocusable(true);row.setOnClickListener(v->action.run());
        return row;
    }

    private static void setNoteIcon(MainActivity a,ImageView image,String key){
        int res=ItemCatalogIcon.drawable(a,key);
        if(res!=0)image.setImageResource(res);
        else image.setImageDrawable(ApprovedPng.drawable(a,"sticky_note"));
    }

    /** The existing category registry and category editor remain the single source of truth. */
    private static void chooseNoteCategory(MainActivity a,String current,java.util.function.Consumer<String> selected){
        java.util.ArrayList<String> names=new java.util.ArrayList<>();
        int checked=-1;
        for(CategoryRegistry.Entry e:CategoryRegistry.all(a)){
            if(e.name.equalsIgnoreCase(current))checked=names.size();
            names.add(e.name);
        }
        a.dialogBuilder().setTitle("Elegir categoría")
            .setSingleChoiceItems(names.toArray(new String[0]),checked,(d,index)->{
                selected.accept(names.get(index));d.dismiss();
            })
            .setNegativeButton("Cancelar",null)
            .setPositiveButton("＋ Nueva categoría",(d,index)->a.showCategoryEditor(null,selected))
            .show();
    }

    /** Appearance is a sub-draft: back/close abandons changes; Listo commits only to the editor draft. */
    private static void personalize(MainActivity a,String title,String body,LocalDate day,String category,
                                    int[] parentColor,String[] parentIcon,Runnable changed){
        final int[] color={parentColor[0]};
        final String[] icon={parentIcon[0]};
        LinearLayout form=a.column();form.setPadding(dp(a,12),dp(a,4),dp(a,12),dp(a,8));
        LinearLayout heading=editorHeading(a,"Personalizar nota");
        TextView iconDetail=editorDetail(a,"Elegir otro icono");iconDetail.setTextColor(UiDesign.BLUE);
        LinearLayout iconRow=editorRow(a,"sticky_note",
            icon[0].isEmpty()?"Icono adaptativo":"Icono de la nota",iconDetail,()->{});
        iconRow.setTag("note_catalog_icon");
        iconRow.setPadding(dp(a,12),dp(a,6),dp(a,12),dp(a,6));
        iconRow.setBackground(UiDesign.shape(a,0xfffff8e7,16,0xffe8d7a0));
        form.addView(iconRow);a.gap(form,15);

        form.addView(text(a,"Color de la nota",16,UiDesign.INK));a.gap(form,8);
        HorizontalScrollView swatches=new HorizontalScrollView(a);swatches.setHorizontalScrollBarEnabled(false);
        LinearLayout palette=a.row();swatches.addView(palette);
        final Button[] colorButtons=new Button[COLORS.length];
        final Runnable[] refreshPreview={null};
        for(int i=0;i<COLORS.length;i++){
            final int idx=i;Button swatch=new Button(a);swatch.setText("");swatch.setMinimumWidth(0);swatch.setMinWidth(0);
            swatch.setPadding(0,0,0,0);swatch.setAllCaps(false);
            swatch.setContentDescription("Color "+COLOR_LABELS[i]);
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(a,40),dp(a,44));lp.rightMargin=dp(a,7);
            palette.addView(swatch,lp);colorButtons[i]=swatch;
            swatch.setOnClickListener(v->{color[0]=idx;refreshPreview[0].run();});
        }
        form.addView(swatches);a.gap(form,14);
        form.addView(text(a,"Vista previa",16,UiDesign.INK));a.gap(form,6);
        FrameLayout preview=new FrameLayout(a);
        form.addView(preview,new LinearLayout.LayoutParams(-1,noteHeight(a,true)+dp(a,3)));
        refreshPreview[0]=()->{
            StickyNotesStore.Note draft=new StickyNotesStore.Note();
            draft.title=title;draft.body=body;draft.day=day;draft.category=category;draft.color=color[0];draft.iconKey=icon[0];
            preview.removeAllViews();preview.addView(card(a,draft,true,false),new FrameLayout.LayoutParams(-1,-1));
            setNoteIcon(a,(ImageView)iconRow.getChildAt(0),icon[0]);
            TextView iconLabel=(TextView)((LinearLayout)iconRow.getChildAt(1)).getChildAt(0);
            iconLabel.setText(icon[0].isEmpty()?"Icono adaptativo":CourseIconPolicy.label(icon[0]));
            for(int i=0;i<colorButtons.length;i++){
                android.graphics.drawable.GradientDrawable bg=UiDesign.shape(a,COLORS[i],12,
                    i==color[0]?UiDesign.BLUE:UiDesign.BORDER);
                if(i==color[0])bg.setStroke(dp(a,2),UiDesign.BLUE);
                Button button=colorButtons[i];button.setBackground(bg);button.setSelected(i==color[0]);
                button.setText(i==color[0]?"✓":"");button.setTextColor(0xff57401f);
                button.setContentDescription("Color "+COLOR_LABELS[i]+(i==color[0]?", seleccionado":""));
            }
        };
            iconRow.setOnClickListener(v->TaskIconSheet.openNote(a,title,icon[0],chosenKey->{
                icon[0]=ItemCatalogIcon.valid(chosenKey);refreshPreview[0].run();
            }));
        refreshPreview[0].run();
        ScrollView scroll=new WindowLayout.DialogScroll(a);scroll.addView(form);
        AlertDialog dialog=a.dialogBuilder().setCustomTitle(heading)
            .setView(scroll).setPositiveButton("Listo",(d,index)->{
                parentColor[0]=color[0];parentIcon[0]=icon[0];changed.run();
            }).create();
        heading.getChildAt(2).setOnClickListener(v->dialog.dismiss());
        dialog.setOnShowListener(d->{
            Button done=dialog.getButton(DialogInterface.BUTTON_POSITIVE);
            UiDesign.button(done,true);
            if(done.getParent() instanceof LinearLayout){
                LinearLayout bar=(LinearLayout)done.getParent();
                for(int i=0;i<bar.getChildCount();i++){
                    View child=bar.getChildAt(i);
                    if(child instanceof android.widget.Space)child.setVisibility(View.GONE);
                }
            }
            if(done.getLayoutParams() instanceof LinearLayout.LayoutParams){
                LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)done.getLayoutParams();
                lp.width=-1;lp.weight=0;done.setLayoutParams(lp);
            }
        });
        dialog.show();
    }
'''
out = one(out, '\n    public static void showEditor(MainActivity a,StickyNotesStore.Note original){',
    '\n' + helpers + '\n    public static void showEditor(MainActivity a,StickyNotesStore.Note original){')

# Protect the existing data and dictation paths.
for token in (
    'VoiceQuickTask.captureText(a,"Dictar nota"',
    'dialog.setOnDismissListener(d->VoiceQuickTask.closeFor(a));',
    'StickyNotesStore.get(a).save(note)',
    'StickyNotesStore.get(a).delete(original.id)',
    'note.day=day[0];note.category=category[0];note.color=color[0];note.iconKey=noteIcon[0];',
    'StickyNotesWidget.refresh(a.getApplicationContext())',
    'if(name.isEmpty()){title.setError("Escribe un título para tu nota.");return;}',
    'new android.text.InputFilter.LengthFilter(90)',
    'new android.text.InputFilter.LengthFilter(2000)'
):
    if token not in out:
        raise RuntimeError("Existing note behavior lost: "+token)
assert out.count('form.addView(preview') == 1
assert out.count('TaskIconSheet.openNote(') == 1
assert 'Nueva nota adhesiva' not in out
if "--check" not in sys.argv:
    p.write_text(out,encoding="utf-8")
print("NOTE_EDITOR_COMPACT_READY: title, voice, date/category, one appearance sub-draft, real preview and original save/remove paths")
