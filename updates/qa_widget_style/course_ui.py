import re,sys
from xml.etree import ElementTree as E
nodes=list(E.parse(sys.stdin).iter("node"))
labels={n.get("text","") for n in nodes}
expected=sys.argv[1]
if expected=="initial": assert {"En curso","Taller de escritura","Tareas","Evaluaciones","1 pendiente","Entregar el borrador","Ensayo de unidad"}.issubset(labels),labels
if expected=="next": assert {"Próxima clase","Seminario de lectura","Tareas","Evaluaciones","Sin pendientes","Clase 3 de 5 · Hoy"}.issubset(labels),labels
if expected=="prev": assert {"Clase finalizada","Didáctica de la literatura","Tareas","Evaluaciones","Sin pendientes","Clase 1 de 5 · Hoy"}.issubset(labels),labels
if expected in ("next","prev"):
    assert "1 pendiente" not in labels and "Entregar el borrador" not in labels and "Ensayo de unidad" not in labels,labels
if len(sys.argv)>2:
 n=next(x for x in nodes if x.get("content-desc")==sys.argv[2])
 l,t,r,b=map(int,re.findall(r"\d+",n.get("bounds","")))
 assert r>l and b>t
 print((l+r)//2,(t+b)//2)
