import re,sys
from xml.etree import ElementTree as E
nodes=list(E.parse(sys.stdin).iter("node"))
labels={n.get("text","") for n in nodes}
expected=sys.argv[1]
if expected=="initial": assert {"En curso","Taller de escritura","Tareas","Evaluaciones","3 pendientes","2 pendientes","Entregar el borrador","Leer capítulo 3","Ensayo de unidad","Exposición oral","+1 pendiente"}.issubset(labels),labels
if expected=="next": assert {"Próxima clase","Seminario de lectura","Tareas","Evaluaciones","Sin pendientes","Clase 3 de 5 · Hoy"}.issubset(labels),labels
if expected=="prev": assert {"Clase finalizada","Didáctica de la literatura","Tareas","Evaluaciones","Sin pendientes","Clase 1 de 5 · Hoy"}.issubset(labels),labels
if expected=="initial":
    assert sum(x.get("text","").startswith("Entrega:") for x in nodes)==4,labels
if expected=="full":
    assert {"Entregar el borrador","Leer capítulo 3","Subir la versión final"}.issubset(labels),labels
    assert sum(x.get("text","").startswith("Entrega:") for x in nodes)==3,labels
if expected=="exams":
    assert {"Evaluaciones","Taller de escritura","Ensayo de unidad","Exposición oral"}.issubset(labels),labels
    assert sum(x.get("text","").startswith("Entrega:") for x in nodes)==2,labels
if expected in ("next","prev"):
    assert "3 pendientes" not in labels and "Entregar el borrador" not in labels and "Ensayo de unidad" not in labels,labels
if len(sys.argv)>2:
 n=next(x for x in nodes if x.get("content-desc")==sys.argv[2])
 l,t,r,b=map(int,re.findall(r"\d+",n.get("bounds","")))
 assert r>l and b>t
 print((l+r)//2,(t+b)//2)
