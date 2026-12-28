"""Install the approved, independent Habit gallery extension after the original 200-icon stages."""
from pathlib import Path
import hashlib
import json
import shutil
import struct
import re

here = Path(__file__).resolve().parent
main = Path("AgendaClara/app/src/main")
java = main / "java/pe/agendaclara/app"
assets = main / "res/drawable-nodpi"
keep = main / "res/raw/agenda_catalog_keep.xml"
entries = json.loads((here / "catalogo_habitos_48.json").read_text(encoding="utf-8"))
keys = {e["key"] for e in entries}
assert len(entries) == len(keys) == 48
assert len({e["file"] for e in entries}) == 48
assert len({e["sha256"] for e in entries}) == 48

def one(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError("Expected one anchor: " + old)
    return text.replace(old, new, 1)

def quoted(value):
    return json.dumps(value, ensure_ascii=False)

def read(name):
    return (java / name).read_text(encoding="utf-8")

def write(name, content):
    (java / name).write_text(content, encoding="utf-8")

catalog = read("AgendaIconCatalogData.java")
policy = read("CourseIconPolicy.java")
existing = set(re.findall(r'^\s*\{"([a-z0-9_]+)",', catalog, flags=re.M))
original = set(re.findall(r'"([a-z0-9_]+)"', policy.split("String[] OPTIONS={")[1].split("};")[0]))
assert len(existing) == 160 and len(original) == 40 and not existing & original
assert not keys & (existing | original), "Habit icon IDs collide with existing icons"
for row in entries:
    key = row["key"]
    assert re.fullmatch(r"[a-z][a-z0-9_]{0,70}", key)
    assert row["file"] == "ic_habit_" + key + ".png"
    assert row["title"].strip() and row["category"].strip()
    assert row["aliases"] and all(a.strip() for a in row["aliases"])
    raw = (here / "art" / row["file"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == row["sha256"]
    assert raw[:8] == b"\x89PNG\r\n\x1a\n" and raw[12:16] == b"IHDR"
    assert struct.unpack(">IIBB", raw[16:26]) == (256, 256, 8, 6)

rows = "".join("        {" + ", ".join(quoted(e[k]) for k in ("key", "title", "category")) + "},\n" for e in entries)
catalog = one(catalog, "    };\n    private static final java.util.Map", rows + "    };\n    private static final java.util.Map")
drawable = one(read("AgendaSubjectIcons.java"),
    '        if(AgendaIconCatalogData.has(key))return IconografiaFase26.drawable(context,"ic_agenda_"+key);',
    '        if(HabitIconCatalog.has(key))return IconografiaFase26.drawable(context,"ic_habit_"+key);\n'
    '        if(AgendaIconCatalogData.has(key))return IconografiaFase26.drawable(context,"ic_agenda_"+key);')
drawable = one(drawable,
    'String text=CourseIconPolicy.normalize(item.title+" "+item.category+" "+item.key);',
    'String text=CourseIconPolicy.normalize(item.title+" "+item.category+" "+item.key+" "+HabitIconCatalog.tags(item.key));')
search = one(read("TaskIconSearch.java"), '            default: return "";', '            default: return HabitIconCatalog.tags(key);')
sheet = read("TaskIconSheet.java")
sheet = one(sheet, "    static void openCourse(", """    static void openHabit(Activity a,String title,String previous,Consumer<String> selection){
        openFor(a,title,previous,"hábito",HabitIconCatalog.suggest(title),"","Usar sugerencia automática",selection);
    }
    static void openCourse(""")
sheet = one(sheet,
    '        quickKeys=note?NOTE_QUICK:course?java.util.Arrays.copyOfRange(CourseIconPolicy.OPTIONS,0,8):QUICK;',
    '''        boolean habit="hábito".equals(kind);
        quickKeys=habit?new String[]{"tender_cama","cepillado_dental","ducha","agua","estudio_concentrado","pesas","meditacion","sueno"}:
            note?NOTE_QUICK:course?java.util.Arrays.copyOfRange(CourseIconPolicy.OPTIONS,0,8):QUICK;''')
sheet = one(sheet, '(course?"este curso":"esta "+kind)', '(course?"este curso":habit?"este hábito":"esta "+kind)')
# Normal task/note suggestion remains identical; the extra icons are available manually.
sheet = one(sheet,
    '            if(i.key.equals("general")||!TaskIconSearch.phrase(title,i.label))continue;',
    '            if(HabitIconCatalog.has(i.key)||i.key.equals("general")||!TaskIconSearch.phrase(title,i.label))continue;')

definitions = "".join(
    "        {" + ", ".join(quoted(t) for t in [e["key"], e["title"], *e["aliases"]]) + "},\n"
    for e in entries)
habit = """package pe.agendaclara.app;

/** Shared automatic suggestions for habits; saved manual choices always win. */
final class HabitIconCatalog {
    private HabitIconCatalog(){}
    private static final String[][] HABITS={
""" + definitions + """    };
    // Existing assets remain available as habit suggestions when appropriate.
    private static final String[][] EXISTING={
        {"agua","tomar agua","beber agua","hidratarse","agua"},
        {"sueno","dormir","descansar","acostarse","sueño","ir a dormir"},
        {"meditacion","meditar","meditación","respirar profundamente"},
        {"caminata","caminar","dar un paseo","caminata"},
        {"bicicleta","montar bicicleta","salir en bicicleta","bicicleta"},
        {"limpieza","limpiar","hacer limpieza","barrer","trapear"},
        {"alimentacion","desayunar","almorzar","cenar","comer"},
        {"medicacion","tomar medicamentos","tomar medicina","medicación"},
        {"lectura","leer","lectura"},
        {"pendientes","hacer tareas","hacer deberes","hacer pendientes"},
        {"estudio_concentrado","estudiar","estudio","repasar apuntes"},
        {"rutina","rutina"}
    };
    static boolean has(String key){
        if(key==null)return false;
        for(String[] row:HABITS)if(row[0].equals(key))return true;
        return false;
    }
    static String tags(String key){
        for(String[] row:HABITS)if(row[0].equals(key))return String.join(" ",row);
        return "";
    }
    private static int score(String text,String raw){
        String phrase=CourseIconPolicy.normalize(raw);
        if(phrase.isEmpty())return 0;
        if(text.equals(phrase))return 10000+phrase.length();
        return (" "+text+" ").contains(" "+phrase+" ")?phrase.length():0;
    }
    static String suggest(String title){
        String value=CourseIconPolicy.normalize(title);
        int best=0;
        String result="rutina";
        for(String[][] group:new String[][][]{HABITS,EXISTING}){
            for(String[] row:group){
                if(!CourseIconPolicy.valid(row[0]))continue;
                for(String phrase:row){
                    int score=score(value,phrase);
                    if(score>best){best=score;result=row[0];}
                }
            }
        }
        return result;
    }
    static String resolve(String title,String savedKey){
        return CourseIconPolicy.valid(savedKey)?savedKey:suggest(title);
    }
}
"""
keep_text = one(keep.read_text(encoding="utf-8"), "@drawable/ic_subject_*,@drawable/ic_agenda_*", "@drawable/ic_subject_*,@drawable/ic_agenda_*,@drawable/ic_habit_*")
for row in entries:
    shutil.copyfile(here / "art" / row["file"], assets / row["file"])
write("AgendaIconCatalogData.java", catalog)
write("AgendaSubjectIcons.java", drawable)
write("TaskIconSearch.java", search)
write("TaskIconSheet.java", sheet)
write("HabitIconCatalog.java", habit)
keep.write_text(keep_text, encoding="utf-8")
print("AGENDA_HABIT_ICON_CATALOG_READY=248 (200 original + 48 approved)")
