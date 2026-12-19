from pathlib import Path
from urllib.request import urlretrieve
from hashlib import sha256
from zipfile import ZipFile
import os
MODELS={
'adapter.ort':'04b54114c8aab534222922640f7ca0882948ff9f6ed76777f6e184e55a8e8b15',
'cross_kv.ort':'4bfd0a641d72ccdae22751f86bbb2e25ff70c1fba4f81213f2415a1accff9618',
'decoder_kv.ort':'5b77c3d6baf801ef925a5bc54d7eb3db0c35ebbb86f8eaf5390d7f5bb42fef37',
'encoder.ort':'a9b8d6d5d9348d0e319cceffdb0196ef622df8e4e9f3fb4797dcd8dfafd50857',
'frontend.model.ort':'69c76287f49db365aa278d4908ec450e69ca1b4bfb7e836159d963d623ee0c13',
'frontend.weights.ort':'2f5a0eb5f3004c9447810d74274a352746319a32144e31d95ef410f425b84dda',
'streaming_config.json':'12d16c7f5ea6734d197b79baf47914ea7e996d6fca8d303a19aca10d0617cecc',
'tokenizer.bin':'5fbb7d4314dcb18e03c5f975609e4a4cd572b22b01d2b2accb1b3e6830696f36'
}
app=Path('AgendaClara/app');libs=app/'libs';libs.mkdir(exist_ok=True)
assets=app/'src/main/assets/moonshine_small_es_20260824';assets.mkdir(parents=True,exist_ok=True)
def fetch(url,dest,wanted,local=None):
    if dest.exists() and sha256(dest.read_bytes()).hexdigest()==wanted:return dest
    tmp=dest.with_suffix(dest.suffix+'.partial')
    if local is not None:
        import shutil
        shutil.copyfile(local,tmp)
    else:
        import subprocess
        subprocess.run(['curl','-fLsS','--retry','2','--max-time','120',url,'-o',str(tmp)],check=True)
    if sha256(tmp.read_bytes()).hexdigest()!=wanted:raise ValueError(f'Hash no coincide: {dest.name}')
    tmp.replace(dest);return dest
models=os.environ.get('AGENDA_MOON_LOCAL')
for n,h in MODELS.items():
    fetch('https://download.moonshine.ai/model/small-streaming-es/quantized_26_08_24/'+n,assets/n,h,Path(models)/n if models else None)
local=os.environ.get('AGENDA_MOON_AAR')
raw=fetch('https://repo.maven.apache.org/maven2/ai/moonshine/moonshine-voice/0.1.6/moonshine-voice-0.1.6.aar',
          libs/'moonshine-original.download','65282ac1a1381ee99ecf1190f9059c9ef41684e8afb3fea90db8ca150865b52d',Path(local) if local else None)
with ZipFile(raw) as src, ZipFile(libs/'moonshine-local.aar','w') as dst:
    # Use the official Android ONNX Runtime once, matching Moonshine's 1.23.2
    # C API and keeping the corresponding Java bindings for schedule OCR.
    for entry in src.infolist():
        if entry.filename.startswith('jni/') and entry.filename.endswith('/libonnxruntime.so'):continue
        if entry.filename=="AndroidManifest.xml":
            dst.writestr(entry,'<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="ai.moonshine.voice" />')
            continue
        dst.writestr(entry,src.read(entry))
(assets/'NOTICE.txt').write_text('Moonshine Small Streaming Spanish, MIT\nhttps://github.com/moonshine-ai/moonshine\nhttps://moonshine-voice.readthedocs.io/en/stable/models/available-models/\n')
print("Modelo español empaquetado, todos los hashes verificados")
