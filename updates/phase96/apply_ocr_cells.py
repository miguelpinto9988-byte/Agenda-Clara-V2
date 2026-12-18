from pathlib import Path
import sys

root=Path(sys.argv[1] if len(sys.argv)>1 else "AgendaClara")
java=root/"app/src/main/java/pe/agendaclara/app"
files=Path(__file__).parent

def edit(path, substitutions):
    f=java/path
    data=f.read_text()
    for old,new in substitutions:
        if data.count(old)!=1:
            raise SystemExit(f"Unexpected {path} anchor: {old[:90]}")
        data=data.replace(old,new)
    f.write_text(data)

for new in ("ScheduleTableCells.java","ScheduleCellReread.java"):
    (java/new).write_text((files/new).read_text())
edit("ScheduleParser.java",[
    ("public final LinkedHashSet<String> reviewOnlyKeys=new LinkedHashSet<>();}",
     "public final LinkedHashSet<String> reviewOnlyKeys=new LinkedHashSet<>(); public final ArrayList<ScheduleTableCells.Panel> photoPanels=new ArrayList<>();}")
])
edit("ScheduleGridInterpreter.java",[
    ("Matcher m=ScheduleParser.TIME.matcher(folded);",
     "Matcher m=ScheduleParser.TIME.matcher(ScheduleTableCells.restoreClockSeparator(folded));")
])
edit("ScheduleOcr.java",[
    ("""        if(recognized==null)return new ScheduleParser.Result();
        ArrayList<ScheduleGridInterpreter.Line> lines=new ArrayList<>();""",
     """        return analyzeGeometry(recognized,tiles,imageWidth,imageHeight,geometry(recognized),Collections.emptyList());
    }
    public static ScheduleParser.Result analyzePhoto(Text recognized,List<ScheduleGridInterpreter.Tile> tiles,
            android.graphics.Bitmap bitmap,com.google.mlkit.vision.text.TextRecognizer scanner){
        if(recognized==null)return new ScheduleParser.Result();
        ScheduleCellReread.Result refined=ScheduleCellReread.run(scanner,geometry(recognized,tiles),bitmap);
        return analyzeGeometry(recognized,tiles,bitmap.getWidth(),bitmap.getHeight(),refined.lines,refined.notices);
    }
    static List<ScheduleGridInterpreter.Line> geometry(Text recognized){
        return geometry(recognized,Collections.emptyList());
    }
    private static List<ScheduleGridInterpreter.Line> geometry(Text recognized,List<ScheduleGridInterpreter.Tile> tiles){
        ArrayList<ScheduleGridInterpreter.Line> lines=new ArrayList<>();
        if(recognized==null)return lines;"""),
    ("""                    lines.add(new ScheduleGridInterpreter.Line(line.getText(),r.left,r.top,r.right,r.bottom));""",
     """                    if(!splitAtTileEdges(line,tiles,lines))
                        lines.add(new ScheduleGridInterpreter.Line(line.getText(),r.left,r.top,r.right,r.bottom));"""),
    ("""        // 1. Vistazo general: contabilizar encabezados, horas y texto reconocible.""",
     """        return lines;
    }
    private static boolean splitAtTileEdges(Text.Line line,List<ScheduleGridInterpreter.Tile> tiles,
            List<ScheduleGridInterpreter.Line> output){
        if(tiles.size()<2||line.getElements().size()<2)return false;
        LinkedHashMap<ScheduleGridInterpreter.Tile,List<Text.Element>> groups=new LinkedHashMap<>();
        for(Text.Element word:line.getElements()){
            Rect w=word.getBoundingBox();
            if(w==null||w.width()<=0)return false;
            ScheduleGridInterpreter.Tile owner=null;
            for(ScheduleGridInterpreter.Tile tile:tiles){
                int overlap=Math.max(0,Math.min(w.right,tile.right)-Math.max(w.left,tile.left));
                if(w.centerY()<tile.top||w.centerY()>tile.bottom||overlap<w.width()*.72)continue;
                if(owner!=null)return false;
                owner=tile;
            }
            if(owner==null)return false;
            groups.computeIfAbsent(owner,x->new ArrayList<>()).add(word);
        }
        if(groups.size()<2)return false;
        ArrayList<ScheduleGridInterpreter.Tile> ordered=new ArrayList<>(groups.keySet());
        ordered.sort(Comparator.comparingInt(tile->tile.left));
        for(int i=1;i<ordered.size();i++)
            if(ordered.get(i-1).right>ordered.get(i).left+3)return false;
        for(ScheduleGridInterpreter.Tile tile:ordered){
            List<Text.Element> elements=groups.get(tile);
            elements.sort(Comparator.comparingInt(w->w.getBoundingBox().left));
            Rect bounds=new Rect(elements.get(0).getBoundingBox());
            ArrayList<String> words=new ArrayList<>();
            for(Text.Element w:elements){bounds.union(w.getBoundingBox());words.add(w.getText());}
            output.add(new ScheduleGridInterpreter.Line(String.join(" ",words),bounds.left,bounds.top,bounds.right,bounds.bottom));
        }
        return true;
    }
    private static ScheduleParser.Result analyzeGeometry(Text recognized,List<ScheduleGridInterpreter.Tile> tiles,
            int imageWidth,int imageHeight,List<ScheduleGridInterpreter.Line> lines,List<String> textNotices){
        if(recognized==null)return new ScheduleParser.Result();
        List<ScheduleTableCells.Panel> panels=ScheduleTableCells.parse(lines,imageWidth,imageHeight);
        if(panels.size()==1){
            ScheduleParser.Result result=panels.get(0).result;
            result.uncertain.addAll(0,textNotices);
            return result;
        }
        if(panels.size()>1){
            ScheduleParser.Result result=new ScheduleParser.Result();
            result.photoPanels.addAll(panels);
            return result;
        }
        // 1. Vistazo general: contabilizar encabezados, horas y texto reconocible."""),
    ("""        return corroboration(combined,glance);""",
     """        combined.uncertain.addAll(0,textNotices);
        return corroboration(combined,glance);""")
])

p=java/"ScheduleActivity.java"
s=p.read_text()
a=s.index("                int imageWidth=photo.bitmap.getWidth()")
b=s.index("    private void review(){",a)
old=s[a:b]
logic=old[old.index("                        // Preserve"):old.index("                        show(5);")]
logic=logic.replace("                        ","        ",1)
s=s[:a]+'''                final android.graphics.Bitmap overlay=buildPhotoPreview(photo.bitmap,rectangles);
                final ScheduleParser.Result parsed;
                final String title;
                TextRecognizer scanner=TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
                try{
                    com.google.mlkit.vision.text.Text text=com.google.android.gms.tasks.Tasks.await(scanner.process(photo.image));
                    parsed=ScheduleOcr.analyzePhoto(text,rectangles,photo.bitmap,scanner);
                    title=ScheduleTitleParser.suggest(text.getText());
                }catch(Exception ex){
                    overlay.recycle();throw ex;
                }finally{
                    scanner.close();if(!photo.bitmap.isRecycled())photo.bitmap.recycle();
                }
                runOnUiThread(()->{
                    recognizing=false;
                    if(isFinishing()||isDestroyed()){overlay.recycle();return;}
                    if(photoPreview!=null&&!photoPreview.isRecycled())photoPreview.recycle();
                    photoPreview=overlay;detectedTitle=title;
                    applyDetectedPhoto(parsed);show(5);
                });
            }catch(Exception e){runOnUiThread(()->{recognizing=false;if(!isFinishing()&&!isDestroyed()){toast("No se pudo leer la imagen. Prueba con otra foto.");show(1);}});}
        });
    }
    private void applyDetectedPhoto(ScheduleParser.Result result){
        detected=result;
'''+ '\n'.join(line[16:] if line.startswith('                        ') else line.lstrip() for line in old[old.index("                        // Preserve"):old.index("                        show(5);")].splitlines())+'''
    }
'''+s[b:]
s=s.replace('''        if(detected.candidates.isEmpty())top.addView(txt("No se han detectado clases completas. Puedes crearlas manualmente.",14,RED,false));''','''        if(!detected.photoPanels.isEmpty()){
            top.addView(txt("La foto tiene varios horarios. Elige uno para revisarlo por separado.",14,INK,true));
            for(ScheduleTableCells.Panel panel:detected.photoPanels){
                top.addView(btn(panel.label,()->{
                    detectedTitle=panel.label;applyDetectedPhoto(panel.result);show(5);
                },false));
                space(top,6);
            }
            return;
        }
        if(detected.candidates.isEmpty())top.addView(txt("No se han detectado clases completas. Puedes crearlas manualmente.",14,RED,false));''')
p.write_text(s)
