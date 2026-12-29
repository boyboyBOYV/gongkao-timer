"""5ive的考公计时器 · 本地版 — application entry point."""
import ctypes
import os
import sys
import time
import tkinter as tk
import traceback

import theme


def _setup_tcl():
    if not sys.platform.startswith("win"):
        return
    roots = []
    if getattr(sys, "_MEIPASS", None):
        roots.append(sys._MEIPASS)
    roots.append(getattr(sys, "base_prefix", ""))
    roots.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for root in roots:
        if not root:
            continue
        tcl = os.path.join(root, "tcl", "tcl8.6")
        tk = os.path.join(root, "tcl", "tk8.6")
        if os.path.exists(os.path.join(tcl, "init.tcl")):
            os.environ.setdefault("TCL_LIBRARY", tcl)
            os.environ.setdefault("TK_LIBRARY", tk)
            return


_setup_tcl()


def _setup_dpi():
    """Keep logical geometry and pixels aligned on scaled Windows displays.

    Without this, a DPI-unaware packaged exe gets its 1600x1025 window scaled
    down to ~1280x820 by Windows while Tk still lays out at 1600x1025, which
    clips the right column.  Runtime awareness must be set before Tk creates
    its first window.
    """
    if not sys.platform.startswith("win"):
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
        return
    except Exception:
        pass
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


_setup_dpi()

from records_page import RecordsPage
from settings_page import SettingsPage
from focus_guard import FocusGuard
from focus_page import FocusPage
from store import Store, data_dir
from tray import TrayIcon, TRAY_RESTORE, WINDOW_CLASS
from theme import (
    ACCENT, BG, BORDER, FONT_UI, HEADER, S, SURFACE, SURFACE_2, TEXT, TEXT_DIM, TEXT_FAINT,
    fmt, font, round_rect,
)
from timer_page import TimerPage
from widgets import Chip, PillButton, Segmented, Toast, confirm, get_font

APP_TITLE = "5ive的考公计时器 · 本地版"


_BOOT_OPENED = False


def _boot_log(message):
    global _BOOT_OPENED
    try:
        path = os.path.join(data_dir(), "startup.log")
        with open(path, "w" if not _BOOT_OPENED else "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + message + "\n")
        _BOOT_OPENED = True
    except Exception:
        pass


def resource_path(name):
    base = getattr(sys, "_MEIPASS", None)
    if base:
        p = os.path.join(base, name)
        if os.path.exists(p):
            return p
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, name), os.path.join(os.path.dirname(here), name)):
        if os.path.exists(cand):
            return cand
    return os.path.join(here, name)


def _weekday_char(tm_wday):
    return "一二三四五六日"[tm_wday]


class Header(tk.Frame):
    def __init__(self, master, on_tab, initial=0):
        super().__init__(master, bg=HEADER, height=S(66))
        self.pack_propagate(False)

        left = tk.Frame(self, bg=HEADER)
        left.pack(side="left", padx=(S(22), 0))
        logo = tk.Canvas(left, bg=HEADER, width=S(34), height=S(34), highlightthickness=0, bd=0)
        logo.pack(side="left", padx=(0, S(12)))
        self._draw_logo(logo)

        brand = tk.Frame(left, bg=HEADER)
        brand.pack(side="left")
        tk.Label(brand, text="5ive的考公计时器", bg=HEADER, fg=TEXT,
                 font=get_font(17, "bold"), anchor="w").pack(anchor="w")
        tk.Label(brand, text="分模块计时　套题曲线　全部存在本机", bg=HEADER, fg=TEXT_FAINT,
                 font=get_font(9), anchor="w").pack(anchor="w")

        right = tk.Frame(self, bg=HEADER)
        right.pack(side="right", padx=(0, S(20)))
        self.clock = tk.Label(right, bg=HEADER, fg=TEXT_FAINT, font=get_font(9.5), anchor="e")
        self.clock.pack(side="left", padx=(0, S(14)))

        nav_holder = tk.Frame(self, bg=HEADER)
        nav_holder.pack(side="left", fill="both", expand=True)
        self.nav = Segmented(nav_holder, ["计时", "专注", "记录", "模块设置"], command=on_tab,
                             index=initial, height=40, padx=18, font_size=12)
        self.nav.pack(expand=True)
        self._tick_clock()

        line = tk.Frame(self, bg=theme.C("BORDER_SOFT"), height=1)
        line.place(relx=0, rely=1.0, anchor="sw", relwidth=1.0)

    def _tick_clock(self):
        now = time.localtime()
        week = _weekday_char(now.tm_wday)
        self.clock.configure(text=f"{now.tm_year} 年 {now.tm_mon} 月 {now.tm_mday} 日 · 周{week} · "
                                  f"{now.tm_hour:02d}:{now.tm_min:02d}")
        self.after(20000, self._tick_clock)

    def _draw_logo(self, c):
        import math
        s = S(34)
        round_rect(c, 0, 0, s, s, S(9), theme.C("ACCENT"), outline="")
        c.create_line(S(9), S(2), S(25), S(2), fill="#66B2FF", width=1)
        cx, cy, r = s * 0.50, s * 0.545, s * 0.275
        # Top crown button & stem
        round_rect(c, cx - s * 0.085, s * 0.14, cx + s * 0.085, s * 0.20, S(2), "#FFFFFF", outline="")
        c.create_rectangle(cx - s * 0.032, s * 0.19, cx + s * 0.032, s * 0.30, fill="#FFFFFF", outline="")
        # Right-top split button (~42 deg)
        bx = cx + (r + s * 0.045) * math.cos(math.radians(-48))
        by = cy + (r + s * 0.045) * math.sin(math.radians(-48))
        c.create_oval(bx - s * 0.04, by - s * 0.04, bx + s * 0.04, by + s * 0.04,
                      fill="#FFFFFF", outline="")
        # White dial
        c.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#FFFFFF", outline="")
        # Subtle track & active blue arc (-90 deg clockwise to +15 deg => Tk start=90, extent=-105)
        ri = r * 0.74
        c.create_oval(cx - ri, cy - ri, cx + ri, cy + ri, outline="#E6ECF5", width=max(2, S(1.6)))
        c.create_arc(cx - ri, cy - ri, cx + ri, cy + ri, start=90, extent=-105,
                     style="arc", outline=theme.C("ACCENT"), width=max(2, S(1.9)))
        # Dark carbon hand pointing along +15 deg
        ang = math.radians(15)
        hl = r * 0.58
        c.create_line(cx, cy, cx + hl * math.cos(ang), cy + hl * math.sin(ang),
                      fill="#1D1D1F", width=max(2, S(1.7)), capstyle="round")
        # Center pivot: dark ring + Apple orange core
        rp = max(2, s * 0.048)
        rc = max(1, s * 0.023)
        c.create_oval(cx - rp, cy - rp, cx + rp, cy + rp, fill="#1D1D1F", outline="")
        c.create_oval(cx - rc, cy - rc, cx + rc, cy + rc, fill="#FF9500", outline="")


class App(tk.Tk):
    def __init__(self):
        _boot_log("App: tk init")
        super().__init__()
        self.withdraw()
        # Never let the fixed 1280x820 layout outgrow a short screen (e.g. 1080p
        # at 150% scaling): cap the design scale by the available height.
        try:
            import theme as _theme
            fit = self.winfo_screenheight() * 0.92 / 780.0
            if fit < _theme.SCALE:
                _theme.SCALE = max(0.9, fit)
        except Exception:
            pass
        self.store = Store()
        _boot_log("App: store ready")
        self.hwnd = 0
        self.tray = None
        self._tray_hidden = False
        self._quitting = False
        self.focus_guard = FocusGuard(self)
        self.theme_mode = "light"  # blue-white is the only theme now
        theme.set_mode("light")
        theme.sync_imports()
        self.configure(bg=theme.C("BG"))
        self.title(APP_TITLE)
        self.minsize(S(1120), S(800))
        try:
            if os.path.exists(resource_path("app_icon.ico")):
                self.iconbitmap(resource_path("app_icon.ico"))
        except Exception:
            pass

        self._page = "timer"
        self.header = Header(self, self._on_nav, initial=0)
        self.header.pack(fill="x")
        self.page_host = tk.Frame(self, bg=theme.C("BG"))
        self.page_host.pack(fill="both", expand=True)
        self.page_host.grid_rowconfigure(0, weight=1)
        self.page_host.grid_columnconfigure(0, weight=1)

        self.timer_page = TimerPage(self.page_host, self)
        _boot_log("App: timer page")
        self.records_page = RecordsPage(self.page_host, self)
        _boot_log("App: records page")
        self.settings_page = SettingsPage(self.page_host, self)
        _boot_log("App: settings page")
        self.focus_page = FocusPage(self.page_host, self)
        _boot_log("App: focus page")
        self._pages = {
            "timer": self.timer_page,
            "focus": self.focus_page,
            "records": self.records_page,
            "settings": self.settings_page,
        }
        self._page_anim_job = None
        for page in self._pages.values():
            page.place(x=0, y=0, relwidth=1.0, relheight=1.0)

        self.toaster = Toast(self)
        _boot_log("App: placing window")
        self._place_window()
        _boot_log(f"App: placed {self.geometry()} screen={self.winfo_screenwidth()}x{self.winfo_screenheight()} size={self.winfo_width()}x{self.winfo_height()}")
        self._apply_titlebar()
        self.deiconify()
        self.lift()
        if sys.platform.startswith("win"):
            try:
                self.tray = TrayIcon(self, resource_path("app_icon.ico"))
                _boot_log(f"App: tray icon added={self.tray.icon_added}")
                self.after(200, self._poll_tray)
            except Exception:
                self.tray = None
                _boot_log("App: tray failed\n" + traceback.format_exc())
        self.after(80, self._grab_focus)
        self.after(120, self._apply_titlebar)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.report_callback_exception = self._handle_exception
        self._bind_keys()
        start_page = os.environ.get("GKT_PAGE", "timer")
        self.show_page(start_page if start_page in ("timer", "focus", "records", "settings")
                       else "timer")
        _boot_log("App: ready")
        if os.environ.get("GKT_AUTOSTART"):
            self.after(900, self._dev_start)

    # ------------------------------------------------------------------ dev hooks
    def _dev_start(self):
        self.timer_page.toggle_start()
        try:
            nxt = float(os.environ.get("GKT_AUTONEXT", "0") or 0)
        except Exception:
            nxt = 0
        if nxt > 0:
            self.after(int(nxt * 1000), self.timer_page.next_module)
        try:
            fin = float(os.environ.get("GKT_AUTOFINISH", "0") or 0)
        except Exception:
            fin = 0
        if fin > 0:
            self.after(int(fin * 1000), self._dev_finish)

    def _dev_finish(self):
        self.timer_page.finish()

    # ------------------------------------------------------------------ window
    def _place_window(self):
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w = min(S(1280), int(sw * 0.94))
        h = min(S(820), int(sh * 0.92))
        x = (sw - w) // 2
        y = max(0, (sh - h) // 2 - S(10))
        geo = self.store.state.get("ui", {}).get("geometry")
        placed = False
        if isinstance(geo, str):
            import re as _re
            m_geo = _re.match(r'^(\d+)x(\d+)\+(-?\d+)\+(-?\d+)$', geo.strip())
            if m_geo:
                ww, hh, gx, gy = [int(v) for v in m_geo.groups()]
                ww = max(S(640), min(ww, sw))
                hh = max(S(480), min(hh, sh))
                gx = max(0, min(gx, max(0, sw - ww)))
                gy = max(0, min(gy, max(0, sh - hh)))
                self.geometry(f"{ww}x{hh}+{gx}+{gy}")
                placed = True
        if not placed:
            self.geometry(f"{w}x{h}+{x}+{y}")

    def _apply_titlebar(self):
        if not sys.platform.startswith("win"):
            return
        try:
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            self.hwnd = hwnd
            val = ctypes.c_int(0 if self.theme_mode == "light" else 1)
            for attr in (20, 19):
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(val),
                                                           ctypes.sizeof(val))
            corner = ctypes.c_int(2)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(corner),
                                                       ctypes.sizeof(corner))

            def _ref(hexstr):
                h = hexstr.lstrip("#")
                r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
                return r | (g << 8) | (b << 16)

            # Win11: paint the native caption with our own palette so the
            # system accent colour does not clash with the blue-white UI.
            for attr, key in ((35, "BG"), (36, "TEXT"), (34, "BORDER")):
                try:
                    col = ctypes.c_int(_ref(theme.C(key)))
                    ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(col),
                                                               ctypes.sizeof(col))
                except Exception:
                    pass
        except Exception:
            pass

    def _grab_focus(self):
        try:
            self.lift()
            self.focus_force()
        except Exception:
            pass

    def minimize_to_taskbar(self):
        """Minimize the whole window; the timer keeps running in the taskbar."""
        try:
            self.iconify()
        except Exception:
            try:
                self.state("iconic")
            except Exception:
                pass

    # ------------------------------------------------------------------ tray
    def hide_to_tray(self):
        """The window's X button parks the app in the tray; the clock keeps going."""
        if self._tray_hidden or self._quitting:
            return
        if not self.tray or not self.tray.icon_added:
            # No tray icon means no way back: fall back to the taskbar.
            self.minimize_to_taskbar()
            return
        self._tray_hidden = True
        try:
            self.store.state.setdefault("ui", {})["geometry"] = self.geometry()
            self.store.save()
        except Exception:
            pass
        self.withdraw()
        if self.tray:
            self.tray.set_tip("5ive的考公计时器 · 本地版（已收进托盘，计时继续）")

    def restore_from_tray(self):
        self._tray_hidden = False
        try:
            self.deiconify()
            self.state("normal")
            self.lift()
        except Exception:
            pass
        if self.tray:
            self.tray.set_tip("5ive的考公计时器 · 本地版（计时在后台继续）")
        self.after(60, self._grab_focus)
        self.after(90, self._apply_titlebar)

    def on_tray_event(self, kind):
        if kind == "show":
            self.restore_from_tray()
        elif kind == "exit":
            self.quit_app()

    def _poll_tray(self):
        tray = self.tray
        if tray is not None and not self._quitting:
            while tray.events:
                self.on_tray_event(tray.events.popleft())
                if self._quitting:
                    return
        try:
            self.after(200, self._poll_tray)
        except Exception:
            pass

    def _place_toast(self):
        pass

    # ------------------------------------------------------------------ pages
    def _on_nav(self, idx):
        self.show_page(["timer", "focus", "records", "settings"][idx])

    def show_page(self, name, remember=True):
        pages = getattr(self, "_pages", {
            "timer": self.timer_page, "focus": self.focus_page,
            "records": self.records_page, "settings": self.settings_page,
        })
        order = {"timer": 0, "focus": 1, "records": 2, "settings": 3}
        idx = order.get(name, 0)
        target = pages.get(name)
        if target is None:
            return
        old_idx = order.get(self._page, 0)
        old_page = pages.get(self._page)
        changed = name != self._page
        self._cancel_page_anim()
        self._page = name
        self.header.nav.set_index(idx)
        target.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        target.lift()
        if changed and self.winfo_ismapped():
            width = self.page_host.winfo_width()
            if width < 10:
                width = S(1280)
            offset = width if idx > old_idx else -width
            target.place(x=offset, y=0, relwidth=1.0, relheight=1.0)
            self._slide_pages(old_page, target, offset)
        if name == "records":
            self.records_page.on_show()
        elif name == "settings":
            self.settings_page.sync_from_store()
        elif name == "focus":
            self.focus_page.refresh()
        elif name == "timer":
            self.timer_page._refresh(force=True)
        if remember:
            try:
                self.store.state.setdefault("ui", {})["page"] = name
            except Exception:
                pass

    def _cancel_page_anim(self):
        if getattr(self, "_page_anim_job", None):
            try:
                self.after_cancel(self._page_anim_job)
            except Exception:
                pass
            self._page_anim_job = None
        for page in getattr(self, "_pages", {}).values():
            try:
                page.place(x=0, y=0, relwidth=1.0, relheight=1.0)
            except Exception:
                pass

    def _slide_pages(self, old_page, page, offset):
        """Move the outgoing and incoming pages together.

        A one-sided slide leaves the old page peeking out from behind the new
        one for half the transition. Moving both keeps the animation legible
        and gives the pages a sense of physical space.
        """
        start = time.perf_counter()
        duration = 0.24

        def step():
            if not page.winfo_exists():
                self._page_anim_job = None
                return
            ratio = min(1.0, (time.perf_counter() - start) / duration)
            eased = theme.ease_out_cubic(ratio)
            try:
                page.place(x=int(offset * (1.0 - eased)), y=0,
                           relwidth=1.0, relheight=1.0)
                if old_page is not None and old_page.winfo_exists():
                    old_page.place(x=int(-offset * eased), y=0,
                                   relwidth=1.0, relheight=1.0)
            except Exception:
                self._page_anim_job = None
                return
            if ratio < 1.0:
                self._page_anim_job = self.after(16, step)
            else:
                self._page_anim_job = None
                try:
                    page.place(x=0, y=0, relwidth=1.0, relheight=1.0)
                    if old_page is not None:
                        old_page.place(x=0, y=0, relwidth=1.0, relheight=1.0)
                except Exception:
                    pass

        step()

    # ------------------------------------------------------------------ misc
    def toast(self, text, kind="info"):
        self.toaster.show(text, kind)

    def refresh_focus_views(self):
        try:
            self.focus_page.refresh()
        except Exception:
            pass
        try:
            self.timer_page._refresh_focus_note()
        except Exception:
            pass

    def set_title(self, timer_text=""):
        title = f"{timer_text} · 5ive的考公计时器" if timer_text else APP_TITLE
        if self.title() != title:
            self.title(title)

    def _bind_keys(self):
        self.bind_all("<space>", self._key_space)
        self.bind_all("<Key-n>", self._key_next)
        self.bind_all("<Key-N>", self._key_next)
        self.bind_all("<Control-Return>", self._key_finish)

    def _shortcut_allowed(self):
        if self._page != "timer":
            return False
        focus = self.focus_get()
        if focus is None or focus.winfo_toplevel() is not self:
            return False
        if isinstance(focus, (tk.Entry, tk.Text)):
            return False
        return True

    def _key_space(self, _):
        if not self._shortcut_allowed():
            return
        self.timer_page.key_toggle()

    def _key_next(self, _):
        if not self._shortcut_allowed():
            return
        self.timer_page.key_next()

    def _key_finish(self, _):
        if not self._shortcut_allowed():
            return
        if self._page != "timer":
            return
        focus = self.focus_get()
        if isinstance(focus, tk.Entry):
            return
        self.timer_page.finish()

    def _handle_exception(self, exc, val, tb):
        try:
            os.makedirs(data_dir(), exist_ok=True)
            with open(os.path.join(data_dir(), "error.log"), "a", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%d %H:%M:%S\n"))
                traceback.print_exception(exc, val, tb, file=f)
                f.write("\n")
        except Exception:
            pass
        try:
            self.toast("出现异常，已写入 error.log", "error")
        except Exception:
            pass

    def on_close(self):
        # The X button hides to the tray instead of exiting; use the tray menu
        # 「退出程序」 (or quit_app) when you really want to stop.
        self.hide_to_tray()

    def quit_app(self):
        if self._quitting:
            return
        if self._tray_hidden:
            self.restore_from_tray()
            try:
                self.update_idletasks()
            except Exception:
                pass
        tp = self.timer_page
        if tp.is_active_run():
            if not confirm(self, "退出程序",
                           f"当前计时（{fmt(tp.total)}）还没有保存，退出后会丢失。仍然退出吗？",
                           "仍然退出", danger=True):
                return
        self._quitting = True
        try:
            if self.tray:
                self.tray.stop()
        except Exception:
            pass
        try:
            self.focus_guard.stop()
        except Exception:
            pass
        try:
            self.store.state.setdefault("ui", {})["geometry"] = self.geometry()
            self.store.save()
        except Exception:
            pass
        self.destroy()

    def destroy(self):
        if self.tray is not None:
            try:
                self.tray.stop()
            except Exception:
                pass
            self.tray = None
        super().destroy()


# pages call app.toast(...) which clashes with the Toast instance; expose as method


def _single_instance():
    """Keep one running copy; bring the existing window forward instead of
    letting a second process overwrite the same JSON data."""
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateMutexW.restype = ctypes.c_void_p
        kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
        handle = kernel32.CreateMutexW(None, False, "Local\\GongkaoTimer_SingleInstance")
        if ctypes.get_last_error() != 183:
            return handle
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        woke_tray = False
        try:
            user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
            user32.FindWindowW.restype = ctypes.c_void_p
            user32.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                            ctypes.c_size_t, ctypes.c_size_t]
            tray = user32.FindWindowW(WINDOW_CLASS, None)
            if tray:
                woke_tray = bool(user32.PostMessageW(tray, TRAY_RESTORE, 0, 0))
        except Exception:
            pass
        found = []
        proc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        user32.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
        user32.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
        user32.GetClassNameW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
        user32.GetClassNameW.restype = ctypes.c_int
        user32.IsWindowVisible.argtypes = [ctypes.c_void_p]
        user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
        user32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
        user32.EnumWindows.argtypes = [proc, ctypes.c_void_p]
        user32.MessageBoxW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p,
                                       ctypes.c_wchar_p, ctypes.c_uint]

        def visit(hwnd, _):
            n = user32.GetWindowTextLengthW(hwnd)
            if n:
                cls_buf = ctypes.create_unicode_buffer(64)
                user32.GetClassNameW(hwnd, cls_buf, 64)
                if cls_buf.value != "TkTopLevel":
                    return True
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                title = buf.value
                if title == APP_TITLE or title.endswith(" · 5ive的考公计时器"):
                    found.append(hwnd)
            return True

        user32.EnumWindows(proc(visit), None)
        if found:
            user32.ShowWindow(found[0], 9)
            user32.SetForegroundWindow(found[0])
        elif not woke_tray:
            user32.MessageBoxW(None, "5ive的考公计时器已经在运行，请查看任务栏。",
                               "5ive的考公计时器", 0x40)
        return None
    except Exception:
        return True


def main():
    if not _single_instance():
        return
    _boot_log(f"main: start frozen={getattr(sys, 'frozen', False)}")
    try:
        app = App()
        app.update_idletasks()
        _boot_log(f"main: idle geometry={app.geometry()} state={app.state()} size={app.winfo_width()}x{app.winfo_height()}")
        app.mainloop()
    except Exception:
        _boot_log("main: CRASH\n" + traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
