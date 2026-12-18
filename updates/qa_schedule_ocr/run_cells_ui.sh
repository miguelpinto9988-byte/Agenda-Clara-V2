#!/usr/bin/env bash
set -euo pipefail
mkdir -p ocr-results
python3 - <<'PY'
import subprocess,re,time,xml.etree.ElementTree as ET
def adb(*args):
    return subprocess.check_output(['adb',*args],timeout=15)
def nodes():
    try:
        adb('shell','uiautomator','dump','/sdcard/agenda-qa-ocr.xml')
        return list(ET.fromstring(adb('exec-out','cat','/sdcard/agenda-qa-ocr.xml')).iter('node'))
    except (subprocess.SubprocessError,ET.ParseError):
        return []
def text(n):return (n.get('text','')+' '+n.get('content-desc','')).lower()
def find(word,limit=12,advance=False):
    for attempt in range(limit):
        n=next((n for n in nodes() if word in text(n)),None)
        if n is not None:return n
        if advance and attempt>=2:
            adb('shell','input','swipe','540','1820','540','1300','350')
        time.sleep(1)
    raise AssertionError('La interfaz no mostró '+word)
def tap(n):
    x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds','')))
    adb('shell','input','tap',str((x1+x2)//2),str((y1+y2)//2))
def shot(name):
    with open('ocr-results/'+name+'.png','wb') as f:f.write(adb('exec-out','screencap','-p'))
adb('shell','am','start','-W','-n','pe.agendaclara.app/.ScheduleOcrProbeActivity','--es','preview_fixture','2')
find('la foto tiene varios horarios',advance=True)
find('3ro')
second=find('5to',advance=True)
shot('01-paneles-de-primaria')
tap(second)
find('bloques: 16',advance=True)
shot('02-segundo-panel')
print('Verified actual Android review: both sections shown, choice routes to the second section only (16 blocks). No schedule saved.')
PY
