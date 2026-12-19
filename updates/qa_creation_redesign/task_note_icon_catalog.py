from pathlib import Path
import re,sys
root=Path("AgendaClara/app/src/main")
src=root/"java/pe/agendaclara/app"
dry="--check" in sys.argv
def one(s,a,b):
    if s.count(a)!=1:
        raise RuntimeError(f"Expected 1 anchor, got {s.count(a)}: {a[:180]!r}")
    return s.replace(a,b,1)
def update(path,f):
    value=f(path.read_text())
    if not dry:
        path.write_text(value)
    print("Verified" if dry else "Patched",path.name)
def java(name, f):
    update(src/(name+".java"),f)
def multi(s,*pairs):
    for a,b in pairs:
        s=one(s,a,b)
    return s

java("Task",lambda s:one(s,'    public String category="General";','    public String category="General", iconKey="";'))
java("Store",lambda s:multi(s,
    ('super(c,"agenda_clara.db",null,7)', 'super(c,"agenda_clara.db",null,8)'),
    ("origin_key TEXT UNIQUE,completed_at INTEGER NOT NULL DEFAULT 0)", "origin_key TEXT UNIQUE,completed_at INTEGER NOT NULL DEFAULT 0,icon_key TEXT NOT NULL DEFAULT '')"),
    ('        if(old<7)createTrash(db);','''        if(old<7)createTrash(db);
        if(old<8)db.execSQL("ALTER TABLE tasks ADD COLUMN icon_key TEXT NOT NULL DEFAULT ''");'''),
    ('        // Once completed, edits do not restart the deletion timer.',
     '''        v.put("icon_key",ItemCatalogIcon.valid(t.iconKey));
        // Once completed, edits do not restart the deletion timer.'''),
    ('        t.originKey=c.isNull', '''        t.iconKey=ItemCatalogIcon.valid(c.getString(c.getColumnIndexOrThrow("icon_key")));
        t.originKey=c.isNull'''),
    ('            newId=db.insertOrThrow("tasks",null,v);',
     '''            v.put("icon_key",ItemCatalogIcon.valid(t.iconKey));
            newId=db.insertOrThrow("tasks",null,v);''')
))
java("TaskBackup",lambda s:multi(s,
    ('      .put("subtasks",subtasksToJson(context,t.id)));',
     '''      .put("iconKey",ItemCatalogIcon.valid(t.iconKey))
      .put("subtasks",subtasksToJson(context,t.id)));'''),
    ('      v.put("category",TaskOrganization.category(o.optString("category","General")));',
     '''      v.put("category",TaskOrganization.category(o.optString("category","General")));
      v.put("icon_key",ItemCatalogIcon.valid(o.optString("iconKey","")));''')
))
java("TaskRecycleBin",lambda s:multi(s,
    ('       .put("offsets",t.offsets).put("repeat",t.repeatMinutes).put("duration",t.duration);',
     '''       .put("offsets",t.offsets).put("repeat",t.repeatMinutes).put("duration",t.duration)
       .put("iconKey",ItemCatalogIcon.valid(t.iconKey));'''),
    ('    t.category=TaskOrganization.category(o.optString("category","General"));',
     '''    t.category=TaskOrganization.category(o.optString("category","General"));
    t.iconKey=ItemCatalogIcon.valid(o.optString("iconKey",""));''')
))
java("StickyNotesStore",lambda s:multi(s,
    ('super(context,"agenda-sticky-notes.db",null,1)','super(context,"agenda-sticky-notes.db",null,2)'),
    ('''"updated_at INTEGER NOT NULL)");''','''"updated_at INTEGER NOT NULL, icon_key TEXT NOT NULL DEFAULT '')");'''),
    ('''        // There is no destructive migration: schema version 1 has no upgrade path yet.
        if(oldVersion!=newVersion)throw new IllegalStateException("Unsupported sticky notes schema migration");''',
     '''        if(oldVersion<2)db.execSQL("ALTER TABLE sticky_notes ADD COLUMN icon_key TEXT NOT NULL DEFAULT ''");'''),
    ('        public String title="",body="",category="Notas";','        public String title="",body="",category="Notas",iconKey="";'),
    ('        n.day=LocalDate.parse(c.getString(3));n.category=c.getString(4);n.color=c.getInt(5);','''        n.day=LocalDate.parse(c.getString(3));n.category=c.getString(4);n.color=c.getInt(5);
        n.iconKey=ItemCatalogIcon.valid(c.getString(6));'''),
    ('new String[]{"id","title","body","day","category","color"}','new String[]{"id","title","body","day","category","color","icon_key"}'),
    ('        row.put("category",category);row.put("color",n.color);row.put("updated_at",System.currentTimeMillis());',
     '''        row.put("category",category);row.put("color",n.color);row.put("updated_at",System.currentTimeMillis());
        row.put("icon_key",ItemCatalogIcon.valid(n.iconKey));''')
))
java("MainActivity",lambda s:multi(s,
    ('        details.addView(name);\n        String category=TaskOrganization.category(t.category);',
     '''        ItemCatalogIcon.decorate(name,t.iconKey,20);
        details.addView(name);
        String category=TaskOrganization.category(t.category);'''),
    ('        pane.addView(text(task.title,20,INK,true));gap(pane,14);',
     '''        TextView detailTitle=text(task.title,20,INK,true);
        ItemCatalogIcon.decorate(detailTitle,task.iconKey,26);
        pane.addView(detailTitle);gap(pane,14);'''),
    ('        EditText notes=input("Notas (opcional)",t.notes,','''        final String[] taskIcon={ItemCatalogIcon.valid(draft!=null?draft.getString("catalog_icon",t.iconKey):t.iconKey)};
        Button taskIconButton=button("",()->{});
        taskIconButton.setTag("task_catalog_icon");
        ItemCatalogIcon.bind(taskIconButton,taskIcon[0],"task");
        taskIconButton.setOnClickListener(v->TaskIconSheet.open(this,title.getText().toString(),taskIcon[0],chosenKey->{
            taskIcon[0]=ItemCatalogIcon.valid(chosenKey);
            ItemCatalogIcon.bind(taskIconButton,taskIcon[0],"task");
        }));
        box.addView(taskIconButton);
        EditText notes=input("Notas (opcional)",t.notes,'''),
    ('b.putString("title",title.getText().toString());b.putString("notes",notes.getText().toString());',
     '''b.putString("title",title.getText().toString());b.putString("notes",notes.getText().toString());b.putString("catalog_icon",taskIcon[0]);'''),
    ('                t.title=value;t.category=String.valueOf(categoryPicker.getSelectedItem());',
     '''                t.title=value;t.iconKey=taskIcon[0];t.category=String.valueOf(categoryPicker.getSelectedItem());''')
))
java("StickyNotesUi",lambda s:multi(s,
    ('        title.setMaxLines(large?2:2);content.addView(title);',
     '''        title.setMaxLines(2);ItemCatalogIcon.decorate(title,note.iconKey,large?24:20);content.addView(title);'''),
    ('            note.day=original.day;note.category=original.category;note.color=original.color;}',
     '''            note.day=original.day;note.category=original.category;note.color=original.color;note.iconKey=original.iconKey;}'''),
    ('        final Runnable[] refreshPreview={null};',
     '''        final Runnable[] refreshPreview={null};
        final String[] noteIcon={ItemCatalogIcon.valid(note.iconKey)};'''),
    ('        UiDesign.text(title,true);form.addView(title);a.gap(form,14);',
     '''        UiDesign.text(title,true);form.addView(title);a.gap(form,8);
        Button iconButton=a.button("",()->{});
        iconButton.setTag("note_catalog_icon");
        ItemCatalogIcon.bind(iconButton,note.iconKey,"sticky_note");
        form.addView(iconButton);a.gap(form,14);'''),
    ('        form.addView(swatches);a.gap(form,13);',
     '''        form.addView(swatches);a.gap(form,13);
        iconButton.setOnClickListener(v->AgendaSubjectIcons.pick(a,noteIcon[0],chosenKey->{
            noteIcon[0]=ItemCatalogIcon.valid(chosenKey);
            ItemCatalogIcon.bind(iconButton,noteIcon[0],"sticky_note");
            refreshPreview[0].run();
        }));'''),
    ('            draft.day=day[0];draft.category=category[0];draft.color=color[0];',
     '''            draft.day=day[0];draft.category=category[0];draft.color=color[0];draft.iconKey=noteIcon[0];'''),
    ('                note.day=day[0];note.category=category[0];note.color=color[0];',
     '''                note.day=day[0];note.category=category[0];note.color=color[0];note.iconKey=noteIcon[0];''')
))
java("TaskWidget",lambda s:one(s,
    '        row.setTextViewText(R.id.row_meta,',
    '''        ItemCatalogIcon.render(row,c,R.id.row_catalog_icon,t.iconKey);
        row.setTextViewText(R.id.row_meta,'''))
java("StickyNotesWidget",lambda s:one(s,
    '        view.setTextViewText(R.id.sticky_widget_title,note.title);',
    '''        ItemCatalogIcon.render(view,c,R.id.sticky_catalog_icon,note.iconKey);
        view.setTextViewText(R.id.sticky_widget_title,note.title);'''))

def title_icon(s,which,image):
    match = re.findall(r'<TextView android:id="@\+id/'+which+r'"[^>]*?/>',s)
    if len(match)!=1:
        raise RuntimeError("Título cambiado: "+which)
    original=match[0]
    title=one(original,'android:layout_width="match_parent"','android:layout_width="0dp" android:layout_weight="1"')
    return one(s,original,f'''<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical">
      <ImageView android:id="@+id/{image}" android:layout_width="20dp" android:layout_height="20dp" android:layout_marginEnd="6dp" android:scaleType="fitCenter" android:visibility="gone" android:contentDescription="@null" />
      {title}
    </LinearLayout>''')
update(root/"res/layout/widget_row.xml",lambda s:title_icon(s,"row_title","row_catalog_icon"))
for name in ("widget_notes_board_row","widget_notes_board_row_compact"):
    update(root/"res/layout"/(name+".xml"),lambda s:title_icon(s,"sticky_widget_title","sticky_catalog_icon"))
helper='''package pe.agendaclara.app;

import android.content.Context;
import android.graphics.drawable.Drawable;
import android.view.View;
import android.widget.Button;
import android.widget.RemoteViews;
import android.widget.TextView;

/** Optional catalogue icons for records which previously only showed their type/category. */
final class ItemCatalogIcon {
    private ItemCatalogIcon(){}
    static String valid(String key){
        return key!=null && key.length()<=80 && AgendaSubjectIcons.isKey(key) ? key : "";
    }
    static int drawable(Context c,String key){
        String k=valid(key);
        return k.isEmpty()?0:AgendaSubjectIcons.drawable(c,k);
    }
    static void bind(Button b,String key,String fallback){
        int res=drawable(b.getContext(),key);
        b.setText(res==0?"Elegir icono (opcional)":"Cambiar icono");
        if(res==0)ApprovedPng.button(b,fallback,24);
        else{
            Drawable d=b.getContext().getDrawable(res);
            if(d==null){ApprovedPng.button(b,fallback,24);return;}
            int size=UiDesign.dp(b.getContext(),28);
            d.setBounds(0,0,size,size);
            ApprovedPng.pair(b,d,6,14);
        }
    }
    static void decorate(TextView v,String key,int sizeDp){
        int id=drawable(v.getContext(),key);
        if(id==0)return;
        Drawable d=v.getContext().getDrawable(id);
        if(d==null)return;
        int size=UiDesign.dp(v.getContext(),sizeDp);
        d.setBounds(0,0,size,size);
        v.setCompoundDrawablesRelative(d,null,null,null);
        v.setCompoundDrawablePadding(UiDesign.dp(v.getContext(),6));
    }
    static void render(RemoteViews v,Context c,int view,String key){
        int res=drawable(c,key);
        v.setImageViewResource(view,res);
        v.setViewVisibility(view,res==0?View.GONE:View.VISIBLE);
    }
}
'''
if not dry:
    (src/"ItemCatalogIcon.java").write_text(helper)

# Keep the prototype limited to Tareas; the original picker remains for Notas and Cursos.
for source in ("TaskIconSearch.java", "TaskIconSheet.java"):
    value=Path(__file__).with_name(source).read_text(encoding="utf-8")
    if not dry:
        (src/source).write_text(value,encoding="utf-8")
