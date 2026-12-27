"""Settings page: module template editor and local data tools."""
import os
import tkinter as tk
from tkinter import filedialog

import theme

from store import PRESETS
from theme import (
    ACCENT, AMBER, BG, BORDER, BORDER_SOFT, DANGER, FONT_MONO, MINT, MODULE_COLORS,
    S, SURFACE, SURFACE_2, SURFACE_3, TEXT, TEXT_DIM, TEXT_FAINT, fmt, font,
)
from widgets import (
    Card, PillButton, RoundedEntry, ScrollFrame, confirm, get_font, round_rect,
)


def label(parent, text="", size=11, color=None, weight="normal", bg=None, **kw):
    color = color or theme.C("TEXT_DIM")
    bg = bg or theme.C("SURFACE")
    return tk.Label(parent, text=text, bg=bg, fg=color, font=get_font(size, weight), **kw)


class ModuleEditRow(tk.Frame):
    def __init__(self, master, index, name, target_min, color, on_up, on_down, on_delete):
        super().__init__(master, bg=theme.C("SURFACE"), height=S(54))
        self.pack_propagate(False)
        tk.Frame(self, bg=theme.C("BORDER_SOFT"), height=1).pack(side="bottom", fill="x")
        self.index = index
        dot = tk.Canvas(self, bg=theme.C("SURFACE"), width=S(14), height=S(14),
                        highlightthickness=0, bd=0)
        dot.pack(side="left", padx=(S(2), S(8)))
        dot.create_oval(S(2), S(2), S(12), S(12), fill=color, outline="")

        PillButton(self, "×", on_delete, "plain", height=30, width=32, font_size=11,
                   parent_bg=SURFACE).pack(side="right", padx=(S(2), S(2)))
        PillButton(self, "↓", on_down, "plain", height=30, width=32, font_size=11,
                   parent_bg=SURFACE).pack(side="right", padx=S(2))
        PillButton(self, "↑", on_up, "plain", height=30, width=32, font_size=11,
                   parent_bg=SURFACE).pack(side="right", padx=S(2))
        label(self, "分", 9.5, TEXT_FAINT).pack(side="right", padx=(S(4), S(8)))
        self.target_entry = RoundedEntry(self, height=34, width=60, font_size=11,
                                         align="center", parent_bg=SURFACE, radius=8)
        self.target_entry.pack(side="right", padx=(0, 0))
        self.target_entry.set(str(int(target_min) if float(target_min).is_integer() else target_min))
        label(self, "目标", 9, TEXT_FAINT).pack(side="right", padx=(S(6), S(6)))
        self.name_entry = RoundedEntry(self, height=34, font_size=11.5, parent_bg=SURFACE, radius=8)
        self.name_entry.pack(side="left", fill="x", expand=True, padx=(0, S(4)))
        self.name_entry.set(name)

    def values(self):
        return self.name_entry.get().strip(), self.target_entry.get().strip()


class TargetPreview(tk.Canvas):
    """Stacked bar preview of how the total target splits across modules."""

    def __init__(self, master, fill=None, height=26):
        fill = fill or theme.C("SURFACE")
        super().__init__(master, bg=fill, height=S(height), highlightthickness=0, bd=0)
        self.items = []
        self.bind("<Configure>", lambda e: self._render())

    def set_items(self, items):
        self.items = items
        self._render()

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 20:
            return
        self.delete("all")
        total = sum(max(0.0, i.get("target_min", 0)) for i in self.items)
        if not total:
            return
        gap = S(3)
        usable = w - gap * (len(self.items) - 1)
        x = 0
        for i, item in enumerate(self.items):
            seg = max(S(3), usable * (max(0.0, item.get("target_min", 0)) / total))
            seg = min(seg, w - x)
            round_rect(self, x, 0, x + seg, h, min(S(8), h / 2), item["color"], outline="")
            if seg > S(34):
                label = f"{int(item['target_min']) if float(item['target_min']).is_integer() else item['target_min']}"
                ink = theme.C("BG") if theme.MODE == "dark" else theme.C("WHITE")
                self.create_text(x + seg / 2, h / 2, text=label, fill=ink,
                                 font=get_font(8.5, "bold"), anchor="center")
            x += seg + gap
            if x >= w:
                break


class SettingsPage(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=BG)
        self.app = app
        self.store = app.store
        self.rows = []
        self.current_preset = self.store.state.get("preset", "行测")
        self._build()
        self.sync_from_store()

    def _build(self):
        content = tk.Frame(self, bg=BG)
        content.pack(fill="both", expand=True, padx=S(22), pady=S(18))
        content.grid_columnconfigure(0, weight=61, uniform="cols")
        content.grid_columnconfigure(1, weight=39, uniform="cols")
        content.grid_rowconfigure(0, weight=1)

        # ---------------- module editor
        left = Card(content, pad=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, S(8)))
        body = left.body
        head = tk.Frame(body, bg=SURFACE)
        head.pack(fill="x")
        label(head, "模块模板", 14, TEXT, "bold").pack(side="left")
        self.preset_tag = label(head, "", 9.5, theme.C("TAG"))
        self.preset_tag.pack(side="right")
        self.tip_label = label(body, "设置每个模块的目标用时；用 ↑ ↓ 调整顺序，计时页固定按这个顺序进行。",
                               9.5, TEXT_FAINT, anchor="w")
        self.tip_label.pack(fill="x", pady=(S(4), S(10)))

        total_row = tk.Frame(body, bg=SURFACE)
        total_row.pack(fill="x", pady=(0, S(10)))
        self.total_cap = label(total_row, "总时长目标", 10.5, TEXT_DIM)
        self.total_cap.pack(side="left")
        label(total_row, "分钟", 9.5, TEXT_FAINT).pack(side="left", padx=(S(6), 0))
        self.total_entry = RoundedEntry(total_row, height=34, width=76, font_size=11,
                                        align="center", radius=8)
        self.total_entry.pack(side="left", padx=(S(10), 0))
        self.sum_label = label(total_row, "", 9.5, TEXT_FAINT)
        self.sum_label.pack(side="right")

        self.scroll = ScrollFrame(body, bg=SURFACE)
        self.scroll.pack(fill="both", expand=True)
        self.rows_box = self.scroll.inner

        prev_head = tk.Frame(body, bg=SURFACE)
        prev_head.pack(fill="x", pady=(S(6), S(4)))
        label(prev_head, "时间分配预览", 9.5, TEXT_DIM).pack(side="left")
        label(prev_head, "按各模块目标分钟数", 9, TEXT_FAINT).pack(side="right")
        self.preview = TargetPreview(body, height=26)
        self.preview.pack(fill="x", pady=(0, S(8)))

        foot = tk.Frame(body, bg=SURFACE)
        foot.pack(fill="x", pady=(S(12), 0))
        self.btn_add = PillButton(foot, "+ 添加模块", self.add_module, "soft", height=34, width=104,
                                  font_size=10.5)
        self.btn_add.pack(side="left")
        PillButton(foot, "行测模板", lambda: self.load_preset("行测"), "ghost", height=34,
                   width=82, font_size=10.5).pack(side="left", padx=(S(6), 0))
        PillButton(foot, "申论模板", lambda: self.load_preset("申论"), "ghost", height=34,
                   width=82, font_size=10.5).pack(side="left", padx=(S(6), 0))
        PillButton(foot, "公安模板", lambda: self.load_preset("公安"), "ghost", height=34,
                   width=82, font_size=10.5).pack(side="left", padx=(S(6), 0))
        PillButton(foot, "保存设置", self.save, "primary", height=34, width=100,
                   font_size=11).pack(side="right")

        # ---------------- data card
        right = tk.Frame(content, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(S(8), 0))
        data_card = Card(right, pad=18)
        data_card.pack(fill="both", expand=True)
        dbody = data_card.body
        label(dbody, "数据与备份", 14, TEXT, "bold", anchor="w").pack(fill="x")
        label(dbody, "所有记录保存在本机 JSON 文件，不会联网上传。", 9.5, TEXT_FAINT,
              anchor="w").pack(fill="x", pady=(S(4), S(12)))

        path_box = tk.Frame(dbody, bg=SURFACE_2, padx=S(12), pady=S(10),
                            highlightbackground=BORDER, highlightthickness=1)
        path_box.pack(fill="x")
        label(path_box, "存储位置", 9, TEXT_FAINT, bg=SURFACE_2).pack(anchor="w")
        self.path_label = tk.Label(path_box, text=self.store.path, bg=SURFACE_2, fg=TEXT_DIM,
                                   font=get_font(9, family=FONT_MONO), justify="left",
                                   wraplength=S(360), anchor="w")
        self.path_label.pack(fill="x", pady=(S(3), 0))

        self.stats_label = label(dbody, "", 9.5, TEXT_FAINT, anchor="w")
        self.stats_label.pack(fill="x", pady=(S(8), S(8)))

        metrics = tk.Frame(dbody, bg=SURFACE)
        metrics.pack(fill="x", pady=(0, S(12)))
        metrics.grid_columnconfigure(0, weight=1)
        metrics.grid_columnconfigure(1, weight=1)
        self.metric_values = []
        for i, cap in enumerate(["套题记录", "平均总用时", "最快完卷", "累计计时"]):
            box = tk.Frame(metrics, bg=SURFACE_2, padx=S(10), pady=S(7),
                           highlightbackground=BORDER_SOFT, highlightthickness=1)
            box.grid(row=i // 2, column=i % 2, sticky="ew",
                     padx=(0, S(7)) if i % 2 == 0 else (0, 0), pady=S(3))
            label(box, cap, 8.8, TEXT_FAINT, bg=SURFACE_2, anchor="w").pack(fill="x")
            val = tk.Label(box, text="—", bg=SURFACE_2, fg=TEXT, font=get_font(11.5, "bold", FONT_MONO),
                           anchor="w")
            val.pack(fill="x")
            self.metric_values.append(val)

        PillButton(dbody, "打开数据文件夹", self.open_folder, "ghost", height=36, width=150,
                   font_size=10.5).pack(fill="x")
        PillButton(dbody, "导出全部记录 CSV", self.export_csv, "ghost", height=36, width=150,
                   font_size=10.5).pack(fill="x", pady=(S(8), 0))
        PillButton(dbody, "清空历史记录", self.clear_history, "danger", height=36, width=150,
                   font_size=10.5).pack(fill="x", pady=(S(8), 0))

        line = tk.Frame(dbody, bg=BORDER_SOFT, height=1)
        line.pack(fill="x", pady=(S(18), S(12)))
        label(dbody, "使用提示", 10, TEXT_DIM, "bold", anchor="w").pack(fill="x", pady=(0, S(6)))
        tips = [
            "开考前先给这套题命名，结束后点「结束并保存」。",
            "计时页每套从第 1 段开始；开始后点任意科目行可直接跳过去。",
            "记录页点图例，可把单个模块的曲线叠加到趋势图。",
            "记录页「编辑数据」可修正每块用时并补录得分。",
            "公安卷不分模块：整卷一条计时，只录一个总分即可。",
            "「专注」页的学霸模式可在计时中挡回白名单外的程序。",
            "点右上角 X 会收进托盘，计时继续；右键托盘图标可退出。",
        ]
        for t in tips:
            row = tk.Frame(dbody, bg=SURFACE)
            row.pack(fill="x", pady=S(1))
            label(row, "·", 9.5, TEXT_FAINT).pack(side="left")
            tk.Label(row, text=t, bg=SURFACE, fg=TEXT_FAINT, font=get_font(9.3),
                     anchor="w", justify="left", wraplength=S(380)).pack(side="left", fill="x",
                                                                        padx=(S(6), 0))
        label(dbody, "5ive的考公计时器 · 本地版 v2.1.1", 9, theme.C("VERSION_TEXT")).pack(side="bottom", anchor="w",
                                                                  pady=(S(10), 0))

    # ------------------------------------------------------------------ sync / rows
    def sync_from_store(self):
        st = self.store.state
        self.current_preset = st.get("preset", "行测")
        self.preset_tag.configure(text=f"当前模板：{self.current_preset}")
        self.total_entry.set(str(int(st["total_target_min"])
                                  if float(st["total_target_min"]).is_integer()
                                  else st["total_target_min"]))
        self._build_rows([{"name": m["name"], "target_min": m["target_min"]}
                          for m in st["modules"]])
        self.refresh_stats()

    def _build_rows(self, mods):
        for r in self.rows:
            r.destroy()
        self.rows = []
        if getattr(self, "single_hint", None):
            try:
                self.single_hint.destroy()
            except tk.TclError:
                pass
            self.single_hint = None
        for i, m in enumerate(mods):
            row = ModuleEditRow(
                self.rows_box, i, m["name"], m.get("target_min", 10),
                MODULE_COLORS[i % len(MODULE_COLORS)],
                on_up=lambda idx=i: self.move(idx, -1),
                on_down=lambda idx=i: self.move(idx, 1),
                on_delete=lambda idx=i: self.remove(idx),
            )
            row.pack(fill="x", pady=S(2))
            row.target_entry.on_change = self._on_edit
            self.rows.append(row)
        if len(mods) == 1:
            self.single_hint = self._build_single_hint()
            self.single_hint.pack(fill="x", pady=(S(14), S(2)), padx=S(1))
        self._apply_mode_ui()
        self._update_sum()

    def _build_single_hint(self):
        box = tk.Frame(self.rows_box, bg=SURFACE_2, padx=S(16), pady=S(14),
                       highlightbackground=BORDER_SOFT, highlightthickness=1)
        label(box, "公安卷 · 整体计时", 10.5, TEXT_DIM, "bold", bg=SURFACE_2,
              anchor="w").pack(fill="x")
        for tip in ["整卷只有一个模块，计时页不会出现「下一模块」。",
                    "目标默认 120 分钟，可按自己的节奏改；总目标始终跟它一致。",
                    "记录页只需给整卷录一个总分，趋势图按总分画折线。"]:
            row = tk.Frame(box, bg=SURFACE_2)
            row.pack(fill="x", pady=S(2))
            label(row, "·", 9.3, TEXT_FAINT, bg=SURFACE_2).pack(side="left")
            tk.Label(row, text=tip, bg=SURFACE_2, fg=TEXT_FAINT, font=get_font(9.3),
                     anchor="w", justify="left", wraplength=S(560)).pack(side="left", fill="x",
                                                                        padx=(S(6), 0))
        return box

    def _apply_mode_ui(self):
        """The 公安 template is a single whole-paper timer, so adding rows is off."""
        single = len(self.rows) == 1
        self.btn_add.set_enabled(not single)
        self.total_entry.set_enabled(not single)
        self.total_cap.configure(text="整卷目标" if single else "总时长目标")
        self.tip_label.configure(
            text=("公安卷不分模块：只有一个整卷目标，「添加模块」已关闭。" if single
                  else "设置每个模块的目标用时；用 ↑ ↓ 调整顺序，计时页固定按这个顺序进行。"))

    def _collect(self):
        out = []
        for row in self.rows:
            name, target = row.values()
            try:
                t = float(target)
            except Exception:
                t = 10.0
            out.append({"name": name, "target_min": t})
        return out

    def _update_sum(self):
        mods = self._collect()
        total = sum(m["target_min"] for m in mods)
        self.sum_label.configure(text=f"{len(mods)} 个模块 · 合计 {fmt(total * 60)}")
        self.preview.set_items([
            {"target_min": max(0.5, m["target_min"]),
             "color": MODULE_COLORS[i % len(MODULE_COLORS)]}
            for i, m in enumerate(mods)
        ])

    def _on_edit(self, _=None):
        self._update_sum()

    def move(self, idx, direction):
        mods = self._collect()
        j = idx + direction
        if 0 <= j < len(mods):
            mods[idx], mods[j] = mods[j], mods[idx]
            self._build_rows(mods)

    def remove(self, idx):
        mods = self._collect()
        if len(mods) <= 1:
            self.app.toast("至少保留一个模块", "warn")
            return
        mods.pop(idx)
        self._build_rows(mods)

    def add_module(self):
        if self.current_preset == "公安":
            self.app.toast("公安卷不分模块，只保留一个整卷计时", "warn")
            return
        mods = self._collect()
        if len(mods) >= 16:
            self.app.toast("最多 16 个模块", "warn")
            return
        mods.append({"name": "新模块", "target_min": 10})
        self._build_rows(mods)
        self.app.toast("已添加模块，记得保存", "info")

    def load_preset(self, name):
        if self.rows and not confirm(self.app, "载入模板",
                                     f"用「{name}」默认模块替换当前编辑内容？（保存后才生效）",
                                     "载入"):
            return
        preset = PRESETS[name]
        self.current_preset = name
        self.preset_tag.configure(text=f"当前模板：{name}")
        self.total_entry.set(str(preset["total_min"]))
        self._build_rows([dict(m) for m in preset["modules"]])
        self.app.toast(f"已载入{name}模板，点「保存设置」生效", "info")

    # ------------------------------------------------------------------ save / data
    def save(self):
        mods = []
        names = set()
        for i, row in enumerate(self.rows):
            name, target = row.values()
            name = name.strip()
            if not name:
                self.app.toast("模块名称不能为空", "warn")
                return
            if name in names:
                self.app.toast(f"模块名称重复：{name}", "warn")
                return
            names.add(name)
            try:
                t = float(target)
            except Exception:
                self.app.toast(f"「{name}」的目标用时请填数字（分钟）", "warn")
                return
            if t < 0.5 or t > 600:
                self.app.toast(f"「{name}」的目标用时需在 0.5 - 600 分钟之间", "warn")
                return
            mods.append({"name": name, "target_min": round(t, 1)})
        try:
            total = float(self.total_entry.get())
        except Exception:
            self.app.toast("总时长目标请填数字（分钟）", "warn")
            return
        if total < 1 or total > 600:
            self.app.toast("总时长目标需在 1 - 600 分钟之间", "warn")
            return
        if len(mods) == 1:
            # 整体计时模板没有独立的总目标，始终跟随唯一模块的目标。
            total = mods[0]["target_min"]
            self.total_entry.set(f"{total:g}")
        self.store.set_modules(mods, preset=self.current_preset, total_min=round(total, 1))
        self.app.timer_page.on_template_changed()
        self.refresh_stats()
        self.app.toast("设置已保存，下一套生效", "ok")

    def refresh_stats(self):
        runs = self.store.state["runs"]
        size = 0
        try:
            size = os.path.getsize(self.store.path)
        except Exception:
            pass
        self.stats_label.configure(
            text=f"数据文件 {max(1, size // 1024)} KB · 每次保存自动写入"
        )
        self.path_label.configure(text=self.store.path)
        totals = [r["total"] for r in runs]
        avg = sum(totals) / len(totals) if totals else 0
        values = [str(len(runs)), fmt(avg) if totals else "—",
                  fmt(min(totals)) if totals else "—", fmt(sum(totals)) if totals else "—"]
        for lbl, val in zip(self.metric_values, values):
            lbl.configure(text=val)

    def open_folder(self):
        try:
            os.startfile(self.store.dir)
        except Exception as exc:
            self.app.toast(f"无法打开文件夹：{exc}", "error")

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            parent=self.app, title="导出计时记录", defaultextension=".csv",
            filetypes=[("CSV 文件", "*.csv")], initialfile="5ive考公记录.csv",
        )
        if not path:
            return
        try:
            self.store.export_csv(path)
        except Exception as exc:
            self.app.toast(f"导出失败：{exc}", "error")
            return
        self.app.toast(f"已导出到 {path}", "ok")

    def clear_history(self):
        n = len(self.store.state["runs"])
        if n == 0:
            self.app.toast("还没有历史记录", "info")
            return
        if not confirm(self.app, "清空历史",
                       f"将删除全部 {n} 套计时记录，且无法恢复。建议先导出 CSV 备份。",
                       "全部删除", danger=True):
            return
        self.store.clear_runs()
        self.app.records_page.selected_id = None
        self.app.records_page.refresh()
        self.app.timer_page._refresh(force=True)
        self.refresh_stats()
        self.app.toast("历史记录已清空", "info")
