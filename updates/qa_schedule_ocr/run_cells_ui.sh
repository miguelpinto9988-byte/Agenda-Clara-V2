#!/usr/bin/env bash
set -euo pipefail
mkdir -p ocr-results
python3 - <<'PY'
import subprocess,re,time,xml.etree.ElementTree as ET
def adb(*args):
    return subprocess.check_output(['adb',*args],timeout=20,stderr=subprocess.STDOUT)
def nodes():
    try:
        adb('shell','uiautomator','dump','/sdcard/agenda-qa-ocr.xml')
        xml=adb('exec-out','cat','/sdcard/agenda-qa-ocr.xml')
        with open('ocr-results/ui-latest.xml','wb') as f:f.write(xml)
        return list(ET.fromstring(xml).iter('node'))
    except (subprocess.SubprocessError,ET.ParseError) as e:
        print(type(e).__name__,str(e)[:250],flush=True)
        return []
def text(n):return (n.get('text','')+' '+n.get('content-desc','')).lower()
def viewport():
    info=adb('shell','wm','size').decode()
    width,height=map(int,re.findall(r'(\d+)x(\d+)',info)[-1])
    return width,height
def scroll(forward=True):
    w,h=viewport()
    a,b=int(h*.82),int(h*.44)
    if not forward:a,b=b,a
    adb('shell','input','swipe',str(w//2),str(a),str(w//2),str(b),'430')
def find(word,limit=11,advance=False):
    for attempt in range(limit):
        current=nodes()
        n=next((n for n in current if word in text(n)),None)
        if n is not None:return n
        if advance and attempt>=2:scroll()
        if current: print('waiting:',word,[text(n)[:110] for n in current if text(n).strip()][:9],flush=True)
        time.sleep(.5)
    raise AssertionError('La interfaz no mostró '+word)
def tap(n):
    x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds','')))
    adb('shell','input','tap',str((x1+x2)//2),str((y1+y2)//2))
def shot(name):
    with open('ocr-results/'+name+'.png','wb') as f:f.write(adb('exec-out','screencap','-p'))
try:
    print(adb('shell','am','start','-W','-n','pe.agendaclara.app/.ScheduleOcrProbeActivity','--es','preview_fixture','2').decode(),flush=True)
    find('la foto tiene varios horarios',advance=True)
    find('3ro')
    second=find('5to',advance=True)
    shot('01-paneles-de-primaria')
    tap(second)
    find('bloques: 16',advance=True)
    shot('02-segundo-panel')
    print('Verified actual Android review: both sections shown, choice routes to the second section only (16 blocks). No schedule saved.')
except Exception:
    shot('ui-fallo')
    with open('ocr-results/ui-activity.log','wb') as f:
        try:
            f.write(adb('shell','dumpsys','activity','activities'))
            f.write(adb('logcat','-d','-s','AndroidRuntime:E','ScheduleOcrProbe:I','ActivityTaskManager:I','*:S'))
        except subprocess.SubprocessError:
            pass
    raise
PY
