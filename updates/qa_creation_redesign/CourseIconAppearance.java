package pe.agendaclara.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.view.Gravity;
import android.view.View;
import android.widget.GridLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.function.Consumer;

/** One course icon for a schedule, with ephemeral overrides during review. */
public final class CourseIconAppearance {
    private CourseIconAppearance(){}
    private static String saved(Context c,String scheduleId,String course){
        if(scheduleId==null||scheduleId.isEmpty())return "";
        return ScheduleDatabase.get(c).courseIcon(scheduleId,course);
    }
    public static int drawable(Context c,String scheduleId,String course){
        return drawableDraft(c,scheduleId,course,null);
    }
    static int drawableDraft(Context c,String scheduleId,String course,String draft){
        String existing=CourseIconPolicy.draftChoice(draft)?null:saved(c,scheduleId,course);
        String key=CourseIconPolicy.resolve(course,existing,draft);
        int res=IconografiaFase26.drawable(c,"ic_subject_"+key);
        return res!=0?res:R.drawable.ic_subject_general;
    }
    public static void bind(ImageView view,String scheduleId,String course){
        bindDraft(view,scheduleId,course,null);
    }
    public static void bindDraft(ImageView view,String scheduleId,String course,String draft){
        view.setImageResource(drawableDraft(view.getContext(),scheduleId,course,draft));
        view.setScaleType(ImageView.ScaleType.FIT_CENTER);
    }
    public static void save(Context c,String scheduleId,String course,String selected){
        if(CourseIconPolicy.draftChoice(selected)&&
                ScheduleDatabase.get(c).saveCourseIcon(scheduleId,course,selected)){
            AcademicWidgetSync.request(c);
        }
    }
    static void choose(Activity a,String scheduleId,String course,String draft,Consumer<String> selection){
        if(a.isFinishing()||a.isDestroyed()||selection==null)return;
        ScrollView scroll=new WindowLayout.DialogScroll(a);
        LinearLayout root=new LinearLayout(a);root.setOrientation(LinearLayout.VERTICAL);
        int pad=UiDesign.dp(a,12);root.setPadding(pad,pad,pad,pad);scroll.addView(root);
        String suggested=CourseIconPolicy.suggested(course);
        String active=CourseIconPolicy.resolve(course,saved(a,scheduleId,course),draft);
        TextView heading=new TextView(a);
        String name=course==null?"":course.trim();
        heading.setText(name.isEmpty()?"Elegir un ícono para el curso":
            (name.length()>120?name.substring(0,120):name));
        heading.setTextColor(UiDesign.INK);heading.setTextSize(16);UiDesign.text(heading,true);
        root.addView(heading);
        AlertDialog dialog=new AlertDialog.Builder(a,R.style.DialogTheme)
            .setTitle("Ícono del curso").setView(scroll).setNegativeButton("Cancelar",null).create();
        android.widget.Button automatic=new android.widget.Button(a);
        automatic.setText("Usar sugerencia · "+CourseIconPolicy.label(suggested));automatic.setAllCaps(false);
        automatic.setMinHeight(UiDesign.dp(a,48));UiDesign.button(automatic,false);
        automatic.setOnClickListener(v->{dialog.dismiss();selection.accept(CourseIconPolicy.AUTO);});
        root.addView(automatic,new LinearLayout.LayoutParams(-1,-2));
        GridLayout grid=new GridLayout(a);grid.setColumnCount(3);
        grid.setAlignmentMode(GridLayout.ALIGN_MARGINS);root.addView(grid,new LinearLayout.LayoutParams(-1,-2));
        for(int i=0;i<CourseIconPolicy.OPTIONS.length;i++){
            final String key=CourseIconPolicy.OPTIONS[i],label=CourseIconPolicy.LABELS[i];
            LinearLayout tile=new LinearLayout(a);tile.setOrientation(LinearLayout.VERTICAL);
            tile.setGravity(Gravity.CENTER);tile.setMinimumHeight(UiDesign.dp(a,82));
            tile.setPadding(0,UiDesign.dp(a,7),0,UiDesign.dp(a,7));
            android.util.TypedValue surface=new android.util.TypedValue();
            if(a.getTheme().resolveAttribute(android.R.attr.selectableItemBackground,surface,true)
                &&surface.resourceId!=0)tile.setForeground(a.getDrawable(surface.resourceId));
            tile.setContentDescription(label+(key.equals(active)?", seleccionado":""));
            tile.setFocusable(true);tile.setClickable(true);tile.setSelected(key.equals(active));
            ImageView icon=new ImageView(a);
            bindDraft(icon,"",course,key);
            icon.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            tile.addView(icon,new LinearLayout.LayoutParams(UiDesign.dp(a,36),UiDesign.dp(a,36)));
            TextView caption=new TextView(a);caption.setText(label+(key.equals(active)?"  ✓":""));caption.setGravity(Gravity.CENTER);
            caption.setTextColor(UiDesign.INK);caption.setTextSize(10);
            caption.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            tile.addView(caption,new LinearLayout.LayoutParams(-1,-2));
            GridLayout.LayoutParams pos=new GridLayout.LayoutParams(
                GridLayout.spec(i/3),GridLayout.spec(i%3,GridLayout.FILL,1f));
            int gap=UiDesign.dp(a,3);pos.setMargins(gap,gap,gap,gap);pos.width=0;pos.height=-2;
            grid.addView(tile,pos);
            tile.setOnClickListener(v->{dialog.dismiss();selection.accept(key);});
        }
        dialog.show();WindowLayout.boundDialog(a,dialog);
    }
}

