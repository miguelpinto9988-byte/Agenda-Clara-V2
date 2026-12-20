package pe.agendaclara.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.Dialog;
import android.content.Context;
import android.view.inputmethod.InputMethodManager;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.GradientDrawable;
import android.text.Editable;
import android.text.InputType;
import android.text.TextUtils;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.widget.BaseAdapter;
import android.widget.EditText;
import android.widget.GridView;
import android.widget.HorizontalScrollView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.function.Consumer;

/** Shared catalog picker. Choosing an icon changes the editor draft through its callback. */
final class TaskIconSheet {
    private static final int BLUE=0xff286bc9, PALE=0xffeaf4ff, EDGE=0xffdbe7f6;
    private static final int INK=0xff172b48, MUTED=0xff4e6683, WHITE=0xfffbfdff;
    private static final String ALL="Todos los íconos", SUBJECTS="Materias", TASKS="Tareas y plazos", NOTES="Notas y organización";
    private static final String[] QUICK={"entrega","vencimiento","prioridad","anotacion","pendientes","recordatorio","preparar","revisar"};
    private static final String[] NOTE_QUICK={"nota_adhesiva","idea","borrador","referencia","anotacion","diario","recorte","etiqueta"};
    private final Activity a;
    private final String[] quickKeys;
    private final String resetKey;
    private final Dialog dialog;
    private final Consumer<String> result;
    private final ArrayList<Item> catalog=new ArrayList<>(), visible=new ArrayList<>();
    private final LinkedHashSet<String> categories=new LinkedHashSet<>();
    private String category=ALL, selected;
    private boolean openCatalog;
    private final String suggested;
    private final EditText search;
    private final TextView count, confirm, allLink;
    private final LinearLayout chips, suggestion;
    private final GridView grid;
    private final BaseAdapter adapter;

    static void open(Activity a,String title,String previous,Consumer<String> selection){
        openFor(a,title,previous,"tarea",null,"","Usar predeterminado",selection);
    }
    static void openNote(Activity a,String title,String previous,Consumer<String> selection){
        openFor(a,title,previous,"nota",null,"","Usar predeterminado",selection);
    }
    static void openCourse(Activity a,String course,String previous,String suggested,Consumer<String> selection){
        openFor(a,course,previous,"curso",suggested,CourseIconPolicy.AUTO,"Usar sugerencia",selection);
    }
    private static void openFor(Activity a,String title,String previous,String kind,String suggested,String reset,String resetLabel,Consumer<String> selection){
        if(a.isFinishing()||a.isDestroyed()||selection==null)return;
        new TaskIconSheet(a,title,previous,kind,suggested,reset,resetLabel,selection).show();
    }
    private TaskIconSheet(Activity a,String title,String previous,String kind,String forcedSuggestion,String reset,String resetLabel,Consumer<String> selection){
        this.a=a;result=selection;selected=previous==null?"":previous;resetKey=reset;
        boolean note="nota".equals(kind), course="curso".equals(kind);
        quickKeys=note?NOTE_QUICK:course?java.util.Arrays.copyOfRange(CourseIconPolicy.OPTIONS,0,8):QUICK;
        for(int i=0;i<CourseIconPolicy.OPTIONS.length;i++)add(CourseIconPolicy.OPTIONS[i],CourseIconPolicy.LABELS[i],SUBJECTS);
        for(String[] row:AgendaIconCatalogData.ENTRIES)add(row[0],row[1],row[2]);
        suggested=forcedSuggestion!=null?forcedSuggestion:suggest(title,note);
        dialog=new Dialog(a);dialog.requestWindowFeature(Window.FEATURE_NO_TITLE);
        LinearLayout root=column();root.setPadding(dp(16),dp(9),dp(16),dp(12));
        root.setBackground(shape(WHITE,0,26));root.setFocusableInTouchMode(true);
        View handle=new View(a);handle.setBackground(shape(0xffbacbe0,0,6));
        LinearLayout.LayoutParams hp=new LinearLayout.LayoutParams(dp(40),dp(4));hp.gravity=Gravity.CENTER;hp.bottomMargin=dp(6);
        root.addView(handle,hp);
        LinearLayout header=row();TextView heading=label("Elegir ícono",23,INK,true);
        header.addView(heading,new LinearLayout.LayoutParams(0,dp(44),1));
        TextView close=pill("×",false);close.setContentDescription("Cerrar selector de íconos");
        header.addView(close,new LinearLayout.LayoutParams(dp(44),dp(44)));close.setOnClickListener(v->dialog.dismiss());
        root.addView(header);
        if(title!=null&&!title.trim().isEmpty()){
            TextView subtitle=label(title,12,MUTED,false);subtitle.setSingleLine();subtitle.setEllipsize(TextUtils.TruncateAt.END);
            root.addView(subtitle);
        }
        LinearLayout searchBox=row();searchBox.setBackground(shape(PALE,EDGE,13));searchBox.setPadding(dp(11),0,dp(3),0);
        search=new EditText(a);search.setTextSize(15);search.setTextColor(INK);search.setHintTextColor(MUTED);
        search.setHint("Buscar íconos");search.setContentDescription("Buscar íconos");
        search.setSingleLine();search.setInputType(InputType.TYPE_CLASS_TEXT);search.setBackgroundColor(Color.TRANSPARENT);
        search.setPadding(dp(2),0,dp(2),0);search.setGravity(Gravity.CENTER_VERTICAL);
        TextView clear=pill("×",false);clear.setContentDescription("Borrar búsqueda");clear.setVisibility(View.INVISIBLE);
        clear.setOnClickListener(v->search.setText(""));
        searchBox.addView(search,new LinearLayout.LayoutParams(0,dp(46),1));
        searchBox.addView(clear,new LinearLayout.LayoutParams(dp(44),dp(44)));root.addView(searchBox,gap(-1,-2,8));
        HorizontalScrollView chipScroll=new HorizontalScrollView(a);chipScroll.setHorizontalScrollBarEnabled(false);
        chips=row();chipScroll.addView(chips);root.addView(chipScroll,gap(-1,dp(45),4));
        suggestion=row();suggestion.setBackground(shape(PALE,EDGE,14));suggestion.setPadding(dp(10),dp(3),dp(8),dp(3));
        Item tip=find(suggested);
        if(tip!=null){
            suggestion.addView(icon(tip),new LinearLayout.LayoutParams(dp(49),dp(49)));
            LinearLayout copy=column();copy.setPadding(dp(9),0,0,0);
            copy.addView(label("Sugerido para "+(course?"este curso":"esta "+kind),11,BLUE,true));
            copy.addView(label(tip.label,16,INK,true));
            suggestion.addView(copy,new LinearLayout.LayoutParams(0,-2,1));
            suggestion.setContentDescription("Sugerido: "+tip.label);suggestion.setFocusable(true);
            suggestion.setOnClickListener(v->{selected=tip.key;adapterChanged();});
        }
        root.addView(suggestion,gap(-1,dp(57),2));
        LinearLayout top=row();count=label("",13,MUTED,true);count.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        top.addView(count,new LinearLayout.LayoutParams(0,dp(40),1));
        allLink=label("Catálogo completo ›",12,BLUE,true);
        top.addView(allLink,new LinearLayout.LayoutParams(-2,dp(44)));
        allLink.setOnClickListener(v->{openCatalog=true;setCategory(ALL);});
        root.addView(top);
        grid=new GridView(a);grid.setNumColumns(a.getResources().getConfiguration().screenWidthDp>=360?4:3);
        grid.setHorizontalSpacing(dp(5));grid.setVerticalSpacing(dp(5));grid.setStretchMode(GridView.STRETCH_COLUMN_WIDTH);
        adapter=new BaseAdapter(){
            public int getCount(){return visible.size();}
            public Object getItem(int position){return visible.get(position);}
            public long getItemId(int position){return position;}
            public View getView(int position,View reuse,ViewGroup parent){
                final Item item=visible.get(position);
                final boolean active=item.key.equals(selected);
                LinearLayout tile=column();tile.setGravity(Gravity.CENTER);
                tile.setLayoutParams(new android.widget.AbsListView.LayoutParams(-1,dp(88)));
                tile.setBackground(shape(active?PALE:0xfff2f7fe,active?BLUE:EDGE,13));
                tile.addView(icon(item),new LinearLayout.LayoutParams(dp(45),dp(45)));
                TextView text=label(item.label+(active?" ✓":""),10,INK,true);
                text.setGravity(Gravity.CENTER);text.setMaxLines(2);tile.addView(text,new LinearLayout.LayoutParams(-1,-2));
                tile.setContentDescription(item.label+(active?", seleccionado":""));tile.setFocusable(true);
                tile.setOnClickListener(v->{
                    selected=item.key;
                    InputMethodManager ime=(InputMethodManager)a.getSystemService(Context.INPUT_METHOD_SERVICE);
                    if(ime!=null)ime.hideSoftInputFromWindow(search.getWindowToken(),0);
                    adapterChanged();
                });
                return tile;
            }
        };
        grid.setAdapter(adapter);
        root.addView(grid,new LinearLayout.LayoutParams(-1,0,1));
        LinearLayout footer=row();
        TextView resetButton=label(resetLabel,12,MUTED,true);
        resetButton.setOnClickListener(v->apply(resetKey));resetButton.setFocusable(true);
        footer.addView(resetButton,new LinearLayout.LayoutParams(0,dp(46),1));
        confirm=pill("Usar ícono",true);
        confirm.setOnClickListener(v->{String key=choice();if(!key.isEmpty())apply(key);});
        footer.addView(confirm,new LinearLayout.LayoutParams(-2,dp(46)));
        root.addView(footer,gap(-1,dp(46),5));
        dialog.setContentView(root);
        search.addTextChangedListener(new TextWatcher(){
            public void beforeTextChanged(CharSequence value,int start,int count,int after){}
            public void onTextChanged(CharSequence value,int start,int before,int count){
                clear.setVisibility(value.length()==0?View.INVISIBLE:View.VISIBLE);refresh();
            }
            public void afterTextChanged(Editable value){}
        });
        refreshChips();refresh();root.requestFocus();
    }
    private void show(){
        Window w=dialog.getWindow();
        if(w!=null){w.setGravity(Gravity.BOTTOM);w.setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));
            w.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE|WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN);}
        dialog.show();
        if(w!=null)w.setLayout(-1,Math.round(a.getResources().getDisplayMetrics().heightPixels*.84f));
    }
    private void refreshChips(){
        chips.removeAllViews();
        addChip("Todos",ALL);addChip("Materias",SUBJECTS);addChip("Tareas",TASKS);addChip("Notas",NOTES);
        TextView more=pill(!ALL.equals(category)&&!SUBJECTS.equals(category)&&!TASKS.equals(category)&&!NOTES.equals(category)?category+" ›":"Más ›",false);
        more.setContentDescription("Categoría de íconos");chips.addView(more,new LinearLayout.LayoutParams(-2,dp(42)));
        more.setOnClickListener(v->{String[] labels=categories.toArray(new String[0]);
            new AlertDialog.Builder(a,R.style.DialogTheme).setTitle("Categoría de íconos").setItems(labels,(d,i)->setCategory(labels[i])).show();});
    }
    private void addChip(String title,String key){
        TextView chip=pill(title,key.equals(category));
        chip.setOnClickListener(v->{openCatalog=true;setCategory(key);});
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-2,dp(42));p.rightMargin=dp(5);chips.addView(chip,p);
    }
    private void setCategory(String name){category=name;refreshChips();refresh();}
    private void refresh(){
        String q=TaskIconSearch.normalize(search.getText());
        boolean quick=q.isEmpty()&&ALL.equals(category)&&!openCatalog;
        visible.clear();
        if(quick){for(String key:quickKeys){Item i=find(key);if(i!=null)visible.add(i);}}
        else{
            for(Item i:catalog)if((ALL.equals(category)||i.category.equals(category))&&(q.isEmpty()||rank(i,q)>0))visible.add(i);
            if(!q.isEmpty())visible.sort((x,y)->Integer.compare(rank(y,q),rank(x,q)));
        }
        count.setText(quick?"Accesos rápidos":visible.isEmpty()?"No hay íconos que coincidan":visible.size()+(visible.size()==1?" ícono":" íconos"));
        allLink.setVisibility(quick?View.VISIBLE:View.GONE);
        suggestion.setVisibility(quick&&!suggested.isEmpty()?View.VISIBLE:View.GONE);
        grid.setSelection(0);adapterChanged();
    }
    private void adapterChanged(){
        adapter.notifyDataSetChanged();
        String key=choice();
        confirm.setEnabled(!key.isEmpty());
        confirm.setAlpha(key.isEmpty()?.55f:1f);
        Item item=find(key);
        confirm.setText(item==null?"Usar ícono":(!selected.isEmpty()&&item.label.length()<=16?"Usar "+item.label:
            selected.isEmpty()?"Usar sugerido":"Usar ícono"));
    }
    private String choice(){
        if(find(selected)!=null)return selected;
        if(!TaskIconSearch.normalize(search.getText()).isEmpty())return "";
        return suggested;
    }
    private void apply(String key){dialog.dismiss();result.accept(key);}
    private void add(String key,String title,String category){
        int id=AgendaSubjectIcons.drawable(a,key);
        if(id!=0){catalog.add(new Item(key,title,category,id));categories.add(category);}
    }
    private Item find(String key){for(Item i:catalog)if(i.key.equals(key))return i;return null;}
    private String suggest(String title,boolean note){
        if(TaskIconSearch.normalize(title).isEmpty())return "";
        Item best=null;int score=0;
        for(Item i:catalog){
            if(i.key.equals("general")||!TaskIconSearch.phrase(title,i.label))continue;
            int n=TaskIconSearch.normalize(i.label).length()+((note?NOTES:SUBJECTS).equals(i.category)?50:0);
            if(n>score){score=n;best=i;}
        }
        if(best!=null)return best.key;
        if(!note&&TaskIconSearch.phrase(title,"entregar")&&find("entrega")!=null)return "entrega";
        return "";
    }
    private int rank(Item i,String q){return TaskIconSearch.rank(i.key,i.label,i.category,q);}
    private int dp(int n){return UiDesign.dp(a,n);}
    private LinearLayout column(){LinearLayout v=new LinearLayout(a);v.setOrientation(LinearLayout.VERTICAL);return v;}
    private LinearLayout row(){LinearLayout v=new LinearLayout(a);v.setGravity(Gravity.CENTER_VERTICAL);return v;}
    private LinearLayout.LayoutParams gap(int w,int h,int top){LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(w,h);p.topMargin=dp(top);return p;}
    private TextView label(String s,int size,int c,boolean bold){
        TextView t=new TextView(a);t.setText(s);t.setTextSize(size);t.setTextColor(c);t.setGravity(Gravity.CENTER_VERTICAL);
        if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD);return t;
    }
    private TextView pill(String label,boolean active){
        TextView t=label(label,13,active?Color.WHITE:BLUE,true);t.setGravity(Gravity.CENTER);
        t.setPadding(dp(10),0,dp(10),0);t.setBackground(shape(active?BLUE:PALE,0,14));t.setFocusable(true);return t;
    }
    private GradientDrawable shape(int fill,int edge,int radius){
        GradientDrawable d=new GradientDrawable();d.setColor(fill);d.setCornerRadius(dp(radius));
        if(edge!=0)d.setStroke(dp(1),edge);return d;
    }
    private ImageView icon(Item i){
        ImageView v=new ImageView(a);v.setScaleType(ImageView.ScaleType.FIT_CENTER);
        v.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);v.setImageResource(i.res);return v;
    }
    private static final class Item{
        final String key,label,category;final int res;
        Item(String k,String l,String c,int r){key=k;label=l;category=c;res=r;}
    }
}
