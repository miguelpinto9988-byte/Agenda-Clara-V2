from pathlib import Path
import json,base64
root=Path("AgendaClara/app/src/main")
p=root/"java/pe/agendaclara/app";src=Path(__file__).parent
for name, encoded in json.loads((src/"nav_icons.json").read_text()).items():
    (root/"res/drawable-nodpi"/(name+".png")).write_bytes(base64.b64decode(encoded))
f=p/"ApprovedPng.java";s=f.read_text()
a="    public static Drawable drawable(Context c,String name){"
assert s.count(a)==1
s=s.replace(a,a+'''
        // The approved 3D navigation assets retain their own blue relief.
        if("back".equals(name))return c.getDrawable(R.drawable.ic_agenda_nav_volver).mutate();
        if("help".equals(name))return c.getDrawable(R.drawable.ic_agenda_nav_ayuda).mutate();''')
f.write_text(s)
f=p/"ScheduleActivity.java";s=f.read_text()
a="        int padding=dp(10);\n        button.setPadding(padding,padding,padding,padding);\n        button.setBackground(UiDesign.tintedBackground(this,0xff3864f4,14,13));"
assert s.count(a)==1
s=s.replace(a,"""        int padding=dp(2);
        button.setPadding(padding,padding,padding,padding);
        button.setBackground(new android.graphics.drawable.RippleDrawable(
            ColorStateList.valueOf(0x183b5ff1),null,UiDesign.shape(this,0xffffffff,14,0)));""")
a="if(manualMode)reviewWeeklyDraft();else review();"
assert s.count(a)==1
s=s.replace(a,"if(manualMode)reviewWeeklyDraft();else reviewUnified();")
a="    private void review(){LinearLayout top=card();"
assert s.count(a)==1
s=s.replace(a,(src/"unified_review.inc").read_text()+"\n"+a)
a="        detected=result;\n"
assert s.count(a)==1
s=s.replace(a,a+"""        unifiedRejected.clear();unifiedUncertain.clear();unifiedWarningsOpen=false;unifiedLastRemoved=null;
""")
a="            chosen.add(!optional);"
assert s.count(a)==1
s=s.replace(a,a+'''
            if(optional)unifiedUncertain.add(candidate);''')
a="        ScheduleCourseColors.align(detected.candidates,ScheduleDatabase.get(this).all(profileId));\n    }\n    private ImageView courseMark"
assert s.count(a)==1
s=s.replace(a,"""        Set<String> seenBlocks=new HashSet<>();
        for(int i=0;i<detected.candidates.size();i++)if(chosen.get(i)&&!seenBlocks.add(unifiedKey(detected.candidates.get(i))))chosen.set(i,false);
"""+a)
a="Leyendo texto de la foto para encontrar días, cursos, horas y lugares."
s=s.replace(a,"Localizando la tabla y leyendo cada recuadro por separado.")
f.write_text(s)
print("UNIFIED_REVIEW: one OCR review; duplicate and pair resolution, manual link, fixed confirmation and custom navigation")
