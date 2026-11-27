"""Demo data + screenshots for the single-module 公安 template."""
import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
tmp = tempfile.mkdtemp(prefix="gkt_police_")
os.environ["GKT_DATA_DIR"] = tmp
os.environ["GKT_PAGE"] = "timer"

from store import PRESETS, Store   # noqa: E402

store = Store()
base = 6900
for i in range(6):
    seconds = base + i * 55 + (i % 2) * 40
    store.add_run({
        "name": f"第 {i + 1} 套 · 公安专业科目",
        "preset": "公安",
        "date": f"2026-{(i + 3):02d}-18 14:00",
        "created": time.time() + i * 100,
        "total": seconds,
        "modules": [{"name": "公安专业科目", "seconds": seconds,
                     "target": 120 * 60, "score": 72 + i * 2 + (i % 3)}],
    })
print(tmp, len(store.runs()), "runs")

from PIL import ImageGrab   # noqa: E402
from gk_timer import App    # noqa: E402

OUT = os.path.join(ROOT, "preview")
os.makedirs(OUT, exist_ok=True)


def settle(app, seconds=0.4):
    end = time.time() + seconds
    while time.time() < end:
        app.update()
        time.sleep(0.03)


def shot(app, name):
    settle(app, 0.5)
    app.lift()
    app.attributes("-topmost", True)
    settle(app, 0.4)
    x, y = app.winfo_rootx(), app.winfo_rooty()
    w, h = app.winfo_width(), app.winfo_height()
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h), all_screens=True)
    img.save(os.path.join(OUT, name))
    app.attributes("-topmost", False)
    print(name, img.size)


app = App()
app.update()
settle(app, 0.8)
if app.theme_mode != "light":
    app.toggle_theme()
    app.toaster._hide()
settle(app, 0.5)
app.timer_page._preset_changed(2)
app.show_page("timer")
settle(app, 0.3)
shot(app, "09-公安-计时页.png")

app.show_page("records")
app.records_page.filter_seg.set_index(3, notify=True)
app.records_page.refresh(select_id=app.store.runs()[-1]["id"])
shot(app, "10-公安-记录页.png")
app.records_page.metric_seg.set_index(1, notify=True)
app.update()
shot(app, "11-公安-得分趋势.png")

app.toggle_theme()
app.toaster._hide()
settle(app, 0.4)
app.show_page("timer")
shot(app, "12-公安-夜间.png")

app.toggle_theme()
app.toaster._hide()
app.show_page("settings")
app.settings_page.sync_from_store()
settle(app, 0.4)
shot(app, "13-公安-设置页.png")

app.destroy()
print("done")
