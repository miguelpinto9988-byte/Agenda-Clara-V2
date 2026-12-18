#!/usr/bin/env bash
set -euo pipefail
mkdir -p ocr-results
adb install AgendaClara/app/build/outputs/apk/debug/app-debug.apk
adb shell am start -W -n pe.agendaclara.app/.ScheduleOcrProbeActivity --ez independent true
for i in $(seq 1 150); do
  if adb shell run-as pe.agendaclara.app test -s files/baseline.json; then break; fi
  sleep 3
done
adb logcat -d -s ScheduleOcrProbe:I ScheduleCellQA:D ScheduleHybridQA:I '*:S' > ocr-results/reader.log
adb exec-out run-as pe.agendaclara.app cat files/baseline.json > /tmp/holdout-raw.json
# Public-source documents may contain instructor names. Keep only numeric
# results for that document in publicly accessible CI artifacts.
python3 - <<'PY'
import json,pathlib,re,unicodedata
a=json.load(open('/tmp/holdout-raw.json'))
assert len(a) in (7,8,9,10,11,12) and all('sessions' in x for x in a),a
for r in a:
 if r.get('public_document'):
  s=r.pop('sessions')
  r['public_panel_sizes']=[len(item.get('sessions',[])) for item in r.get('panels',[])]
  r['public_total']=len(s)
  r['public_selected']=sum(bool(x['selected']) for x in s)
  # Human-checked spans for the published page (subject only; tags such as (T) are optional).
  raw=[
  (1,480,580,'Razonamiento Matemático'),(1,580,680,'Razonamiento Matemático'),(1,680,730,'Proyecto Integrador II'),(1,730,830,'Proyecto Integrador II'),
  (2,480,580,'Globalización y Realidad Nacional'),(2,580,680,'Globalización y Realidad Nacional'),(2,680,780,'Globalización y Realidad Nacional'),
  (3,480,580,'Psicofisiología'),(3,580,680,'Psicofisiología'),(3,680,730,'Procesos Cognitivos'),(3,730,830,'Procesos Cognitivos'),
  (4,480,580,'Metodología de la Investigación Científica'),(4,580,680,'Metodología de la Investigación Científica'),(4,680,780,'Metodología de la Investigación Científica'),
  (5,480,580,'Psicobiología'),(5,580,680,'Psicobiología'),(5,680,730,'Epistemología de la Psicología'),(5,730,830,'Epistemología de la Psicología'),
  (6,630,730,'Inglés II')]
  if r['id']==9:
   # Same program (GT), seven course rows. An explicitly split adjacent
   # Thursday course accepts the two printed blocks, not a guessed time.
   raw=[
   (1,1170,1260,'Auditoría Financiera II'),(3,1080,1170,'Auditoría Financiera II'),
   (4,1260,1350,'Finanzas Corporativas'),(5,1170,1260,'Finanzas Corporativas'),
   (2,1170,1260,'Metodología de la Investigación Científica'),(3,1260,1350,'Metodología de la Investigación Científica'),
   (4,1080,1170,'Contabilidad del Sector Público'),(4,1170,1260,'Contabilidad del Sector Público'),
   (1,1080,1170,'Gestión Estratégica de Costos'),(5,1080,1170,'Gestión Estratégica de Costos'),
   (1,1260,1350,'Tributación Aplicada'),(5,1260,1350,'Tributación Aplicada'),
   (2,1170,1260,'Sistemas de Información Contable ( E )'),(3,1170,1260,'Sistemas de Información Contable ( E )')]
  if r['id']==10:
   integr='Proyecto Integrador I'
   teor='Teorías y enfoques de la Psicología'
   estr='Estrategias del aprendizaje universitario'
   desa='Desarrollo Personal'
   pens='Pensamiento Filosófico'
   base='Bases sociales del comportamiento'
   raw=[(1,480,530,integr),(1,530,730,integr),(1,730,830,desa),
        (2,480,580,teor),(2,580,680,teor),(2,680,780,pens),
        (3,480,530,estr),(3,530,630,estr),(3,630,730,desa),(3,730,830,desa),
        (4,480,580,'Inglés'),(4,580,780,'Taller de expresión oral y escrita'),
        (5,480,580,'Biología'),(5,580,680,'Biología'),(5,680,780,estr),(5,780,830,pens),
        (6,480,530,base),(6,530,630,base),(6,630,730,base),(6,780,880,'Actividades culturales y deportivas')]
  if r['id']==11:
   raw=[(6,540,720,'Auditoría Financiera II'),(2,840,1020,'Contabilidad Financiera II'),(5,960,1050,'Contabilidad Financiera II'),
        (1,960,1050,'Contabilidad Financiera II'),(4,870,1050,'Contabilidad Financiera II'),
        (2,540,720,'Doctrina y Fundamentos Contables'),(3,840,1020,'Doctrina y Fundamentos Contables'),
        (2,780,870,'Economía General'),(4,780,870,'Economía General'),
        (5,870,960,'Estadística Descriptiva y Probabilidades'),(5,960,1050,'Estadística Descriptiva y Probabilidades'),
        (6,780,960,'Finanzas Corporativas')]
  if r['id']==12:
   # Score unique course/day/interval triples. Three Friday sections of
   # Actividades I share the exact same interval; they are not three OCR wins.
   a1='Actividades I'
   raw=[(2,796,885,a1),(3,796,885,a1),(4,796,885,a1),(5,886,975,a1)]
   raw += [(1,481,615,'Ciudadanía Intercultural'),(1,616,750,'Geometría Analítica'),
           (3,481,570,'Geometría Analítica'),(6,481,615,'Introducción a la Ingeniería en Ciencia de Datos'),
           (2,616,750,'Lenguaje'),(2,481,615,'Matemática Discreta'),(4,481,615,'Matemática Discreta'),
           (3,616,750,'Métodos de Estudio')]
  def norm(name):
   name=re.sub(r'\s*\((?:T|P\d*)\)\s*[-–]?\s*$', '', name, flags=re.I)
   return ''.join(x for x in unicodedata.normalize('NFKD',name.lower()) if x.isalnum())
  expected={(d,start,end,norm(course)) for d,start,end,course in raw}
  def key(x):return (x['day'],x['start'],x['end'],norm(x['course']))
  r['public_expected']=len(expected)
  r['public_correct']=len({key(x) for x in s}&expected)
  r['public_selected_wrong']=sum(x['selected'] and key(x) not in expected for x in s)
  for field in ('boxes','raw_text','warnings','tile_boxes','panels'): r.pop(field,None)
pathlib.Path('ocr-results/independent.json').write_text(json.dumps(a,ensure_ascii=False,indent=2))
PY
adb shell run-as pe.agendaclara.app rm -f files/baseline.json
adb shell am start -W -n pe.agendaclara.app/.ScheduleOcrProbeActivity
for i in $(seq 1 150); do
  if adb shell run-as pe.agendaclara.app test -s files/baseline.json; then break; fi
  sleep 3
done
adb exec-out run-as pe.agendaclara.app cat files/baseline.json > ocr-results/regression.json
python3 - <<'PY'
import json
a=json.load(open('ocr-results/regression.json'))
assert len(a)==7 and all('sessions' in x for x in a),a
PY
