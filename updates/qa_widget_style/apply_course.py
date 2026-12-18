from pathlib import Path
import sys
from xml.etree import ElementTree as ET
here=Path(__file__).parent
main=Path(sys.argv[1] if len(sys.argv)>1 else "AgendaClara")/"app/src/main"
pkg=main/"java/pe/agendaclara/app"
for n in ("AcademicWeekWidget.java","CourseWidgetSelection.java"):
    (pkg/n).write_bytes((here/n).read_bytes())
n="widget_today_course.xml"
ET.parse(here/n)
(main/"res/layout"/n).write_bytes((here/n).read_bytes())
info=main/"res/xml/widget_academic_week_info.xml"
s=info.read_text()
assert s.count("@layout/widget_academic_week")==2
info.write_text(s.replace("@layout/widget_academic_week","@layout/widget_today_course"))
