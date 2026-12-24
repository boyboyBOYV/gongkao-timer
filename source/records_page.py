"""Records page: history list, trend line chart and per-set breakdown."""
import tkinter as tk
from tkinter import filedialog

import theme

from store import PRESET_ORDER, PRESETS, fmt_score, score_total
from theme import (
    ACCENT, AMBER, BG, BORDER, BORDER_SOFT, DANGER, FONT_MONO, MINT, MODULE_COLORS,
    S, SURFACE, SURFACE_2, SURFACE_3, TEXT, TEXT_DIM, TEXT_FAINT, clip_text, fmt, font,
)
from widgets import (
    BarsPanel, Card, Chip, FlowFrame, LineChart, PillButton, RoundedEntry,
    ScrollFrame, Segmented, ask_text, confirm, get_font, round_rect,
)


def parse_duration(text):
    """Accept ``12`` (minutes), ``8:30`` or ``1:02:03`` and return seconds."""
    raw = str(text or "").strip().replace("：", ":")
    if not raw:
        raise ValueError("empty")
    if ":" not in raw:
        return max(0.0, float(raw) * 60.0)
    parts = [float(p) for p in raw.split(":")]
    if len(parts) == 2:
        minutes, seconds = parts
        return max(0.0, minutes * 60 + seconds)
    if len(parts) == 3:
        hours, minutes, seconds = parts
        return max(0.0, hours * 3600 + minutes * 60 + seconds)
    raise ValueError("format")


def label(parent, text="", size=11, color=None, weight="normal", bg=None, **kw):
    color = color or theme.C("TEXT_DIM")
    bg = bg or theme.C("SURFACE")
    return tk.Label(parent, text=text, bg=bg, fg=color, font=get_font(size, weight), **kw)


class RunRow(tk.Canvas):
    def __init__(self, master, run, delta, selected, on_click, parent_bg=None, height=78):
        parent_bg = parent_bg or theme.C("SURFACE")
        super().__init__(master, bg=parent_bg, height=S(height), highlightthickness=0, bd=0)
        self.run = run
        self.delta = delta
        self.selected = selected
        self.on_click = on_click
        self.hover = False
        self.bind("<Configure>", lambda e: self._render())
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self.bind("<Button-1>", lambda e: self.on_click(run["id"]))

    def _enter(self, _):
        self.hover = True
        self.configure(cursor="hand2")
        self._render()

    def _leave(self, _):
        self.hover = False
        self.configure(cursor="")
        self._render()

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10:
            return
        self.delete("all")
        if self.selected:
            round_rect(self, 1, 1, w - 1, h - 1, S(10), theme.C("ROW_ACTIVE_BG"),
                       outline=theme.C("ROW_ACTIVE_BORDER"), width=1)
            round_rect(self, 1, S(6), S(4), h - S(6), S(2), theme.C("ACCENT"), outline="")
        elif self.hover:
            round_rect(self, 1, 1, w - 1, h - 1, S(10), theme.C("ROW_HOVER_BG"))
        name_f = get_font(11.5, "bold" if self.selected else "normal")
        title = clip_text(name_f, self.run["name"], w - S(18))
        self.create_text(S(14), S(20), text=title,
                         fill=TEXT if self.selected else theme.C("ROW_INACTIVE_TEXT"),
                         font=name_f, anchor="w")
        meta = f"{self.run['date']} · {self.run['preset'] or '自定义'}"
        score = score_total(self.run)
        if score is not None:
            meta += f" · 总分 {fmt_score(score)}"
        self.create_text(S(14), S(42), text=meta, fill=TEXT_FAINT, font=get_font(9), anchor="w")
        self.create_text(w - S(14), S(22), text=fmt(self.run["total"]), fill=TEXT,
                         font=get_font(13, "bold", FONT_MONO), anchor="e")
        if self.delta is None:
            self.create_text(w - S(14), S(46), text="首套", fill=TEXT_FAINT,
                             font=get_font(9), anchor="e")
        else:
            faster = self.delta <= 0
            self.create_text(w - S(14), S(46),
                             text=("↓ " if faster else "↑ ") + fmt(abs(self.delta)),
                             fill=MINT if faster else AMBER, font=get_font(9.5, "bold", FONT_MONO),
                             anchor="e")
        if not self.selected:
            self.create_line(S(12), h - S(1), w - S(12), h - S(1), fill=theme.C("BORDER_SOFT"))


class EditRunDialog(tk.Toplevel):
    """Edit the real elapsed time and score of every module in one saved run."""

    def __init__(self, parent, run):
        super().__init__(parent)
        self.result = None
        self.run = run
        self.entries = []
        self.configure(bg=BG)
        self.title("编辑本套数据")
        self.resizable(False, False)
        self.transient(parent)

        frame = tk.Frame(self, bg=SURFACE, padx=S(22), pady=S(18))
        frame.pack(fill="both", expand=True, padx=1, pady=1)
        tk.Label(frame, text="编辑本套数据", bg=SURFACE, fg=TEXT,
                 font=get_font(15, "bold"), anchor="w").pack(fill="x")
        tk.Label(frame, text="可以修正每个模块的实际用时，并补上得分；保存后总用时和趋势图会一起更新。",
                 bg=SURFACE, fg=TEXT_DIM, font=get_font(10), anchor="w",
                 justify="left", wraplength=S(620)).pack(fill="x", pady=(S(6), S(14)))

        head = tk.Frame(frame, bg=SURFACE)
        head.pack(fill="x", pady=(0, S(4)))
        head.grid_columnconfigure(0, weight=1)
        head.grid_columnconfigure(1, minsize=S(124))
        head.grid_columnconfigure(2, minsize=S(90))
        tk.Label(head, text="模块", bg=SURFACE, fg=TEXT_FAINT, font=get_font(9),
                 anchor="w").grid(row=0, column=0, sticky="w")
        tk.Label(head, text="用时（分:秒）", bg=SURFACE, fg=TEXT_FAINT, font=get_font(9),
                 anchor="e").grid(row=0, column=1, sticky="e")
        tk.Label(head, text="得分", bg=SURFACE, fg=TEXT_FAINT, font=get_font(9),
                 anchor="e").grid(row=0, column=2, sticky="e")

        scroll_wrap = tk.Frame(frame, bg=SURFACE, height=S(322))
        scroll_wrap.pack(fill="x")
        scroll_wrap.pack_propagate(False)
        scroll = ScrollFrame(scroll_wrap, bg=SURFACE)
        scroll.pack(fill="both", expand=True)
        for i, m in enumerate(run["modules"]):
            row = tk.Frame(scroll.inner, bg=SURFACE, height=S(44))
            row.pack(fill="x", pady=S(1))
            row.pack_propagate(False)
            row.grid_columnconfigure(0, weight=1)
            row.grid_columnconfigure(1, minsize=S(124))
            row.grid_columnconfigure(2, minsize=S(90))
            name_box = tk.Frame(row, bg=SURFACE)
            name_box.grid(row=0, column=0, sticky="w")
            color = MODULE_COLORS[i % len(MODULE_COLORS)]
            dot = tk.Canvas(name_box, bg=SURFACE, width=S(14), height=S(14),
                            highlightthickness=0, bd=0)
            dot.pack(side="left", padx=(0, S(8)))
            dot.create_oval(S(2), S(2), S(12), S(12), fill=color, outline="")
            tk.Label(name_box, text=m["name"], bg=SURFACE, fg=TEXT_DIM,
                     font=get_font(10.5), anchor="w").pack(side="left")
            time_entry = RoundedEntry(row, width=104, height=32, font_size=10.5,
                                      align="center", parent_bg=SURFACE, radius=8,
                                      placeholder="08:30")
            time_entry.grid(row=0, column=1, sticky="e")
            time_entry.set(fmt(m.get("seconds", 0)))
            score_entry = RoundedEntry(row, width=68, height=32, font_size=10.5,
                                       align="center", parent_bg=SURFACE, radius=8,
                                       placeholder="—")
            score_entry.grid(row=0, column=2, sticky="e")
            if m.get("score") is not None:
                score_entry.set(fmt_score(m["score"]))
            time_entry.on_change = self._recalc
            score_entry.on_change = self._recalc
            self.entries.append((time_entry, score_entry))

        scroll_wrap.configure(height=min(S(322), max(S(92), len(run["modules"]) * S(45) + S(2))))
        total_row = tk.Frame(frame, bg=SURFACE_2, padx=S(12), pady=S(8))
        total_row.pack(fill="x", pady=(S(10), 0))
        self.total_time = tk.Label(total_row, text="", bg=SURFACE_2, fg=TEXT,
                                   font=get_font(10.5, "bold", FONT_MONO), anchor="w")
        self.total_time.pack(side="left")
        self.total_score = tk.Label(total_row, text="", bg=SURFACE_2, fg=TEXT,
                                    font=get_font(10.5, "bold", FONT_MONO), anchor="e")
        self.total_score.pack(side="right")
        self.hint = tk.Label(frame, text="用时支持 08:30、1:02:03，也可以只填分钟数；得分可留空。",
                             bg=SURFACE, fg=TEXT_FAINT, font=get_font(9), anchor="w")
        self.hint.pack(fill="x", pady=(S(6), 0))
        self.error = tk.Label(frame, text="", bg=SURFACE, fg=DANGER, font=get_font(9.5),
                              anchor="w")
        self.error.pack(fill="x", pady=(S(2), 0))

        buttons = tk.Frame(frame, bg=SURFACE)
        buttons.pack(fill="x", pady=(S(12), 0))
        PillButton(buttons, "保存修改", self._save, "primary", height=36, font_size=11,
                   width=96, parent_bg=SURFACE).pack(side="right")
        PillButton(buttons, "取消", self._cancel, "ghost", height=36, font_size=11,
                   width=74, parent_bg=SURFACE).pack(side="right", padx=(0, S(8)))

        self.bind("<Escape>", lambda e: self._cancel())
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self._recalc()
        self.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        w, h = max(S(690), self.winfo_reqwidth()), self.winfo_reqheight()
        self.geometry(f"{w}x{h}+{px + (pw - w) // 2}+{py + (ph - h) // 2}")
        self.grab_set()
        self.wait_window()

    def _parsed(self):
        rows = []
        for time_entry, score_entry in self.entries:
            try:
                seconds = parse_duration(time_entry.get())
            except Exception:
                raise ValueError("time")
            if seconds > 24 * 3600:
                raise ValueError("time")
            raw_score = score_entry.get().strip()
            if raw_score:
                try:
                    score = float(raw_score)
                except Exception:
                    raise ValueError("score")
                if score < 0 or score > 2000:
                    raise ValueError("score")
            else:
                score = None
            rows.append({"seconds": seconds, "score": score})
        return rows

    def _recalc(self, _=None):
        try:
            rows = self._parsed()
        except ValueError:
            self.total_time.configure(text="总用时 —")
            self.total_score.configure(text="总分 —")
            return
        total = sum(r["seconds"] for r in rows)
        scores = [r["score"] for r in rows if r["score"] is not None]
        self.total_time.configure(text=f"总用时 {fmt(total)}")
        self.total_score.configure(
            text=f"总分 {fmt_score(sum(scores))}" if scores else "总分 —"
        )

    def _save(self):
        try:
            rows = self._parsed()
        except ValueError as exc:
            if str(exc) == "score":
                self.error.configure(text="得分请填 0 - 2000 之间的数字，或留空。")
            else:
                self.error.configure(text="用时格式不对，请用 08:30 或 1:02:03。")
            return
        self.result = rows
        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()


class DetailPanel(tk.Canvas):
    def __init__(self, master, fill=None):
        fill = fill or theme.C("SURFACE")
        super().__init__(master, bg=fill, highlightthickness=0, bd=0)
        self.run = None
        self.avg = {}
        self.bind("<Configure>", lambda e: self._render())

    def set_run(self, run, avg):
        self.run = run
        self.avg = avg or {}
        self._render()

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 40:
            return
        self.delete("all")
        if not self.run:
            self.create_text(w / 2, h / 2, text="选择左侧一条记录，查看每个模块的用时",
                             fill=TEXT_FAINT, font=get_font(10.5))
            return
        rows = self.run["modules"]
        if not rows:
            self.create_text(w / 2, h / 2, text="这条记录没有保存模块明细", fill=TEXT_FAINT,
                             font=get_font(10.5))
            return
        header_y = S(9)
        cols = {
            "name": S(4),
            "bar": int(w * 0.285),
            "pct": int(w * 0.515),
            "time": int(w * 0.665),
            "score": int(w * 0.785),
            "target": int(w * 0.885),
            "delta": w - S(4),
        }
        fh = get_font(9)
        self.create_text(cols["name"], header_y, text="模块", fill=TEXT_FAINT, font=fh, anchor="w")
        self.create_text(cols["bar"], header_y, text="占本套用时", fill=TEXT_FAINT, font=fh, anchor="w")
        self.create_text(cols["time"], header_y, text="用时", fill=TEXT_FAINT, font=fh, anchor="e")
        self.create_text(cols["score"], header_y, text="得分", fill=TEXT_FAINT, font=fh, anchor="e")
        self.create_text(cols["target"], header_y, text="目标", fill=TEXT_FAINT, font=fh, anchor="e")
        self.create_text(cols["delta"], header_y, text="较平均", fill=TEXT_FAINT, font=fh, anchor="e")
        self.create_line(S(2), S(22), w - S(2), S(22), fill=BORDER_SOFT)

        top = S(30)
        scored = [m for m in rows if m.get("score") is not None]
        footer_h = S(28) if scored else 0
        avail = h - top - footer_h - S(2)
        n = len(rows)
        row_h = min(S(30), max(S(22), avail / n))
        total = max(1.0, self.run["total"])
        for i, m in enumerate(rows):
            y = top + i * row_h
            cy = y + row_h / 2 - S(1)
            color = m.get("_color", MODULE_COLORS[i % len(MODULE_COLORS)])
            self.create_oval(S(4), cy - S(3), S(10), cy + S(3), fill=color, outline="")
            name_f = get_font(10.2)
            name = clip_text(name_f, m["name"], cols["bar"] - S(30))
            self.create_text(S(16), cy, text=name, fill=TEXT_DIM, font=name_f, anchor="w")

            bx1, bx2 = cols["bar"], cols["pct"] - S(46)
            bh = S(5)
            round_rect(self, bx1, cy - bh / 2, bx2, cy + bh / 2, S(2), theme.C("TRACK"))
            ratio = max(0.0, min(1.0, m["seconds"] / total))
            if ratio > 0:
                round_rect(self, bx1, cy - bh / 2, max(bx1 + bh, bx1 + (bx2 - bx1) * ratio),
                           cy + bh / 2, S(2), color)
            target = m.get("target") or 0
            if target and target / total < 1:
                tx = bx1 + (bx2 - bx1) * (target / total)
                self.create_line(tx, cy - S(5), tx, cy + S(5), fill=theme.C("TARGET_TICK"), width=1)
            self.create_text(bx2 + S(8), cy, text=f"{ratio * 100:.0f}%",
                             fill=TEXT_FAINT if ratio < 0.6 else TEXT_DIM, font=get_font(9), anchor="w")
            self.create_text(cols["time"], cy, text=fmt(m["seconds"]), fill=TEXT,
                             font=get_font(10.2, "bold", FONT_MONO), anchor="e")
            score = m.get("score")
            self.create_text(cols["score"], cy,
                             text=fmt_score(score) if score is not None else "—",
                             fill=TEXT if score is not None else TEXT_FAINT,
                             font=get_font(10.2, "bold" if score is not None else "normal"),
                             anchor="e")
            self.create_text(cols["target"], cy, text=fmt(target) if target else "—",
                             fill=TEXT_FAINT, font=get_font(9.2, family=FONT_MONO), anchor="e")
            avg = self.avg.get(m["name"])
            if avg is None:
                self.create_text(cols["delta"], cy, text="—", fill=TEXT_FAINT,
                                 font=get_font(9.2), anchor="e")
            else:
                diff = m["seconds"] - avg
                if abs(diff) < 1:
                    self.create_text(cols["delta"], cy, text="持平", fill=TEXT_FAINT,
                                     font=get_font(9.2), anchor="e")
                else:
                    self.create_text(cols["delta"], cy, text=("+" if diff > 0 else "-") + fmt(abs(diff)),
                                     fill=AMBER if diff > 0 else MINT,
                                     font=get_font(9.2, "bold", FONT_MONO), anchor="e")
            if i < n - 1:
                self.create_line(S(4), int(y + row_h), w - S(4), int(y + row_h), fill=theme.C("BORDER_SOFT"))

        if scored:
            fy = h - S(26)
            self.create_line(S(4), fy - S(6), w - S(4), fy - S(6), fill=theme.C("BORDER_SOFT"))
            total_score = sum(m["score"] for m in scored)
            best = max(scored, key=lambda m: m["score"])
            self.create_text(S(4), fy, text=f"本套得分 {fmt_score(total_score)}",
                             fill=ACCENT, font=get_font(10.2, "bold"), anchor="w")
            self.create_text(w - S(4), fy,
                             text=f"最高 {best['name']} {fmt_score(best['score'])} · 已录 {len(scored)}/{n} 块",
                             fill=TEXT_FAINT, font=get_font(9.2), anchor="e")


class RecordsPage(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=BG)
        self.app = app
        self.store = app.store
        self.filter_index = 0
        self.range_index = 0
        self.metric_index = 0
        self.selected_id = None
        self.visible = {"total"}
        self._filtered = []
        self._shown = []
        self._rows = []
        self._build()

    def _build(self):
        content = tk.Frame(self, bg=BG)
        content.pack(fill="both", expand=True, padx=S(22), pady=S(18))
        content.grid_columnconfigure(0, weight=0, minsize=S(380))
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=0)
        content.grid_rowconfigure(1, weight=1)

        # ---------------- left list
        left = Card(content, pad=16)
        left.grid(row=1, column=0, sticky="nsew", padx=(0, S(8)), pady=(S(12), 0))
        body = left.body
        head = tk.Frame(body, bg=SURFACE)
        head.pack(fill="x")
        label(head, "历史记录", 14, TEXT, "bold").pack(side="left")
        self.count_label = label(head, "共 0 套", 9.5, TEXT_FAINT)
        self.count_label.pack(side="right")
        self.filter_seg = Segmented(body, ["全部"] + PRESET_ORDER, command=self._filter_changed,
                                    index=0, height=32, font_size=10.5, padx=12, variant="soft")
        self.filter_seg.pack(anchor="w", pady=(S(10), S(10)))
        self.list_scroll = ScrollFrame(body, bg=SURFACE)
        foot = tk.Frame(body, bg=SURFACE)
        foot.pack(side="bottom", fill="x", pady=(S(10), 0))
        PillButton(foot, "导出 CSV", self.export_csv, "ghost", height=32, width=90,
                   font_size=10.5).pack(side="left")
        self.storage_label = label(foot, "本地 JSON 存储", 9, TEXT_FAINT)
        self.storage_label.pack(side="right")
        self.list_scroll.pack(fill="both", expand=True)
        self.empty_label = label(self.list_scroll.inner, "还没有记录\n完成第一套计时后会自动出现在这里",
                                 10, TEXT_FAINT, bg=SURFACE, justify="center")

        # ---------------- full-width trend sheet
        chart_card = Card(content, pad=16)
        chart_card.configure(height=S(300))
        chart_card.grid(row=0, column=0, columnspan=2, sticky="ew")
        cbody = chart_card.body
        chead = tk.Frame(cbody, bg=SURFACE)
        chead.pack(fill="x")
        label(chead, "学习趋势", 13, TEXT, "bold").pack(side="left")
        self.chart_sub = label(chead, "  每套题的总用时与分段变化（分钟）", 9.5, TEXT_FAINT)
        self.chart_sub.pack(side="left")
        self.stats_label = label(chead, "", 9.5, TEXT_DIM)
        self.stats_label.pack(side="right")
        self.metric_seg = Segmented(chead, ["用时", "得分"], command=self._metric_changed,
                                    index=0, height=28, font_size=9.5, padx=10, variant="soft")
        self.metric_seg.pack(side="left", padx=(S(10), 0))
        controls = tk.Frame(cbody, bg=SURFACE)
        controls.pack(fill="x", pady=(S(8), S(4)))
        self.legend = FlowFrame(controls, bg=SURFACE)
        self.legend.pack(side="left", fill="x", expand=True)
        self.range_seg = Segmented(controls, ["最近 10 套", "全部"], command=self._range_changed,
                                   index=0, height=28, font_size=9.5, padx=10, variant="soft")
        self.range_seg.pack(side="right", padx=(S(10), 0))
        self.chart = LineChart(cbody, on_select=self.select)
        self.chart.pack(fill="both", expand=True, pady=(S(2), 0))

        detail_card = Card(content, pad=16)
        detail_card.grid(row=1, column=1, sticky="nsew", padx=(S(8), 0), pady=(S(12), 0))
        dbody = detail_card.body
        dhead = tk.Frame(dbody, bg=SURFACE)
        dhead.pack(fill="x")
        left_head = tk.Frame(dhead, bg=SURFACE)
        left_head.pack(side="left", fill="x", expand=True)
        self.detail_name = label(left_head, "未选择记录", 12.5, TEXT, "bold", anchor="w")
        self.detail_name.pack(fill="x")
        self.detail_meta = label(left_head, "", 9.5, TEXT_FAINT, anchor="w")
        self.detail_meta.pack(fill="x", pady=(S(2), 0))
        btn_row = tk.Frame(dhead, bg=SURFACE)
        btn_row.pack(side="right")
        self.btn_delete = PillButton(btn_row, "删除", self.delete_selected, "danger", height=30,
                                     width=58, font_size=10)
        self.btn_delete.pack(side="right")
        self.btn_rename = PillButton(btn_row, "重命名", self.rename_selected, "ghost", height=30,
                                     width=70, font_size=10)
        self.btn_rename.pack(side="right", padx=(0, S(6)))
        self.btn_edit = PillButton(btn_row, "编辑数据", self.edit_selected, "soft", height=30,
                                   width=86, font_size=10)
        self.btn_edit.pack(side="right", padx=(0, S(6)))
        self.detail_panel = DetailPanel(dbody)
        self.detail_panel.pack(fill="both", expand=True, pady=(S(6), 0))

    # ------------------------------------------------------------------ data
    def on_show(self):
        self.refresh(select_id=self.selected_id, keep=True)

    def _filter_changed(self, idx):
        self.filter_index = idx
        self.visible = {"total"}
        self.selected_id = None
        self.refresh()

    def _range_changed(self, idx):
        self.range_index = idx
        self.refresh(select_id=self.selected_id, keep=True)

    def _metric_changed(self, idx):
        self.metric_index = idx
        self._rebuild_chart()

    def _filtered_runs(self):
        runs = self.store.runs()
        if self.filter_index == 0:
            return runs
        want = PRESET_ORDER[self.filter_index - 1] if self.filter_index - 1 < len(PRESET_ORDER) else None
        if not want:
            return runs
        return [r for r in runs if r.get("preset") == want]

    def refresh(self, select_id=None, keep=False):
        runs = self._filtered_runs()
        self._filtered = runs
        shown = runs[-10:] if self.range_index == 0 else runs
        self._shown = shown
        self.count_label.configure(text=f"共 {len(runs)} 套")

        ids = {r["id"] for r in shown}
        if select_id:
            self.selected_id = select_id if select_id in ids else None
        if self.selected_id not in ids:
            self.selected_id = shown[-1]["id"] if shown else None

        self._rebuild_list()
        self._rebuild_chart()
        self._update_detail()
        self.btn_rename.set_enabled(bool(self.selected_id))
        self.btn_delete.set_enabled(bool(self.selected_id))
        self.btn_edit.set_enabled(bool(self.selected_id))

    def _delta_of(self, run):
        runs = self._filtered
        idx = next((i for i, r in enumerate(runs) if r["id"] == run["id"]), None)
        if idx is None or idx == 0:
            return None
        return run["total"] - runs[idx - 1]["total"]

    def _rebuild_list(self):
        for row in self._rows:
            row.destroy()
        self._rows = []
        if not self._shown:
            self.empty_label.pack(pady=S(40))
        else:
            self.empty_label.pack_forget()
        for run in reversed(self._shown):
            row = RunRow(self.list_scroll.inner, run, self._delta_of(run),
                         run["id"] == self.selected_id, self.select)
            row.pack(fill="x", pady=S(2), padx=S(1))
            self._rows.append(row)
        self.list_scroll.to_top()

    def _module_colors(self):
        colors = {}
        for i, m in enumerate(self.store.state["modules"]):
            colors[m["name"]] = MODULE_COLORS[i % len(MODULE_COLORS)]
        return colors

    def _rebuild_chart(self):
        self.legend.clear()
        metric = "score" if self.metric_index else "time"
        single_preset = (0 < self.filter_index <= len(PRESET_ORDER)
                         and PRESET_ORDER[self.filter_index - 1] == "公安")
        if metric == "score":
            sub = "  每套题的得分变化（分）" if single_preset else "  每套题的得分与分段变化（分）"
        else:
            sub = "  每套题的总用时变化（分钟）" if single_preset else "  每套题的总用时与分段变化（分钟）"
        self.chart_sub.configure(text=sub)
        if not self._shown:
            self.chart.set_data([], [], None, metric)
            self.stats_label.configure(text="")
            return
        colors = self._module_colors()
        points = [{"id": r["id"], "title": r["name"], "label": f"#{i + 1}"}
                  for i, r in enumerate(self._shown)]

        if metric == "score":
            module_names = []
            for r in self._shown:
                if len(r["modules"]) < 2:
                    continue
                for m in r["modules"]:
                    if m.get("score") is not None and m["name"] not in module_names:
                        module_names.append(m["name"])
            totals = [score_total(r) for r in self._shown]
            if not any(v is not None for v in totals):
                self.chart.set_data([], [], None, "score")
                self.stats_label.configure(text="还没有录入分数")
                return
            series = [{
                "key": "total", "name": "总分", "kind": "total",
                "color": theme.C("CHART_TOTAL"), "values": totals,
                "visible": "total" in self.visible,
            }]
            for i, name in enumerate(module_names):
                color = colors.get(name, MODULE_COLORS[i % len(MODULE_COLORS)])
                vals = []
                for r in self._shown:
                    m = next((x for x in r["modules"] if x["name"] == name), None)
                    vals.append(m.get("score") if m else None)
                series.append({"key": name, "name": name, "color": color, "values": vals,
                               "visible": name in self.visible})
            self.chart.set_data(points, series, None, "score")
            scored = [v for v in totals if v is not None]
            avg = sum(scored) / len(scored)
            self.stats_label.configure(
                text=f"{len(scored)} 套有分 · 平均 {fmt_score(avg)} · 最高 {fmt_score(max(scored))}"
            )
            chips = [("总分", theme.C("CHART_TOTAL"), "total")]
            for name in module_names:
                chips.append((name, colors.get(name, ACCENT), name))
        else:
            module_names = []
            for r in self._shown:
                if len(r["modules"]) < 2:
                    continue
                for m in r["modules"]:
                    if m["name"] not in module_names:
                        module_names.append(m["name"])
            series = [{
                "key": "total", "name": "总用时", "kind": "total",
                "color": theme.C("CHART_TOTAL"),
                "values": [r["total"] / 60 for r in self._shown],
                "visible": "total" in self.visible,
            }]
            for i, name in enumerate(module_names):
                color = colors.get(name, MODULE_COLORS[i % len(MODULE_COLORS)])
                vals = []
                for r in self._shown:
                    m = next((x for x in r["modules"] if x["name"] == name), None)
                    vals.append(m["seconds"] / 60 if m else None)
                series.append({"key": name, "name": name, "color": color, "values": vals,
                               "visible": name in self.visible})
            target_min = None
            if self._shown:
                last_run = self._shown[-1]
                mod_sum = sum(float(mm.get("target", 0) or 0) for mm in last_run.get("modules", []))
                if mod_sum > 0:
                    target_min = mod_sum / 60.0
            if target_min is None:
                if 0 < self.filter_index <= len(PRESET_ORDER):
                    target_min = PRESETS[PRESET_ORDER[self.filter_index - 1]]["total_min"]
                else:
                    target_min = self.store.state["total_target_min"]
            self.chart.set_data(points, series, target_min, "time")
            totals = [r["total"] for r in self._shown]
            avg = sum(totals) / len(totals)
            self.stats_label.configure(
                text=f"{len(self._shown)} 套 · 平均 {fmt(avg)} · 最快 {fmt(min(totals))}"
            )
            chips = [("总用时", theme.C("CHART_TOTAL"), "total")]
            for name in module_names:
                chips.append((name, colors.get(name, ACCENT), name))

        self.chart.selected_id = self.selected_id
        self.chart._render()
        for text, color, key in chips:
            self.legend.add(Chip(self.legend, text, color, key in self.visible,
                                 command=lambda k=key: self._toggle_series(k)))

    def _toggle_series(self, key):
        if key in self.visible:
            if key == "total":
                return
            self.visible.discard(key)
        else:
            self.visible.add(key)
        self._rebuild_chart()

    def _update_detail(self):
        run = self.store.get_run(self.selected_id) if self.selected_id else None
        if not run:
            self.detail_name.configure(text="未选择记录")
            self.detail_meta.configure(text="")
            self.detail_panel.set_run(None, None)
            return
        self.detail_name.configure(text=run["name"])
        delta = self._delta_of(run)
        parts = [run["date"], run["preset"] or "自定义", f"总用时 {fmt(run['total'])}"]
        score = score_total(run)
        if score is not None:
            parts.append(f"总分 {fmt_score(score)}")
        if delta is not None:
            parts.append(("比上套快 " if delta <= 0 else "比上套慢 ") + fmt(abs(delta)))
        self.detail_meta.configure(text="  ·  ".join(parts),
                                   fg=MINT if delta is not None and delta <= 0 else TEXT_FAINT)
        avg = {}
        for name in [m["name"] for m in run["modules"]]:
            vals = []
            for r in self._filtered:
                m = next((x for x in r["modules"] if x["name"] == name), None)
                if m:
                    vals.append(m["seconds"])
            if vals:
                avg[name] = sum(vals) / len(vals)
        colors = self._module_colors()
        rows = []
        for i, m in enumerate(run["modules"]):
            row = dict(m)
            row["_color"] = colors.get(m["name"], MODULE_COLORS[i % len(MODULE_COLORS)])
            rows.append(row)
        self.detail_panel.set_run({**run, "modules": rows}, avg)

    # ------------------------------------------------------------------ actions
    def select(self, run_id):
        if not run_id:
            return
        self.selected_id = run_id
        self._update_detail()
        for row in self._rows:
            row.selected = row.run["id"] == run_id
            row._render()
        self.chart.selected_id = run_id
        self.chart._render()
        self.btn_rename.set_enabled(True)
        self.btn_delete.set_enabled(True)
        self.btn_edit.set_enabled(True)

    def rename_selected(self):
        run = self.store.get_run(self.selected_id) if self.selected_id else None
        if not run:
            return
        new_name = ask_text(self.app, "重命名套题", "修改这套题的名称，历史曲线不受影响。", run["name"])
        if new_name:
            self.store.rename_run(run["id"], new_name)
            self.refresh(select_id=run["id"], keep=True)
            self.app.toast("名称已更新", "ok")

    def edit_selected(self):
        run = self.store.get_run(self.selected_id) if self.selected_id else None
        if not run:
            return
        dialog = EditRunDialog(self.app, run)
        if not dialog.result:
            return
        updated = self.store.update_run_modules(run["id"], dialog.result)
        if not updated:
            return
        self.refresh(select_id=run["id"], keep=True)
        self.app.timer_page._refresh(force=True)
        self.app.toast("本套用时 / 分数已更新", "ok")

    def delete_selected(self):
        run = self.store.get_run(self.selected_id) if self.selected_id else None
        if not run:
            return
        if not confirm(self.app, "删除记录", f"确定删除「{run['name']}」这条记录吗？删除后无法恢复。",
                       "删除", danger=True):
            return
        self.store.delete_run(run["id"])
        self.selected_id = None
        self.refresh()
        self.app.timer_page._refresh(force=True)
        self.app.toast("记录已删除", "info")

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            parent=self.app, title="导出计时记录", defaultextension=".csv",
            filetypes=[("CSV 文件", "*.csv")],
            initialfile="5ive考公记录.csv",
        )
        if not path:
            return
        try:
            self.store.export_csv(path)
        except Exception as exc:
            self.app.toast(f"导出失败：{exc}", "error")
            return
        self.app.toast(f"已导出到 {path}", "ok")
