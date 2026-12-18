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
