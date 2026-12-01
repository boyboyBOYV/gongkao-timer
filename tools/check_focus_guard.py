"""Live check: 学霸模式 minimizes a non-whitelisted window, leaves a
whitelisted one alone, and releases on pause.  The target is a throwaway Tk
window launched in its own hidden-console process.
"""
import ctypes
import ctypes.wintypes as wt
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
os.environ["GKT_DATA_DIR"] = tempfile.mkdtemp(prefix="gkt_focus_")
os.environ["GKT_PAGE"] = "timer"

from gk_timer import App

user32 = ctypes.WinDLL("user32", use_last_error=True)
user32.IsIconic.argtypes = [wt.HWND]
user32.IsIconic.restype = wt.BOOL
user32.ShowWindow.argtypes = [wt.HWND, ctypes.c_int]
user32.SetForegroundWindow.argtypes = [wt.HWND]
user32.SetForegroundWindow.restype = wt.BOOL
user32.AllowSetForegroundWindow.argtypes = [wt.DWORD]
user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
user32.GetWindowThreadProcessId.restype = wt.DWORD
user32.IsWindowVisible.argtypes = [wt.HWND]
user32.IsWindowVisible.restype = wt.BOOL

CREATE_NO_WINDOW = 0x08000000
ASFW_ANY = 0xFFFFFFFF

failures = []


def check(cond, label):
    print(("ok  - " if cond else "FAIL- ") + label)
    if not cond:
        failures.append(label)


def wait(app, seconds):
    end = time.time() + seconds
    while time.time() < end:
        app.update()
        time.sleep(0.03)


def window_of_pid(pid):
    found = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
    def visit(hwnd, _):
        got = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(got))
        if got.value == pid and user32.IsWindowVisible(hwnd):
            found.append(hwnd)
            return False
        return True

    user32.EnumWindows(visit, 0)
    return found[0] if found else 0


def focus_it(hwnd):
    user32.AllowSetForegroundWindow(ASFW_ANY)
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)


TARGET = r'''
import tkinter as tk
r = tk.Tk()
r.title("GKT Test Target")
r.geometry("460x300+240+240")
tk.Label(r, text="blocked target", font=("Segoe UI", 16)).pack(expand=True)
r.mainloop()
'''

app = App()
app.deiconify()
app.update()
tp = app.timer_page

check(app.focus_guard.available(), "focus guard has Win32 access")
app.store.save_focus(enabled=True, whitelist=[{"name": "资源管理器", "exe": "explorer.exe",
                                               "path": ""}])
app.focus_page.refresh()
tp.start()
wait(app, 0.8)
check(app.focus_guard.active, "guard active while the clock runs")

target = subprocess.Popen([sys.executable, "-c", TARGET], creationflags=CREATE_NO_WINDOW)
hwnd = 0
for _ in range(60):
    hwnd = window_of_pid(target.pid)
    if hwnd:
        break
    wait(app, 0.25)
check(bool(hwnd), "test window appeared")

# The desktop may have other apps grabbing focus, so drive the decision
# directly: pretend this target is the foreground window, keep real Win32 calls.
real_u = app.focus_guard._u
app.focus_guard.stop()
wait(app, 0.3)


class ForegroundProxy:
    def __init__(self, real, foreground):
        self._real = real
        self._fg = foreground

    def GetForegroundWindow(self):
        return self._fg

    def __getattr__(self, name):
        return getattr(self._real, name)


app.focus_guard._u = ForegroundProxy(real_u, hwnd)
exe = app.focus_guard._exe_of(target.pid)
print("target exe:", exe)
before = app.focus_guard.blocked
app.focus_guard._check()
wait(app, 0.4)
check(user32.IsIconic(hwnd) == 1, "non-whitelisted window got minimized")
check(app.focus_guard.blocked == before + 1, "block was counted")

user32.ShowWindow(hwnd, 9)
app.store.save_focus(whitelist=[{"name": "资源管理器", "exe": "explorer.exe", "path": ""},
                               {"name": "测试程序", "exe": exe, "path": ""}])
before = app.focus_guard.blocked
app.focus_guard._check()
wait(app, 0.3)
check(user32.IsIconic(hwnd) == 0, "whitelisted window is left alone")
check(app.focus_guard.blocked == before, "whitelisted window is not counted")
app.focus_guard._u = real_u

tp.pause()
wait(app, 0.4)
check(not app.focus_guard.active, "pause unlocks")
tp.resume()
wait(app, 0.4)
check(app.focus_guard.active, "resume locks again")

tp._stop()
try:
    target.terminate()
except Exception:
    pass
app.destroy()

print()
if failures:
    print("FAILED", len(failures))
    sys.exit(1)
print("FOCUS GUARD CHECK PASSED")
