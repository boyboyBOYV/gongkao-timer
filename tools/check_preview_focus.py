"""Screenshots for the 专注 (学霸模式) page."""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
os.environ["GKT_DATA_DIR"] = sys.argv[1]
os.environ["GKT_PAGE"] = "focus"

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
    img.save(os.path.join(OUT, name))
    app.attributes("-topmost", False)
    print(name, img.size, (x, y, w, h))


app = App()
app.update()
settle(app, 0.8)
if app.theme_mode != "light":
    app.toggle_theme()
    app.toaster._hide()
settle(app, 0.5)

app.store.save_focus(
    enabled=True,
    whitelist=[
        {"name": "资源管理器", "exe": "explorer.exe", "path": ""},
        {"name": "有道词典", "exe": "youdao.exe",
         "path": "C:\\Program Files (x86)\\Youdao\\Dict\\youdao.exe"},
        {"name": "计算器", "exe": "calc.exe", "path": ""},
    ],
    blocked=2,
)
app.focus_guard.blocked = 2
app.focus_page.refresh()
app.update()
shot(app, "14-专注-日间.png")

app.toggle_theme()
app.toaster._hide()
settle(app, 0.5)
app.focus_page.refresh()
app.update()
shot(app, "15-专注-夜间.png")

# timer page while locked (blocking disabled so the screenshot run is calm)
app.toggle_theme()
app.toaster._hide()
settle(app, 0.4)
app.focus_guard._u = None
app.show_page("timer")
app.timer_page.start()
settle(app, 2.6)
shot(app, "16-计时页-学霸锁定.png")
app.destroy()
print("done")
