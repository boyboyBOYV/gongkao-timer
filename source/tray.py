"""Tray icon for the timer: closing the window hides it, the clock keeps running.

Pure Win32 (Shell_NotifyIcon) on a message-only window in the Tk thread, so the
Tk main loop dispatches the tray messages and no extra thread is needed.
"""
import ctypes
import collections
from ctypes import wintypes

WM_APP = 0x8000
WM_COMMAND = 0x0111
WM_DESTROY = 0x0002
WM_CLOSE = 0x0010
WM_NULL = 0x0000
WM_LBUTTONUP = 0x0202
WM_LBUTTONDBLCLK = 0x0203
WM_RBUTTONUP = 0x0205
WM_CONTEXTMENU = 0x007B

NIM_ADD = 0
NIM_MODIFY = 1
NIM_DELETE = 2
NIF_MESSAGE = 0x01
NIF_ICON = 0x02
NIF_TIP = 0x04
NIF_INFO = 0x10
NIIF_INFO = 0x01

MF_STRING = 0x0000
MF_SEPARATOR = 0x0800
TPM_RIGHTBUTTON = 0x0002
TPM_RETURNCMD = 0x0100
TPM_NONOTIFY = 0x0080

IMAGE_ICON = 1
LR_LOADFROMFILE = 0x0010
LR_DEFAULTSIZE = 0x0040
IDI_APPLICATION = 32512
IDC_ARROW = 32512

TRAY_CALLBACK = WM_APP + 20
TRAY_RESTORE = WM_APP + 21
WINDOW_CLASS = "GKTrayMessage"

ID_SHOW = 1
ID_EXIT = 2

LRESULT = ctypes.c_ssize_t
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT,
                             wintypes.WPARAM, wintypes.LPARAM)


class GUID(ctypes.Structure):
    _fields_ = [("Data1", ctypes.c_ulong), ("Data2", ctypes.c_ushort),
                ("Data3", ctypes.c_ushort), ("Data4", ctypes.c_ubyte * 8)]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("hWnd", wintypes.HWND),
        ("uID", wintypes.UINT),
        ("uFlags", wintypes.UINT),
        ("uCallbackMessage", wintypes.UINT),
        ("hIcon", wintypes.HANDLE),
        ("szTip", ctypes.c_wchar * 128),
        ("dwState", wintypes.DWORD),
        ("dwStateMask", wintypes.DWORD),
        ("szInfo", ctypes.c_wchar * 256),
        ("uVersion", wintypes.UINT),
        ("szInfoTitle", ctypes.c_wchar * 64),
        ("dwInfoFlags", wintypes.DWORD),
        ("guidItem", GUID),
        ("hBalloonIcon", wintypes.HANDLE),
    ]


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("style", wintypes.UINT),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
        ("hIconSm", wintypes.HICON),
    ]


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


def _bind(api):
    u = ctypes.windll.user32
    k = ctypes.windll.kernel32
    u.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
    u.RegisterClassExW.restype = wintypes.WORD
    u.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR,
                                  wintypes.DWORD, ctypes.c_int, ctypes.c_int,
                                  ctypes.c_int, ctypes.c_int, wintypes.HWND,
                                  wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID]
    u.CreateWindowExW.restype = wintypes.HWND
    u.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM,
                                 wintypes.LPARAM]
    u.DefWindowProcW.restype = LRESULT
    u.DestroyWindow.argtypes = [wintypes.HWND]
    u.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT,
                             ctypes.c_int, ctypes.c_int, wintypes.UINT]
    u.LoadImageW.restype = wintypes.HANDLE
    u.LoadIconW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
    u.LoadIconW.restype = wintypes.HICON
    u.DestroyIcon.argtypes = [wintypes.HICON]
    u.DestroyIcon.restype = wintypes.BOOL
    u.LoadCursorW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
    u.LoadCursorW.restype = wintypes.HANDLE
    shell = ctypes.windll.shell32
    shell.Shell_NotifyIconW.argtypes = [wintypes.DWORD, ctypes.POINTER(NOTIFYICONDATAW)]
    shell.Shell_NotifyIconW.restype = wintypes.BOOL
    u.CreatePopupMenu.restype = wintypes.HMENU
    u.AppendMenuW.argtypes = [wintypes.HMENU, wintypes.UINT, ctypes.c_size_t,
                              wintypes.LPCWSTR]
    u.TrackPopupMenu.argtypes = [wintypes.HMENU, wintypes.UINT, ctypes.c_int,
                                 ctypes.c_int, ctypes.c_int, wintypes.HWND,
                                 ctypes.c_void_p]
    u.TrackPopupMenu.restype = ctypes.c_uint
    u.DestroyMenu.argtypes = [wintypes.HMENU]
    u.GetCursorPos.argtypes = [ctypes.POINTER(POINT)]
    u.SetForegroundWindow.argtypes = [wintypes.HWND]
    u.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM,
                               wintypes.LPARAM]
    k.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    k.GetModuleHandleW.restype = wintypes.HINSTANCE
    u.RegisterWindowMessageW.argtypes = [wintypes.LPCWSTR]
    u.RegisterWindowMessageW.restype = wintypes.UINT
    u.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    u.FindWindowW.restype = wintypes.HWND
    u.GetModuleHandleW = k.GetModuleHandleW
    return u


class TrayIcon:
    def __init__(self, app, icon_path=""):
        self.app = app
        self.icon_path = icon_path
        self.hwnd = 0
        self.icon = None
        self._owns_icon = False
        self.icon_added = False
        self.events = collections.deque()
        self._nid = None
        self._wndproc = None
        self._cls = None
        self._u = _bind(ctypes)
        self._shell = ctypes.windll.shell32
        self._taskbar_created = 0
        self._build()

    # ------------------------------------------------------------------ setup
    def _build(self):
        u = self._u
        hinst = u.GetModuleHandleW(None)
        self._wndproc = WNDPROC(self._dispatch)
        cls = WNDCLASSEXW()
        cls.cbSize = ctypes.sizeof(WNDCLASSEXW)
        cls.style = 0
        cls.lpfnWndProc = self._wndproc
        cls.hInstance = hinst
        cls.hCursor = u.LoadCursorW(None, IDC_ARROW)
        cls.lpszClassName = WINDOW_CLASS
        self._cls = cls
        if not u.RegisterClassExW(ctypes.byref(cls)):
            # Class may already be registered by a previous instance in-process.
            pass
        self.hwnd = u.CreateWindowExW(0, WINDOW_CLASS, "GKTray", 0x80000000, 0, 0, 0, 0,
                                      None, None, hinst, None)
        if not self.hwnd:
            raise OSError("cannot create tray message window")
        self._taskbar_created = u.RegisterWindowMessageW("TaskbarCreated")
        self.icon = self._load_icon()
        self.add_icon()

    def _load_icon(self):
        u = self._u
        if self.icon_path:
            h = u.LoadImageW(None, self.icon_path, IMAGE_ICON, 0, 0,
                             LR_LOADFROMFILE | LR_DEFAULTSIZE)
            if h:
                self._owns_icon = True
                return h
        self._owns_icon = False
        return u.LoadIconW(None, IDI_APPLICATION)

    def add_icon(self):
        if not self.hwnd:
            return False
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.hwnd
        nid.uID = 1
        nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        nid.uCallbackMessage = TRAY_CALLBACK
        nid.hIcon = self.icon
        nid.szTip = "5ive的考公计时器 · 本地版（计时在后台继续）"
        self._nid = nid
        self.icon_added = bool(self._shell.Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid)))
        return self.icon_added

    def set_tip(self, text):
        if not self._nid:
            return
        self._nid.szTip = text[:120]
        self._shell.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(self._nid))

    def stop(self):
        try:
            if self._nid and self.icon_added:
                self._shell.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(self._nid))
                self.icon_added = False
            if self.icon:
                if self._owns_icon:
                    try:
                        self._u.DestroyIcon(self.icon)
                    except Exception:
                        pass
                self.icon = None
                self._owns_icon = False
            if self.hwnd:
                self._u.DestroyWindow(self.hwnd)
                self.hwnd = 0
        except Exception:
            pass

    # ------------------------------------------------------------------ events
    def _dispatch(self, hwnd, msg, wparam, lparam):
        try:
            if msg == TRAY_CALLBACK:
                code = int(lparam) & 0xFFFF
                if code in (WM_LBUTTONUP, WM_LBUTTONDBLCLK):
                    self._notify("show")
                elif code in (WM_RBUTTONUP, WM_CONTEXTMENU):
                    self._popup_menu()
                return 0
            if msg == TRAY_RESTORE:
                self._notify("show")
                return 0
            if msg == WM_COMMAND:
                self._menu_command(int(wparam) & 0xFFFF)
                return 0
            if msg == WM_CLOSE:
                return 0
            if msg == WM_DESTROY:
                return 0
            if self._taskbar_created and msg == self._taskbar_created:
                self.add_icon()
                return 0
        except Exception:
            pass
        return self._u.DefWindowProcW(hwnd, msg, wparam, lparam)

    def _notify(self, kind):
        # WndProc runs inside Tk's Windows message dispatch; never touch Tk
        # here.  Queue the event and let the app poll it from a Tk timer.
        try:
            self.events.append(kind)
        except Exception:
            pass

    def _popup_menu(self):
        u = self._u
        menu = u.CreatePopupMenu()
        if not menu:
            return
        try:
            u.AppendMenuW(menu, MF_STRING, ID_SHOW, "显示主界面")
            u.AppendMenuW(menu, MF_SEPARATOR, 0, None)
            u.AppendMenuW(menu, MF_STRING, ID_EXIT, "退出程序")
            pt = POINT()
            u.GetCursorPos(ctypes.byref(pt))
            u.SetForegroundWindow(self.hwnd)
            cmd = u.TrackPopupMenu(menu, TPM_RIGHTBUTTON | TPM_RETURNCMD | TPM_NONOTIFY,
                                   pt.x, pt.y, 0, self.hwnd, None)
            u.PostMessageW(self.hwnd, WM_NULL, 0, 0)
            if cmd:
                self._menu_command(cmd)
        finally:
            u.DestroyMenu(menu)

    def _menu_command(self, cmd):
        if cmd == ID_SHOW:
            self._notify("show")
        elif cmd == ID_EXIT:
            self._notify("exit")
