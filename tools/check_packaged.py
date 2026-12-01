import ctypes
import ctypes.wintypes
import os
import struct
import subprocess
import sys
import tempfile
import time

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

from PIL import Image, ImageGrab

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exe = sys.argv[1]
out = sys.argv[2]
data = sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp(prefix="gkt_pack_")

env = os.environ.copy()
env["GKT_DATA_DIR"] = data
for key in ("GKT_PAGE", "GKT_THEME"):
    if os.environ.get(key):
        env[key] = os.environ[key]
proc = subprocess.Popen([exe], env=env)
print("pid", proc.pid, "data", data)
hwnd = 0
end = time.time() + 25
while time.time() < end:
    hwnd = ctypes.windll.user32.FindWindowW(None, "5ive的考公计时器 · 本地版")
    if hwnd:
        break
    time.sleep(0.5)
if not hwnd:
    print("NO WINDOW")
    proc.terminate()
    raise SystemExit(2)
print("hwnd", hwnd)
# A forced theme switch shows a toast for ~3.5s; wait it out for clean shots.
time.sleep(4.5 if os.environ.get("GKT_THEME") else 2)

rect = ctypes.wintypes.RECT()
ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
print("rect", rect.left, rect.top, rect.right, rect.bottom)
w, h = rect.right - rect.left, rect.bottom - rect.top


def print_window(hwnd, w, h):
    """Capture the window even when other windows overlap it."""
    user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
    hdc = user32.GetWindowDC(hwnd)
    mem = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mem, bmp)
    ok = user32.PrintWindow(hwnd, mem, 2)  # PW_RENDERFULLCONTENT
    header = struct.pack("IiiHHIIiiII", 40, w, h, 1, 32, 0, w * h * 4, 0, 0, 0, 0)
    info = ctypes.create_string_buffer(header)
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem, bmp, 0, h, buf, info, 0)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem)
    user32.ReleaseDC(hwnd, hdc)
    img = Image.frombuffer("RGB", (w, h), buf, "raw", "BGRX", 0, 1)
    img = img.transpose(Image.FLIP_TOP_BOTTOM)
    return ok, img


ok, img = print_window(hwnd, w, h)
extrema = img.convert("L").getextrema()
print("printwindow", ok, "extrema", extrema)
if ok != 1 or extrema[1] < 30:
    # fallback: bring to front and grab the screen
    ctypes.windll.user32.ShowWindow(hwnd, 9)
    ctypes.windll.user32.SetForegroundWindow(hwnd)
    time.sleep(1.5)
    img = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom), all_screens=True)
    print("fallback ImageGrab", img.size)

img.save(out)
print("saved", out, img.size)
# Onefile spawns a child process; kill the whole tree or the hidden app keeps
# the single-instance mutex (and its tray icon) alive.
try:
    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                   capture_output=True, timeout=10)
except Exception:
    try:
        proc.terminate()
    except Exception:
        pass
print("closed")
