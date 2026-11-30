import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
tmp = tempfile.mkdtemp(prefix="gkt_nodrag_")
os.environ["GKT_DATA_DIR"] = tmp
os.environ["GKT_PAGE"] = "timer"

from gk_timer import App

app = App()
app.deiconify()
app.update()
tp = app.timer_page
sp = app.settings_page
app.update()

row = tp.module_rows[0]
before = [m["name"] for m in tp.modules]
x = row.winfo_rootx() + 20
y = row.winfo_rooty() + 20
last_y = tp.module_rows[-1].winfo_rooty() + tp.module_rows[-1].winfo_height() - 3

# Even a real press/motion/release sequence must not reorder the timer rows.
row.event_generate("<ButtonPress-1>", x=x, y=y)
row.event_generate("<B1-Motion>", x=x, y=last_y)
row.event_generate("<ButtonRelease-1>", x=x, y=last_y)
app.update()
after = [m["name"] for m in tp.modules]
print("timer rows interactive:", row.interactive)
print("timer grip shown:", row.show_grip)
print("timer order unchanged:", before == after)
assert row.interactive is True and row.on_click is not None
assert row.show_grip is False and row.on_drag_end is None
assert before == after

# a real click (press+release, no motion) on another subject must jump there
import time
tp.start()
time.sleep(1.4)
app.update()
click_row = tp.module_rows[2]
cx = click_row.winfo_rootx() + 40
cy = click_row.winfo_rooty() + 20
click_row.event_generate("<ButtonPress-1>", x=cx, y=cy)
click_row.event_generate("<ButtonRelease-1>", x=cx, y=cy)
app.update()
print("clicked row switched active:", tp.active == 2)
assert tp.active == 2
assert tp.running and tp.modules[0]["seconds"] > 1.0
tp._reset_state(keep_name=False, silent=True)
tp._refresh(force=True)

app.show_page("settings")
sp.sync_from_store()
app.update()
first = sp.rows[0].name_entry.get()
print("settings drag handle exists:", hasattr(sp.rows[0], "handle"))
print("settings drag callback exists:", hasattr(sp.rows[0], "_drag_release"))
assert not hasattr(sp.rows[0], "handle")
assert not hasattr(sp.rows[0], "_drag_release")
assert sp.rows[0].name_entry.get() == first

app.destroy()
print("ok - timer drag is inert; settings has no drag handle")
