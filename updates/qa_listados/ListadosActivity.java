package pe.agendaclara.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import java.util.ArrayList;
import java.util.Locale;
import org.json.JSONObject;

/** Approved V5 collection, one checklist and editor; no categories or alternate modes. */
public final class ListadosActivity extends Activity {
    private static final int INK=0xff152646,MUTED=0xff61718a,BLUE=0xff3b5ff1,BG=0xfff7f9fd,EDGE=0xffd9e3f4;
    private static final int[] ACCENTS={0xff258168,0xff4269bb,0xffac6b32,0xffa34d71,0xff7863ad};
    private static final int[] TINTS={0xffe3f2e7,0xffe7edfd,0xfff9ecdd,0xffffeef2,0xfff1edfd};
    private LinearLayout body, root;
    private ScrollView scroll;
    private String selected=null, query="";
    private ListaStore.Collection draft=null;
    private EditText editorName, addField;
    private boolean isEditing, newDraft;
    static void open(Activity a){a.startActivity(new Intent(a,ListadosActivity.class));}
    private int dp(float d){return Math.round(d*getResources().getDisplayMetrics().density);}
    private int colorIndex(ListaStore.Collection c){return Math.max(0,Math.min(ACCENTS.length-1,c.accent));}
    private GradientDrawable shape(int tint,int radius,int border){
        GradientDrawable b=new GradientDrawable();b.setColor(tint);b.setCornerRadius(dp(radius));if(border!=0)b.setStroke(dp(1),border);return b;
    }
    private LinearLayout column(){LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.VERTICAL);return l;}
    private LinearLayout row(){LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.HORIZONTAL);l.setGravity(Gravity.CENTER_VERTICAL);return l;}
    private TextView text(String s,int sz,int color,boolean bold){TextView t=new TextView(this);t.setText(s);t.setTextSize(sz);t.setTextColor(color);if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD);return t;}
    private void wide(LinearLayout p,View v){p.addView(v,new LinearLayout.LayoutParams(-1,-2));}
    private void gap(LinearLayout p,int h){p.addView(new View(this),new LinearLayout.LayoutParams(1,dp(h)));}
    private void pad(View v,int p){v.setPadding(dp(p),dp(p),dp(p),dp(p));}
    private Button button(String label,boolean primary,Runnable click){
        Button b=new Button(this);b.setText(label);b.setAllCaps(false);b.setTextSize(13);b.setTextColor(primary?Color.WHITE:BLUE);
        b.setMinimumWidth(0);b.setMinWidth(0);b.setMinHeight(dp(44));b.setBackground(shape(primary?BLUE:0xffeaf0ff,13,primary?0:EDGE));
        b.setOnClickListener(v->click.run());return b;
    }
    private LinearLayout panel(int bg){LinearLayout p=column();pad(p,12);p.setBackground(shape(bg,17,EDGE));return p;}
    private static String suggest(String title,String saved){
        if(CourseIconPolicy.valid(saved))return saved;
        String n=" "+TaskIconSearch.normalize(title)+" ";
        String[][] aliases={{"compras","compras","supermercado","mercado"},{"portafolio","materiales","clase","utiles","colegio","universidad"},{"viaje","viaje","equipaje","maleta"},{"estudio_concentrado","estudio","estudiar"},{"preparar_cafe","cafe"}};
        for(String[] group:aliases)if(CourseIconPolicy.valid(group[0]))for(int i=1;i<group.length;i++)if(n.contains(" "+group[i]+" "))return group[0];
        String h=HabitIconCatalog.suggest(title);if(!"rutina".equals(h)&&CourseIconPolicy.valid(h))return h;
        for(String[] r:AgendaIconCatalogData.ENTRIES)if(TaskIconSearch.phrase(title,r[1])&&CourseIconPolicy.valid(r[0]))return r[0];
        String subject=CourseIconPolicy.suggested(title);
        return !"general".equals(subject)&&CourseIconPolicy.valid(subject)?subject:"checklist";
    }
    private ImageView picture(String title,String icon,int size){
        ImageView v=new ImageView(this);int res=AgendaSubjectIcons.drawable(this,suggest(title,icon));
        v.setImageResource(res!=0?res:R.drawable.ic_agenda_listados);v.setScaleType(ImageView.ScaleType.FIT_CENTER);
        v.setContentDescription(null);v.setLayoutParams(new LinearLayout.LayoutParams(dp(size),dp(size)));return v;
    }
    private ImageView badge(int d){ImageView v=new ImageView(this);v.setImageResource(R.drawable.ic_agenda_listados);v.setContentDescription("Listados");v.setLayoutParams(new LinearLayout.LayoutParams(dp(d),dp(d)));return v;}
    private EditText field(String hint,String value){
        EditText e=new EditText(this);e.setTextSize(15);e.setTextColor(INK);e.setHintTextColor(MUTED);e.setHint(hint);e.setText(value);
        e.setSingleLine(true);e.setPadding(dp(12),dp(9),dp(12),dp(9));e.setBackground(shape(Color.WHITE,13,EDGE));e.setMinHeight(dp(46));return e;
    }
    private TextWatcher watcher(Runnable r){return new TextWatcher(){public void beforeTextChanged(CharSequence s,int st,int c,int a){} public void onTextChanged(CharSequence s,int st,int before,int c){r.run();} public void afterTextChanged(Editable e){}};}
    private void frame(String title,Runnable back){
        root=column();root.setBackgroundColor(BG);root.setFocusableInTouchMode(true);
        LinearLayout head=row();pad(head,12);head.setBackgroundColor(Color.WHITE);
        Button b=button("‹",false,back);b.setContentDescription("Volver");head.addView(b,new LinearLayout.LayoutParams(dp(44),dp(44)));
        TextView label=text(title,21,INK,true);label.setPadding(dp(10),0,dp(5),0);head.addView(label,new LinearLayout.LayoutParams(0,-2,1));
        if(!isEditing&&selected==null)head.addView(badge(38));wide(root,head);
        scroll=new ScrollView(this);scroll.setFillViewport(true);body=column();pad(body,14);
        scroll.addView(body,new ScrollView.LayoutParams(-1,-2));root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        setContentView(root);WindowLayout.apply(this,root);root.requestFocus();
    }
    private void toast(String s){Toast.makeText(this,s,Toast.LENGTH_SHORT).show();}
    @Override protected void onCreate(Bundle b){
        super.onCreate(b);
        if(b!=null){selected=b.getString("selected");query=b.getString("query","");String raw=b.getString("draft");
            if(raw!=null)try{draft=ListaStore.Collection.read(new JSONObject(raw));newDraft=b.getBoolean("newDraft");isEditing=true;}catch(Exception ignored){}
        }
        if(isEditing&&draft!=null)editor(draft,newDraft);else if(selected!=null)detail(selected,0);else collection();
    }
    @Override protected void onSaveInstanceState(Bundle b){
        b.putString("selected",selected);b.putString("query",query);
        if(isEditing&&draft!=null){readName();appendUncommitted(draft);try{b.putString("draft",draft.json().toString());}catch(Exception ignored){}b.putBoolean("newDraft",newDraft);}
        super.onSaveInstanceState(b);
    }
    @Override protected void onDestroy(){VoiceQuickTask.closeFor(this);super.onDestroy();}
    @Override public void onBackPressed(){if(isEditing)askDiscard();else if(selected!=null)collection();else finish();}
    private void collection(){
        selected=null;draft=null;isEditing=false;frame("Listados",this::finish);
        EditText search=field("Buscar un listado",query);wide(body,search);gap(body,16);
        LinearLayout grid=column();wide(body,grid);
        Runnable rebuild=()->{
            query=search.getText().toString();grid.removeAllViews();
            try{
                ArrayList<ListaStore.Collection> found=new ArrayList<>();String q=TaskIconSearch.normalize(query);
                for(ListaStore.Collection c:ListaStore.all(this))if(TaskIconSearch.normalize(c.name).contains(q))found.add(c);
                wide(grid,text("Mis listados · "+found.size(),17,INK,true));gap(grid,12);
                int span=getResources().getConfiguration().screenWidthDp>=600?3:2;
                LinearLayout line=null;int count=found.size()+1;
                for(int j=0;j<count;j++){
                    if(j%span==0){line=row();line.setGravity(Gravity.TOP);wide(grid,line);}
                    View tile=j<found.size()?cover(found.get(j)):createTile();
                    LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(190),1);lp.rightMargin=dp(6);lp.leftMargin=dp(6);lp.bottomMargin=dp(12);line.addView(tile,lp);
                }
                for(int j=count%span;j>0&&j<span;j++)line.addView(new View(this),new LinearLayout.LayoutParams(0,1,1));
            }catch(IllegalStateException e){wide(grid,text(e.getMessage(),14,INK,true));}
        };
        search.addTextChangedListener(watcher(rebuild));rebuild.run();
    }
    private ProgressBar progress(int full,int done,int color){
        ProgressBar p=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);p.setMax(Math.max(1,full));p.setProgress(done);
        p.setProgressTintList(ColorStateList.valueOf(color));p.setProgressBackgroundTintList(ColorStateList.valueOf(0xffcddfe0));p.setContentDescription(done+" de "+full+" completados");return p;
    }
    private View cover(ListaStore.Collection c){
        int k=colorIndex(c);LinearLayout p=panel(TINTS[k]);p.setElevation(dp(1));TextView mark=text("━",18,ACCENTS[k],true);wide(p,mark);
        ImageView art=picture(c.name,c.icon,66);LinearLayout.LayoutParams ap=new LinearLayout.LayoutParams(dp(66),dp(66));ap.gravity=Gravity.CENTER; p.addView(art,ap);
        TextView name=text(c.name,15,INK,true);name.setMaxLines(2);p.addView(name,new LinearLayout.LayoutParams(-1,0,1));wide(p,text(c.count()+" de "+c.items.size(),12,ACCENTS[k],true));
        p.addView(progress(c.items.size(),c.count(),ACCENTS[k]),new LinearLayout.LayoutParams(-1,dp(7)));
        p.setContentDescription(c.name+", "+c.count()+" de "+c.items.size()+" completados");p.setOnClickListener(v->detail(c.id,0));p.setFocusable(true);return p;
    }
    private View createTile(){
        LinearLayout p=panel(0xffeef3fc);p.setGravity(Gravity.CENTER);TextView plus=text("+",35,BLUE,true);plus.setGravity(Gravity.CENTER);wide(p,plus);
        TextView n=text("Nuevo listado",15,INK,true);n.setGravity(Gravity.CENTER);wide(p,n);p.setOnClickListener(v->editor(new ListaStore.Collection(),true));p.setFocusable(true);return p;
    }
    private void detail(String id,int y){
        selected=id;draft=null;isEditing=false;
        ListaStore.Collection c;
        try{c=ListaStore.get(this,id);}catch(IllegalStateException e){frame("Listados",this::collection);wide(body,text(e.getMessage(),14,INK,true));return;}
        if(c==null){collection();return;}frame(c.name,this::collection);int k=colorIndex(c);
        LinearLayout summary=row();pad(summary,12);summary.setBackground(shape(TINTS[k],17,EDGE));summary.addView(picture(c.name,c.icon,66));
        LinearLayout info=column();info.setPadding(dp(10),0,0,0);wide(info,text(c.count()+" de "+c.items.size()+" completados",16,INK,true));
        info.addView(progress(c.items.size(),c.count(),ACCENTS[k]),new LinearLayout.LayoutParams(-1,dp(8)));
        wide(info,text((c.items.size()-c.count())+" pendientes",12,ACCENTS[k],true));summary.addView(info,new LinearLayout.LayoutParams(0,-2,1));
        Button more=button("•••",false,()->new AlertDialog.Builder(this,R.style.DialogTheme).setItems(new String[]{"Editar listado","Eliminar listado"},(d,which)->{
            if(which==0)editor(c.copy(),false);else confirmDelete(c);
        }).show());more.setContentDescription("Opciones del listado");summary.addView(more,new LinearLayout.LayoutParams(dp(44),dp(44)));wide(body,summary);gap(body,16);
        LinearLayout list=panel(Color.WHITE);wide(body,list);
        if(c.items.isEmpty())wide(list,text("Añade el primer elemento.",14,MUTED,false));
        for(ListaStore.Item item:c.items){
            LinearLayout line=row();line.setMinimumHeight(dp(63));line.setPadding(dp(4),dp(6),dp(4),dp(6));if(item.done)line.setBackground(shape(0xffeff8f2,11,0));
            line.addView(picture(item.name,item.icon,44));TextView label=text(item.name,15,item.done?MUTED:INK,true);label.setPadding(dp(10),0,dp(5),0);
            if(item.done)label.setPaintFlags(label.getPaintFlags()|Paint.STRIKE_THRU_TEXT_FLAG);
            line.addView(label,new LinearLayout.LayoutParams(0,-2,1));CheckBox check=new CheckBox(this);check.setChecked(item.done);check.setButtonTintList(ColorStateList.valueOf(ACCENTS[k]));
            check.setContentDescription(item.name+(item.done?", completado":", pendiente"));line.addView(check);
            check.setOnCheckedChangeListener((v,done)->{item.done=done;try{ListaStore.save(this,c);detail(id,scroll.getScrollY());}catch(IllegalStateException e){item.done=!done;toast(e.getMessage());detail(id,scroll.getScrollY());}});
            label.setOnClickListener(v->check.setChecked(!check.isChecked()));label.setOnLongClickListener(v->{editItem(c,item);return true;});
            wide(list,line);
        }
        gap(body,13);addInput(body,"Añadir elemento…",c,false);gap(body,12);
        wide(body,button("↻  Reiniciar listado",false,()->new AlertDialog.Builder(this,R.style.DialogTheme).setTitle("¿Reiniciar el listado?").setMessage("Se desmarcarán los elementos sin eliminarlos.").setNegativeButton("Cancelar",null).setPositiveButton("Reiniciar",(d,w)->{
            for(ListaStore.Item item:c.items)item.done=false;persist(c,()->detail(c.id,0));
        }).show()));
        scroll.post(()->scroll.scrollTo(0,y));
    }
    private void editItem(ListaStore.Collection c,ListaStore.Item item){
        EditText e=field("Nombre",item.name);
        new AlertDialog.Builder(this,R.style.DialogTheme).setTitle("Editar elemento").setView(e).setNegativeButton("Cancelar",null).setPositiveButton("Guardar",(d,w)->{
            String name=e.getText().toString().trim();if(name.isEmpty()){toast("Escribe un nombre.");return;}item.name=name;persist(c,()->detail(c.id,0));
        }).show();
    }
    private void confirmDelete(ListaStore.Collection c){new AlertDialog.Builder(this,R.style.DialogTheme).setTitle("¿Eliminar listado?").setMessage(c.name).setNegativeButton("Cancelar",null).setPositiveButton("Eliminar",(d,w)->{try{ListaStore.remove(this,c.id);collection();}catch(IllegalStateException e){toast(e.getMessage());}}).show();}
    private void readName(){if(editorName!=null&&draft!=null)draft.name=editorName.getText().toString().trim();}
    private void askDiscard(){
        new AlertDialog.Builder(this,R.style.DialogTheme).setTitle("¿Salir sin guardar?").setNegativeButton("Continuar editando",null).setPositiveButton("Salir",(d,w)->{
            VoiceQuickTask.closeFor(this);String returnTo=newDraft?null:selected;draft=null;isEditing=false;if(returnTo==null)collection();else detail(returnTo,0);
        }).show();
    }
    private void editor(ListaStore.Collection c,boolean isNew){
        draft=c;isEditing=true;newDraft=isNew;frame(isNew?"Nuevo listado":"Editar listado",this::askDiscard);
        int k=colorIndex(c);LinearLayout name=row();pad(name,12);name.setBackground(shape(TINTS[k],17,EDGE));
        ImageView art=picture(c.name,c.icon,65);name.addView(art);LinearLayout fields=column();fields.setPadding(dp(10),0,0,0);
        wide(fields,text("Nombre del listado",12,MUTED,true));editorName=field("Nombre",c.name);wide(fields,editorName);gap(fields,4);
        wide(fields,button("Cambiar icono y color",false,()->{readName();appendUncommitted(c);chooseStyle(c);}));name.addView(fields,new LinearLayout.LayoutParams(0,-2,1));wide(body,name);
        editorName.addTextChangedListener(watcher(()->{readName();int res=AgendaSubjectIcons.drawable(this,suggest(c.name,c.icon));art.setImageResource(res!=0?res:R.drawable.ic_agenda_listados);}));
        gap(body,22);wide(body,text("Elementos",17,INK,true));gap(body,9);
        LinearLayout list=panel(Color.WHITE);wide(body,list);
        if(c.items.isEmpty())wide(list,text("Escribe o dicta lo que quieras incluir.",13,MUTED,false));
        for(ListaStore.Item item:new ArrayList<>(c.items)){
            LinearLayout line=row();line.addView(picture(item.name,item.icon,42));TextView title=text(item.name,15,INK,true);title.setPadding(dp(10),0,0,0);line.addView(title,new LinearLayout.LayoutParams(0,-2,1));
            Button remove=button("×",false,()->{readName();appendUncommitted(c);c.items.remove(item);editor(c,isNew);});remove.setContentDescription("Quitar "+item.name);line.addView(remove,new LinearLayout.LayoutParams(dp(44),dp(44)));wide(list,line);gap(list,4);
            title.setOnClickListener(v->{readName();appendUncommitted(c);EditText e=field("Elemento",item.name);new AlertDialog.Builder(this,R.style.DialogTheme).setTitle("Editar elemento").setView(e).setNegativeButton("Cancelar",null).setPositiveButton("Guardar",(d,w)->{if(!e.getText().toString().trim().isEmpty())item.name=e.getText().toString().trim();editor(c,isNew);}).show();});
        }
        gap(body,13);addInput(body,"Escribe un elemento…",c,true);gap(body,10);wide(body,text("Puedes escribir o dictar varios elementos.",12,MUTED,false));gap(body,18);
        wide(body,button("Guardar listado",true,()->{
            readName();appendUncommitted(c);if(c.name.isEmpty()){editorName.setError("Escribe el nombre del listado");return;}
            persist(c,()->{draft=null;isEditing=false;detail(c.id,0);});
        }));
    }
    private void chooseStyle(ListaStore.Collection c){
        new AlertDialog.Builder(this,R.style.DialogTheme).setTitle("Personalizar listado").setItems(new String[]{"Icono","Color"},(d,w)->{
            if(w==0)TaskIconSheet.openHabit(this,c.name,c.icon,key->{c.icon=key==null?"":key;editor(c,newDraft);});
            else new AlertDialog.Builder(this,R.style.DialogTheme).setTitle("Color del listado").setSingleChoiceItems(new String[]{"Verde","Azul","Ámbar","Rosa","Violeta"},colorIndex(c),(a,which)->{c.accent=which;a.dismiss();editor(c,newDraft);}).setNegativeButton("Cancelar",null).show();
        }).show();
    }
    private void addInput(LinearLayout parent,String hint,ListaStore.Collection c,boolean creating){
        LinearLayout input=row();pad(input,4);input.setBackground(shape(Color.WHITE,14,EDGE));EditText e=field(hint,"");e.setBackgroundColor(Color.TRANSPARENT);input.addView(e,new LinearLayout.LayoutParams(0,-2,1));addField=e;
        Button voice=button("🎙",false,()->VoiceQuickTask.captureText(this,"Dictar elementos","Di los elementos que quieres agregar.",spoken->{
            if(!isFinishing()&&e.isAttachedToWindow()){String old=e.getText().toString().trim();String normalized=spoken.replaceAll("(?i)\\s+y\\s+",", ");e.setText(old.isEmpty()?normalized:old+", "+normalized);e.setSelection(e.length());e.requestFocus();}
        }));voice.setContentDescription("Dictar elementos");input.addView(voice,new LinearLayout.LayoutParams(dp(46),dp(44)));
        Button plus=button("+",true,()->{
            String raw=e.getText().toString();if(raw.trim().isEmpty())return;
            if(creating)readName();int priorSize=c.items.size();addElements(c,raw);e.setText("");
            if(creating)editor(c,newDraft);else {try{ListaStore.save(this,c);detail(c.id,scroll.getScrollY());}catch(IllegalStateException ex){while(c.items.size()>priorSize)c.items.remove(c.items.size()-1);toast(ex.getMessage());e.setText(raw);}}
        });plus.setContentDescription("Añadir elementos");LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(44),dp(44));lp.leftMargin=dp(4);input.addView(plus,lp);wide(parent,input);
        e.setOnEditorActionListener((v,action,event)->{if(action==android.view.inputmethod.EditorInfo.IME_ACTION_DONE){plus.performClick();return true;}return false;});
        e.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_DONE);
    }
    private void appendUncommitted(ListaStore.Collection c){
        if(addField!=null){String value=addField.getText().toString();if(!value.trim().isEmpty()){addElements(c,value);addField.setText("");}}
    }
    private static void addElements(ListaStore.Collection c,String raw){
        // Commas and semicolons are explicit separators; keep multiword items intact.
        for(String token:raw.split("[,;\\n]+")){String n=token.trim();if(n.isEmpty())continue;ListaStore.Item i=new ListaStore.Item();i.name=n;c.items.add(i);}
    }
    private void persist(ListaStore.Collection c,Runnable done){try{ListaStore.save(this,c);done.run();}catch(IllegalStateException e){toast(e.getMessage());}}
}
