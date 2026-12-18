"""Deterministic test layouts unrelated to the seven development fixtures."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
import json, random
out=Path('AgendaClara/app/src/debug/assets/schedule_ocr_independent');out.mkdir(parents=True,exist_ok=True)
ref=Path('ocr-results');ref.mkdir(exist_ok=True)
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans'
FONT=lambda s,b=False:ImageFont.truetype(fontpath+('-Bold' if b else '')+'.ttf',s)
W,H=1440,920
D=['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado']
records={}
def page(title):
    im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
    d.text((67,44),title,fill='#101939',font=FONT(40,True))
    return im,d
def centered(d,xy,s,n=23,fill='#19253a',b=False):
    d.multiline_text(xy,s,fill=fill,font=FONT(n,b),anchor='mm',align='center',spacing=7)
def time(v):return f'{v//60:02d}:{v%60:02d}'
def add(i,im,rows):
    im.save(out/f'{i}.jpg',quality=88,optimize=True)
    records[i]=[dict(day=day,course=course,start=start,end=end) for day,course,start,end in rows]
slots=[(480,535),(535,590),(600,655),(655,710),(725,780)]
cells={
 (0,0,2):'Álgebra II',(0,3,4):'Lectura crítica',(1,1,3):'Arte digital',(1,3,5):'Ciencias sociales',
 (2,0,1):'Historia local',(2,2,4):'Programación I',(3,1,3):'Álgebra I',(4,0,2):'Arte digital',(4,3,5):'Geografía'
}
def cards():
    i,d=page('Centro técnico · Grupo B');x0,y0,w,h=240,235,225,114
    d.line((55,128,1380,128),fill='#0b756b',width=8)
    for j,n in enumerate(D[:5]):
        x=x0+j*w
        d.rounded_rectangle((x,y0-64,x+w-13,y0-7),radius=9,fill='#197b73')
        centered(d,(x+(w-13)//2,y0-34),n,24,'white',True)
    for r,(s,e) in enumerate(slots):
        y=y0+r*h
        d.rounded_rectangle((65,y+4,x0-14,y+h-9),radius=8,fill='#e9eeef')
        centered(d,(140,y+h//2),time(s)+'–'+time(e),23,b=True)
    rows=[]
    for (col,r,end),name in cells.items():
        x=x0+col*w;y=y0+r*h
        d.rounded_rectangle((x+1,y+3,x+w-14,y0+end*h-8),radius=8,fill=['#d9f0f1','#f9e8bd','#f6dde6'][col%3])
        centered(d,(x+106,(y+y0+end*h)//2),name,24,b=True)
        rows.append((col+1,name,slots[r][0],slots[end-1][1]))
    return i,rows
im,rows=cards();add(1,im,rows)
rot=im.rotate(6,Image.Resampling.BICUBIC,expand=False,fillcolor='#d1d6d8')
add(2,rot,rows)
dim=ImageEnhance.Brightness(im).enhance(.59)
dim=ImageEnhance.Contrast(dim).enhance(.68)
add(3,dim.resize((940,600),Image.Resampling.BILINEAR),rows)
i,d=page('Ciclo de invierno · Sección 02')
x0,y0,w,h=232,201,188,120
for j,n in enumerate(D):
    x=x0+j*w
    d.rectangle((x,y0-61,x+w,y0),fill='#d9e7ff',outline='#30374b',width=2)
    centered(d,(x+w//2,y0-32),n,21,b=True)
for r,(s,e) in enumerate(slots):
    y=y0+r*h
    d.rectangle((54,y,x0,y+h),outline='#30374b',width=2)
    centered(d,(130,y+h//2),time(s)+' — '+time(e),23)
    for c in range(6):
        x=x0+c*w
        d.rectangle((x,y,x+w,y+h),outline='#30374b',width=2)
grid={(0,0):'Biología',(0,2):'Dibujo',(1,1):'Música',(2,2):'Geometría II',(2,3):'Cívica',
      (3,0):'Robótica',(3,4):'Geometría I',(4,3):'Biología',(5,1):'Historia',(5,4):'Música'}
for (c,r),course in grid.items():
    centered(d,(x0+c*w+w//2,y0+r*h+h//2),course,21,b=True)
add(4,i,[(c+1,name,*slots[r]) for (c,r),name in grid.items()])
i,d=page('Horario de talleres · Turno de mañana')
ys=[233,327,421,515,609,703]
agenda=[(1,'Composición visual',515,605),(2,'Cultura digital',630,725),(3,'Debate',480,575),(5,'Portugués II',600,675),(6,'Botánica',510,570),(6,'Debate',590,665)]
for k,(day,name,start,end) in enumerate(agenda):
    y=ys[k];d.rounded_rectangle((63,y-30,1368,y+43),radius=12,fill=['#e9eefb','#f1eee5'][k%2])
    d.text((95,y-12),D[day-1],font=FONT(27,True),fill='#1c2845')
    d.text((355,y-12),name,font=FONT(27),fill='#1c2845')
    d.text((1000,y-12),time(start)+' a '+time(end),font=FONT(25,True),fill='#1c2845')
add(5,i,agenda)
i,d=page('Horario semanal · Días en filas')
x0,y0,w,h=228,218,231,92
for r,(s,e) in enumerate(slots):
    x=x0+r*w; d.rectangle((x,y0-65,x+w,y0),fill='#e3edf3',outline='#26354e',width=2)
    centered(d,(x+w//2,y0-30),time(s)+'–'+time(e),22,b=True)
for c,day in enumerate(D):
    y=y0+c*h;d.rectangle((55,y,x0,y+h),fill='#e3edf3',outline='#26354e',width=2)
    centered(d,(140,y+h//2),day,22,b=True)
    for r in range(len(slots)):
        x=x0+r*w;d.rectangle((x,y,x+w,y+h),outline='#26354e',width=2)
for (c,r),course in grid.items():
    centered(d,(x0+r*w+w//2,y0+c*h+h//2),course,22,b=True)
add(6,i,[(c+1,name,*slots[r]) for (c,r),name in grid.items()])
i,d=page('Avisos al personal · Sin horario de clases')
notes=['Lunes 08:00 - 08:50 mantenimiento de red.', 'Martes 09:40 - 10:30 limpieza del patio.',
       'Viernes 11:20 - 12:10 inventario de biblioteca.','Los horarios de clases se publicarán por separado.']
for k,n in enumerate(notes):d.text((84,180+110*k),n,font=FONT(34),fill='#24375a')
add(7,i,[])
(ref/'independent-labels.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
