import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
os.environ["GKT_DATA_DIR"] = sys.argv[1]
os.environ["GKT_PAGE"] = "timer"

from PIL import ImageGrab

from gk_timer import App

OUT = os.path.join(ROOT, "preview", "hallmark-desktop")
os.makedirs(OUT, exist_ok=True)


def settle(app, seconds=0.45):
    end = time.time() + seconds
    while time.time() < end:
        app.update()
        time.sleep(0.03)


def shot(app, name):
    settle(app, 0.55)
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
app.geometry("1280x820")
app.update()
settle(app, 0.8)
if app.theme_mode != "dark":
    app.toggle_theme()
    app.toaster._hide()
settle(app, 0.5)

for page, name in [
    ("timer", "01-timer-dark-1280.png"),
    ("focus", "02-focus-dark-1280.png"),
    ("records", "03-records-dark-1280.png"),
    ("settings", "04-settings-dark-1280.png"),
]:
    app.show_page(page)
    if page == "records" and app.store.runs():
        app.records_page.refresh(select_id=app.store.runs()[-1]["id"])
    shot(app, name)

app.show_page("records")
if app.store.runs():
    app.records_page.metric_seg.set_index(1, notify=True)
    app.update()
shot(app, "05-records-score-dark-1280.png")
app.records_page.metric_seg.set_index(0, notify=True)
app.update()

app.show_page("timer")
app.toggle_theme()
app.toaster._hide()
settle(app, 0.6)
for page, name in [
    ("timer", "06-timer-light-1280.png"),
    ("focus", "07-focus-light-1280.png"),
    ("records", "08-records-light-1280.png"),
    ("settings", "09-settings-light-1280.png"),
]:
    app.show_page(page)
    if page == "records" and app.store.runs():
        app.records_page.refresh(select_id=app.store.runs()[-1]["id"])
    shot(app, name)

app.destroy()
print("done")
