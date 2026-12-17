#!/usr/bin/env python3
"""Preflight: every canonical Android icon is packaged as its own transparent PNG."""
from pathlib import Path
import hashlib,json,sys,re,xml.etree.ElementTree as ET
from PIL import Image
here=Path(__file__).resolve().parent
root=Path(sys.argv[1])/'app/src/main'
manifest=json.loads((here/'assets.json').read_text())
art=root/'res/drawable-nodpi'
images=list(art.glob('agenda_art_*.png'))
assert len(images)==len(manifest)==54
for key,meta in manifest.items():
 p=art/('agenda_art_'+key+'.png')
 assert p.read_bytes()==(here/'icons'/(key+'.png')).read_bytes()
 assert hashlib.sha256(p.read_bytes()).hexdigest()==meta['sha256']
 with Image.open(p) as im:
  assert im.mode=='RGBA' and im.getchannel('A').getextrema()[0]==0
  assert list(im.size)==meta['pixels']
j=root/'java/pe/agendaclara/app'
role=(j/'AgendaIconography.java').read_text()
names=set(re.findall(r'R.drawable.agenda_art_(\w+)',role))
assert names==set(manifest),(names-set(manifest),set(manifest)-names)
assert not any(x in role for x in ['BitmapRegionDecoder','createBitmap','getPixels('])
ns='{http://schemas.android.com/apk/res/android}'
d=ET.parse(root/'AndroidManifest.xml').getroot().find('application')
assert d.attrib[ns+'icon']=='@mipmap/agenda_launcher'
for f in ('res/mipmap-anydpi-v26/agenda_launcher.xml','res/mipmap-nodpi/agenda_launcher.png'):
 assert (root/f).is_file()
# Existing product identifiers and notification-resource choices remain unchanged.
assert '@string/app_name' == d.attrib[ns+'label']
assert 'ColorStateList.valueOf(RED)' not in (j/'ScheduleActivity.java').read_text().split('remove.setImageDrawable')[0][-90:]
print('PASS: 54 PNG/roles with transparency, safe launcher resources and identical packaged checksums')
