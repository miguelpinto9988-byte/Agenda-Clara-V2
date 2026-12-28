#!/usr/bin/env bash
# Apply the validated app changes to reconstructed production sources.
set -euo pipefail
python3 updates/phase107/apply_schedule.py
python3 updates/phase108/apply_voice.py
python3 updates/phase109/apply.py
python3 updates/phase110/apply.py
python3 updates/phase111/patch.py
python3 updates/phase112/patch.py
python3 updates/phase113/patch.py
python3 updates/phase114/patch.py
python3 updates/phase115/patch.py
python3 updates/phase116/patch.py
python3 updates/phase117/patch.py
python3 updates/phase118/patch.py
python3 updates/phase119/patch.py
python3 updates/phase120/patch.py
python3 updates/phase121/patch.py
python3 updates/phase122/patch.py
python3 updates/qa_creation_redesign/calendar_icons.py
python3 updates/qa_creation_redesign/syllabus_insets.py
python3 updates/qa_creation_redesign/schedule_nav.py
python3 updates/qa_creation_redesign/task_note_flow.py
python3 updates/qa_creation_redesign/apply_course_icons.py
python3 updates/qa_creation_redesign/horario_flow.py
python3 updates/qa_creation_redesign/schedule_course_icons.py
python3 updates/qa_creation_redesign/course_icons_other_surfaces.py
python3 updates/qa_creation_redesign/clean_icon_surfaces.py
python3 updates/qa_creation_redesign/install_course_art.py
cp updates/qa_creation_redesign/expanded_art/ic_agenda_*.png AgendaClara/app/src/main/res/drawable-nodpi/
python3 updates/qa_creation_redesign/expanded_icon_catalog.py --require-assets "$@"
python3 updates/qa_creation_redesign/task_note_icon_catalog.py
python3 updates/apply_widget_catalog_icons.py
python3 "updates/qa_whatsapp/apply_link_groups.py"
python3 "updates/qa_whatsapp/apply_tasks.py"
python3 "updates/qa_whatsapp/apply_whatsapp_iso.py"
python3 "updates/qa_whatsapp/apply_explicit_obligations.py"
python3 "updates/qa_whatsapp/apply_conversation_cycle2.py"
python3 "updates/qa_whatsapp/apply_history_period.py"
python3 "updates/qa_whatsapp/apply_history_fallback.py"
python3 "updates/qa_whatsapp/apply_native_history.py"
python3 "updates/qa_whatsapp/apply_reconnection_guard.py"
python3 "updates/qa_whatsapp/apply_review_all.py"
python3 "updates/qa_whatsapp/apply_cycle2.py"
python3 "updates/qa_whatsapp/apply_five_day_review.py"
python3 "updates/qa_whatsapp/apply_confirm_history_request.py"
python3 updates/phase109/bundle.py

python3 updates/qa_ocr_blocks/apply.py
python3 updates/qa_home_two_actions/apply.py

python3 updates/qa_habit_icons/apply.py
python3 updates/qa_habits/apply.py

python3 updates/qa_listados/apply.py

python3 updates/qa_task_editor_compact/apply.py
python3 updates/qa_note_editor_compact/apply.py

python3 updates/qa_ocr_strict/apply.py
python3 updates/qa_ocr_strict/apply_review.py
