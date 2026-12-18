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
# Reserved real sections: same institutions, different semesters/programs.
# Neither is used for development decisions or copied to the repository.
add_reserve(){
 local previous="$1" index="$2" page="$3" href="$4" title="$5" x0="$6" y0="$7" x1="$8" y1="$9"
 if test -f "$d/$previous.jpg" && curl -fLsS --retry 1 --max-time 20 "$href" -o "/tmp/reserve-$index.pdf" && pdftoppm -f "$page" -l "$page" -r 145 -jpeg -singlefile "/tmp/reserve-$index.pdf" "/tmp/reserve-$index"; then
    python3 - "$d/$index.jpg" "$index" "$x0" "$y0" "$x1" "$y1" <<'PY'
import sys
from PIL import Image
dest,i,*coords=sys.argv[1:]
im=Image.open(f'/tmp/reserve-{i}.jpg')
w,h=im.size
side=list(map(float,coords))
im.crop(tuple(round(v*(w if k%2==0 else h)) for k,v in enumerate(side))).save(dest,quality=93)
PY
    printf '%s\n%s\n' "$title" "$href" >> ocr-results/public-fixture.txt
 fi
}
add_reserve 9 10 4 'https://web.unfv.edu.pe/facultades/faps/images/escuela_profesional/Horarios/HORARIO_2026_I.pdf' 'UNFV Psicología 2026-I, primer ciclo MD, parte superior de la página 4' .031 .166 .969 .760
add_reserve 10 11 1 'https://contabilidad.unmsm.edu.pe/wp-content/uploads/2026/10/HORARIO-DE-IMPLEMENTACON-SEMESTRE-ACADEMICO-2026-II-ACTUALIZADO-Y-FIRMADOF-1.pdf' 'UNMSM Contabilidad cursos implementados 2026-II, primeras ocho filas' .018 .221 .969 .600
add_reserve 11 12 1 'https://fia.usmp.edu.pe/wp-content/uploads/2026/03/ciencia_datos-1.pdf' 'USMP Ingeniería en Ciencia de Datos, primer ciclo: título compartido entre varias actividades' .053 .193 .958 .553
