"""Timer page: suite naming, module timing, total clock."""
import time
import tkinter as tk
import uuid

import theme

from theme import (
    ACCENT, AMBER, BG, BORDER, BORDER_SOFT, DANGER, FONT_DISPLAY, FONT_MONO, INPUT, MINT,
    MINT_BG, MODULE_COLORS, S, SURFACE, SURFACE_2, SURFACE_3, TEXT, TEXT_DIM,
    TEXT_FAINT, fmt, font,
)
from store import PRESET_ORDER
from widgets import (
    BarsPanel, Card, ModuleRow, PillButton, RoundedEntry, ScrollFrame, Segmented,
    TextDialog, confirm, get_font, round_rect,
)


def label(parent, text="", size=11, color=None, weight="normal", bg=None,
          family=None, **kw):
    color = color or theme.C("TEXT_DIM")
    bg = bg or theme.C("SURFACE")
    f = get_font(size, weight, family) if family else get_font(size, weight)
    return tk.Label(parent, text=text, bg=bg, fg=color, font=f, **kw)


class BigTimer(tk.Canvas):
    def __init__(self, master, height=92, fill=None):
        fill = fill or theme.C("SURFACE")
        super().__init__(master, bg=fill, height=S(height), highlightthickness=0, bd=0)
        self.text = ""
        self.color = TEXT
        self.bind("<Configure>", lambda e: self._render())

    def set(self, text, color=TEXT):
        if text == self.text and color == self.color:
            return
        self.text = text
        self.color = color
        self._render()

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 40:
            return
        self.delete("all")
        size = 68
        f = get_font(size, "normal", FONT_DISPLAY)
        while size > 30 and f.measure(self.text) > w - S(8):
            size -= 2
            f = get_font(size, "normal", FONT_DISPLAY)
        self.create_text(S(2), h / 2 - S(2), text=self.text, fill=self.color, font=f, anchor="w")


class MiniBar(tk.Canvas):
    def __init__(self, master, fill=None, height=4):
        fill = fill or theme.C("SURFACE")
        super().__init__(master, bg=fill, height=S(height), highlightthickness=0, bd=0)
        self.ratio = 0.0
        self.over = False
        self.bind("<Configure>", lambda e: self._render())

    def set(self, ratio, over=False):
        if abs(ratio - self.ratio) < 0.0005 and over == self.over:
            return
        self.ratio, self.over = ratio, over
        self._render()

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4:
            return
        self.delete("all")
        round_rect(self, 0, 0, w, h, S(2), theme.C("TRACK"), outline="")
        r = max(0.0, min(1.0, self.ratio))
        if r > 0:
            round_rect(self, 0, 0, max(S(4), w * r), h, S(2),
                       AMBER if self.over else ACCENT, outline="")


class TargetTimeDialog(tk.Toplevel):
    """Quick per-module target editor reachable from the timer page."""

    def __init__(self, parent, modules, total_min, single=False):
        super().__init__(parent)
        self.result = None
        self.entries = []
        self.single = single
        self.configure(bg=BG)
        self.title("调整整体目标" if single else "调整模块目标")
        self.resizable(False, False)
        self.transient(parent)

        frame = tk.Frame(self, bg=SURFACE, padx=S(22), pady=S(18))
        frame.pack(fill="both", expand=True, padx=1, pady=1)
        tk.Label(frame, text="调整整体目标" if single else "调整模块目标", bg=SURFACE, fg=TEXT,
                 font=get_font(15, "bold"), anchor="w").pack(fill="x")
        tk.Label(frame,
                 text=("公安卷不分模块，整卷只有一个目标用时；只影响之后开始的套题。"
                       if single else
                       "每个模块的目标用时可以单独设置；只影响之后开始的套题，正在计时的这一套不变。"),
                 bg=SURFACE, fg=TEXT_DIM, font=get_font(10), anchor="w", justify="left",
                 wraplength=S(540)).pack(fill="x", pady=(S(6), S(14)))

        self.total_row = top = tk.Frame(frame, bg=SURFACE)
        tk.Label(top, text="总时长目标", bg=SURFACE, fg=TEXT_DIM,
                 font=get_font(10.5)).pack(side="left")
        self.total_entry = RoundedEntry(top, width=82, height=34, font_size=10.5,
                                        align="center", parent_bg=SURFACE, radius=8)
        self.total_entry.pack(side="left", padx=(S(8), S(4)))
        self.total_entry.set(f"{float(total_min):g}")
        tk.Label(top, text="分钟", bg=SURFACE, fg=TEXT_FAINT,
                 font=get_font(9.5)).pack(side="left")
        if not single:
            top.pack(fill="x", pady=(0, S(10)))

        head = tk.Frame(frame, bg=SURFACE)
        head.pack(fill="x", pady=(0, S(4)))
        head.grid_columnconfigure(0, weight=1)
        head.grid_columnconfigure(1, minsize=S(112))
        tk.Label(head, text="模块", bg=SURFACE, fg=TEXT_FAINT, font=get_font(9),
                 anchor="w").grid(row=0, column=0, sticky="w")
        tk.Label(head, text="目标（分钟）", bg=SURFACE, fg=TEXT_FAINT, font=get_font(9),
                 anchor="e").grid(row=0, column=1, sticky="e")

        scroll_wrap = tk.Frame(frame, bg=SURFACE, height=S(300))
        scroll_wrap.pack(fill="x")
        scroll_wrap.pack_propagate(False)
        scroll = ScrollFrame(scroll_wrap, bg=SURFACE)
        scroll.pack(fill="both", expand=True)
        for i, m in enumerate(modules):
            row = tk.Frame(scroll.inner, bg=SURFACE, height=S(42))
            row.pack(fill="x", pady=S(1))
            row.pack_propagate(False)
            row.grid_columnconfigure(0, weight=1)
            row.grid_columnconfigure(1, minsize=S(112))
            name_box = tk.Frame(row, bg=SURFACE)
            name_box.grid(row=0, column=0, sticky="w")
            dot = tk.Canvas(name_box, bg=SURFACE, width=S(14), height=S(14),
                            highlightthickness=0, bd=0)
            dot.pack(side="left", padx=(0, S(8)))
            dot.create_oval(S(2), S(2), S(12), S(12), fill=m["color"], outline="")
            tk.Label(name_box, text=m["name"], bg=SURFACE, fg=TEXT_DIM,
                     font=get_font(10.5), anchor="w").pack(side="left")
            entry = RoundedEntry(row, width=88, height=32, font_size=10.5,
                                  align="center", parent_bg=SURFACE, radius=8)
            entry.grid(row=0, column=1, sticky="e")
            entry.set(f"{m['target'] / 60:g}")
            entry.on_change = self._recalc
            self.entries.append(entry)
        # A fixed 300px well leaves a large hole under 6 rows; fit the well
        # to the actual module count, capped for long templates.
        scroll_wrap.configure(height=min(S(300), max(S(92), len(modules) * S(45) + S(2))))
        self.sum_label = tk.Label(frame, text="", bg=SURFACE, fg=TEXT_FAINT,
                                  font=get_font(9.5), anchor="w")
        self.sum_label.pack(fill="x", pady=(S(6), 0))
        self.error = tk.Label(frame, text="", bg=SURFACE, fg=DANGER, font=get_font(9.5),
                              anchor="w")
        self.error.pack(fill="x", pady=(S(2), 0))

        buttons = tk.Frame(frame, bg=SURFACE)
        buttons.pack(fill="x", pady=(S(12), 0))
        PillButton(buttons, "保存目标", self._save, "primary", height=36, font_size=11,
                   width=96, parent_bg=SURFACE).pack(side="right")
        PillButton(buttons, "取消", self._cancel, "ghost", height=36, font_size=11,
                   width=74, parent_bg=SURFACE).pack(side="right", padx=(0, S(8)))
        self.bind("<Escape>", lambda e: self._cancel())
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.total_entry.on_change = self._recalc
        self._recalc()
        self.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        w, h = max(S(600), self.winfo_reqwidth()), self.winfo_reqheight()
        self.geometry(f"{w}x{h}+{px + (pw - w) // 2}+{py + (ph - h) // 2}")
        self.grab_set()
        self.wait_window()

    def _collect(self):
        values = []
        for entry in self.entries:
            try:
                v = float(entry.get())
            except Exception:
                raise ValueError("module")
            if v < 0.5 or v > 600:
                raise ValueError("module")
            values.append(v)
        if self.single:
            return values, values[0]
        try:
            total = float(self.total_entry.get())
        except Exception:
            raise ValueError("total")
        if total < 1 or total > 600:
            raise ValueError("total")
        return values, total

    def _recalc(self, _=None):
        try:
            values, total = self._collect()
        except ValueError:
            self.sum_label.configure(text="请检查目标分钟数（0.5 - 600 分钟）")
            return
        if self.single:
            self.sum_label.configure(text=f"整卷一个目标 · {fmt(values[0] * 60)} · 不分模块")
        else:
            self.sum_label.configure(
                text=f"{len(values)} 个模块 · 合计 {fmt(sum(values) * 60)} · 套题目标 {fmt(total * 60)}"
            )

    def _save(self):
        try:
            values, total = self._collect()
        except ValueError as exc:
            self.error.configure(text="目标分钟数需在 0.5 - 600 之间。"
                                 if str(exc) in ("module", "total") else "请检查输入。")
            return
        self.result = (values, total)
        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()


class TimerPage(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=BG)
        self.app = app
        self.store = app.store
        self.modules = []
        self.module_rows = []
        self.active = 0
        self.total = 0.0
        self.total_target = 0.0
        self.running = False
        self.paused = False
        self.saved = True
        self._last = None
        self._started_at = None
        self._name_touched = False
        self._tick_job = None
        self._build()
        self.load_template(reset_name=True)
        self._tick_job = self.after(220, self._tick)

    # ------------------------------------------------------------------ layout
    def _build(self):
        self.grid_columnconfigure(0, weight=63, uniform="cols")
        self.grid_columnconfigure(1, weight=37, uniform="cols")
        self.grid_rowconfigure(0, weight=1)

        content = tk.Frame(self, bg=BG)
        content.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=S(22), pady=S(18))
        content.grid_columnconfigure(0, weight=63, uniform="cols")
        content.grid_columnconfigure(1, weight=37, uniform="cols")
        content.grid_rowconfigure(0, weight=1)

        left = tk.Frame(content, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, S(8)))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(2, weight=1)

        # ---------------- name card
        name_card = Card(left, pad=16)
        name_card.configure(height=S(108))
        name_card.grid(row=0, column=0, sticky="ew")
        body = name_card.body
        top = tk.Frame(body, bg=SURFACE)
        top.pack(fill="x")
        label(top, "套题名称", 10.5, TEXT_DIM).pack(side="left")
        label(top, "命名后开始计时，结束自动存为一条记录", 9, TEXT_FAINT).pack(side="right")
        row = tk.Frame(body, bg=SURFACE)
        row.pack(fill="x", pady=(S(7), 0))
        self.name_entry = RoundedEntry(
            row, height=44, font_size=13,
            placeholder="例如：第 3 套 · 2024 国考行政执法",
            on_change=self._name_typed, select_all=True,
        )
        self.name_entry.pack(side="left", fill="x", expand=True, padx=(0, S(10)))
        self.preset_seg = Segmented(row, PRESET_ORDER, command=self._preset_changed,
                                    index=0, height=44, padx=16, font_size=12)
        self.preset_seg.pack(side="right")

        # ---------------- module card
        self.mod_card = Card(left, pad=14)
        self.mod_card.grid(row=2, column=0, sticky="nsew")
        mbody = self.mod_card.body
        head = tk.Frame(mbody, bg=SURFACE)
        head.pack(fill="x", padx=S(4))
        self.mod_head_label = label(head, "模块分段", 13, TEXT, "bold")
        self.mod_head_label.pack(side="left")
        self.seg_hint = label(head, "", 9.5, TEXT_FAINT)
        self.seg_hint.pack(side="right")
        self.modules_scroll = ScrollFrame(mbody, bg=SURFACE)
        self.modules_scroll.pack(fill="both", expand=True, pady=(S(8), 0))
        mod_foot = tk.Frame(mbody, bg=SURFACE)
        mod_foot.pack(fill="x", pady=(S(6), 0), padx=S(4))
        self.mod_foot_hint = label(mod_foot, "开始前点模块行选起始段；计时中可随时切换，也可点「下一模块」", 9, TEXT_FAINT)
        self.mod_foot_hint.pack(side="left")
        self.btn_targets = PillButton(mod_foot, "调整目标", self.edit_targets, "ghost",
                                      height=28, width=76, font_size=9.5,
                                      parent_bg=SURFACE)
        self.btn_targets.pack(side="right")

        # ---------------- action bar
        self.action_card = Card(left, pad=12)
        self.action_card.configure(height=S(76))
        self.action_card.grid(row=4, column=0, sticky="ew", pady=(S(12), 0))
        self.action_bar = bar = self.action_card.body
        self.action_row = row = tk.Frame(bar, bg=SURFACE)
        row.pack(fill="x")
        self.btn_start = PillButton(row, "开始计时", self.toggle_start, "primary",
                                    height=46, width=120, font_size=13)
        self.btn_start.pack(side="left")
        self.btn_next = PillButton(row, "下一模块  →", self.next_module, "soft",
                                   height=46, width=116, font_size=12)
        self.btn_next.pack(side="left", padx=(S(10), 0))
        self.btn_finish = PillButton(row, "结束并保存", self.finish, "mint",
                                     height=46, width=118, font_size=12)
        self.btn_finish.pack(side="right")
        self.btn_reset = PillButton(row, "重置", self.reset_clicked, "plain",
                                    height=46, width=74, font_size=12)
        self.btn_reset.pack(side="right", padx=(0, S(10)))

        # ---------------- right column
        right = tk.Frame(content, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(S(8), 0))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        self.total_card = total_card = Card(right, pad=18)
        total_card.configure(height=S(262))
        total_card.grid(row=0, column=0, sticky="ew")
        tbody = total_card.body
        head = tk.Frame(tbody, bg=SURFACE)
        head.pack(fill="x")
        head_left = tk.Frame(head, bg=SURFACE)
        head_left.pack(side="left")
        label(head_left, "总用时", 13, TEXT, "bold").pack(side="left")
        self.focus_chip = tk.Label(head_left, text="", bg=SURFACE_2, fg=TEXT_FAINT,
                                   font=get_font(9), padx=S(8), pady=S(2))
        self.total_target_label = label(head, "", 9.5, TEXT_FAINT)
        self.total_target_label.pack(side="right")
        self.big = BigTimer(tbody, height=94)
        self.big.pack(fill="x", pady=(S(4), 0))
        self.remain_label = label(tbody, "剩余 2:00:00", 10.5, TEXT_DIM)
        self.remain_label.pack(fill="x", pady=(S(2), S(6)))
        self.total_bar = MiniBar(tbody)
        self.total_bar.pack(fill="x")
        status = tk.Frame(tbody, bg=SURFACE)
        status.pack(fill="x", pady=(S(10), 0))
        self.active_dot = tk.Canvas(status, bg=SURFACE, width=S(10), height=S(10),
                                    highlightthickness=0, bd=0)
        self.active_dot.pack(side="left", padx=(0, S(6)))
        self.active_name = label(status, "未开始", 10, TEXT_DIM)
        self.active_name.pack(side="left")
        self.active_detail = label(status, "", 9.5, TEXT_FAINT, family=FONT_MONO)
        self.active_detail.pack(side="right")

        dist_card = Card(right, pad=16)
        dist_card.grid(row=1, column=0, sticky="nsew", pady=(S(12), 0))
        dbody = dist_card.body
        dhead = tk.Frame(dbody, bg=SURFACE)
        dhead.pack(fill="x")
        self.dist_head_label = label(dhead, "本套分段", 13, TEXT, "bold")
        self.dist_head_label.pack(side="left")
        self.dist_hint = label(dhead, "", 9.5, TEXT_FAINT)
        self.dist_hint.pack(side="right")
        self.bars = BarsPanel(dbody)
        self.bars.pack(fill="both", expand=True, pady=(S(8), 0))
        self.single_dist_note = tk.Frame(dbody, bg=SURFACE)
        label(self.single_dist_note, "整卷计分", 10, TEXT_DIM, "bold", anchor="w").pack(fill="x")
        for tip in ["结束后在「记录」页点「编辑数据」，给整卷录一个总分。",
                    "趋势图切到「得分」，就能看每套总分的折线变化。",
                    "「调整目标」可随时改整卷目标时长，只影响之后的套题。"]:
            row = tk.Frame(self.single_dist_note, bg=SURFACE)
            row.pack(fill="x", pady=S(3))
            label(row, "·", 9.5, TEXT_FAINT).pack(side="left")
            tk.Label(row, text=tip, bg=SURFACE, fg=TEXT_FAINT, font=get_font(9.5),
                     anchor="w", justify="left", wraplength=S(320)).pack(side="left", fill="x",
                                                                        padx=(S(6), 0))

        tips_card = Card(right, pad=14)
        tips_card.configure(height=S(96))
        tips_card.grid(row=2, column=0, sticky="ew", pady=(S(12), 0))
        tbody2 = tips_card.body
        label(tbody2, "快捷键", 10, TEXT_DIM, "bold").pack(fill="x")
        grid = tk.Frame(tbody2, bg=SURFACE)
        grid.pack(fill="x", pady=(S(6), 0))
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)
        hints = [("空格", "开始 / 暂停"), ("N", "顺序进入下一模块"),
                 ("Ctrl+回车", "结束并保存")]
        self.hint_cells = []
        for i, (k, desc) in enumerate(hints):
            cell = tk.Frame(grid, bg=SURFACE)
            cell.grid(row=i // 2, column=i % 2, sticky="w", pady=S(1))
            label(cell, k, 9.5, theme.C("KEY_HINT"), "bold", family=FONT_MONO).pack(side="left")
            label(cell, "  " + desc, 9.5, TEXT_FAINT).pack(side="left")
            self.hint_cells.append(cell)

    # ------------------------------------------------------------------ data
    def load_template(self, reset_name=False):
        st = self.store.state
        preset = st.get("preset", "行测")
        idx = PRESET_ORDER.index(preset) if preset in PRESET_ORDER else 0
        self.preset_seg.set_index(idx)
        self.modules = []
        for i, m in enumerate(st["modules"]):
            self.modules.append({
                "name": m["name"],
                "target": float(m["target_min"]) * 60,
                "color": MODULE_COLORS[i % len(MODULE_COLORS)],
                "seconds": 0.0,
            })
        self.total_target = float(st["total_target_min"]) * 60
        self.active = 0
        self._rebuild_rows()
        self._apply_mode_ui()
        if reset_name or not self._name_touched:
            self.name_entry.set(self.store.next_suite_name(preset))
            self._name_touched = False
        self._refresh(force=True)

    def _apply_mode_ui(self):
        """Single-module templates (公安) run as one whole-paper clock."""
        single = len(self.modules) == 1
        self.mod_head_label.configure(text="整体计时" if single else "模块分段")
        self.dist_head_label.configure(text="整体用时" if single else "本套分段")
        self.mod_foot_hint.configure(
            text="整套一次计时，不需要切换模块" if single else "点科目行可随时切换；点「下一模块」按顺序推进")
        self.seg_hint.configure(
            text=(f"不分模块 · 目标 {fmt(self.total_target)}" if single
                  else f"按顺序计时 · {len(self.modules)} 段 · 目标 {fmt(self.total_target)}"))
        self.dist_hint.configure(text=f"目标 {fmt(self.total_target)}")
        if getattr(self, "_single_mode", None) == single:
            return
        self._single_mode = single
        for btn in (self.btn_start, self.btn_next, self.btn_finish, self.btn_reset):
            btn.pack_forget()
        self.btn_start.pack(side="left")
        if not single:
            self.btn_next.pack(side="left", padx=(S(10), 0))
        self.btn_finish.pack(side="right")
        self.btn_reset.pack(side="right", padx=(0, S(10)))
        if single:
            self.hint_cells[1].grid_remove()
            self.bars.pack_forget()
            self.single_dist_note.pack(fill="both", expand=True, pady=(S(10), 0))
        else:
            self.hint_cells[1].grid(row=0, column=1, sticky="w", pady=S(1))
            self.single_dist_note.pack_forget()
            self.bars.pack(fill="both", expand=True, pady=(S(8), 0))

    def _rebuild_rows(self):
        for row in self.module_rows:
            row.destroy()
        self.module_rows = []
        if getattr(self, "single_info", None):
            try:
                self.single_info.destroy()
            except tk.TclError:
                pass
            self.single_info = None
        self.single_cells = []
        single = len(self.modules) == 1
        for i, m in enumerate(self.modules):
            row = ModuleRow(self.modules_scroll.inner, m["name"], m["color"], m["target"],
                            interactive=not single, show_grip=False,
                            on_click=(None if single else (lambda i=i: self.switch_module(i))),
                            height=96 if single else 68)
            row.pack(fill="x", pady=S(3), padx=S(1))
            self.module_rows.append(row)
        if single:
            self.single_info = self._build_single_info()
            self.single_info.pack(fill="x", pady=(S(12), S(2)), padx=S(1))
        self.bars.set_items([
            {"name": m["name"], "color": m["color"], "seconds": m["seconds"], "active": i == self.active}
            for i, m in enumerate(self.modules)
        ])
        self.total_target_label.configure(text=f"目标 {fmt(self.total_target)}")

    def _build_single_info(self):
        """Three live read-outs under the single 公安 module row."""
        box = tk.Frame(self.modules_scroll.inner, bg=SURFACE)
        grid = tk.Frame(box, bg=SURFACE)
        grid.pack(fill="x")
        for i in range(3):
            grid.grid_columnconfigure(i, weight=1, uniform="single")
        for i, cap in enumerate(["目标用时", "已完成", "剩余"]):
            cell = tk.Frame(grid, bg=SURFACE_2, padx=S(14), pady=S(10),
                            highlightbackground=BORDER_SOFT, highlightthickness=1)
            cell.grid(row=0, column=i, sticky="ew",
                      padx=(0, S(8)) if i < 2 else (0, 0))
            label(cell, cap, 8.8, TEXT_FAINT, bg=SURFACE_2, anchor="w").pack(fill="x")
            val = tk.Label(cell, text="—", bg=SURFACE_2, fg=TEXT,
                           font=get_font(14, "bold", FONT_MONO), anchor="w")
            val.pack(fill="x", pady=(S(2), 0))
            self.single_cells.append(val)
        label(box, "公安卷不分模块：点「开始计时」后整卷连续累计，中途不需要切段；"
                   "结束后在记录页给整卷录一个总分。",
              9.3, TEXT_FAINT, anchor="w", justify="left",
              wraplength=S(820)).pack(fill="x", padx=S(4), pady=(S(12), 0))
        return box

    def _name_typed(self, _):
        if self.name_entry.get().strip() != self.store.next_suite_name(self.store.state.get("preset", "行测")):
            self._name_touched = True

    # ------------------------------------------------------------------ timer
    def _accumulate(self):
        if self.running and self._last is not None:
            now = time.perf_counter()
            delta = now - self._last
            if delta > 0 and self.modules:
                self.total += delta
                self.modules[self.active]["seconds"] += delta
            self._last = now

    def start(self):
        if self.total > 0 and not self.saved:
            if not confirm(self.app, "重新开始", "当前计时还没有保存，确定要清空重新开始吗？", "清空重开", danger=True):
                return
        if not self.modules:
            self.app.toast("请先在「模块设置」里添加模块", "warn")
            return
        # Start from the module selected before the clock starts.  A new set
        # still resets all elapsed time, so the chosen module is only a start
        # point, not a continuation of previous data.
        start_index = self.active
        self._reset_state(keep_name=True, silent=True, start_index=start_index)
        self.running = True
        self.paused = False
        self.saved = False
        self._started_at = time.time()
        self._last = time.perf_counter()
        self._refresh(force=True)
        try:
            self.app.focus_guard.start(reset=True)
        except Exception:
            pass
        self.app.refresh_focus_views()

    def pause(self):
        self._accumulate()
        self.running = False
        self.paused = True
        try:
            self.app.focus_guard.stop()
        except Exception:
            pass
        self._refresh(force=True)
        self.app.refresh_focus_views()

    def resume(self):
        if not self.modules:
            return
        self._last = time.perf_counter()
        self.running = True
        self.paused = False
        try:
            self.app.focus_guard.start()
        except Exception:
            pass
        self._refresh(force=True)
        self.app.refresh_focus_views()

    def toggle_start(self):
        if self.running:
            self.pause()
        elif self.paused:
            self.resume()
        else:
            self.start()

    def switch_module(self, idx, quiet=False):
        if idx < 0 or idx >= len(self.modules) or idx == self.active:
            return
        # Before the clock starts any subject row can choose the starting
        # module.  Once running, the same click still jumps to any module.
        if not self.running and not self.paused:
            self.active = idx
            self._refresh(force=True)
            if not quiet:
                self.app.toast(f"起始模块设为「{self.modules[idx]['name']}」", "info")
            return
        self._accumulate()
        self.active = idx
        if self.running:
            self._last = time.perf_counter()
        self._refresh(force=True)
        if not quiet:
            self.app.toast(f"切换到「{self.modules[idx]['name']}」", "info")

    def next_module(self):
        if self.total <= 0 and not (self.running or self.paused):
            self.app.toast("先点「开始计时」，再切换模块", "warn")
            return
        if self.active + 1 >= len(self.modules):
            self.app.toast("已经是最后一个模块了", "warn")
            return
        self.switch_module(self.active + 1, quiet=True)

    def reset_clicked(self):
        if self.total > 0 and not self.saved:
            if not confirm(self.app, "重置计时", "当前计时还未保存，确定要清空吗？", "清空", danger=True):
                return
        self._stop()
        self._reset_state(keep_name=False)
        self._refresh(force=True)
        self.app.toast("已重置", "info")

    def _stop(self):
        self._accumulate()
        self.running = False
        self.paused = False
        self._last = None
        try:
            self.app.focus_guard.stop()
        except Exception:
            pass

    def _reset_state(self, keep_name=True, silent=False, start_index=0):
        self.running = False
        self.paused = False
        self._last = None
        try:
            self.app.focus_guard.stop()
        except Exception:
            pass
        self.total = 0.0
        self.active = start_index if 0 <= start_index < len(self.modules) else 0
        for m in self.modules:
            m["seconds"] = 0.0
            m.pop("_warned_over", None)
            m.pop("_warned_80", None)
        self.saved = True
        self._started_at = None
        if not keep_name:
            self.name_entry.set(self.store.next_suite_name(self.store.state.get("preset", "行测")))
            self._name_touched = False

    def finish(self):
        if self.total < 3:
            self.app.toast("还没有有效计时，先开始做题吧", "warn")
            self._refresh(force=True)
            return
        self._stop()
        name = self.name_entry.get().strip()
        preset = self.store.state.get("preset", "行测")
        if not name:
            name = self.store.next_suite_name(preset)
        when = self._started_at or time.time()
        run = {
            "id": uuid.uuid4().hex,
            "name": name,
            "preset": preset,
            "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(when)),
            "created": when,
            "total": round(self.total, 1),
            "modules": [
                {"name": m["name"], "seconds": round(m["seconds"], 1), "target": round(m["target"], 1)}
                for m in self.modules
            ],
        }
        self.store.add_run(run)
        saved_name = run["name"]
        self._reset_state(keep_name=False)
        self._refresh(force=True)
        self.app.records_page.refresh(select_id=run["id"])
        self.app.show_page("records", remember=True)
        self.app.toast(f"已保存「{saved_name}」· 可在记录页补分数", "ok")

    # ------------------------------------------------------------------ preset
    def _preset_changed(self, idx):
        target = PRESET_ORDER[idx] if 0 <= idx < len(PRESET_ORDER) else PRESET_ORDER[0]
        current = self.store.state.get("preset", "行测")
        if target == current:
            return
        if self.total > 0 and not self.saved:
            if not confirm(self.app, "切换试卷模板", "切换模板会清空当前未保存的计时，确定吗？", "切换", danger=True):
                self.preset_seg.set_index(PRESET_ORDER.index(current) if current in PRESET_ORDER else 0)
                return
        self._stop()
        self._reset_state(keep_name=False, silent=True)
        self.store.apply_preset(target)
        self.load_template(reset_name=True)
        self.app.settings_page.sync_from_store()
        self._refresh(force=True)

    def on_template_changed(self):
        if self.total <= 0:
            self.load_template(reset_name=True)

    def edit_targets(self):
        if self.total > 0:
            self.app.toast("当前这套还在计时，请先结束或重置后再改目标", "warn")
            return
        dialog = TargetTimeDialog(self.app, self.modules, self.total_target / 60,
                                  single=len(self.modules) == 1)
        if not dialog.result:
            return
        values, total = dialog.result
        mods = [{"name": m["name"], "target_min": round(v, 1)}
                for m, v in zip(self.modules, values)]
        self.store.set_modules(mods, preset=self.store.state.get("preset", "行测"),
                               total_min=round(total, 1))
        self.load_template(reset_name=False)
        self.app.settings_page.sync_from_store()
        self.app.toast("整体目标已更新，下一套生效" if len(mods) == 1 else "模块目标已更新，下一套生效",
                       "ok")

    # ------------------------------------------------------------------ ui loop
    def _tick(self):
        if not self.winfo_exists():
            return
        if self.running:
            self._accumulate()
            self._refresh()
        self._tick_job = self.after(220, self._tick)

    def _refresh(self, force=False):
        if not self.modules:
            return
        self.big.set(fmt(self.total), AMBER if self.total > self.total_target else TEXT)
        if self.total > self.total_target:
            self.remain_label.configure(text=f"已超时 {fmt(self.total - self.total_target)}",
                                        fg=AMBER)
        else:
            self.remain_label.configure(text=f"剩余 {fmt(self.total_target - self.total)} · 已完成 "
                                             f"{int(min(1.0, self.total / max(1, self.total_target)) * 100)}%",
                                        fg=TEXT_DIM)
        self.total_bar.set(self.total / max(1, self.total_target), self.total > self.total_target)

        m = self.modules[self.active]
        single = len(self.modules) == 1
        if self.running:
            status = "进行中"
        elif self.paused:
            status = "已暂停"
        elif self.total > 0:
            status = "已停止"
        else:
            status = "未开始"
        if self.total <= 0:
            self.active_name.configure(
                text="未开始 · 整卷计时" if single else f"未开始 · 从「{m['name']}」开始", fg=TEXT_FAINT)
            self.active_detail.configure(text=f"目标 {fmt(m['target'])}")
        else:
            self.active_name.configure(text=m["name"], fg=m["color"])
            diff = m["target"] - m["seconds"]
            detail = f"{fmt(m['seconds'])} / {fmt(m['target'])}"
            if diff < 0:
                detail += f"  ·  滞后 {fmt(-diff)}"
                self.active_detail.configure(text=detail, fg=AMBER)
                if not m.get("_warned_over"):
                    m["_warned_over"] = True
                    try:
                        import winsound
                        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                    except Exception:
                        pass
            elif m["seconds"] >= m["target"] * 0.8:
                detail += f"  ·  剩余 {fmt(diff)}（预警）"
                self.active_detail.configure(text=detail, fg=AMBER)
                if not m.get("_warned_80"):
                    m["_warned_80"] = True
            else:
                detail += f"  ·  领先预算 {fmt(diff)}"
                self.active_detail.configure(text=detail, fg=TEXT_FAINT)
        self.active_dot.delete("all")
        dot_color = m["color"] if self.total > 0 else theme.C("DOT_MUTED")
        self.active_dot.create_oval(0, 0, S(10), S(10), fill=dot_color, outline="")
        if self.total <= 0:
            self.seg_hint.configure(
                text=(f"未开始 · 整卷一次计时 · 目标 {fmt(self.total_target)}" if single
                      else f"未开始 · 从「{m['name']}」开始 · 目标 {fmt(self.total_target)}"))
        else:
            self.seg_hint.configure(
                text=(f"{status} · 整体计时 · 目标 {fmt(self.total_target)}" if single
                      else f"{status} · 点科目可切换 · {len(self.modules)} 段 · 目标 {fmt(self.total_target)}"))

        for i, row in enumerate(self.module_rows):
            row.update_data(self.modules[i]["seconds"], i == self.active)
        if self.single_cells:
            used = self.total
            left = self.total_target - used
            pct = int(min(1.0, used / max(1, self.total_target)) * 100)
            self.single_cells[0].configure(text=fmt(self.total_target), fg=TEXT)
            self.single_cells[1].configure(text=f"{pct}%", fg=TEXT)
            self.single_cells[2].configure(text=("超 " + fmt(-left)) if left < 0 else fmt(left),
                                           fg=AMBER if left < 0 else TEXT)
        self.bars.set_items([
            {"name": mm["name"], "color": mm["color"], "seconds": mm["seconds"], "active": i == self.active}
            for i, mm in enumerate(self.modules)
        ])

        if self.running:
            start_text = "暂停计时"
        elif self.paused:
            start_text = "继续计时"
        else:
            start_text = "开始计时"
        self.btn_start.set_text(start_text)
        self.btn_next.set_enabled(self.total > 0 and self.active < len(self.modules) - 1)
        self.btn_finish.set_enabled(self.total > 3)
        self.btn_reset.set_enabled(self.total > 0)
        preset = self.store.state.get("preset", "行测")
        title = f"{fmt(self.total)} · {preset}"
        self.app.set_title(title if self.total > 0 else "")
        self._refresh_focus_note()

    def _refresh_focus_note(self):
        chip = getattr(self, "focus_chip", None)
        if chip is None:
            return
        focus = self.store.focus()
        guard = getattr(self.app, "focus_guard", None)
        blocked = guard.blocked if guard else 0
        if not focus.get("enabled"):
            chip.pack_forget()
            return
        if self.running:
            chip.configure(text=f"学霸模式 锁定中 · 挡回 {blocked} 次",
                           bg=MINT_BG, fg=MINT)
        elif self.paused:
            chip.configure(text=f"学霸模式 已暂停 · 挡回 {blocked} 次",
                           bg=SURFACE_2, fg=TEXT_DIM)
        else:
            chip.configure(text="学霸模式 已开启 · 开始后锁定",
                           bg=SURFACE_2, fg=TEXT_DIM)
        if not chip.winfo_manager():
            chip.pack(side="left", padx=(S(10), 0))

    # ------------------------------------------------------------------ keyboard
    def key_toggle(self):
        focus = self.app.focus_get()
        if isinstance(focus, tk.Entry):
            return
        self.toggle_start()

    def key_next(self):
        focus = self.app.focus_get()
        if isinstance(focus, tk.Entry):
            return
        self.next_module()

    def is_active_run(self):
        return self.total > 0 and not self.saved
