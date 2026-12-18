from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT=Path(sys.argv[1] if len(sys.argv)>1 else "AgendaClara")/"app/src/main/res"
A="http://schemas.android.com/apk/res/android"
ET.register_namespace("android",A)
def k(s): return "{"+A+"}"+s
def set_(node, **props):
    for key,val in props.items(): node.set(k(key),val)
    return node
def get(node,key): return node.get(k(key),"")
def node(tag,**props): return set_(ET.Element(tag),**props)
def byid(root,name): return next(x for x in root.iter() if get(x,"id")=="@+id/"+name)
def sources(root, old, new):
    changed=[x for x in root.iter() if get(x,"src")=="@drawable/"+old]
    assert changed,old
    for x in changed: set_(x,src="@drawable/"+new)
def replace_art_with_surface(root,old,style):
    for p in list(root.iter()):
        for c in list(p):
            if get(c,"src")=="@drawable/"+old:
                p.remove(c)
                set_(p,background="@drawable/"+style)
def remove_source(root,old):
    for p in list(root.iter()):
        for c in list(p):
            if get(c,"src")=="@drawable/"+old: p.remove(c)
def write(root,path): ET.indent(root,space="  ");ET.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)
def shape(name,fill,edge,radius):
    r=node("shape",shape="rectangle")
    r.append(node("solid",color=fill));r.append(node("corners",radius=f"{radius}dp"))
    r.append(node("stroke",width="1dp",color=edge))
    write(r,ROOT/"drawable"/(name+".xml"))
for args in [
 ("agenda_widget_shell","#FBFCFF","#DBE3F4",24),
 ("agenda_widget_blue","#EDF2FF","#D9E3FB",16),
 ("agenda_widget_violet","#F4EFFF","#E4DBF8",16),
 ("agenda_widget_paper","#FFFFFF","#E0E7F6",15),
 ("agenda_widget_button","#E4ECFF","#D2DEFF",15),
 ("ac_day_shell","#FBFCFF","#DBE3F4",24),
 ("ac_day_card_lilac","#F4EFFF","#E4DBF8",15),
 ("ac_day_card_mint","#EBF5FF","#D7E7FD",15),
]: shape(*args)

placeholder=node("inset",drawable="@drawable/agenda_art_gallery",inset="34dp")
write(placeholder,ROOT/"drawable"/"agenda_widget_gallery_placeholder.xml")

for name, fill, edge in [
    ("yellow","#FFF5CE","#F0DC90"),("pink","#FDECF4","#F1CADC"),
    ("blue","#E9F4FF","#C5DFF8"),("green","#E9F8EF","#C5E6D0"),
    ("purple","#F2EBFF","#DACAF4"),("peach","#FFF1E4","#F2D4B9"),
]:
    shape("agenda_widget_note_"+name,fill,edge,13)

names=("widget_tasks","widget_row","widget_notes_board","widget_notes_board_compact",
       "widget_notes_board_row","widget_notes_board_row_compact","widget_academic_day",
       "widget_academic_week","widget_photo")
for name in names:
    path=ROOT/"layout"/(name+".xml")
    root=ET.parse(path).getroot()
    ids={get(x,"id"):x.tag for x in root.iter() if get(x,"id")}
    if name=="widget_tasks":
        set_(root,background="@drawable/agenda_widget_shell",padding="11dp")
        header=root[0]
        set_(header,background="@drawable/agenda_widget_blue",paddingStart="8dp",paddingEnd="5dp",layout_height="56dp")
        sources(root,"ic_ref_widget_brand","agenda_art_task")
        sources(root,"ic_ref_widget_plus","agenda_art_add")
        set_(header[0],layout_width="34dp",layout_height="34dp",contentDescription="@null")
        set_(header[1],paddingStart="6dp")
        set_(byid(root,"widget_header"),textSize="17sp",maxLines="1",ellipsize="end")
        set_(byid(root,"widget_subtitle"),textSize="12sp",textColor="#466088",maxLines="1",ellipsize="end")
        set_(byid(root,"widget_add"),layout_width="40dp",layout_height="40dp",padding="7dp",background="@drawable/agenda_widget_button")
        set_(root[1],background="@drawable/agenda_widget_paper",layout_marginTop="7dp")
    elif name=="widget_row":
        set_(byid(root,"row_title"),textColor="#172744")
        set_(byid(root,"row_check"),textColor="#355BE1")
        set_(byid(root,"row_meta"),textSize="12sp")
    elif name in ("widget_notes_board","widget_notes_board_compact"):
        set_(root,background="@drawable/agenda_widget_shell")
        remove_source(root,"ac_notes_landscape");root.remove(root[0])
        replace_art_with_surface(root,"ac_notes_header","agenda_widget_violet")
        replace_art_with_surface(root,"ac_notes_counter","agenda_widget_paper")
        replace_art_with_surface(root,"ac_notes_add","agenda_widget_button")
        sources(root,"ac_notes_stack","agenda_art_sticky")
        set_(byid(root,"sticky_widget_add_label"),textColor="#243FA6")
        set_(byid(root,"sticky_widget_empty"),background="@drawable/agenda_widget_paper")
    elif name.startswith("widget_notes_board_row"):
        set_(root,background="@drawable/agenda_widget_note_yellow")
        set_(byid(root,"sticky_widget_art"),visibility="gone")
        set_(root[1],paddingTop="26dp",paddingStart="10dp",paddingEnd="10dp")
        set_(byid(root,"sticky_widget_pin"),layout_width="22dp",layout_height="22dp",layout_marginStart="9dp",layout_marginTop="2dp")
        sources(root,"ac_notes_date","agenda_art_date")
        set_(byid(root,"sticky_widget_title"),textSize="13sp",textColor="#172744")
        set_(byid(root,"sticky_widget_body"),textSize="12sp",textColor="#263B5A")
    elif name=="widget_academic_day":
        outer=root[0][0]
        remove_source(outer,"ac_day_landscape");remove_source(outer,"ac_day_icon_calendar")
        set_(outer,layout_height="76dp",background="@drawable/agenda_widget_violet")
        inner=outer[0]
        set_(inner,layout_width="match_parent",layout_margin="0dp",padding="10dp",paddingEnd="59dp",background="@null")
        set_(inner[0],layout_width="match_parent",layout_marginStart="0dp")
        set_(byid(root,"academic_day_date"),textSize="12sp",textColor="#466088")
        set_(byid(root,"academic_day_profile"),textSize="11sp")
        sources(root,"ac_day_icon_cap","agenda_art_book")
        set_(byid(root,"academic_day_cap_front"),layout_width="44dp",layout_height="44dp",layout_marginTop="19dp",layout_marginEnd="16dp",contentDescription="@null")
        for a,b in [("ac_day_icon_clock","agenda_art_clock"),("ac_day_icon_books","agenda_art_events"),("ac_day_icon_flask","agenda_art_cat_estudios"),("ac_day_icon_check","agenda_art_done")]: sources(root,a,b)
    elif name=="widget_academic_week":
        set_(root,background="@drawable/agenda_widget_shell",clipToOutline="true")
        remove_source(root,"ac_week_landscape")
        set_(root[0],padding="10dp")
        heading=byid(root,"ac_week_heading")
        set_(heading,background="@drawable/agenda_widget_blue",padding="6dp",layout_height="51dp")
        row=heading[0]
        set_(row[0],src="@drawable/agenda_art_events",contentDescription="@null",layout_width="32dp",layout_height="32dp")
        row.remove(row[1]);row.append(node("TextView",layout_width="0dp",layout_weight="1",layout_height="wrap_content",layout_marginStart="7dp",layout_marginEnd="39dp",text="Mi horario",textColor="#172744",textStyle="bold",textSize="17sp",maxLines="1",ellipsize="end"))
        set_(byid(root,"ac_week_cap_front"),src="@drawable/agenda_art_cat_estudios",layout_width="34dp",layout_height="34dp",layout_marginEnd="18dp",layout_marginTop="18dp",contentDescription="@null")
        replace_art_with_surface(root,"ac_week_selector","agenda_widget_blue")
        replace_art_with_surface(root,"ac_week_card","agenda_widget_paper")
        replace_art_with_surface(root,"ac_week_card_alt","agenda_widget_paper")
        replace_art_with_surface(root,"ac_week_icon_tile","agenda_widget_violet")
        remove_source(root,"ac_week_calendar")
        sources(root,"ac_week_clock","agenda_art_clock")
        for x in root.iter():
            if get(x,"background")=="#1D4F77":set_(x,background="#DBE3F4")
            if get(x,"textSize")=="9sp":set_(x,textSize="10sp")
            if get(x,"textSize")=="12sp":set_(x,textSize="14sp")
    else:
        set_(root,background="@drawable/agenda_widget_shell",clipToOutline="true",padding="4dp")
        set_(byid(root,"photo_image"),background="@drawable/agenda_widget_blue",
             clipToOutline="true",src="@drawable/agenda_widget_gallery_placeholder",scaleType="fitXY")
    assert ids=={get(x,"id"):x.tag for x in root.iter() if get(x,"id")},name
    write(root,path)

# Provider-driven art keeps class icons in the app's own illustration family.
week=ROOT.parent/"java/pe/agendaclara/app/AcademicWeekWidget.java"
s=week.read_text()
assert "R.drawable.ac_week_books" in s and "R.drawable.ac_week_flask" in s
# Validate view IDs are retained; runtime click and data binding stay unchanged.
week.write_text(s.replace("R.drawable.ac_week_books","R.drawable.agenda_art_book")
                .replace("R.drawable.ac_week_flask","R.drawable.agenda_art_cat_estudios")
                .replace("height < 175 ? View.GONE : View.VISIBLE);",
                         "height < 175 ? View.GONE : View.VISIBLE);\n"
                         "        views.setViewVisibility(R.id.ac_week_cap_front, height < 175 ? View.GONE : View.VISIBLE);"))
notes=ROOT.parent/"java/pe/agendaclara/app/StickyNotesWidget.java"
s=notes.read_text()
old='view.setTextViewText(R.id.sticky_widget_header,"Notas adhesivas");'
assert s.count(old)==1
notes.write_text(s.replace(old,'view.setTextViewText(R.id.sticky_widget_header,compact?"Notas":"Notas adhesivas");'))
print("PASS: 5 widgets restyled; existing views, provider IDs and actions preserved")

# Paint the entire note card so text and the date always stay on their paper color.
s=notes.read_text()
old="view.setImageViewResource(R.id.sticky_widget_art,paper(note.color,compact));"
assert s.count(old)==1
s=s.replace(old,"""int[] colors={R.drawable.agenda_widget_note_yellow,R.drawable.agenda_widget_note_pink,
            R.drawable.agenda_widget_note_blue,R.drawable.agenda_widget_note_green,
            R.drawable.agenda_widget_note_purple,R.drawable.agenda_widget_note_peach};
        int color=note.color>=0&&note.color<colors.length?note.color:0;
        view.setInt(R.id.sticky_widget_row,"setBackgroundResource",colors[color]);""")
notes.write_text(s)
task=ROOT.parent/"java/pe/agendaclara/app/TaskWidget.java"
s=task.read_text()
old='TaskLogic.status(t,System.currentTimeMillis())+" · "+TaskLogic.when(t.due)'
assert s.count(old)==1
task.write_text(s.replace(old,'TaskLogic.status(t,System.currentTimeMillis())+(t.due>0?" · "+TaskLogic.when(t.due):"")'))
