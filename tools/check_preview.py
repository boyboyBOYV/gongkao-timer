import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
os.environ["GKT_DATA_DIR"] = sys.argv[1]
os.environ["GKT_PAGE"] = "timer"

import ctypes
from PIL import ImageGrab

from gk_timer import App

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
    path = os.path.join(OUT, name)
    img.save(path)
    app.attributes("-topmost", False)
    print(name, img.size, (x, y, w, h))


app = App()
app.update()
settle(app, 0.8)
if app.theme_mode != "light":
    app.toggle_theme()
    app.toaster._hide()
settle(app, 0.5)

app.show_page("timer")
shot(app, "01-计时页-日间.png")

app.show_page("records")
app.records_page.refresh(select_id=app.store.runs()[-1]["id"])
shot(app, "02-记录页-日间.png")
app.records_page.metric_seg.set_index(1, notify=True)
app.update()
shot(app, "06-记录页-得分.png")
app.records_page.metric_seg.set_index(0, notify=True)
app.update()

app.show_page("settings")
shot(app, "03-设置页-日间.png")

app.show_page("timer")
app.toggle_theme()
app.toaster._hide()
settle(app, 0.5)
shot(app, "04-计时页-夜间.png")

app.show_page("records")
app.records_page.refresh(select_id=app.store.runs()[-1]["id"])
shot(app, "05-记录页-夜间.png")

app.destroy()
print("done")
