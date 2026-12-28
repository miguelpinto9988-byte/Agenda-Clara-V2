package pe.agendaclara.app;

import android.app.AlertDialog;
import android.graphics.Color;
import android.graphics.drawable.Drawable;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.time.LocalDate;
import java.time.LocalTime;

/** View-only components for the compact V2 task editor. No task/database writes. */
final class TaskEditorCompact {
    private TaskEditorCompact(){}
    private static int dp(MainActivity a,int n){return a.dp(n);}
    static void detach(View v){
        if(v.getParent() instanceof ViewGroup)((ViewGroup)v.getParent()).removeView(v);
    }
    static void put(LinearLayout parent,View child){
        detach(child);parent.addView(child,new LinearLayout.LayoutParams(-1,-2));
    }
    static LinearLayout group(MainActivity a){
        LinearLayout box=a.column();box.setBackground(UiDesign.shape(a,0xfff5f8fc,17,UiDesign.BORDER));
        box.setPadding(dp(a,10),dp(a,3),dp(a,10),dp(a,3));
        return box;
    }
    static void divide(MainActivity a,LinearLayout parent){
        View line=new View(a);line.setBackgroundColor(UiDesign.BORDER);
        parent.addView(line,new LinearLayout.LayoutParams(-1,dp(a,1)));
    }
    static final class Row extends LinearLayout {
        final TextView subtitle;
        final String label;
        Row(MainActivity a,String role,String label,String detail){
            super(a);this.label=label;setOrientation(HORIZONTAL);setGravity(Gravity.CENTER_VERTICAL);
            setPadding(dp(a,4),dp(a,10),dp(a,5),dp(a,10));setMinimumHeight(dp(a,58));
            if(role!=null&&!role.isEmpty()){
                ImageView image=AgendaIconography.decorative(a,role,28);
                LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(dp(a,32),dp(a,32));p.rightMargin=dp(a,12);
                addView(image,p);
            }
            LinearLayout copy=a.column();
            copy.addView(a.text(label,15,UiDesign.INK,true));
            subtitle=a.text("",12,UiDesign.MUTED,false);subtitle.setMaxLines(3);
            copy.addView(subtitle,new LinearLayout.LayoutParams(-1,-2));
            addView(copy,new LinearLayout.LayoutParams(0,-2,1));
            TextView arrow=a.text("›",23,UiDesign.BLUE,true);arrow.setGravity(Gravity.CENTER);
            addView(arrow,new LinearLayout.LayoutParams(dp(a,25),-2));
            setFocusable(true);setClickable(true);setSummary(detail);
        }
        void setSummary(String detail){
            subtitle.setText(detail);subtitle.setVisibility(detail==null||detail.isEmpty()?View.GONE:View.VISIBLE);
            setContentDescription(detail==null||detail.isEmpty()?label:label+". "+detail);
        }
    }
    static void show(MainActivity a,String heading,String icon,LinearLayout pane,Runnable completed){
        detach(pane);
        final AlertDialog[] current={null};
        LinearLayout body=a.column();body.setPadding(dp(a,14),dp(a,9),dp(a,14),dp(a,15));
        body.addView(header(a,heading,icon,()->{if(current[0]!=null)current[0].dismiss();}));a.gap(body,10);
        put(body,pane);a.gap(body,10);
        Button ready=a.button("Listo",()->{if(current[0]!=null)current[0].dismiss();});
        UiDesign.button(ready,true);put(body,ready);
        AlertDialog dialog=a.dialogBuilder().setView(body).create();current[0]=dialog;
        dialog.setOnDismissListener(d->{detach(pane);if(completed!=null)completed.run();});
        dialog.show();
    }
    static String due(boolean enabled,boolean daySet,boolean hourSet,LocalDate day,LocalTime hour){
        if(!enabled)return "Sin fecha límite";
        LocalDate now=LocalDate.now();
        String date=!daySet?"Elige una fecha":day.equals(now)?"Hoy":day.equals(now.plusDays(1))?"Mañana":
                day.format(java.time.format.DateTimeFormatter.ofPattern("d MMM yyyy",new java.util.Locale("es","PE")));
        if(!hourSet)return date+" · Elige la hora";
        int h=hour.getHour(),m=hour.getMinute();
        return date+" · "+(h%12==0?12:h%12)+":"+String.format(java.util.Locale.ROOT,"%02d",m)+(h<12?" a. m.":" p. m.");
    }
    static String category(Button category,Button course){
        String c=category.getText().toString().replace("›","").trim();
        String link=course.getText().toString().replace("›","").trim();
        if(link.startsWith("Curso: "))link=link.substring(7);
        else link="Sin curso vinculado";
        return c+" · "+link;
    }
    /** Mirrors the existing picker suggestion policy, without implicitly saving it. */
    static String suggested(MainActivity a,CharSequence title){
        if(TaskIconSearch.normalize(title).isEmpty())return "";
        String best="";int score=0;
        for(int i=0;i<CourseIconPolicy.OPTIONS.length;i++){
            String k=CourseIconPolicy.OPTIONS[i],label=CourseIconPolicy.LABELS[i];
            if(k.equals("general")||!TaskIconSearch.phrase(title.toString(),label)||ItemCatalogIcon.drawable(a,k)==0)continue;
            int n=TaskIconSearch.normalize(label).length()+50;
            if(n>score){score=n;best=k;}
        }
        for(String[] row:AgendaIconCatalogData.ENTRIES){
            if(row[0].equals("general")||!TaskIconSearch.phrase(title.toString(),row[1])||ItemCatalogIcon.drawable(a,row[0])==0)continue;
            int n=TaskIconSearch.normalize(row[1]).length()+("Materias".equals(row[2])?50:0);
            if(n>score){score=n;best=row[0];}
        }
        if(best.isEmpty()&&TaskIconSearch.phrase(title.toString(),"entregar")&&ItemCatalogIcon.drawable(a,"entrega")!=0)best="entrega";
        return best;
    }
    static void icon(MainActivity a,Button button,String manual,CharSequence title){
        String key=manual==null||manual.isEmpty()?suggested(a,title):manual;
        int res=ItemCatalogIcon.drawable(a,key);
        Drawable image=res==0?ApprovedPng.drawable(a,"task"):a.getDrawable(res);
        int size=dp(a,30);
        if(image!=null)image.setBounds(0,0,size,size);
        button.setCompoundDrawablesRelative(null,image,null,null);button.setCompoundDrawablePadding(dp(a,2));
        button.setText("Icono");button.setTextSize(UiPreferences.scaled(a,12));
        button.setPadding(dp(a,3),dp(a,6),dp(a,3),dp(a,6));button.setMinimumWidth(0);button.setMinWidth(0);
        button.setMinimumHeight(dp(a,52));button.setBackgroundColor(Color.TRANSPARENT);button.setTextColor(UiDesign.BLUE);
        button.setContentDescription(manual==null||manual.isEmpty()
                ?(key.isEmpty()?"Elegir icono opcional":"Icono sugerido; toca para usarlo o cambiarlo"):"Cambiar icono de la tarea");
    }
    static LinearLayout header(MainActivity a,String title,Runnable close){return header(a,title,"task",close);}
    static LinearLayout header(MainActivity a,String title,String role,Runnable close){
        LinearLayout line=a.row();line.setGravity(Gravity.CENTER_VERTICAL);
        ImageView icon=AgendaIconography.decorative(a,role,34);
        line.addView(icon,new LinearLayout.LayoutParams(dp(a,38),dp(a,38)));
        TextView text=a.text(title,22,UiDesign.INK,true);
        LinearLayout.LayoutParams titleSize=new LinearLayout.LayoutParams(0,-2,1);titleSize.leftMargin=dp(a,10);
        line.addView(text,titleSize);
        Button x=a.button("×",close);x.setContentDescription("Cerrar editor");x.setMinWidth(0);x.setMinimumWidth(0);
        x.setPadding(0,0,0,0);line.addView(x,new LinearLayout.LayoutParams(dp(a,42),dp(a,44)));
        return line;
    }
}
