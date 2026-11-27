import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
tmp = tempfile.mkdtemp(prefix="gkt_anim_")
os.environ["GKT_DATA_DIR"] = tmp
os.environ["GKT_PAGE"] = "timer"

from gk_timer import App

app = App()
app.deiconify()
app.update()
for _ in range(8):
    app.update()
    time.sleep(0.03)

print("pages placed:", [(p.winfo_x(), p.winfo_ismapped()) for p in app._pages.values()])
app.show_page("records")
app.update()
print("records slide start x:", app.records_page.winfo_x())
end = time.time() + 0.45
while time.time() < end:
    app.update()
    time.sleep(0.02)
print("records slide end x:", app.records_page.winfo_x())
print("timer old page x:", app.timer_page.winfo_x())
print("nav pos:", app.header.nav._display_pos, "idx:", app.header.nav.index)

print("min button present:", hasattr(app.header, "min_btn"))
app.minimize_to_taskbar()
app.update()
print("state after native minimize:", app.state())
app.deiconify()
app.update()
print("state after restore:", app.state())

# A running timer must survive minimizing to the taskbar.
app.timer_page.start()
for _ in range(10):
    app.update()
    time.sleep(0.05)
start_total = app.timer_page.total
app.minimize_to_taskbar()
app.update()
for _ in range(12):
    app.update()
    time.sleep(0.05)
app.deiconify()
app.update()
print("timer after minimize/restore:", round(start_total, 2), "->", round(app.timer_page.total, 2))
app.timer_page._stop()

# Rapid page switching should cancel the previous slide without errors.
for name in ("records", "settings", "timer", "records", "timer"):
    app.show_page(name)
    app.update()
end = time.time() + 0.45
while time.time() < end:
    app.update()
    time.sleep(0.02)
print("rapid switch page/x:", app._page, app.timer_page.winfo_x())

btn = app.header.theme_btn
btn._on_enter(None)
end = time.time() + 0.2
while time.time() < end:
    app.update()
print("theme hover:", round(btn._hover_t, 2))
btn._on_leave(None)
end = time.time() + 0.2
while time.time() < end:
    app.update()
print("theme leave:", round(btn._hover_t, 2))

app.destroy()
print("OK")
