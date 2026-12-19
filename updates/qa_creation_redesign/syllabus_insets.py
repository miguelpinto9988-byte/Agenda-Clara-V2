from pathlib import Path
p=Path("AgendaClara/app/src/main/java/pe/agendaclara/app/SyllabusImportActivity.java")
s=p.read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
sub('        body.setBackgroundColor(UiDesign.BG);scroll.addView(body);setContentView(scroll);','''        body.setBackgroundColor(UiDesign.BG);
        scroll.setBackgroundColor(UiDesign.BG);scroll.setClipToPadding(true);
        scroll.addView(body);setContentView(scroll);
        WindowLayout.apply(this,scroll);
        androidx.core.view.WindowInsetsControllerCompat bars=
                new androidx.core.view.WindowInsetsControllerCompat(getWindow(),scroll);
        bars.setAppearanceLightStatusBars(true);
        bars.setAppearanceLightNavigationBars(true);''')
sub('        upload.setOnClickListener(v->openDocument());panel.addView(upload);','''        ApprovedPng.button(upload,"syllabus",24);upload.setSingleLine(false);
        upload.setOnClickListener(v->openDocument());panel.addView(upload);''')
sub('        manual.setOnClickListener(v->chooseCourseForManual());panel.addView(manual);','''        ApprovedPng.button(manual,"exam",24);manual.setSingleLine(false);
        manual.setOnClickListener(v->chooseCourseForManual());panel.addView(manual);''')
p.write_text(s)
