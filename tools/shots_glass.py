import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
os.environ["GKT_DATA_DIR"] = tempfile.mkdtemp(prefix="gkt-shot-")
os.environ["GKT_PAGE"] = "timer"

from PIL import ImageGrab  # noqa: E402

import time as _time  # noqa: E402

from store import Store  # noqa: E402

MODS = ["常识判断", "言语理解", "数量关系", "判断推理", "资料分析", "涂卡检查"]
BASE = [7.5, 31.0, 14.5, 33.0, 26.0, 4.5]

st = Store()
for i in range(5):
    mods = []
    total = 0.0
    for j, name in enumerate(MODS):
        sec = BASE[j] * 60 * (0.82 + 0.09 * i + 0.02 * j)
        total += sec
        mods.append({"name": name, "seconds": round(sec, 1),
                     "target": round(BASE[j] * 60, 1),
                     "score": round(3.2 + 1.4 * i + 0.3 * j, 1) if j < 5 else None})
    st.add_run({
        "id": f"seed{i}", "name": f"第 {i + 1} 套 · 行测", "preset": "行测",
        "date": f"2026-12-{6 + i:02d}", "created": _time.time() - (5 - i) * 86400,
        "total": round(total, 1), "modules": mods,
    })

from gk_timer import App  # noqa: E402

OUT = os.path.join(ROOT, "preview", "glass-desktop")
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
    settle(app, 0.35)
    x, y = app.winfo_rootx(), app.winfo_rooty()
    w, h = app.winfo_width(), app.winfo_height()
    try:
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h), all_screens=True)
    except OSError:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from wingrab import grab_hwnd
        img = grab_hwnd(app.winfo_id(), w, h)
    path = os.path.join(OUT, name)
    img.save(path)
    app.attributes("-topmost", False)
    print(name, img.size)


app = App()
app.geometry("1280x820")
app.update()
settle(app, 0.9)
if app.theme_mode != "dark":
    app.toggle_theme()
app.toaster._hide()
settle(app, 0.4)

tag = sys.argv[1] if len(sys.argv) > 1 else "x"
for page, name in [
    ("timer", f"{tag}-timer-dark.png"),
    ("records", f"{tag}-records-dark.png"),
    ("settings", f"{tag}-settings-dark.png"),
]:
    app.show_page(page)
    if page == "records" and app.store.runs():
        app.records_page.refresh(select_id=app.store.runs()[-1]["id"])
    shot(app, name)

app.show_page("timer")
app.toggle_theme()
app.toaster._hide()
settle(app, 0.5)
for page, name in [
    ("timer", f"{tag}-timer-light.png"),
    ("records", f"{tag}-records-light.png"),
    ("settings", f"{tag}-settings-light.png"),
]:
    app.show_page(page)
    if page == "records" and app.store.runs():
        app.records_page.refresh(select_id=app.store.runs()[-1]["id"])
    shot(app, name)

app.destroy()
print("done")
