import os
import sys
import tempfile
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
tmp = tempfile.mkdtemp(prefix="gkt_light_")
os.environ["GKT_DATA_DIR"] = tmp
os.environ["GKT_PAGE"] = "timer"
with open(os.path.join(tmp, "data.json"), "w", encoding="utf-8") as f:
    json.dump({"preset": "行测", "ui": {"theme": "light"}, "modules": [], "runs": []}, f)

from gk_timer import App
import theme

app = App()
app.withdraw()
app.update()
print("startup", app.theme_mode, theme.MODE, app.cget("bg"), app.header.cget("bg"))
print("btn", app.header.theme_btn.text)
print("label", app.timer_page.name_entry.entry.cget("bg"), app.timer_page.name_entry.entry.cget("fg"))
app.destroy()
print("ok")
