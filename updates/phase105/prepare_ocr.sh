#!/usr/bin/env bash
# Apply the production-only timetable reader after phase 94.
# No signing or publishing. Model is bundled and does not require internet at runtime.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
for phase in   phase96/apply_ocr_cells.py phase97/apply_portable_layouts.py   phase98/apply_split_clock.py phase99/apply_tiny_print.py   phase100/apply_dense_geometry.py phase101/apply_multi_intervals.py   phase102/apply_explicit_cells.py phase103/apply_merged_subjects.py   phase104/apply_header_reread.py phase105/apply_hybrid_product.py; do
  python3 "updates/$phase"
done
asset=AgendaClara/app/src/main/assets
mkdir -p "$asset"
model="$asset/schedule_table_transformer_c11f4033.onnx"
tmp="$(mktemp "$asset/.tatr.XXXXXXXX")"
trap 'rm -f "$tmp"' EXIT
if [[ -n "${AGENDA_TATR_LOCAL:-}" ]]; then
  cp "$AGENDA_TATR_LOCAL" "$tmp"
else
  curl --fail --location --silent --show-error --retry 2 --max-time 120     'https://huggingface.co/Xenova/table-transformer-structure-recognition/resolve/5387550de655512721e1b88e4e42117001ba4813/onnx/model_quantized.onnx' -o "$tmp"
fi
printf '%s  %s\n' c11f4033da75e9c4d41c403ef356e89caa0a37a7d111b55461e7d5ba856bb6b6 "$tmp" | sha256sum -c -
mv "$tmp" "$model"
cp updates/phase105/NOTICE-Table-Transformer.txt "$asset/NOTICE-Table-Transformer.txt"
# Apply the weekly schedule presentation after OCR reconstruction.
python3 updates/phase107/apply_schedule.py
# Keep speech recognition local; improve interpretation of the transcript.
python3 updates/phase108/apply_voice.py
