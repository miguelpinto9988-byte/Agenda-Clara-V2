import re,sys
from xml.etree import ElementTree as E
nodes=list(E.parse(sys.stdin).iter("node"))
labels={n.get("text","") for n in nodes}
expected=sys.argv[1]
if expected=="initial": assert {"En curso","Taller de escritura","1 tarea","1 evaluación"}.issubset(labels),labels
if expected=="next": assert {"Próxima clase","Seminario de lectura","Sin tareas","Sin evaluaciones","Clase 3 de 5 · Hoy"}.issubset(labels),labels
if expected=="prev": assert {"Clase finalizada","Didáctica de la literatura","Sin tareas","Sin evaluaciones","Clase 1 de 5 · Hoy"}.issubset(labels),labels
if len(sys.argv)>2:
 n=next(x for x in nodes if x.get("content-desc")==sys.argv[2])
 l,t,r,b=map(int,re.findall(r"\d+",n.get("bounds","")))
 assert r>l and b>t
 print((l+r)//2,(t+b)//2)
