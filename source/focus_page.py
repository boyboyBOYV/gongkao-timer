"""专注页：学霸模式的开关、白名单与拦截统计。"""
import os
import tkinter as tk
from tkinter import filedialog

import theme
from theme import (
    ACCENT, ACCENT_TEXT, AMBER, BG, BORDER_SOFT, FONT_DISPLAY, FONT_MONO, MINT, S,
    SURFACE, SURFACE_2, TEXT, TEXT_DIM, TEXT_FAINT, fmt, font, round_rect,
)
from widgets import Card, PillButton, ScrollFrame, ToggleSwitch, confirm, get_font


def label(parent, text="", size=11, color=None, weight="normal", bg=None, **kw):
    color = color or theme.C("TEXT_DIM")
    bg = bg or theme.C("SURFACE")
    return tk.Label(parent, text=text, bg=bg, fg=color, font=get_font(size, weight), **kw)


class WhitelistRow(tk.Frame):
    def __init__(self, master, item, on_remove):
        super().__init__(master, bg=theme.C("SURFACE"), height=S(50))
        self.pack_propagate(False)
        tk.Frame(self, bg=theme.C("BORDER_SOFT"), height=1).pack(side="bottom", fill="x")
        icon = tk.Canvas(self, bg=theme.C("SURFACE"), width=S(28), height=S(28),
                         highlightthickness=0, bd=0)
        icon.pack(side="left", padx=(S(2), S(10)))
        round_rect(icon, S(3), S(3), S(25), S(25), S(6),
                   theme.C("ACCENT_SOFT"), outline="")
        icon.create_text(S(14), S(14), text="✓", fill=ACCENT_TEXT, font=get_font(11, "bold"))
        PillButton(self, "×", on_remove, "plain", height=28, width=30, font_size=10.5,
                   parent_bg=SURFACE).pack(side="right", padx=(S(4), S(2)))
        text = tk.Frame(self, bg=theme.C("SURFACE"))
        text.pack(side="left", fill="x", expand=True)
        label(text, item["name"], 11, TEXT, "bold", anchor="w").pack(fill="x")
        sub = item["exe"] if not item.get("path") else item["path"]
        tk.Label(text, text=sub, bg=theme.C("SURFACE"), fg=TEXT_FAINT,
                 font=get_font(9, family=FONT_MONO), anchor="w",
                 justify="left").pack(fill="x")


class FocusPage(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=BG)
        self.app = app
        self.store = app.store
        self._sig = None
        self._build()
        self.refresh()

    # ------------------------------------------------------------------ layout
    def _build(self):
        content = tk.Frame(self, bg=BG)
        content.pack(fill="both", expand=True, padx=S(22), pady=S(18))
        content.grid_columnconfigure(0, weight=62, uniform="cols")
        content.grid_columnconfigure(1, weight=38, uniform="cols")
        content.grid_rowconfigure(0, weight=1)

        left = Card(content, pad=18)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, S(8)))
        body = left.body

        head = tk.Frame(body, bg=SURFACE)
        head.pack(fill="x")
        label(head, "学霸模式", 15, TEXT, "bold").pack(side="left")
        self.toggle = ToggleSwitch(head, value=False, command=self._on_toggle,
                                   parent_bg=SURFACE)
        self.toggle.pack(side="right")
        self.state_line = label(body, "", 10, TEXT_FAINT, anchor="w")
        self.state_line.pack(fill="x", pady=(S(6), S(12)))

        stats = tk.Frame(body, bg=SURFACE)
        stats.pack(fill="x", pady=(0, S(14)))
        for i in range(3):
            stats.grid_columnconfigure(i, weight=1, uniform="focus")
        self.stat_values = []
        for i, cap in enumerate(["本次拦截", "累计拦截", "白名单"]):
            cell = tk.Frame(stats, bg=SURFACE_2, padx=S(12), pady=S(9),
                            highlightbackground=BORDER_SOFT, highlightthickness=1)
            cell.grid(row=0, column=i, sticky="ew",
                      padx=(0, S(8)) if i < 2 else (0, 0))
            label(cell, cap, 8.8, TEXT_FAINT, bg=SURFACE_2, anchor="w").pack(fill="x")
            val = tk.Label(cell, text="—", bg=SURFACE_2, fg=TEXT,
                           font=get_font(14, "bold", FONT_MONO), anchor="w")
            val.pack(fill="x", pady=(S(2), 0))
            self.stat_values.append(val)

        list_head = tk.Frame(body, bg=SURFACE)
        list_head.pack(fill="x")
        label(list_head, "允许的程序", 11.5, TEXT, "bold").pack(side="left")
        label(list_head, "计时中可以直接切到这些程序", 9, TEXT_FAINT).pack(side="left",
                                                                       padx=(S(8), 0))
        PillButton(list_head, "+ 添加程序", self.add_program, "soft", height=30,
                   width=96, font_size=9.5).pack(side="right")

        self.scroll = ScrollFrame(body, bg=SURFACE)
        self.scroll.pack(fill="both", expand=True, pady=(S(8), 0))
        self.rows_box = self.scroll.inner

        foot = tk.Frame(body, bg=SURFACE)
        foot.pack(fill="x", pady=(S(10), 0))
        self.foot_hint = label(foot, "", 9, TEXT_FAINT, anchor="w",
                               justify="left", wraplength=S(560))
        self.foot_hint.pack(side="left")
        PillButton(foot, "恢复默认", self.reset_default, "ghost", height=28,
                   width=76, font_size=9.5, parent_bg=SURFACE).pack(side="right")

        # ---------------- rules / counters
        right = tk.Frame(content, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(S(8), 0))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        counter = Card(right, pad=18)
        counter.configure(height=S(190))
        counter.grid(row=0, column=0, sticky="ew")
        cbody = counter.body
        label(cbody, "挡回次数", 12, TEXT_DIM, "bold", anchor="w").pack(fill="x")
        num_row = tk.Frame(cbody, bg=SURFACE)
        num_row.pack(fill="x", pady=(S(2), 0))
        self.big_count = tk.Label(num_row, text="0", bg=SURFACE, fg=ACCENT_TEXT,
                                  font=get_font(54, "bold", FONT_DISPLAY), anchor="w")
        self.big_count.pack(side="left")
        label(num_row, "次", 11, TEXT_FAINT, bg=SURFACE).pack(side="left",
                                                              padx=(S(8), 0),
                                                              pady=(S(22), 0))
        self.count_note = label(cbody, "开启后，非白名单窗口会被最小化并拉回", 9,
                                TEXT_FAINT, anchor="w")
        self.count_note.pack(fill="x")

        rules = Card(right, pad=18)
        rules.grid(row=1, column=0, sticky="nsew", pady=(S(12), 0))
        rbody = rules.body
        label(rbody, "它是怎么挡的", 12, TEXT, "bold", anchor="w").pack(fill="x")
        items = [
            ("只挡窗口，不杀进程", "检测到前台是白名单外的程序，就把那个窗口最小化，"
                              "再把计时器拉回前台；不会结束任何进程，不会丢未保存的东西。"),
            ("运行中才生效", "点「开始计时」后进入锁定；暂停、结束、重置都会立刻解除，"
                        "需要临时查资料就先按空格暂停。"),
            ("挡回也在统计里", "每次被挡回都记一次，专注页能看到本次和累计次数。"),
        ]
        for title, desc in items:
            box = tk.Frame(rbody, bg=SURFACE)
            box.pack(fill="x", pady=(S(10), 0))
            label(box, title, 10.5, TEXT_DIM, "bold", anchor="w").pack(fill="x")
            tk.Label(box, text=desc, bg=SURFACE, fg=TEXT_FAINT, font=get_font(9.3),
                     anchor="w", justify="left", wraplength=S(380)).pack(fill="x",
                                                                       pady=(S(2), 0))

        note = tk.Frame(rbody, bg=SURFACE_2, padx=S(12), pady=S(10),
                        highlightbackground=BORDER_SOFT, highlightthickness=1)
        note.pack(fill="x", pady=(S(16), 0))
        for tip in ["任务栏、开始菜单、输入法、UAC 弹窗属于系统外壳，始终放行。",
                    "全屏独占（DirectX）的游戏可能挡不住，建议用窗口化。",
                    "白名单里的词典、计算器、PDF 阅读器可以正常使用。"]:
            row = tk.Frame(note, bg=SURFACE_2)
            row.pack(fill="x", pady=S(2))
            label(row, "·", 9.3, TEXT_FAINT, bg=SURFACE_2).pack(side="left")
            tk.Label(row, text=tip, bg=SURFACE_2, fg=TEXT_FAINT, font=get_font(9.3),
                     anchor="w", justify="left", wraplength=S(360)).pack(side="left",
                                                                       fill="x",
                                                                       padx=(S(6), 0))

    # ------------------------------------------------------------------ data
    def refresh(self):
        focus = self.store.focus()
        enabled = bool(focus.get("enabled"))
        wl = focus.get("whitelist", [])
        guard = self.app.focus_guard
        self.toggle.set(enabled)
        if enabled:
            self.state_line.configure(
                text="已开启 · 计时运行期间，除白名单外的程序都会被挡回去", fg=MINT)
        else:
            self.state_line.configure(
                text="未开启 · 打开右侧开关后，只在计时运行时生效", fg=TEXT_FAINT)
        self.stat_values[0].configure(text=str(guard.blocked))
        self.stat_values[1].configure(text=str(focus.get("blocked", 0)))
        self.stat_values[2].configure(text=f"{len(wl)} 个")
        self.big_count.configure(text=str(guard.blocked))
        sig = tuple((i["name"], i["exe"], i.get("path", "")) for i in wl)
        if sig != self._sig:
            self._sig = sig
            self._build_rows(wl)
        self.foot_hint.configure(
            text=("计时中无法打开新程序；需要查资料先暂停。\n"
                  "白名单按窗口所属程序判断，cmd 等控制台窗口可能不生效。"
                  if enabled else
                  "开启后，计时中只允许白名单程序留在前台。"))

    def _build_rows(self, wl):
        for child in self.rows_box.winfo_children():
            child.destroy()
        if not wl:
            label(self.rows_box, "还没有白名单程序：除系统和本程序外都会被挡回。",
                  9.5, TEXT_FAINT, anchor="w").pack(fill="x", pady=(S(6), 0))
            return
        for i, item in enumerate(wl):
            row = WhitelistRow(self.rows_box, item,
                              on_remove=lambda idx=i: self.remove_item(idx))
            row.pack(fill="x", pady=S(2))

    # ------------------------------------------------------------------ actions
    def _on_toggle(self, value):
        self.store.save_focus(enabled=value)
        guard = self.app.focus_guard
        if value:
            if self.app.timer_page.running:
                guard.start()
                self.app.toast("学霸模式已开启，正在锁定", "ok")
            else:
                self.app.toast("学霸模式已开启，下一套计时生效", "info")
        else:
            guard.stop()
            self.app.toast("学霸模式已关闭", "info")
        self.refresh()
        self.app.refresh_focus_views()

    def add_program(self):
        path = filedialog.askopenfilename(
            parent=self.app, title="选择允许使用的程序",
            filetypes=[("程序", "*.exe"), ("所有文件", "*.*")],
            initialdir=os.environ.get("ProgramFiles", "C:\\"),
        )
        if not path:
            return
        exe = os.path.basename(path).lower()
        if not exe.endswith(".exe"):
            self.app.toast("请选择 .exe 程序", "warn")
            return
        wl = list(self.store.focus().get("whitelist", []))
        if any(i["exe"] == exe for i in wl):
            self.app.toast("这个程序已经在白名单里了", "info")
            return
        if len(wl) >= 50:
            self.app.toast("白名单最多 50 个程序", "warn")
            return
        wl.append({"name": os.path.splitext(os.path.basename(path))[0][:40],
                   "exe": exe, "path": path[:260]})
        self.store.save_focus(whitelist=wl)
        self.app.toast(f"已允许「{os.path.splitext(os.path.basename(path))[0]}」", "ok")
        self.refresh()

    def remove_item(self, idx):
        wl = list(self.store.focus().get("whitelist", []))
        if not (0 <= idx < len(wl)):
            return
        name = wl.pop(idx)["name"]
        self.store.save_focus(whitelist=wl)
        self.app.toast(f"已移出白名单：{name}", "info")
        self.refresh()

    def reset_default(self):
        if not confirm(self.app, "恢复默认白名单",
                       "只保留「资源管理器」，其他程序都会被挡回。继续吗？", "恢复"):
            return
        self.store.reset_whitelist()
        self.refresh()
        self.app.toast("已恢复默认白名单", "ok")
