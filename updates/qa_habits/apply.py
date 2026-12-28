#!/usr/bin/env python3
"""Install approved native Habits after icon gallery and home two-actions patches."""
from pathlib import Path
from shutil import copyfile
here = Path(__file__).parent
main = Path("AgendaClara/app/src/main")
java = main / "java/pe/agendaclara/app"
def change(path, old, new):
    raw = path.read_text()
    if new in raw:
        return
    assert raw.count(old) == 1, f"{path}: expected unique anchor {old!r}"
    path.write_text(raw.replace(old, new, 1))
for name in ("HabitStore.java", "HabitAlarm.java", "HabitVoiceDraft.java", "HabitsActivity.java"):
    copyfile(here / name, java / name)
change(java / "MiDiaDashboard.java",
       "        MiDiaActivitiesUi.addCourse(activity, body,",
       "        HabitsActivity.addToday(activity, body);\n        MiDiaActivitiesUi.addCourse(activity, body,")
change(java / "MiDiaMorePage.java", '        section(a, "Organización");',
       '        section(a, "Organización");\n        link(a, a.body, "Hábitos", "Organiza tus rutinas y avisos diarios", "calendar",\n                () -> HabitsActivity.open(a));')
manifest = main / "AndroidManifest.xml"
change(manifest, '        <receiver android:name=".ReminderReceiver" android:exported="false" />',
'''        <activity android:name=".HabitsActivity" android:exported="false" android:configChanges="orientation|screenSize|keyboardHidden" android:windowSoftInputMode="adjustResize"/>
        <receiver android:name=".HabitAlarm" android:exported="false">
            <intent-filter>
                <action android:name="android.intent.action.BOOT_COMPLETED" />
                <action android:name="android.intent.action.MY_PACKAGE_REPLACED" />
                <action android:name="android.intent.action.TIME_SET" />
                <action android:name="android.intent.action.TIMEZONE_CHANGED" />
                <action android:name="android.app.action.SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED" />
            </intent-filter>
        </receiver>
        <receiver android:name=".ReminderReceiver" android:exported="false" />''')
assert (java / "HabitIconCatalog.java").exists(), "Apply approved habit icon catalog first"
assert 'static void openHabit(' in (java / "TaskIconSheet.java").read_text()
assert 'static void captureText(' in (java / "VoiceQuickTask.java").read_text()
assert (java / "MiDiaQuickActions.java").read_text().count("option(activity, parent,") == 2
print("Hábitos: native source, direct entry points and independent reminders installed")
