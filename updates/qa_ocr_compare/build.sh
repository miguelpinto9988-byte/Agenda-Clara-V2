#!/usr/bin/env bash
set -euo pipefail
root="$PWD"
base="$RUNNER_TEMP/agenda-baseline"
git fetch --no-tags --depth=1 origin f65d53dad06bcaa6b4817d185ed122312e065421
git worktree add --detach "$base" FETCH_HEAD
git fetch --no-tags --depth=1 origin 857cebc4e95c20805fdb3db0326db739a1c36ca4
test "$(git rev-parse FETCH_HEAD)" = 857cebc4e95c20805fdb3db0326db739a1c36ca4
git archive FETCH_HEAD updates/qa_schedule_ocr | tar -x -C "$base"
git archive FETCH_HEAD updates/qa_schedule_ocr | tar -x -C "$root"
keytool -genkeypair -keystore "$RUNNER_TEMP/agenda-qa.jks" -storepass android -keypass android -alias agendaclara -dname "CN=QA OCR" -keyalg RSA -validity 30 -storetype JKS
build() {
  local dir="$1" tag="$2"
  cd "$dir"
  bash updates/phase92/reconstruct_31510.sh
  bash updates/phase94/apply_design.sh
  bash updates/phase105/prepare_ocr.sh
  python3 updates/phase43/install_vosk_es.py
  python3 updates/phase106/prepare_version.py
  bash updates/apply_icons_whatsapp.sh
  python3 updates/release31512/prepare_version.py
  python3 AgendaClara/tools/build_whatsapp.py --go "$(command -v go)" --ndk "${ANDROID_HOME}/ndk/28.2.13676358"
  mkdir -p AgendaClara/signing
  cp "$RUNNER_TEMP/agenda-qa.jks" AgendaClara/signing/development.jks
  chmod +x AgendaClara/gradlew
  # Only in the QA source checkout, not production.
  python3 updates/qa_schedule_ocr/install.py
  python3 "$root/updates/qa_ocr_compare/probe_metrics.py"
  if [[ "$tag" == candidate ]]; then
    python3 updates/phase77/generate_ocr_fixture.py
    python3 updates/qa_ocr_blocks/probe.py
    python3 "$root/updates/qa_ocr_compare/synthetic_probe.py"
    python3 "$root/updates/qa_ocr_compare/progress_probe.py"
  fi
  (cd AgendaClara && ./gradlew --no-daemon :app:assembleDebug)
  cp AgendaClara/app/build/outputs/apk/debug/app-debug.apk "$RUNNER_TEMP/agenda-$tag.apk"
  cd "$root"
}
build "$base" baseline
build "$root" candidate
