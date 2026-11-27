import ctypes
import ctypes.wintypes
import os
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

from PIL import ImageGrab

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exe = sys.argv[1]
out = sys.argv[2]
data = sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp(prefix="gkt_pack_")

env = os.environ.copy()
env["GKT_DATA_DIR"] = data
proc = subprocess.Popen([exe], env=env)
print("pid", proc.pid, "data", data)
hwnd = 0
end = time.time() + 25
while time.time() < end:
    hwnd = ctypes.windll.user32.FindWindowW(None, "公考计时器 · 本地版")
    if hwnd:
        break
    time.sleep(0.5)
if not hwnd:
    print("NO WINDOW")
    proc.terminate()
    raise SystemExit(2)
print("hwnd", hwnd)
time.sleep(2)
rect = ctypes.wintypes.RECT()
ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
print("rect", rect.left, rect.top, rect.right, rect.bottom)
img = ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom), all_screens=True)
img.save(out)
print("saved", out, img.size)
ctypes.windll.user32.PostMessageW(hwnd, 0x0010, 0, 0)
time.sleep(2)
try:
    proc.terminate()
except Exception:
    pass
print("closed")
