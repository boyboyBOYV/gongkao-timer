import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
tmp = tempfile.mkdtemp(prefix="gkt_dialogs_")
os.environ["GKT_DATA_DIR"] = tmp

from gk_timer import App
from records_page import EditRunDialog, parse_duration
from timer_page import TargetTimeDialog

passed = []
failed = []


def check(condition, name):
    (passed if condition else failed).append(name)
    print(("  ok  - " if condition else "  FAIL- ") + name)


def close_enough(a, b, tol=0.01):
    return abs(float(a) - float(b)) <= tol


print("duration parsing")
check(parse_duration("12") == 720, "plain minutes")
check(parse_duration("8:30") == 510, "mm:ss")
check(parse_duration("1:02:03") == 3723, "hh:mm:ss")
check(parse_duration("08：30") == 510, "full-width colon")


app = App()
app.update()

print("target dialog")
timer = app.timer_page


class TargetTest(TargetTimeDialog):
    def wait_window(self, *args, **kwargs):
        pass


target_dialog = TargetTest(app, timer.modules, timer.total_target / 60)
app.update()
target_dialog.entries[0].set("10")
target_dialog.total_entry.set("125")
target_dialog._save()
check(target_dialog.result is not None, "target dialog returned a value")
if target_dialog.result:
    values, total = target_dialog.result
    check(close_enough(values[0], 10), "first module target edited")
    check(close_enough(values[1], 33), "other module targets preserved")
    check(close_enough(total, 125), "suite target edited")

print("single-module target dialog")
single_mods = [{"name": "公安专业科目", "target": 120 * 60, "color": "#3B82F6"}]
single_dialog = TargetTest(app, single_mods, 120, single=True)
app.update()
check(single_dialog.winfo_exists(), "single dialog built")
check(not single_dialog.total_row.winfo_manager(), "single dialog hides the total row")
single_dialog.entries[0].set("100")
single_dialog._save()
check(single_dialog.result is not None, "single dialog returned a value")
if single_dialog.result:
    values, total = single_dialog.result
    check(close_enough(values[0], 100), "single module target edited")
    check(close_enough(total, 100), "single dialog total follows the module")

print("run data dialog")
run = app.store.runs()[-1] if app.store.runs() else None
if not run:
    app.store.add_run({
        "name": "弹窗测试套",
        "preset": "行测",
        "date": "2026-11-24 20:00",
        "total": 120,
        "modules": [{"name": "常识判断", "seconds": 120, "target": 480, "score": None}],
    })
    run = app.store.runs()[-1]


class EditTest(EditRunDialog):
    def wait_window(self, *args, **kwargs):
        pass


edit_dialog = EditTest(app, run)
app.update()
edit_dialog.entries[0][0].set("08:30")
edit_dialog.entries[0][1].set("12")
edit_dialog._save()
check(edit_dialog.result is not None, "edit dialog returned a value")
if edit_dialog.result:
    check(close_enough(edit_dialog.result[0]["seconds"], 510), "actual time edited")
    check(close_enough(edit_dialog.result[0]["score"], 12), "score edited")

app.destroy()
print()
print(f"PASSED {len(passed)} / {len(passed) + len(failed)}")
if failed:
    print("FAILED:", failed)
    raise SystemExit(1)
print("DIALOG CHECKS PASSED")
