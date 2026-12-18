#!/usr/bin/env bash
set -euo pipefail
mkdir -p ocr-results
d=AgendaClara/app/src/debug/assets/schedule_ocr_independent
url='https://web.unfv.edu.pe/facultades/faps/images/escuela_profesional/Horarios/HORARIO_2026_2.pdf'
if command -v pdftoppm >/dev/null && curl -fLsS --retry 2 --max-time 22 "$url" -o /tmp/ocr-unfv.pdf && pdftoppm -f 4 -l 4 -r 135 -jpeg -singlefile /tmp/ocr-unfv.pdf /tmp/ocr-unfv-page && test -s /tmp/ocr-unfv-page.jpg; then
  cp /tmp/ocr-unfv-page.jpg "$d/8.jpg"
  printf 'UNFV Psicología, p. 4\n%s\n' "$url" > ocr-results/public-fixture.txt
else
  echo 'Public sample unavailable on runner; no replacement counted as real.' > ocr-results/public-fixture.txt
fi
# Different university and layout. The test uses the first section only.
san='https://contabilidad.unmsm.edu.pe/wp-content/uploads/2026/03/HORARIO-2026-I-AULAS-ADICIONALESF.pdf'
if test -f "$d/8.jpg" && curl -fLsS --retry 1 --max-time 18 "$san" -o /tmp/ocr-unmsm.pdf && pdftoppm -f 1 -l 1 -r 170 -jpeg -singlefile /tmp/ocr-unmsm.pdf /tmp/ocr-unmsm-page; then
  python3 - <<'PY'
from PIL import Image
im=Image.open('/tmp/ocr-unmsm-page.jpg')
w,h=im.size
im.crop((round(w*.055),round(h*.219),round(w*.848),round(h*.442))).save(
    'AgendaClara/app/src/debug/assets/schedule_ocr_independent/9.jpg',quality=92)
PY
  printf 'UNMSM Contabilidad, primera sección del documento de aulas adicionales\n%s\n' "$san" >> ocr-results/public-fixture.txt
fi
