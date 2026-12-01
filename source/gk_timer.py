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
    ACCENT, BG, BORDER, HEADER, S, SURFACE, SURFACE_2, TEXT, TEXT_DIM, TEXT_FAINT,
    fmt, font,
)
from timer_page import TimerPage
from widgets import Chip, PillButton, Segmented, Toast, confirm, get_font
from theme import ACCENT_SOFT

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


class Header(tk.Frame):
    def __init__(self, master, on_tab, initial=0, theme_mode="dark", on_theme=None):
        super().__init__(master, bg=HEADER, height=S(66))
        self.pack_propagate(False)
        self.theme_mode = theme_mode
        logo = tk.Canvas(self, bg=HEADER, width=S(34), height=S(34), highlightthickness=0, bd=0)
        logo.pack(side="left", padx=(S(24), S(10)))
        self._draw_logo(logo)

        brand = tk.Frame(self, bg=HEADER)
        brand.pack(side="left")
        tk.Label(brand, text="5ive的考公计时器", bg=HEADER, fg=TEXT, font=get_font(17, "bold"),
                 anchor="w").pack(anchor="w")
        tk.Label(brand, text="分模块计时 · 套题曲线 · 全部存在本机", bg=HEADER, fg=TEXT_FAINT,
                 font=get_font(9), anchor="w").pack(anchor="w")

        self.nav = Segmented(self, ["计时", "专注", "记录", "模块设置"], command=on_tab,
                             index=initial, height=38, padx=18, font_size=12)
        self.nav.pack(side="right", padx=(0, S(20)))
        self.theme_btn = PillButton(self, "日间" if theme_mode == "dark" else "夜间",
                                    on_theme, "ghost", height=32, width=62,
                                    font_size=9.5, parent_bg=HEADER)
        self.theme_btn.pack(side="right", padx=(0, S(8)))
        self.clock = tk.Label(self, bg=HEADER, fg=TEXT_FAINT, font=get_font(9.5), anchor="e")
        self.clock.pack(side="right", padx=(0, S(14)))
        self._tick_clock()

        line = tk.Frame(self, bg=BORDER, height=1)
        line.place(relx=0, rely=1.0, anchor="sw", relwidth=1.0)

    def set_theme(self, mode):
        self.theme_mode = mode
        self.theme_btn.set_text("日间" if mode == "dark" else "夜间")

    def _tick_clock(self):
        now = time.localtime()
        week = "日一二三四五六"[now.tm_wday]
        self.clock.configure(text=f"{now.tm_year} 年 {now.tm_mon} 月 {now.tm_mday} 日 · 周{week} · "
                                  f"{now.tm_hour:02d}:{now.tm_min:02d}")
        self.after(20000, self._tick_clock)

    def _draw_logo(self, c):
        S_ = S
        c.create_oval(S_(1), S_(1), S_(33), S_(33), fill=ACCENT_SOFT, outline=theme.C("BORDER"))
        cx = cy = S_(17)
        r = S_(10)
        c.create_oval(cx - r, cy - r, cx + r, cy + r, outline=theme.C("ACCENT_HOVER"), width=S(2))
        c.create_arc(cx - r, cy - r, cx + r, cy + r, start=-90, extent=-250,
                     style="arc", outline=ACCENT, width=S(3))
        c.create_line(cx, cy, cx - S(4), cy - S(5), fill=theme.C("TEXT"), width=S(2))
        c.create_line(cx, cy, cx + S(5), cy - S(2), fill=theme.C("MINT"), width=S(2))
        c.create_oval(cx - S(1.5), cy - S(1.5), cx + S(1.5), cy + S(1.5), fill=theme.C("AMBER"), outline="")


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
        self.theme_mode = self.store.state.get("ui", {}).get("theme", "dark")
        if self.theme_mode not in ("dark", "light"):
            self.theme_mode = "dark"
        theme.set_mode(self.theme_mode)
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
        self.header = Header(self, self._on_nav, initial=0, theme_mode=self.theme_mode,
                             on_theme=self.toggle_theme)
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
        want_theme = os.environ.get("GKT_THEME", "")
        if want_theme in ("dark", "light") and want_theme != self.theme_mode:
            self.after(250, self.toggle_theme)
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
        if isinstance(geo, str) and geo.count("+") >= 2:
            try:
                size, gx, gy = geo.replace("+-", "+-").split("+")
                if size and "+" not in size:
                    ww, hh = [int(v) for v in size.split("x")]
                    gx, gy = int(gx), int(gy)
                    if ww <= sw and hh <= sh and gx >= -ww // 2 and gy >= -hh // 2:
                        self.geometry(f"{ww}x{hh}+{gx}+{gy}")
                        placed = True
            except Exception:
                placed = False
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

    def toggle_theme(self):
        new_mode = "light" if self.theme_mode == "dark" else "dark"
        self.theme_mode = new_mode
        self.store.state.setdefault("ui", {})["theme"] = new_mode
        self.store.save()
        theme.apply_mode(new_mode, root=self)
        self.configure(bg=theme.C("BG"))
        self.page_host.configure(bg=theme.C("BG"))
        self.header.set_theme(new_mode)
        self._apply_titlebar()
        self.timer_page._refresh(force=True)
        self.records_page.refresh(select_id=self.records_page.selected_id, keep=True)
        self.focus_page.refresh()
        self.toast("已切换到日间模式" if new_mode == "light" else "已切换到夜间模式", "info")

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

    def _key_space(self, _):
        if self._page != "timer":
            return
        self.timer_page.key_toggle()

    def _key_next(self, _):
        if self._page != "timer":
            return
        self.timer_page.key_next()

    def _key_finish(self, _):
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
        kernel32 = ctypes.windll.kernel32
        kernel32.CreateMutexW.restype = ctypes.c_void_p
        kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
        kernel32.GetLastError.restype = ctypes.c_uint
        handle = kernel32.CreateMutexW(None, False, "Local\\GongkaoTimer_SingleInstance")
        if kernel32.GetLastError() != 183:
            return handle
        user32 = ctypes.windll.user32
        found = []
        proc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        user32.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
        user32.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
        user32.IsWindowVisible.argtypes = [ctypes.c_void_p]
        user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
        user32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
        user32.EnumWindows.argtypes = [proc, ctypes.c_void_p]
        user32.MessageBoxW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p,
                                       ctypes.c_wchar_p, ctypes.c_uint]

        def visit(hwnd, _):
            n = user32.GetWindowTextLengthW(hwnd)
            if n:
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                if "5ive的考公计时器" in buf.value:
                    found.append(hwnd)
            return True

        user32.EnumWindows(proc(visit), None)
        if found:
            try:
                user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
                user32.FindWindowW.restype = ctypes.c_void_p
                user32.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                                ctypes.c_size_t, ctypes.c_size_t]
                tray = user32.FindWindowW(WINDOW_CLASS, None)
                if tray:
                    user32.PostMessageW(tray, TRAY_RESTORE, 0, 0)
            except Exception:
                pass
            user32.ShowWindow(found[0], 9)
            user32.SetForegroundWindow(found[0])
        else:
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
