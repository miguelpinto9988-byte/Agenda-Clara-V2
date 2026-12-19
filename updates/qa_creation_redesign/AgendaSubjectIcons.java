package pe.agendaclara.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.AdapterView;
import android.widget.ArrayAdapter;
import android.widget.BaseAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.Spinner;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.function.Consumer;

/** Reusable picker. Only installed, original drawable artwork is selectable. */
public final class AgendaSubjectIcons {
    private AgendaSubjectIcons(){}
    public static boolean isKey(String key){return CourseIconPolicy.valid(key);}
    public static int drawable(Context context,String key){
        if(key==null||key.isEmpty())return 0;
        if(AgendaIconCatalogData.has(key))return IconografiaFase26.drawable(context,"ic_agenda_"+key);
        return CourseIconPolicy.valid(key)?IconografiaFase26.drawable(context,"ic_subject_"+key):0;
    }
    public static void pick(Activity activity,String currentKey,Consumer<String> selection){
        pick(activity,"Ícono",currentKey,"Usar ícono predeterminado","",selection);
    }
    static void pick(Activity activity,String title,String currentKey,String resetLabel,String resetValue,Consumer<String> selection){
        if(activity.isFinishing()||activity.isDestroyed()||selection==null)return;
        LinearLayout root=new LinearLayout(activity);root.setOrientation(LinearLayout.VERTICAL);
        int pad=UiDesign.dp(activity,12);root.setPadding(pad,pad,pad,pad);
        AlertDialog dialog=new AlertDialog.Builder(activity,R.style.DialogTheme).setTitle(title)
            .setView(root).setNegativeButton("Cancelar",null).create();
        Button reset=new Button(activity);reset.setText(resetLabel);reset.setAllCaps(false);
        reset.setMinHeight(UiDesign.dp(activity,48));UiDesign.button(reset,false);
        reset.setOnClickListener(v->{dialog.dismiss();selection.accept(resetValue);});
        root.addView(reset,new LinearLayout.LayoutParams(-1,-2));
        EditText search=new EditText(activity);search.setHint("Buscar íconos");
        search.setSingleLine(true);search.setTextColor(UiDesign.INK);
        root.addView(search,new LinearLayout.LayoutParams(-1,-2));
        ArrayList<Item> available=new ArrayList<>();
        for(int i=0;i<CourseIconPolicy.OPTIONS.length;i++){
            String key=CourseIconPolicy.OPTIONS[i];
            int res=drawable(activity,key);
            if(res!=0)available.add(new Item(key,CourseIconPolicy.LABELS[i],"Materias",res));
        }
        LinkedHashSet<String> categories=new LinkedHashSet<>();
        categories.add("Todos los íconos");categories.add("Materias");
        for(String[] row:AgendaIconCatalogData.ENTRIES){
            int res=drawable(activity,row[0]);
            if(res!=0){available.add(new Item(row[0],row[1],row[2],res));categories.add(row[2]);}
        }
        Spinner category=new Spinner(activity);
        category.setContentDescription("Categoría de íconos");
        ArrayAdapter<String> spinnerAdapter=new ArrayAdapter<>(activity,android.R.layout.simple_spinner_item,new ArrayList<>(categories));
        spinnerAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        category.setAdapter(spinnerAdapter);
        root.addView(category,new LinearLayout.LayoutParams(-1,UiDesign.dp(activity,48)));
        TextView feedback=new TextView(activity);feedback.setTextColor(UiDesign.INK);
        feedback.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        root.addView(feedback,new LinearLayout.LayoutParams(-1,-2));
        ListView list=new ListView(activity);list.setDivider(null);list.setItemsCanFocus(true);
        int height=Math.min(UiDesign.dp(activity,332),activity.getResources().getDisplayMetrics().heightPixels/3);
        root.addView(list,new LinearLayout.LayoutParams(-1,height));
        Tiles adapter=new Tiles(activity,currentKey,key->{dialog.dismiss();selection.accept(key);});
        list.setAdapter(adapter);
        Runnable refresh=()->{
            Object chosen=category.getSelectedItem();
            String categoryName=chosen==null?"Todos los íconos":chosen.toString();
            String query=CourseIconPolicy.normalize(search.getText().toString());
            adapter.items.clear();
            for(Item item:available)if(("Todos los íconos".equals(categoryName)||item.category.equals(categoryName))
                &&matches(item,query))adapter.items.add(item);
            adapter.notifyDataSetChanged();list.setSelection(0);
            feedback.setText(adapter.items.isEmpty()?"No hay íconos que coincidan":adapter.items.size()+" íconos");
        };
        category.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener(){
            public void onItemSelected(AdapterView<?> parent,View view,int pos,long id){refresh.run();}
            public void onNothingSelected(AdapterView<?> parent){refresh.run();}
        });
        search.addTextChangedListener(new TextWatcher(){
            public void beforeTextChanged(CharSequence s,int start,int count,int after){}
            public void onTextChanged(CharSequence s,int start,int before,int count){refresh.run();}
            public void afterTextChanged(Editable editable){}
        });
        refresh.run();root.setFocusableInTouchMode(true);root.requestFocus();
        dialog.show();WindowLayout.boundDialog(activity,dialog);
        if(dialog.getWindow()!=null)dialog.getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN);
    }
    private static boolean matches(Item item,String query){
        if(query.isEmpty())return true;
        String text=CourseIconPolicy.normalize(item.title+" "+item.category+" "+item.key);
        for(String term:query.split(" "))if(!text.contains(term))return false;
        return true;
    }
    private static final class Item {
        final String key,title,category;final int resource;
        Item(String k,String t,String c,int r){key=k;title=t;category=c;resource=r;}
    }
    private static final class Tiles extends BaseAdapter {
        static final int COLS=3;
        final Activity activity;final String current;final Consumer<String> selection;
        final ArrayList<Item> items=new ArrayList<>();
        Tiles(Activity a,String key,Consumer<String> s){activity=a;current=key;selection=s;}
        public int getCount(){return (items.size()+COLS-1)/COLS;}
        public Object getItem(int position){return items.get(position*COLS);}
        public long getItemId(int position){return position;}
        public boolean isEnabled(int position){return false;}
        public View getView(int row,View convert, ViewGroup parent){
            LinearLayout strip=(LinearLayout)convert;
            if(strip==null){
                strip=new LinearLayout(activity);
                for(int i=0;i<COLS;i++){
                    LinearLayout tile=new LinearLayout(activity);tile.setGravity(Gravity.CENTER);
                    tile.setOrientation(LinearLayout.VERTICAL);
                    tile.setMinimumHeight(UiDesign.dp(activity,86));
                    tile.setPadding(UiDesign.dp(activity,3),0,UiDesign.dp(activity,3),0);
                    ImageView icon=new ImageView(activity);
                    icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
                    icon.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
                    tile.addView(icon,new LinearLayout.LayoutParams(UiDesign.dp(activity,36),UiDesign.dp(activity,36)));
                    TextView caption=new TextView(activity);caption.setTextColor(UiDesign.INK);
                    caption.setGravity(Gravity.CENTER);caption.setTextSize(11);caption.setMaxLines(3);
                    caption.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
                    tile.addView(caption,new LinearLayout.LayoutParams(-1,-2));
                    LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,-1,1f);
                    int gap=UiDesign.dp(activity,3);lp.setMargins(gap,gap,gap,gap);strip.addView(tile,lp);
                }
            }
            for(int i=0;i<COLS;i++){
                LinearLayout tile=(LinearLayout)strip.getChildAt(i);int n=row*COLS+i;
                if(n>=items.size()){tile.setVisibility(View.INVISIBLE);tile.setOnClickListener(null);continue;}
                tile.setVisibility(View.VISIBLE);Item item=items.get(n);
                boolean active=item.key.equals(current);
                tile.setBackground(UiDesign.shape(activity,active?0xffe7efff:0xfff7f9fe,11,active?0xff3568e9:0xffdbe4f8));
                ((ImageView)tile.getChildAt(0)).setImageResource(item.resource);
                ((TextView)tile.getChildAt(1)).setText(item.title+(active?"  ✓":""));
                tile.setContentDescription(item.title+(active?", seleccionado":""));
                tile.setSelected(active);tile.setFocusable(true);
                tile.setOnClickListener(v->selection.accept(item.key));
            }
            return strip;
        }
    }
}
