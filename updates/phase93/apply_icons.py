#!/usr/bin/env python3
"""Install the approved individually drawn transparent artwork on the reconstructed app."""
from pathlib import Path
import sys,hashlib,json,re,shutil
from PIL import Image
HERE=Path(__file__).resolve().parent
ROOT=Path(sys.argv[1] if len(sys.argv)>1 else 'AgendaClara')/'app/src/main'
JAVA=ROOT/'java/pe/agendaclara/app'
RES=ROOT/'res'
PNG=RES/'drawable-nodpi'
PNG.mkdir(exist_ok=True)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
manifest=json.loads((HERE/'assets.json').read_text())
assert len(manifest)==54, f"Expected 54 independently sourced icons, got {len(manifest)}"
for key,item in manifest.items():
    assert re.fullmatch(r'[a-z0-9_]+',key),key
    p=HERE/'icons'/(key+'.png')
    assert sha(p)==item['sha256'],p
    with Image.open(p) as im:
        assert list(im.size)==item['pixels'] and im.mode=='RGBA' and im.getchannel('A').getextrema()[0]==0,p
    shutil.copyfile(p,PNG/('agenda_art_'+key+'.png'))

# No atlases, source rectangles, masks or generated composites are used at runtime.
ALIASES={
    'Inicio':'home','Estudio':'book','Tareas':'task','Calendario':'date','Más':'more',
    'calendar':'date','calendar_task':'date','calendar_note':'date','device-calendar':'date','device_calendar':'date',
    'schedule':'events','class_schedule':'events','today_jump':'today','voice_calendar':'date','time':'clock','voice_clock':'clock',
    'notes':'syllabus','voice_notes':'task','sticky_note':'sticky','category':'folder','notification':'bell','notifications':'bell',
    'reminder-settings':'bell','voice_bell':'bell','repetition':'repeat','save':'done','check':'task','voice_check':'done',
    'google-calendar':'google','google_calendar':'google','widget_art_manual':'task','widget_manual':'task','widget_art_voice':'mic','widget_voice':'mic',
    'voice_microphone':'mic','voice_waveform':'mic','widgets':'panels','settings':'gear','grid':'panels','color':'palette',
    'photo':'camera','manual':'edit','study':'cat_estudios','graduation':'cat_estudios','event':'events',
    'health':'cat_salud','projects':'cat_proyectos','work':'cat_trabajo','personal':'cat_personal',
    'travel':'cat_viajes','finance':'cat_finanzas','sport':'cat_deporte','leisure':'cat_ocio',
    'food':'cat_comida','family':'cat_familia','other':'cat_otros',
    'cat_study':'cat_estudios','cat_health':'cat_salud','cat_projects':'cat_proyectos','cat_work':'cat_trabajo',
    'cat_personal':'cat_personal','cat_travel':'cat_viajes','cat_finance':'cat_finanzas','cat_sport':'cat_deporte',
    'cat_leisure':'cat_ocio','cat_food':'cat_comida','cat_family':'cat_familia','cat_other':'cat_otros',
    'trophy':'achievements','progress':'achievements','goal':'goals','weather':'weather',
}
for k in manifest:ALIASES[k]=k
assert all(k in manifest for k in ALIASES.values())
switch='\n'.join(f'            case "{k}": return R.drawable.agenda_art_{v};' for k,v in ALIASES.items())
(JAVA/'AgendaIconography.java').write_text('''package pe.agendaclara.app;

/** Resolves a semantic role to an independently packaged transparent image. */
final class AgendaIconography {
    private AgendaIconography() {}
    static int id(String key) {
        if (key == null) return 0;
        switch (key) {
'''+switch+'''
            default: return 0;
        }
    }
    static android.widget.ImageView decorative(android.content.Context context, String role, int size) {
        android.widget.ImageView icon = ApprovedPng.view(context, role, size);
        icon.setContentDescription(null);
        icon.setImportantForAccessibility(android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        return icon;
    }
    static void trailing(android.widget.TextView field, String role, int dp) {
        android.graphics.drawable.Drawable image = ApprovedPng.drawable(field.getContext(), role);
        int size=UiDesign.dp(field.getContext(),dp);
        image.setBounds(0,0,size,size);
        field.setCompoundDrawablesRelative(null,null,image,null);
        field.setCompoundDrawablePadding(UiDesign.dp(field.getContext(),8));
    }
}
''',encoding='utf-8')
def mutate(file, fn):
    p=JAVA/file;s=p.read_text();t=fn(s);assert t!=s,file;p.write_text(t,encoding='utf-8')
def change(file, replacements):
    def replace(s):
        for a,b in replacements:
            if a not in s:raise RuntimeError(f'{file}: Missing {a[:160]!r}')
            s=s.replace(a,b,1)
        return s
    mutate(file, replace)
change('ApprovedPng.java',[
 ('String resource="ic_ref_"+key(name);','''int artwork=AgendaIconography.id(name);
        if(artwork!=0){
            Drawable choice=c.getDrawable(artwork);
            if(choice!=null)return choice.mutate();
        }
        String resource="ic_ref_"+key(name);'''),
 ('if(b.getContentDescription()==null)b.setContentDescription(b.getText());','// Button text remains Android\'s accessible label, even when it changes.')
])
(JAVA/'AgendaReliefIcons.java').write_text('''package pe.agendaclara.app;

import android.widget.ImageView;

/** Shows the standalone artwork for navigation and recurring home actions. */
final class AgendaReliefIcons {
    private AgendaReliefIcons() {}
    static void show(ImageView view, String role) {
        String key = "link".equals(role) ? "whatsapp" : "notes".equals(role) ? "sticky" : role;
        view.setScaleType(ImageView.ScaleType.FIT_CENTER);
        view.setImageDrawable(ApprovedPng.drawable(view.getContext(),key));
    }
}
''',encoding='utf-8')

def action_roles(s):
    begin=s.index('    public static void actionIcon(');end=s.index('    public static ImageView icon(',begin)
    return s[:begin]+r'''    public static void actionIcon(Button b,String caption) {
        if(caption==null||caption.equals("＋"))return; // keep the primary plus control intact
        String s=caption.toLowerCase(java.util.Locale.ROOT);
        String role=null;
        if(s.contains("whatsapp"))role="whatsapp";
        else if(s.contains("google calendar"))role="google-calendar";
        else if(s.contains("limpieza")||s.contains("borrar mensajes"))role="clean";
        else if(s.contains("papelera")||s.contains("borrar tarea")||s.contains("eliminar"))role="trash";
        else if(s.contains("restaurar")||s.contains("recuperar"))role="restore";
        else if(s.contains("cifrada")||s.contains("contraseña"))role="security";
        else if(s.contains("exportar")||s.contains("copia de seguridad"))role="backup";
        else if(s.contains("permiso")||s.contains("acceso de lectura"))role="permission";
        else if(s.contains("pegar texto")||s.contains("intérprete"))role="paste";
        else if(s.contains("mis grupos")||s.contains("vincular"))role="link";
        else if(s.contains("propuestas"))role="inbox";
        else if(s.contains("editar"))role="edit";
        else if(s.contains("guardar")||s.contains("confirmar e incorporar"))role="done";
        else if(s.contains("nueva subtarea")||s.contains("agregar otro día")||s.contains("nuevo horario"))role="add";
        else if(s.contains("gestionar subtareas")||s.contains("todas las tareas")||s.contains("nueva actividad"))role="task";
        else if(s.contains("categor")||s.startsWith("gestionar"))role="folder";
        else if(s.contains("repetir")||s.contains("repetición"))role="repeat";
        else if(s.contains("recordatorio")||s.contains("aviso")||s.contains("notificac"))role="bell";
        else if(s.contains("preferencia"))role="gear";
        else if(s.contains("ir a hoy"))role="today";
        else if(s.contains("calendario")||s.contains("fecha"))role="date";
        else if(s.startsWith("hora")||s.contains("elegir hora"))role="clock";
        else if(s.contains("buscar"))role="search";
        else if(s.contains("galería")||s.contains("cambiar imagen"))role="gallery";
        else if(s.contains("foto")||s.contains("subir imagen"))role="camera";
        else if(s.contains("widget"))role="panels";
        else if(s.contains("sílabo")||s.contains("licencias"))role="syllabus";
        else if(s.contains("examen")||s.contains("evaluación"))role="exam";
        else if(s.contains("manualmente"))role="edit";
        else if(s.contains("horario")||s.contains("clase"))role="events";
        else if(s.contains("curso"))role="book";
        else if(s.contains("tarea rápida")||s.contains("grabar"))role="mic";
        if(role==null)return;
        // Replace a legacy emoji/glyph, never the label or the tap target.
        String clean=caption.replaceFirst("^[＋+✎☑▣◎▧⚑♻🔒🔑]\\s+", "");
        if(!clean.equals(caption))b.setText(clean);
        ApprovedPng.button(b,role,18);
    }
''' + s[end:]
mutate('UiDesign.java',action_roles)

change('MiDiaHeaderView.java',[('logo.setImageResource(R.drawable.ic_app)','logo.setImageResource(R.drawable.agenda_art_launcher3d)')])
change('MiDiaQuickActions.java',[('"save", () -> activity.openEditor','"task", () -> activity.openEditor')])
change('MainActivity.java',[
 ('icon.setImageResource(R.drawable.ic_app)','icon.setImageResource(R.drawable.agenda_art_launcher3d)'),
 ('ModernGlyph.view(this,"date",ModernGlyph.BLUE,24)','AgendaIconography.decorative(this,"date",24)'),
 ('ModernGlyph.view(this,"bell",ModernGlyph.AMBER,24)','AgendaIconography.decorative(this,"bell",24)'),
 ('Button newTask=button("＋ Nueva",()->showCreationMenu());','Button newTask=button("Nueva",()->showCreationMenu());\n                ApprovedPng.button(newTask,"add",15);'),
 ('Button reminderButton=button("",()->{});box.addView(reminderButton);','Button reminderButton=button("",()->{});ApprovedPng.button(reminderButton,"bell",19);box.addView(reminderButton);'),
 ('row.addView(button("Editar",()->{for(AlertDialog d:new ArrayList<>(dialogs))if(d.isShowing())d.dismiss();handler.post(()->showCategoryEditor(entry.name,edited->showCategories()));}));','''Button edit=button("Editar",()->{for(AlertDialog d:new ArrayList<>(dialogs))if(d.isShowing())d.dismiss();handler.post(()->showCategoryEditor(entry.name,edited->showCategories()));});
                edit.setMinimumWidth(0);edit.setMinWidth(0);edit.setPadding(dp(5),dp(6),dp(5),dp(6));
                edit.setCompoundDrawablePadding(dp(3));edit.setSingleLine(true);edit.setTextSize(12);
                row.addView(edit,new LinearLayout.LayoutParams(dp(76),-2));
                categoryInfo.setMinimumWidth(dp(62));'''),
 ('row.addView(button("×",()->dialogBuilder().setTitle("Eliminar "+entry.name)','Button removeCategory=button("×",()->dialogBuilder().setTitle("Eliminar "+entry.name)'),
 ('                    }).show()));\n            }else row.addView(text("  Fija",12,MUTED,false));','''                    }).show());
                removeCategory.setMinimumWidth(0);removeCategory.setMinWidth(0);removeCategory.setPadding(0,0,0,0);
                removeCategory.setContentDescription("Eliminar categoría "+entry.name);
                row.addView(removeCategory,new LinearLayout.LayoutParams(dp(46),-2));
            }else row.addView(text("  Fija",12,MUTED,false));'''),
 ('.setTitle("Detalle de tarea").setView(scroll)', '.setTitle("Detalle de tarea").setIcon(ApprovedPng.drawable(this,"task")).setView(scroll)'),
 ('.setTitle("Nueva subtarea").setView(wrap)', '.setTitle("Nueva subtarea").setIcon(ApprovedPng.drawable(this,"add")).setView(wrap)'),
 ('.setTitle("Papelera · "+entries.size()+" tareas").setView(scroller)', '.setTitle("Papelera · "+entries.size()+" tareas").setIcon(ApprovedPng.drawable(this,"trash")).setView(scroller)'),
 ('.setTitle(exporting?"Crear copia cifrada":"Restaurar copia cifrada")', '.setTitle(exporting?"Crear copia cifrada":"Restaurar copia cifrada").setIcon(ApprovedPng.drawable(this,exporting?"security":"restore"))'),
 ('.setTitle("Limpieza de datos")', '.setTitle("Limpieza de datos").setIcon(ApprovedPng.drawable(this,"clean"))'),
 ('.setTitle("Licencias y fuentes").setView(scroll)', '.setTitle("Licencias y fuentes").setIcon(ApprovedPng.drawable(this,"syllabus")).setView(scroll)'),
 ('.setTitle("Aviso personalizado").setView(wrap)', '.setTitle("Aviso personalizado").setIcon(ApprovedPng.drawable(this,"bell")).setView(wrap)'),
 ('.setTitle("¿Cuándo te aviso?").setMultiChoiceItems', '.setTitle("¿Cuándo te aviso?").setIcon(ApprovedPng.drawable(this,"bell")).setMultiChoiceItems')
])
# Use drawables with explicit intrinsic dimensions for titles, unlike the full-size masters.
p=JAVA/'AgendaIconography.java'
p.write_text(p.read_text().replace('    static void trailing(','''    static android.graphics.drawable.Drawable dialogIcon(android.content.Context context,String role) {
        android.graphics.drawable.LayerDrawable result=new android.graphics.drawable.LayerDrawable(
            new android.graphics.drawable.Drawable[]{ApprovedPng.drawable(context,role)});
        int side=UiDesign.dp(context,28);
        result.setLayerSize(0,side,side);
        result.setLayerGravity(0,android.view.Gravity.FILL);
        return result;
    }
    static void trailing('''))
p=JAVA/'MainActivity.java'
s=p.read_text()
s=re.sub(r'\.setIcon\(ApprovedPng\.drawable\(this,([^)]*)\)\)',r'.setIcon(AgendaIconography.dialogIcon(this,\1))',s)
for needle,arg in [
 ('body.addView(search);gap(body,8);\n        reviewList','body.addView(search);gap(body,8);\n        reviewList'),
]:
 if needle in s:
  s=s.replace(needle,'AgendaIconography.trailing(search,"search",19);\n        '+arg,1)
for regex in [r'(search\.setContentDescription\("Buscar[^"\n]*"\);)']:
 # Apply to search fields, but not selectors or editable task names.
 s=re.sub(regex,lambda m:m[1]+'\n        AgendaIconography.trailing(search,"search",19);',s)
p.write_text(s)
change('ModernPickers.java',[
 ('.setTitle(title).setView(scroll(a,content))','.setTitle(title).setIcon(AgendaIconography.dialogIcon(a,title.contains("hora")?"clock":title.contains("categor")?"folder":"date")).setView(scroll(a,content))'),
 ('ModernGlyph.view(a,"date",BLUE,24)','AgendaIconography.decorative(a,"date",24)'),
 ('Button clock=chip(a,"◷  Reloj",true),keyboard=chip(a,"⌨  Teclado",false);','''Button clock=chip(a,"Reloj",true),keyboard=chip(a,"Teclado",false);
        ApprovedPng.button(clock,"clock",14);ApprovedPng.button(keyboard,"keyboard",14);''')
])
change('ModernRepeat.java',[
 ('.setTitle("Repetición del aviso")','.setTitle("Repetición del aviso").setIcon(AgendaIconography.dialogIcon(a,"repeat"))'),
 ('.setTitle("Repetición personalizada")','.setTitle("Repetición personalizada").setIcon(AgendaIconography.dialogIcon(a,"repeat"))')
])
change('ScheduleActivity.java',[
 ('ModernGlyph.view(this,icon,ModernGlyph.BLUE,28)','AgendaIconography.decorative(this,icon,28)'),
 ('heading.contains("manual")?"manual"','heading.contains("manual")?"edit"'),
 ('remove.setImageResource(android.R.drawable.ic_menu_delete);\n                remove.setImageTintList(ColorStateList.valueOf(RED));','''remove.setImageDrawable(ApprovedPng.drawable(this,"trash"));
                remove.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
                remove.setPadding(dp(11),dp(11),dp(11),dp(11));'''),
 ('.setTitle("Colores del horario")','.setTitle("Colores del horario").setIcon(AgendaIconography.dialogIcon(this,"palette"))'),
 ('.setTitle("Personalizar color del curso")','.setTitle("Personalizar color del curso").setIcon(AgendaIconography.dialogIcon(this,"palette"))'),
 ('.setTitle("Agregar día al curso")','.setTitle("Agregar día al curso").setIcon(AgendaIconography.dialogIcon(this,"events"))')
])
change('SyllabusImportActivity.java',[
 ('b.setText(text);UiDesign.button(b,primary);return b;','b.setText(text);UiDesign.button(b,primary);UiDesign.actionIcon(b,text);return b;'),
 ('.setTitle("¿A qué curso corresponde este sílabo?")','.setTitle("¿A qué curso corresponde este sílabo?").setIcon(AgendaIconography.dialogIcon(this,"syllabus"))'),
 ('.setTitle("Elegir curso y horario")','.setTitle("Elegir curso y horario").setIcon(AgendaIconography.dialogIcon(this,"exam"))'),
 ('.setTitle("Confirmar "+count+" evaluaciones")','.setTitle("Confirmar "+count+" evaluaciones").setIcon(AgendaIconography.dialogIcon(this,"syllabus"))')
])
change('CategorySymbolChooser.java',[
 ('.setTitle(existing==null?"Crear categoría":"Editar categoría")','.setTitle(existing==null?"Crear categoría":"Editar categoría").setIcon(AgendaIconography.dialogIcon(a,"folder"))')
])
change('StickyNotesUi.java',[
 ('.setTitle(original==null?"Crear nota":"Editar nota")','.setTitle(original==null?"Crear nota":"Editar nota").setIcon(AgendaIconography.dialogIcon(a,"sticky"))')
])
change('PhotoConfigActivity.java',[
 ('choose.setText("Cambiar imagen");UiDesign.button(choose,false);','choose.setText("Cambiar imagen");UiDesign.button(choose,false);ApprovedPng.button(choose,"gallery",21);'),
 ('save.setText("Guardar widget");UiDesign.button(save,true);','save.setText("Guardar widget");UiDesign.button(save,true);ApprovedPng.button(save,"done",20);')
])
# Keep notification small icons unchanged: the launcher uses an adaptive 108 dp canvas.
adaptive=RES/'mipmap-anydpi-v26'
adaptive.mkdir(exist_ok=True)
(adaptive/'agenda_launcher.xml').write_text('''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/agenda_launcher_background" />
    <foreground android:drawable="@drawable/agenda_art_launcher3d" />
</adaptive-icon>
''')
(RES/'values'/'agenda_iconography.xml').write_text('''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="agenda_launcher_background">#124CDC</color>
</resources>
''')
legacy=RES/'mipmap-nodpi';legacy.mkdir(exist_ok=True)
shutil.copyfile(PNG/'agenda_art_launcher3d.png',legacy/'agenda_launcher.png')
f=ROOT/'AndroidManifest.xml'
raw=f.read_text()
a='android:icon="@drawable/ic_app"'
assert raw.count(a)==1
f.write_text(raw.replace(a,'android:icon="@mipmap/agenda_launcher" android:roundIcon="@mipmap/agenda_launcher"'))

# Match the approved action semantics (create is not a completed-task check).
change('CreationChoices.java',[('"Nueva tarea","Registrar una actividad","save"','"Nueva tarea","Registrar una actividad","task"')])
change('ScheduleActivity.java',[
 ('TextView symbol=txt("▧  Imagen del horario",20,BLUE,true);symbol.setGravity(Gravity.CENTER);symbol.setPadding(dp(14),dp(45),dp(14),dp(45));symbol.setBackground(outline(PALE,18));c.addView(symbol);space(c,14);','''LinearLayout imageHint=row();
        imageHint.setGravity(Gravity.CENTER);imageHint.setPadding(dp(14),dp(45),dp(14),dp(45));
        imageHint.setBackground(outline(PALE,18));
        LinearLayout.LayoutParams galleryIcon=new LinearLayout.LayoutParams(dp(26),dp(26));
        galleryIcon.rightMargin=dp(8);
        imageHint.addView(AgendaIconography.decorative(this,"gallery",24),galleryIcon);
        imageHint.addView(txt("Imagen del horario",20,BLUE,true));
        c.addView(imageHint);space(c,14);''')
])

# Make the new relief legible without enlarging the 44 dp notification button.
change('MiDiaHeaderView.java',[
 ('FrameLayout.LayoutParams picture = new FrameLayout.LayoutParams(dp(24), dp(24), Gravity.CENTER);',
  'int iconSize = "bell".equals(iconName) ? 28 : 24;\n        FrameLayout.LayoutParams picture = new FrameLayout.LayoutParams(dp(iconSize), dp(iconSize), Gravity.CENTER);')
])
change('ApprovedPng.java',[
 ('int size=UiDesign.dp(b.getContext(),iconDp+4);',
  'int opticalExtra=AgendaIconography.id(name)==R.drawable.agenda_art_bell?2:0;\n        int size=UiDesign.dp(b.getContext(),iconDp+4+opticalExtra);')
])

# A large transparent margin made some independent artwork look half-sized
# in Android compound buttons. Fit visible art inside the existing icon box.
# Source PNGs and the button tap targets remain unchanged.
optical=[]
for key in manifest:
    if key in {'launcher3d','bell','whatsapp','google'}:
        continue
    with Image.open(PNG/('agenda_art_'+key+'.png')) as im:
        l,t,r,b=im.getchannel('A').point(lambda a:255 if a>63 else 0).getbbox()
        w,h=im.size
        if max(r-l,b-t)/max(w,h)<.75:
            optical.append((key,w,h,l,t,r,b))
assert all(any(x[0]==name for x in optical) for name in
           ('search','gallery','keyboard','add','edit','cat_personal','cat_ocio','cat_proyectos'))
metrics='\n'.join('            if (id == R.drawable.agenda_art_%s) return new OpticalIcon(art, %d,%d,%d,%d,%d,%d);'%row for row in optical)
component='''
    /** Measured on individual PNGs; no bitmap slicing, filtering or extra decode. */
    static android.graphics.drawable.Drawable fit(int id, android.graphics.drawable.Drawable art) {
'''+metrics+'''
        return art;
    }
    private static final class OpticalIcon extends android.graphics.drawable.Drawable {
        private final android.graphics.drawable.Drawable art;
        private final int w,h,l,t,r,b;
        OpticalIcon(android.graphics.drawable.Drawable art,int w,int h,int l,int t,int r,int b){
            this.art=art;this.w=w;this.h=h;this.l=l;this.t=t;this.r=r;this.b=b;
            art.setFilterBitmap(true);
        }
        @Override public int getIntrinsicWidth(){return art.getIntrinsicWidth();}
        @Override public int getIntrinsicHeight(){return art.getIntrinsicHeight();}
        @Override protected void onBoundsChange(android.graphics.Rect bounds){
            float fullCanvasFit=Math.min((float)bounds.width()/w,(float)bounds.height()/h);
            float scale=Math.min(fullCanvasFit*1.72f,
                Math.min(bounds.width()*.80f/(r-l),bounds.height()*.80f/(b-t)));
            if(scale<=0f){art.setBounds(0,0,0,0);return;}
            float x=bounds.exactCenterX()-(l+r)*.5f*scale;
            float y=bounds.exactCenterY()-(t+b)*.5f*scale;
            art.setBounds(Math.round(x),Math.round(y),Math.round(x+w*scale),Math.round(y+h*scale));
        }
        @Override public void draw(android.graphics.Canvas c){
            int checkpoint=c.save();c.clipRect(getBounds());art.draw(c);c.restoreToCount(checkpoint);
        }
        @Override public void setAlpha(int alpha){art.setAlpha(alpha);invalidateSelf();}
        @Override public void setColorFilter(android.graphics.ColorFilter f){art.setColorFilter(f);invalidateSelf();}
        @Override public int getOpacity(){return android.graphics.PixelFormat.TRANSLUCENT;}
    }
'''
p=JAVA/'AgendaIconography.java'
raw=p.read_text()
assert raw.endswith('}\n')
p.write_text(raw[:-2]+component+'}\n',encoding='utf-8')
change('ApprovedPng.java',[
 ('if(choice!=null)return choice.mutate();','if(choice!=null)return AgendaIconography.fit(artwork,choice.mutate());')
])
print('PASS: optical size compensation for',len(optical),'transparent icons without changing layouts')


# Keep native buttons and their touch targets. A start-aligned compound drawable
# and label form one contiguous group; a centered label did not move the drawable.
change('ApprovedPng.java',[
 ('b.setCompoundDrawablesRelative(d,null,null,null);\n        b.setCompoundDrawablePadding(UiDesign.dp(b.getContext(),10));',
  '''pair(b,d,5,14);
    }
    static void pair(Button b,Drawable d,int gapDp,int minSp){
        b.setCompoundDrawablesRelative(d,null,null,null);
        b.setGravity(android.view.Gravity.START|android.view.Gravity.CENTER_VERTICAL);
        b.setCompoundDrawablePadding(UiDesign.dp(b.getContext(),gapDp));
        float minTextPx=android.util.TypedValue.applyDimension(
            android.util.TypedValue.COMPLEX_UNIT_SP,minSp,b.getResources().getDisplayMetrics());
        if(b.getTextSize()<minTextPx)b.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,minTextPx);''')
])
change('MainActivity.java',[
 ('chip.setCompoundDrawablePadding(dp(11));','chip.setCompoundDrawablePadding(dp(5));')
])
change('ModernPickers.java',[
 ('ApprovedPng.button(clock,"clock",14);ApprovedPng.button(keyboard,"keyboard",14);',
  '''ApprovedPng.button(clock,"clock",20);ApprovedPng.button(keyboard,"keyboard",20);
        clock.setTextSize(15);keyboard.setTextSize(15);
        clock.setPaddingRelative(dp(a,7),0,dp(a,5),0);
        keyboard.setPaddingRelative(dp(a,7),0,dp(a,5),0);'''),
 ('label(a,"Hora límite de entrega",13,MUTED)','label(a,"Hora límite de entrega",15,MUTED)'),
 ('TextView text=label(a,"   "+chosen,15,UiDesign.accentInk(color));\n            card.addView(text,new LinearLayout.LayoutParams(0,-2,1));',
  '''TextView text=label(a,chosen,15,UiDesign.accentInk(color));
            LinearLayout.LayoutParams categoryText=new LinearLayout.LayoutParams(0,-2,1);
            categoryText.setMarginStart(dp(a,6));card.addView(text,categoryText);''')
])
change('ScheduleActivity.java',[
 ('separate.setCompoundDrawablesRelative(remove,null,null,null);','ApprovedPng.pair(separate,remove,5,14);'),
 ('together.setCompoundDrawablesRelative(check,null,null,null);','ApprovedPng.pair(together,check,5,14);')
])
print('PASS: shared icon-label spacing for action buttons and compact pickers')

# Resolutions from the three unmodified baseline passes.
change('ModernPickers.java',[
 ('LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,dp(a,48),1);\n            p.setMargins(dp(a,3),0,dp(a,3),0);quick.addView(b,p);',
  '''LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,dp(a,48),b==choose?1.5f:1f);
            b.setMinWidth(0);b.setPaddingRelative(dp(a,3),0,dp(a,3),0);
            p.setMargins(dp(a,2),0,dp(a,2),0);quick.addView(b,p);'''),
 ('dialWrap.addView(dial,new LinearLayout.LayoutParams(dp(a,244),dp(a,244)));',
  '''final int[] dialSize={dp(a,244)};
        dialWrap.addView(dial,new LinearLayout.LayoutParams(dialSize[0],dialSize[0]));'''),
 ('FrameLayout.LayoutParams lp=new FrameLayout.LayoutParams(dp(a,38),dp(a,38));\n                lp.leftMargin=dp(a,122-19+(int)Math.round(91*Math.cos(theta)));\n                lp.topMargin=dp(a,122-19+(int)Math.round(91*Math.sin(theta)));',
  '''int diameter=dialSize[0], hit=Math.min(dp(a,38),diameter/5);
                float radius=Math.min(diameter*.373f,(diameter-hit)/2f);
                FrameLayout.LayoutParams lp=new FrameLayout.LayoutParams(hit,hit);
                lp.leftMargin=Math.round((diameter-hit)/2f+(float)(radius*Math.cos(theta)));
                lp.topMargin=Math.round((diameter-hit)/2f+(float)(radius*Math.sin(theta)));'''),
 ('am.setOnClickListener(v->{pm[0]=false;redraw[0].run();});',
  '''dialWrap.addOnLayoutChangeListener((view,left,top,right,bottom,oldLeft,oldTop,oldRight,oldBottom)->{
            int width=right-left;
            if(width<=0)return;
            int target=Math.min(dp(a,244),width);
            if(target==dialSize[0])return;
            dialSize[0]=target;
            dial.setLayoutParams(new LinearLayout.LayoutParams(target,target));
            redraw[0].run();
        });
        am.setOnClickListener(v->{pm[0]=false;redraw[0].run();});''')
])
change('CategorySymbolChooser.java',[
 ('for(int i=0;i<SYMBOLS.length;i++){\n            if(i%3==0)symbols.addView(linear(a,true));',
  '''android.content.res.Configuration display=a.getResources().getConfiguration();
        final int columns=(display.screenWidthDp<=360||display.fontScale>=1.12f)?2:3;
        for(int i=0;i<SYMBOLS.length;i++){
            if(i%columns==0)symbols.addView(linear(a,true));'''),
 ('TextView label=text(a,LABELS[i],12,UiDesign.INK);label.setGravity(Gravity.CENTER);',
  'TextView label=text(a,LABELS[i],14,UiDesign.INK);label.setGravity(Gravity.CENTER);')
])
change('CalendarVisuals.java',[
 ('LinearLayout chip=a.row();chip.setGravity(Gravity.CENTER);',
  '''android.content.res.Configuration display=a.getResources().getConfiguration();
        boolean stacked=display.screenWidthDp<=360||display.fontScale>=1.12f;
        LinearLayout chip=stacked?a.column():a.row();chip.setGravity(Gravity.CENTER);
        LinearLayout artwork=stacked?a.row():chip;artwork.setGravity(Gravity.CENTER);'''),
 ('if("calendar_both".equals(icon)){icon(a,chip,"calendar_task",18);icon(a,chip,"calendar_note",18);}\n        else icon(a,chip,icon,24);\n        TextView title=a.text(name,11,MainActivity.INK,true);title.setSingleLine(true);\n        chip.addView(title);',
  '''if("calendar_both".equals(icon)){
            icon(a,artwork,"task",18);
            icon(a,artwork,"sticky",18);
        }else{
            String role="calendar_task".equals(icon)?"task":"calendar_note".equals(icon)?"sticky":icon;
            icon(a,artwork,role,stacked?20:24);
        }
        if(stacked)chip.addView(artwork,new LinearLayout.LayoutParams(-1,a.dp(20)));
        TextView title=a.text(name,12,MainActivity.INK,true);title.setSingleLine(true);
        LinearLayout.LayoutParams titleSpace=new LinearLayout.LayoutParams(-2,-2);
        if(!stacked)titleSpace.setMarginStart(a.dp(4));
        chip.addView(title,titleSpace);'''),
])
change('MainActivity.java',[
 ('for(Button b:new Button[]{today,tomorrow,dateBtn}){b.setMinWidth(0);b.setPadding(dp(5),0,dp(5),0);LinearLayout.LayoutParams quickParams=new LinearLayout.LayoutParams(0,dp(48),1);quickParams.setMargins(dp(4),0,dp(4),dp(4));b.setTextSize(UiPreferences.scaled(this,12));quick.addView(b,quickParams);}\n        ModernGlyph.button(dateBtn,"date",ModernGlyph.BLUE,19);',
  '''boolean narrowDate=getResources().getConfiguration().screenWidthDp<=360
            ||getResources().getConfiguration().fontScale>=1.12f;
        for(Button b:new Button[]{today,tomorrow,dateBtn}){
            b.setMinWidth(0);b.setPadding(dp(5),0,dp(5),0);
            b.setTextSize(UiPreferences.scaled(this,14));
            if(b==dateBtn&&narrowDate)dateSection.addView(b,new LinearLayout.LayoutParams(-1,dp(48)));
            else{
                LinearLayout.LayoutParams quickParams=new LinearLayout.LayoutParams(0,dp(48),b==dateBtn?1.7f:1f);
                quickParams.setMargins(dp(4),0,dp(4),dp(4));quick.addView(b,quickParams);
            }
        }
        ModernGlyph.button(dateBtn,"date",ModernGlyph.BLUE,19);'''),
])
print('PASS: responsive time dial, date controls, category symbols and calendar legend')
# Screenshot-based follow-up: keep numeric labels above their own flexible wheels.
change('ModernPickers.java',[
 ('''        numeric.addView(label(a,"Hora",14,INK));
        numeric.addView(hours,new LinearLayout.LayoutParams(dp(a,82),dp(a,120)));
        numeric.addView(label(a,"Min",14,INK));
        numeric.addView(minutes,new LinearLayout.LayoutParams(dp(a,82),dp(a,120)));''',
  '''        numeric.setPaddingRelative(dp(a,4),0,dp(a,4),0);
        for(int i=0;i<2;i++){
            LinearLayout field=column(a);field.setGravity(Gravity.CENTER_HORIZONTAL);
            TextView fieldLabel=label(a,i==0?"Hora":"Minutos",14,INK);
            fieldLabel.setGravity(Gravity.CENTER);
            field.addView(fieldLabel,new LinearLayout.LayoutParams(-1,-2));
            field.addView(i==0?hours:minutes,new LinearLayout.LayoutParams(-1,dp(a,96)));
            LinearLayout.LayoutParams fieldParams=new LinearLayout.LayoutParams(0,-2,1);
            fieldParams.setMarginStart(dp(a,4));fieldParams.setMarginEnd(dp(a,4));
            numeric.addView(field,fieldParams);
        }'''),
 ('int target=Math.min(dp(a,244),width);','int target=Math.min(dp(a,244),width-dp(a,16));\n            if(target<=0)return;')
])
