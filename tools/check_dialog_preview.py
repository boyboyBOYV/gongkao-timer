import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
tmp = tempfile.mkdtemp(prefix="gkt_dlg_preview_")
os.environ["GKT_DATA_DIR"] = tmp

from PIL import ImageGrab

from gk_timer import App
from records_page import EditRunDialog
from timer_page import TargetTimeDialog


class TargetShot(TargetTimeDialog):
    def wait_window(self, *args, **kwargs):
        pass


class EditShot(EditRunDialog):
    def wait_window(self, *args, **kwargs):
        pass


def settle(app, seconds=0.5):
    end = time.time() + seconds
    while time.time() < end:
        app.update()
        time.sleep(0.03)


def shot(widget, name):
    widget.update_idletasks()
    try:
        widget.lift()
        widget.attributes("-topmost", True)
    except Exception:
        pass
    for _ in range(10):
        widget.update()
        time.sleep(0.05)
    x, y = widget.winfo_rootx(), widget.winfo_rooty()
    w, h = widget.winfo_width(), widget.winfo_height()
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h), all_screens=True)
    try:
        widget.attributes("-topmost", False)
    except Exception:
        pass
    img.save(os.path.join(ROOT, "preview", name))
    print(name, img.size, (x, y, w, h))


app = App()
app.update()
settle(app, 0.6)
if app.theme_mode != "light":
    app.toggle_theme()
    app.toaster._hide()
settle(app, 0.4)

d = TargetShot(app, app.timer_page.modules, app.timer_page.total_target / 60)
app.update()
settle(app, 0.5)
shot(d, "07-调整目标.png")
d._cancel()
app.update()

# ensure there is one scored run for the edit dialog preview
if not app.store.runs():
    mods = app.store.state["modules"]
    app.store.add_run({
        "name": "第 1 套 · 2025 国考行政执法",
        "preset": "行测",
        "date": "2026-11-24 20:00",
        "total": 7200,
        "modules": [{"name": m["name"], "seconds": m["target_min"] * 60,
                     "target": m["target_min"] * 60,
                     "score": 6 + i * 3} for i, m in enumerate(mods)],
    })
e = EditShot(app, app.store.runs()[-1])
app.update()
settle(app, 0.5)
shot(e, "08-编辑数据.png")
e._cancel()
app.update()
app.destroy()
print("dialog previews done")
