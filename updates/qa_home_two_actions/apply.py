#!/usr/bin/env python3
"""Only the Inicio > Acciones rápidas presentation changes."""
from pathlib import Path
import re
p = Path("AgendaClara/app/src/main/java/pe/agendaclara/app/MiDiaQuickActions.java")
source = p.read_text()
voice = re.compile(r'\n\s*option\(activity, parent, "Tarea rápida",.*?\);\n', re.S)
match = voice.search(source)
assert match and source.count('"Tarea rápida"') == 1, "Existing voice shortcut changed"
assert "VoiceQuickTask.show(activity)" in match.group(0), "Voice shortcut no longer opens its existing workflow"
assert source.count("option(activity, parent,") == 3
result = source[:match.start()] + "\n" + source[match.end():]
assert result.count("option(activity, parent,") == 2
assert 'option(activity, parent, "Nueva tarea",' in result
assert 'option(activity, parent, "Nueva nota",' in result
assert 'activity.openEditor(-1, null, null)' in result
assert 'StickyNotesUi.showEditor(activity, null)' in result
# Dictation remains in both original editors.
main = (p.parent / "MainActivity.java").read_text()
notes = (p.parent / "StickyNotesUi.java").read_text()
assert 'VoiceQuickTask.captureText(this,"Dictar tarea"' in main
assert 'VoiceQuickTask.captureText(a,"Dictar nota"' in notes
p.write_text(result)
print("PASS: Inicio now has exactly two shortcuts; the original task and note editors and their dictation are preserved.")
