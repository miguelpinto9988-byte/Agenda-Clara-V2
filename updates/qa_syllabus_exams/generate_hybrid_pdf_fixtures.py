from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",42)
image=Image.new("RGB",(1250,640),"white"); d=ImageDraw.Draw(image)
for i,line in enumerate(("PRIMER EXAMEN PARCIAL 09/10/2026","SEGUNDO EXAMEN PARCIAL 13/11/2026","TERCER EXAMEN PARCIAL 11/12/2026")):
    y=105+i*140
    d.rectangle((28,y-12,1200,y+72),outline="black",width=3)
    d.text((58,y),line,font=font,fill="black")
decor=Image.effect_noise((850,530),45).convert("RGB")
header=(
 "Documento de planificación. Este curso desarrolla métodos de trabajo y aprendizaje.",
 "El equipo docente presenta información para el desarrollo de las sesiones prácticas.",
 "En este documento se identifican las actividades previstas para el semestre."
)
for name in ("mixed","pure","cover","small_logo","digital"):
    c=canvas.Canvas(name+".pdf",pagesize=(612,792))
    if name!="pure":
        c.setFont("Helvetica",10)
        for i,line in enumerate(header):c.drawString(48,736-i*17,line)
        c.setFont("Helvetica-Bold",14)
        c.drawString(48,633,"PORTADA DEL PROGRAMA" if name=="cover" else "8.2 Cronograma de evaluación")
    if name in ("mixed","pure","cover","small_logo"):
        w,h=(100,65) if name=="small_logo" else (510,330)
        c.drawImage(ImageReader(decor if name in ("cover","small_logo") else image),48,239,width=w,height=h)
    if name=="digital":
        c.setFont("Helvetica",14)
        for i,line in enumerate(("Primer examen parcial 09/10/2026","Segundo examen parcial 13/11/2026","Tercer examen parcial 11/12/2026")):
            c.drawString(48,560-i*40,line)
    c.showPage();c.save()
