"""Packaged-exe tray smoke test: X hides, clock keeps running, tray restores."""
import ctypes
import ctypes.wintypes as wt
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

WM_CLOSE = 0x0010
WM_COMMAND = 0x0111
TRAY_RESTORE = 0x8000 + 21
WINDOW_CLASS = "GKTrayMessage"

u = ctypes.windll.user32
u.EnumWindows.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
u.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
u.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
u.IsWindowVisible.argtypes = [ctypes.c_void_p]
u.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t,
                           ctypes.c_size_t]
u.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
u.FindWindowW.restype = ctypes.c_void_p

exe = sys.argv[1]
data = sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp(prefix="gkt_packtray_")
env = os.environ.copy()
env["GKT_DATA_DIR"] = data
env["GKT_AUTOSTART"] = "1"
proc = subprocess.Popen([exe], env=env)
print("pid", proc.pid, "data", data)

FOUND = []


def visit(hwnd, _):
    n = u.GetWindowTextLengthW(hwnd)
    if n:
        buf = ctypes.create_unicode_buffer(n + 1)
        u.GetWindowTextW(hwnd, buf, n + 1)
        if "5ive的考公计时器" in buf.value:
            FOUND.append((hwnd, buf.value))
    return True


def find_main():
    FOUND.clear()
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p,
                                     ctypes.c_void_p)(visit), None)
    return FOUND[0] if FOUND else (0, "")


hwnd = 0
end = time.time() + 25
while time.time() < end:
    hwnd, title = find_main()
    if hwnd:
        break
    time.sleep(0.5)
if not hwnd:
    proc.terminate()
    raise SystemExit("no main window")

time.sleep(4)
v0 = u.IsWindowVisible(hwnd)
t0 = find_main()[1]
u.PostMessageW(hwnd, WM_CLOSE, 0, 0)
time.sleep(1.5)
hidden = u.IsWindowVisible(hwnd) == 0
time.sleep(3.5)
t1 = find_main()[1]
alive = proc.poll() is None
tray = u.FindWindowW(WINDOW_CLASS, None)
if tray:
    u.PostMessageW(tray, TRAY_RESTORE, 0, 0)
time.sleep(1.8)
shown = u.IsWindowVisible(hwnd) == 1
print("visible_before", v0, "hidden_after_x", hidden, "process_alive", alive)
print("title_before", t0, "| title_hidden_later", t1)
print("tray_window", tray, "shown_after_restore", shown)
ok = v0 and hidden and alive and shown and t0 != t1
try:
    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                   capture_output=True, timeout=10)
except Exception:
    proc.terminate()
print("PACKAGED TRAY CHECK " + ("PASSED" if ok else "FAILED"))
raise SystemExit(0 if ok else 1)
