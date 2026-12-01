"""Headful check for the tray: X hides, clock continues, tray click restores."""
import os
import sys
import time
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
os.environ["GKT_DATA_DIR"] = tempfile.mkdtemp(prefix="gkt_tray_")

from gk_timer import App  # noqa: E402
from tray import TRAY_CALLBACK, TRAY_RESTORE, WM_LBUTTONUP  # noqa: E402

FAIL = []


def check(ok, label):
    print(("ok   - " if ok else "FAIL - ") + label)
    if not ok:
        FAIL.append(label)


def pump(app, seconds):
    end = time.time() + seconds
    while time.time() < end:
        app.update()
        time.sleep(0.03)


app = App()
app.update()
pump(app, 0.6)
check(app.tray is not None, "tray icon object created")
check(bool(app.tray and app.tray.icon_added), "Shell_NotifyIcon accepted the icon")
check(app.tray.hwnd != 0, "tray message window exists")

# The real title-bar X sends WM_CLOSE to the top-level window.
app.tray._u.PostMessageW(app.hwnd, 0x0010, 0, 0)
pump(app, 0.8)
check(app._tray_hidden, "title-bar X hides instead of exiting")
check(app.state() == "withdrawn", "window withdrawn after X")
app.restore_from_tray()
pump(app, 0.5)
check(app.state() == "normal", "restored before starting the clock")

tp = app.timer_page
tp.start()
pump(app, 2.0)
first = tp.total
check(first > 0, "clock is running before hiding")

app.hide_to_tray()
pump(app, 0.3)
check(app._tray_hidden, "X parks the app in the tray")
check(app.state() == "withdrawn", "window is withdrawn")
pump(app, 2.0)
check(tp.total >= first + 2, "clock keeps counting while hidden")

# Focus mode must not pull a hidden window back to the foreground.
fp = app.focus_page
app.store.save_focus(enabled=True)
pump(app, 0.2)
app.focus_guard._raise_app()
pump(app, 0.2)
check(app.state() == "withdrawn", "focus mode leaves the tray window hidden")

# Left-click on the tray icon (the same callback Explorer would send).
app.tray._u.PostMessageW(app.tray.hwnd, TRAY_CALLBACK, 1, WM_LBUTTONUP)
pump(app, 1.0)
check(not app._tray_hidden, "left click on the tray icon restores")
check(app.state() == "normal", "window normal after tray click")

app.hide_to_tray()
pump(app, 0.3)
# A second instance asks the first one to come back through this message.
app.tray._u.PostMessageW(app.tray.hwnd, TRAY_RESTORE, 0, 0)
pump(app, 1.2)
check(not app._tray_hidden, "restore message wakes the app")
check(app.state() == "normal", "window restored")

app.hide_to_tray()
pump(app, 0.2)
app.tray._menu_command(1)  # 显示主界面
pump(app, 1.0)
check(not app._tray_hidden, "tray menu show brings it back")

tp.pause()
tp._reset_state()
app.store.save_focus(enabled=False)
app.quit_app()
print("TRAY CHECK " + ("FAILED" if FAIL else "PASSED"))
raise SystemExit(1 if FAIL else 0)
