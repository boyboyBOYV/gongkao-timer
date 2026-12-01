"""Second launch should wake an instance parked in the tray."""
import ctypes
import ctypes.wintypes as wt
import os
import subprocess
import sys
import tempfile
import time

WM_CLOSE = 0x0010
u = ctypes.windll.user32
u.EnumWindows.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
u.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
u.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
u.IsWindowVisible.argtypes = [ctypes.c_void_p]
u.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t,
                           ctypes.c_size_t]


def find_main():
    found = []

    def visit(hwnd, _):
        n = u.GetWindowTextLengthW(hwnd)
        if n:
            buf = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(hwnd, buf, n + 1)
            if "5ive的考公计时器" in buf.value:
                found.append(hwnd)
        return True

    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p,
                                     ctypes.c_void_p)(visit), None)
    return found[0] if found else 0


exe = sys.argv[1]
env = os.environ.copy()
env["GKT_DATA_DIR"] = tempfile.mkdtemp(prefix="gkt_second_")
p1 = subprocess.Popen([exe], env=env)
hwnd = 0
end = time.time() + 25
while time.time() < end:
    hwnd = find_main()
    if hwnd:
        break
    time.sleep(0.5)
if not hwnd:
    p1.terminate()
    raise SystemExit("first instance: no window")
time.sleep(3)
u.PostMessageW(hwnd, WM_CLOSE, 0, 0)
time.sleep(1.5)
hidden = u.IsWindowVisible(hwnd) == 0

p2 = subprocess.Popen([exe], env=env)
end = time.time() + 15
while time.time() < end and p2.poll() is None:
    time.sleep(0.5)
p2_done = p2.poll() is not None
shown = u.IsWindowVisible(hwnd) == 1
print("hidden", hidden, "second_exited", p2_done, "first_shown", shown)
try:
    subprocess.run(["taskkill", "/PID", str(p1.pid), "/T", "/F"],
                   capture_output=True, timeout=10)
except Exception:
    p1.terminate()
try:
    if p2.poll() is None:
        subprocess.run(["taskkill", "/PID", str(p2.pid), "/T", "/F"],
                       capture_output=True, timeout=10)
except Exception:
    pass
ok = hidden and p2_done and shown
print("SECOND LAUNCH CHECK " + ("PASSED" if ok else "FAILED"))
raise SystemExit(0 if ok else 1)
