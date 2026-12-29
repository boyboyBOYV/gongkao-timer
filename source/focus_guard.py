"""学霸模式：计时运行期间把非白名单程序最小化并拉回计时页。

Only windows are minimized; no process is ever terminated, so a mis-click
cannot destroy someone's work.  System shell surfaces (taskbar, Start, UAC,
lock screen) are always allowed, otherwise the desktop itself would stop
responding.
"""
import ctypes
import os
import sys
import time
from ctypes import wintypes

# always allowed: shell chrome and secure-desktop surfaces
SYSTEM_ALLOW = {
    "explorer.exe",
    "startmenuexperiencehost.exe",
    "searchhost.exe",
    "shellexperiencehost.exe",
    "textinputhost.exe",
    "lockapp.exe",
    "logonui.exe",
    "consent.exe",
    "dwm.exe",
    "csrss.exe",
    "winlogon.exe",
}

IGNORE_CLASSES = {
    "shell_traywnd",
    "progman",
    "workerw",
    "taskswitcherwnd",
    "multitaskingviewframe",
    "windows.ui.core.corewindow",
}

SW_MINIMIZE = 6
SW_RESTORE = 9
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000


class FocusGuard:
    INTERVAL = 0.35  # seconds between foreground probes

    def __init__(self, app):
        self.app = app
        self.active = False
        self.blocked = 0
        self._flushed_blocked = 0
        self.last_blocked = ""
        self._job = None
        self._last_toast = 0.0
        self._dirty = False
        self._our_pid = os.getpid()
        self._u = None
        self._k = None
        if sys.platform.startswith("win"):
            try:
                self._bind_win32()
            except Exception:
                self._u = None

    # ------------------------------------------------------------------ win32
    def _bind_win32(self):
        u = ctypes.WinDLL("user32", use_last_error=True)
        k = ctypes.WinDLL("kernel32", use_last_error=True)

        u.GetForegroundWindow.restype = wintypes.HWND
        u.GetWindowThreadProcessId.argtypes = [wintypes.HWND,
                                               ctypes.POINTER(wintypes.DWORD)]
        u.GetWindowThreadProcessId.restype = wintypes.DWORD
        u.IsWindowVisible.argtypes = [wintypes.HWND]
        u.IsWindowVisible.restype = wintypes.BOOL
        u.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
        u.ShowWindow.restype = wintypes.BOOL
        u.SetForegroundWindow.argtypes = [wintypes.HWND]
        u.SetForegroundWindow.restype = wintypes.BOOL
        u.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        u.GetClassNameW.restype = ctypes.c_int
        u.IsIconic.argtypes = [wintypes.HWND]
        u.IsIconic.restype = wintypes.BOOL

        k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        k.OpenProcess.restype = wintypes.HANDLE
        k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD,
                                                 wintypes.LPWSTR,
                                                 ctypes.POINTER(wintypes.DWORD)]
        k.QueryFullProcessImageNameW.restype = wintypes.BOOL
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        k.CloseHandle.restype = wintypes.BOOL
        self._u, self._k = u, k

    def available(self):
        return self._u is not None

    def _exe_of(self, pid):
        handle = self._k.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return ""
        try:
            size = wintypes.DWORD(560)
            buf = ctypes.create_unicode_buffer(560)
            if self._k.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
                return os.path.basename(buf.value).lower()
        finally:
            self._k.CloseHandle(handle)
        return ""

    def _class_of(self, hwnd):
        buf = ctypes.create_unicode_buffer(256)
        if self._u.GetClassNameW(hwnd, buf, 256):
            return buf.value.lower()
        return ""

    # ------------------------------------------------------------------ state
    def allowed(self):
        names = set(SYSTEM_ALLOW)
        for item in self.app.store.focus().get("whitelist", []):
            if item.get("exe"):
                names.add(item["exe"].lower())
        return names

    def should_lock(self):
        return bool(self.app.store.focus().get("enabled")) and self.app.timer_page.running

    def reset_session(self):
        self.blocked = 0
        self._flushed_blocked = 0
        self._dirty = False

    def start(self, reset=False):
        if reset:
            self.reset_session()
        if self._u is None or not self.should_lock():
            return
        if self.active:
            return
        self.active = True
        self._schedule()

    def stop(self, keep_stats=True):
        self.active = False
        if self._job is not None:
            try:
                self.app.after_cancel(self._job)
            except Exception:
                pass
            self._job = None
        if self._dirty:
            delta = self.blocked - self._flushed_blocked
            if delta > 0:
                focus = self.app.store.focus()
                self.app.store.save_focus(blocked=int(focus.get("blocked", 0)) + delta)
                self._flushed_blocked = self.blocked
            self._dirty = False
        if not keep_stats:
            self.blocked = 0
            self._flushed_blocked = 0

    def _schedule(self):
        self._job = self.app.after(int(self.INTERVAL * 1000), self._poll)

    # ------------------------------------------------------------------ poll
    def _poll(self):
        self._job = None
        if not self.active:
            return
        try:
            self._check()
        except Exception:
            pass
        if self.active:
            self._schedule()

    def _check(self):
        hwnd = self._u.GetForegroundWindow()
        if not hwnd:
            return
        pid = wintypes.DWORD()
        self._u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value or pid.value == self._our_pid:
            return
        if not self._u.IsWindowVisible(hwnd):
            return
        if self._class_of(hwnd) in IGNORE_CLASSES:
            return
        exe = self._exe_of(pid.value)
        if not exe or exe in self.allowed():
            return
        self.block(hwnd, exe)

    def block(self, hwnd, exe):
        self._u.ShowWindow(hwnd, SW_MINIMIZE)
        self.blocked += 1
        self._dirty = True
        self.last_blocked = exe
        self._raise_app()
        if self.app.timer_page.running:
            self.app.refresh_focus_views()
            now = time.perf_counter()
            if now - self._last_toast > 2.0:
                self._last_toast = now
                label = exe[:-4] if exe.endswith(".exe") else exe
                self.app.toast(f"学霸模式：已挡回「{label}」", "warn")

    def _raise_app(self):
        if getattr(self.app, "_tray_hidden", False):
            return
        hwnd = getattr(self.app, "hwnd", None) or 0
        if not hwnd:
            return
        try:
            if self._u.IsIconic(hwnd):
                self._u.ShowWindow(hwnd, SW_RESTORE)
            self._u.SetForegroundWindow(hwnd)
        except Exception:
            pass
        try:
            self.app.lift()
        except Exception:
            pass
