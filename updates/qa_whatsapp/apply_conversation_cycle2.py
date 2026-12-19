from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path("AgendaClara/app/src/main/java/pe/agendaclara/app")
p=root/"ActivityClassifier.java"
s=p.read_text()
def change(old,new):
    global s
    assert s.count(old)==1,(s.count(old),old[:120])
    s=s.replace(old,new,1)
change('^(?:falta|faltan|queda pendiente','^(?:falta|faltan|nos queda|nos quedan|queda pendiente')
change('|pago|documento|entrega)','|pago|documento|entrega|reporte)')
change('|seria bueno','|seria bueno|sabremos si|se sabra si|averiguaremos si|falta confirmar si')
change('|no olvides|recordatorio)','|no olvides|no dejen pendiente|no dejes pendiente|recordatorio)')
change('    private static final Pattern CHATTER=',r'''    private static final Pattern INTRO=p("^(?:(?:buenos dias|buenas tardes|buenas noches|hola)(?:,?\\s+(?:grupo|chicos|equipo|a todos))?|finalmente|salvo nuevo aviso)\\s*[:,]\\s*");
    private static final Pattern COMMENT_ONLY=p("^(?:(?:el|la)\\s+)?(?:tarea|actividad|entrega|informe|trabajo)\\b[^;:!?]{0,42}\\b(?:es (?:facil|dificil|aburrid[oa]|un ejemplo)\\b|era un ejemplo\\b)|^trabajo\\s+en\\s+(?:el|la|un|una|mi)\\b");
    private static final Pattern CHATTER=''')
change('        if(s.length()<7)return r;','        for(int i=0;i<2;i++)s=INTRO.matcher(s).replaceFirst("");\n        if(s.length()<7)return r;')
change('        if(dateKnown&&(NOMINAL.matcher(s).find()||ANNOUNCED.matcher(s).find())){','        if(COMMENT_ONLY.matcher(s).find()&&!s.contains(":"))return r;\n        if(dateKnown&&(NOMINAL.matcher(s).find()||ANNOUNCED.matcher(s).find())){')
p.write_text(s)
