import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
tmp = tempfile.mkdtemp(prefix="gkt_theme_")
os.environ["GKT_DATA_DIR"] = tmp
os.environ["GKT_PAGE"] = "timer"

from gk_timer import App
import theme

app = App()
app.withdraw()
app.update()
print("initial", app.theme_mode, theme.MODE, app.cget("bg"), app.header.cget("bg"))

tp = app.timer_page
print("start module", tp.active, tp.modules[tp.active]["name"], tp.btn_start.text)
tp.start()
time.sleep(1.2)
app.update()
print("running", tp.running, tp.active, round(tp.total, 1))

app.toggle_theme()
app.update()
print("after light", app.theme_mode, theme.MODE, app.cget("bg"), app.header.cget("bg"))
print("timer bg", tp.cget("bg"), "big bg", tp.big.cget("bg"), "card fill", tp.module_rows[0].cget("bg"))
print("text", tp.active_name.cget("fg"))
print("theme btn", app.header.theme_btn.text)

tp.pause()
app.toggle_theme()
app.update()
print("back dark", app.theme_mode, theme.MODE, app.cget("bg"), app.header.cget("bg"))
print("timer bg", tp.cget("bg"), "big bg", tp.big.cget("bg"))

app.destroy()
print("ok")
