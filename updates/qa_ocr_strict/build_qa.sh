#!/usr/bin/env bash
set -euo pipefail
git fetch --no-tags --depth=1 origin 857cebc4e95c20805fdb3db0326db739a1c36ca4
test "$(git rev-parse FETCH_HEAD)" = 857cebc4e95c20805fdb3db0326db739a1c36ca4
git archive FETCH_HEAD updates/qa_schedule_ocr | tar -x -C "$PWD"
bash updates/phase92/reconstruct_31510.sh
bash updates/phase94/apply_design.sh
bash updates/phase105/prepare_ocr.sh
python3 updates/phase43/install_vosk_es.py
python3 updates/phase106/prepare_version.py
bash updates/apply_icons_whatsapp.sh
python3 updates/release31512/prepare_version.py
python3 updates/release31513/prepare_version.py
python3 updates/phase77/generate_ocr_fixture.py
python3 updates/qa_schedule_ocr/install.py
python3 updates/qa_ocr_strict/probe_metrics.py
python3 updates/qa_ocr_strict/install_qa.py
python3 AgendaClara/tools/build_whatsapp.py --go "$(command -v go)" --ndk "${ANDROID_HOME}/ndk/28.2.13676358"
mkdir -p AgendaClara/signing
keytool -genkeypair -keystore AgendaClara/signing/development.jks -storepass android -keypass android -alias agendaclara -dname "CN=QA OCR" -keyalg RSA -validity 30 -storetype JKS
chmod +x AgendaClara/gradlew
(cd AgendaClara && ./gradlew --no-daemon :app:assembleDebug)
