"""Reusable blue-white widgets drawn on tkinter canvases."""
import math
import time
import tkinter as tk
import tkinter.font as tkfont

import theme

from theme import (
    ACCENT, ACCENT_HOVER, ACCENT_PRESS, ACCENT_SOFT, ACCENT_TEXT, AMBER, BG, BORDER,
    BORDER_SOFT, DANGER, FONT_DISPLAY, FONT_MONO, FONT_UI, INPUT, MINT, S, SURFACE,
    SURFACE_2, SURFACE_3, TEXT, TEXT_DIM, TEXT_FAINT, blend, clip_text, ease_out_cubic,
    fmt, font, mono, round_rect,
)

_FONT_CACHE = {}


def get_font(size, weight="normal", family=FONT_UI):
    key = (family, S(size), weight)
    f = _FONT_CACHE.get(key)
    if f is None:
        f = tkfont.Font(family=family, size=-S(size), weight=weight)
        _FONT_CACHE[key] = f
    return f


def _parent_bg(widget):
    try:
        return widget.cget("bg")
    except Exception:
        return BG


class Card(tk.Canvas):
    """Soft paper panel with a hairline rule and a padded frame body."""

    def __init__(self, master, fill=None, radius=18, pad=20, border=True, shadow=False,
                 top_rule=False, **kw):
        fill = fill or theme.C("SURFACE")
        super().__init__(master, bg=_parent_bg(master), highlightthickness=0, bd=0, **kw)
        self.fill = fill
        self.radius = radius if radius is not None else 18
        self.pad = pad
        self.border = border
        self.shadow = shadow
        self.top_rule = top_rule
        self.body = tk.Frame(self, bg=fill)
        self._win = self.create_window(0, 0, window=self.body, anchor="nw")
        self.bind("<Configure>", self._redraw)

    def _redraw(self, event=None):
        w = event.width if event else self.winfo_width()
        h = event.height if event else self.winfo_height()
        if w < 4 or h < 4:
            return
        self.delete("cardbg")
        bottom = h - 2
        r = S(self.radius)
        round_rect(
            self, 1, 2, w - 1, bottom + 1, r, theme.C("SHADOW_SOFT"),
            outline=None, width=0, tags=("cardbg",),
        )
        round_rect(
            self, 1, 1, w - 1, bottom, r, self.fill,
            outline=theme.C("BORDER_SOFT") if self.border else None, width=1, tags=("cardbg",),
        )
        self.tag_lower("cardbg")
        self.coords(self._win, S(self.pad), S(self.pad))
        self.itemconfig(self._win, width=max(1, w - 2 * S(self.pad)),
                        height=max(1, bottom - 2 * S(self.pad)))


class PillButton(tk.Canvas):
    def __init__(self, master, text="", command=None, variant="ghost", height=40,
                 padx=18, font_size=13, width=None, radius=None, parent_bg=None, **kw):
        pb = parent_bg or _parent_bg(master)
        super().__init__(master, bg=pb, height=S(height), highlightthickness=0, bd=0, **kw)
        self.command = command
        self.variant = variant
        self.text = text
        self.f = get_font(font_size, "bold" if variant == "primary" else "normal")
        self.padx = padx
        self.radius = radius  # None -> capsule
        self.enabled = True
        self.hover = False
        self.pressed = False
        self._hover_t = 0.0
        self._hover_to = 0.0
        self._hover_from = 0.0
        self._hover_start = 0.0
        self._hover_job = None
        self.explicit_width = width
        if width is None:
            width = self.f.measure(text) + S(padx) * 2
        self.configure(width=S(width))
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Configure>", lambda e: self._render())

    def _style(self):
        return {
            "primary": (theme.C("ACCENT"), theme.C("ACCENT_HOVER"),
                        theme.C("ACCENT_PRESS"), theme.C("ACCENT_INK"), ""),
            "ghost": (theme.C("SURFACE_2"), theme.C("SURFACE_3"),
                      theme.C("GHOST_PRESS"), theme.C("TEXT"), ""),
            "soft": (theme.C("ACCENT_SOFT"), theme.C("SOFT_HOVER"),
                     theme.C("SOFT_PRESS"), theme.C("ACCENT_TEXT"), ""),
            "danger": (theme.C("DANGER_BG"), theme.C("DANGER_HOVER"),
                       theme.C("DANGER_PRESS"), theme.C("DANGER"), ""),
            "mint": (theme.C("MINT_BG"), theme.C("MINT_HOVER"),
                     theme.C("MINT_PRESS"), "#1F8B3C", ""),
            "plain": (None, theme.C("SURFACE_2"), theme.C("SURFACE_3"),
                      theme.C("TEXT_DIM"), ""),
        }.get(self.variant, (None, theme.C("SURFACE_2"),
                             theme.C("GHOST_PRESS"), theme.C("TEXT"), theme.C("BORDER")))

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 2 or h < 2:
            return
        # Clean Apple neutral focus outline (match RoundedEntry & quick-power)
        self.delete("all")
        fill, hover, press, fg, outline = self._style()
        if not self.enabled:
            fill, fg, outline = theme.C("DISABLED_BG"), theme.C("DISABLED_FG"), ""
        elif self.pressed:
            base = fill or self.cget("bg")
            target = press or hover
            if target:
                fill = blend(base, target, max(self._hover_t, 0.65))
            else:
                fill = base
        elif self.hover or self._hover_t > 0.001:
            base = fill or self.cget("bg")
            target = hover or base
            fill = blend(base, target, self._hover_t)
        if fill is None:
            fill = self.cget("bg")
        radius = S(self.radius) if self.radius else min(S(11), h // 2)
        round_rect(self, 1, 1, w - 1, h - 1, radius, fill, outline=outline or None, width=1)
        self.create_text(w // 2, h // 2, text=self.text, fill=fg, font=self.f, anchor="center")

    def _animate_hover(self, target):
        if not self.enabled:
            self._hover_t = 0.0
            return
        target = float(target)
        self._hover_to = target
        self._hover_from = self._hover_t
        self._hover_start = time.perf_counter()
        if self._hover_job is None:
            self._hover_job = self.after(16, self._hover_step)

    def _hover_step(self):
        if not self.winfo_exists():
            return
        elapsed = time.perf_counter() - self._hover_start
        ratio = min(1.0, elapsed / 0.13)
        self._hover_t = self._hover_from + (self._hover_to - self._hover_from) * ease_out_cubic(ratio)
        self._render()
        if ratio < 1.0:
            self._hover_job = self.after(16, self._hover_step)
        else:
            self._hover_t = self._hover_to
            self._hover_job = None
            self._render()

    def _on_enter(self, _):
        self.hover = True
        self.configure(cursor="hand2")
        self._animate_hover(1.0)

    def _on_leave(self, _):
        self.hover = False
        self.pressed = False
        self.configure(cursor="")
        self._animate_hover(0.0)

    def _on_press(self, _):
        if not self.enabled:
            return
        self.pressed = True
        self._hover_t = max(self._hover_t, 0.65)
        self._render()

    def _on_release(self, _):
        if not self.enabled:
            return
        was = self.pressed
        self.pressed = False
        if was:
            self._hover_t = max(self._hover_t, 0.65)
        self._render()
        if was and self.command:
            self.command()

    def set_text(self, text):
        if text == self.text:
            return
        self.text = text
        if self.explicit_width is None:
            self.configure(width=S(self.f.measure(text) + self.padx * 2))
        self._render()

    def set_enabled(self, enabled):
        enabled = bool(enabled)
        if enabled == self.enabled:
            return
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "")
        self._render()


class RoundedEntry(tk.Canvas):
    def __init__(self, master, text="", placeholder="", width=220, height=42,
                 font_size=13, align="left", parent_bg=None, fill=None,
                 radius=10, on_change=None, show=None, select_all=False, **kw):
        fill = fill or theme.C("INPUT")
        pb = parent_bg or _parent_bg(master)
        super().__init__(master, bg=pb, width=S(width), height=S(height),
                         highlightthickness=0, bd=0, **kw)
        self.fill = fill
        self.radius = radius if radius is not None else 10
        self.f = get_font(font_size)
        self.placeholder = placeholder
        self.on_change = on_change
        self.select_all = select_all
        self._focused = False
        self._ph_active = False
        self.entry = tk.Entry(
            self, bd=0, relief="flat", bg=fill, fg=TEXT, insertbackground=TEXT,
            disabledbackground=fill, disabledforeground=TEXT_FAINT,
            highlightthickness=0, font=self.f, justify=align,
        )
        if show:
            self.entry.configure(show=show)
        self._win = self.create_window(S(13), S(height / 2), window=self.entry, anchor="w",
                                       width=S(width - 26), height=S(height - 14))
        self.bind("<Configure>", self._redraw)
        self.entry.bind("<FocusIn>", self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)
        self.entry.bind("<KeyRelease>", self._changed)
        if text:
            self.set(text)
        elif placeholder:
            self._show_placeholder()

    def _redraw(self, event=None):
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 4:
            return
        cur_fill = theme.C("SURFACE") if self._focused else self.fill
        try:
            self.entry.configure(bg=cur_fill, disabledbackground=cur_fill)
        except Exception:
            pass
        self.delete("entrybg")
        round_rect(self, 1, 1, w - 1, h - 1, S(self.radius), cur_fill,
                   outline=theme.C("ACCENT") if self._focused else theme.C("BORDER_SOFT"),
                   width=1, tags=("entrybg",))
        self.tag_lower("entrybg")
        self.coords(self._win, S(13), h // 2)
        self.itemconfig(self._win, width=max(10, w - S(26)), height=max(10, h - S(14)))

    def _focus_in(self, _):
        self._focused = True
        if self._ph_active:
            self.entry.delete(0, "end")
            self.entry.configure(fg=TEXT)
            self._ph_active = False
        if self.select_all and self.entry.get():
            self.entry.selection_range(0, "end")
            self.entry.icursor("end")
        self._redraw()

    def _focus_out(self, _):
        self._focused = False
        if self.placeholder and not self.entry.get():
            self._show_placeholder()
        self._redraw()
        self._changed()

    def _show_placeholder(self):
        self._ph_active = True
        self.entry.delete(0, "end")
        self.entry.insert(0, self.placeholder)
        self.entry.configure(fg=TEXT_FAINT)

    def _changed(self, _=None):
        if self._ph_active:
            return
        if self.on_change:
            self.on_change(self.get())

    def get(self):
        return "" if self._ph_active else self.entry.get()

    def set(self, value):
        self.entry.delete(0, "end")
        if value:
            self._ph_active = False
            self.entry.configure(fg=TEXT)
            self.entry.insert(0, value)
        elif self.placeholder:
            self._show_placeholder()
        else:
            self.entry.configure(fg=TEXT)

    def set_enabled(self, enabled):
        self.entry.configure(state="normal" if enabled else "disabled")
        self.configure(cursor="xterm" if enabled else "")


class Segmented(tk.Canvas):
    def __init__(self, master, items, command=None, index=0, height=38,
                 font_size=12, padx=16, parent_bg=None, variant="tab", width=None, **kw):
        pb = parent_bg or _parent_bg(master)
        super().__init__(master, bg=pb, height=S(height), highlightthickness=0, bd=0, **kw)
        self.items = list(items)
        self.index = index
        self.command = command
        self.f = get_font(font_size, "normal")
        self.padx = padx
        self.variant = variant
        self.height_design = height
        self.hover_index = None
        widths = [self.f.measure(t) + S(padx) * 2 for t in self.items]
        self.seg_widths = widths
        total = sum(widths) + S(8)
        self.configure(width=S(width) if width else total, height=S(height))
        self._display_pos = float(index)
        self._anim_job = None
        self.bind("<Configure>", lambda e: self._render())
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", self._leave)
        self.bind("<Button-1>", self._click)

    def _geom(self):
        w = self.winfo_width()
        inner_w = w - S(8)
        total = sum(self.seg_widths)
        scale = inner_w / total if total else 1
        widths = [int(x * scale) for x in self.seg_widths]
        xs = [S(4)]
        for x in widths[:-1]:
            xs.append(xs[-1] + x)
        return xs, widths

    def _pill_rect(self, xs, widths):
        pos = max(0.0, min(len(self.items) - 1.0, self._display_pos))
        left_i = int(math.floor(pos))
        right_i = min(len(self.items) - 1, left_i + 1)
        frac = pos - left_i
        x = xs[left_i] + (xs[right_i] - xs[left_i]) * frac
        w = widths[left_i] + (widths[right_i] - widths[left_i]) * frac
        return x, w

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10 or h < 10:
            return
        self.delete("all")
        xs, widths = self._geom()
        x, iw = self._pill_rect(xs, widths)
        container_fill = theme.C("TRACK")
        round_rect(self, 1, 1, w - 1, h - 1, S(10), container_fill, outline=None, width=0)
        pill_fill = theme.C("SURFACE")
        round_rect(self, x, S(3), x + iw, h - S(3), S(8), pill_fill,
                   outline=theme.C("BORDER_SOFT"), width=1)
        if not hasattr(self, "_f_bold"):
            self._f_bold = get_font(
                max(8, round(abs(self.f.cget("size")) / max(1.0, theme.SCALE))), "bold"
            )
        for i, (label, sx, sw) in enumerate(zip(self.items, xs, widths)):
            active = i == self.index
            if active:
                fg = theme.C("TEXT")
                lf = self._f_bold
            else:
                fg = theme.C("TEXT_DIM") if self.hover_index != i else theme.C("TEXT")
                lf = self.f
            self.create_text(sx + sw / 2, h / 2, text=label, fill=fg, font=lf, anchor="center")

    def _animate_index(self):
        if self._anim_job is not None:
            return
        self._anim_from = self._display_pos
        self._anim_start = time.perf_counter()
        self._anim_job = self.after(16, self._anim_step)

    def _anim_step(self):
        if not self.winfo_exists():
            self._anim_job = None
            return
        ratio = min(1.0, (time.perf_counter() - self._anim_start) / 0.22)
        self._display_pos = self._anim_from + (self.index - self._anim_from) * ease_out_cubic(ratio)
        self._render()
        if ratio < 1.0:
            self._anim_job = self.after(16, self._anim_step)
        else:
            self._display_pos = float(self.index)
            self._anim_job = None
            self._render()

    def _motion(self, e):
        xs, widths = self._geom()
        idx = None
        for i, (x, w) in enumerate(zip(xs, widths)):
            if x <= e.x <= x + w:
                idx = i
        if idx != self.hover_index:
            self.hover_index = idx
            self.configure(cursor="hand2" if idx is not None else "")
            self._render()

    def _leave(self, _):
        self.hover_index = None
        self.configure(cursor="")
        self._render()

    def _click(self, e):
        xs, widths = self._geom()
        for i, (x, w) in enumerate(zip(xs, widths)):
            if x <= e.x <= x + w and i != self.index:
                self.set_index(i, notify=True)
                return

    def set_index(self, idx, notify=False, animate=True):
        idx = max(0, min(len(self.items) - 1, int(idx)))
        if idx == self.index and abs(self._display_pos - idx) < 0.01:
            return
        self.index = idx
        if animate and self.winfo_ismapped():
            self._animate_index()
        else:
            self._display_pos = float(idx)
            self._render()
        if notify and self.command:
            self.command(idx)


class Chip(tk.Canvas):
    def __init__(self, master, text, color=None, active=True, command=None,
                 parent_bg=None, font_size=11, height=28, **kw):
        color = color or theme.C("ACCENT")
        pb = parent_bg or _parent_bg(master)
        super().__init__(master, bg=pb, height=S(height), highlightthickness=0, bd=0, **kw)
        self.text = text
        self.color = color
        self.active = active
        self.command = command
        self.f = get_font(font_size)
        w = S(10) + S(7) + self.f.measure(text) + S(10)
        self.configure(width=w, height=S(height))
        self.bind("<Button-1>", lambda e: self.command and self.command())
        self.bind("<Configure>", lambda e: self._render())
        self.bind("<Enter>", lambda e: self.configure(cursor="hand2"))
        self.bind("<Leave>", lambda e: self.configure(cursor=""))

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4:
            return
        self.delete("all")
        fill = SURFACE_2 if self.active else theme.C("SURFACE_2")
        round_rect(self, 1, 1, w - 1, h - 1, S(h / 2), fill,
                   outline=BORDER_SOFT, width=1)
        dot_color = self.color if self.active else TEXT_FAINT
        cy = h / 2
        self.create_oval(S(11) - S(3), cy - S(3), S(11) + S(3), cy + S(3),
                         fill=dot_color, outline="")
        self.create_text(S(10) + S(7) + S(2), cy, text=self.text,
                         fill=TEXT if self.active else TEXT_FAINT, font=self.f, anchor="w")


class ScrollFrame(tk.Frame):
    """Vertically scrollable container; content goes into .inner."""

    def __init__(self, master, bg=None, parent_bg=None, **kw):
        bg = bg or theme.C("SURFACE")
        pb = parent_bg or _parent_bg(master)
        super().__init__(master, bg=pb, **kw)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self._bg = bg
        self.inner.bind("<Configure>", self._on_inner)
        self.canvas.bind("<Configure>", self._on_canvas)
        self._wheel_bound = False
        self.bind("<Enter>", self._bind_wheel, add="+")
        self.bind("<Leave>", self._unbind_wheel, add="+")
        self.bind("<Destroy>", self._on_destroy, add="+")
        self.canvas.bind("<Enter>", self._bind_wheel, add="+")
        self.inner.bind("<Enter>", self._bind_wheel, add="+")

    def _bind_wheel(self, _=None):
        if not self._wheel_bound and self.winfo_exists():
            self._wheel_bound = True
            self.canvas.bind("<MouseWheel>", self._wheel)
            self.inner.bind("<MouseWheel>", self._wheel)
            self.bind("<MouseWheel>", self._wheel)

    def _unbind_wheel(self, _=None):
        if not self._wheel_bound:
            return
        self._wheel_bound = False
        for target in (self.canvas, self.inner, self):
            try:
                if target.winfo_exists():
                    target.unbind("<MouseWheel>")
            except Exception:
                pass

    def _on_destroy(self, event):
        if event.widget is self:
            self._unbind_wheel()

    def _on_inner(self, _):
        bbox = self.canvas.bbox("all")
        if bbox:
            self.canvas.configure(scrollregion=(0, 0, bbox[2], bbox[3]))

    def _on_canvas(self, event):
        self.canvas.itemconfig(self._win, width=event.width)
        self._on_inner(None)

    def _wheel(self, event):
        if not self.winfo_exists():
            return
        try:
            widget = self.winfo_containing(event.x_root, event.y_root)
        except Exception:
            return
        inside = False
        w = widget
        while w is not None:
            if w is self.canvas or w is self.inner or w is self:
                inside = True
                break
            try:
                w = w.master
            except Exception:
                break
        if not inside:
            return
        bbox = self.canvas.bbox("all")
        if not bbox or bbox[3] <= self.canvas.winfo_height():
            return
        self.canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")

    def to_top(self):
        self.canvas.yview_moveto(0)


class FlowFrame(tk.Frame):
    """A frame that lays its children out left-to-right, wrapping as needed."""

    def __init__(self, master, bg=None, gap=6, row_gap=2, **kw):
        bg = bg or theme.C("SURFACE")
        super().__init__(master, bg=bg, **kw)
        self._items = []
        self._gap = S(gap)
        self._rgap = S(row_gap)
        self.bind("<Configure>", self._reflow)

    def add(self, widget):
        self._items.append(widget)
        widget.place(x=0, y=0)
        self.after_idle(self._reflow)

    def clear(self):
        for w in self._items:
            w.destroy()
        self._items = []

    def _reflow(self, _=None):
        w = self.winfo_width()
        if w < 10:
            return
        x = y = rowh = 0
        for item in self._items:
            iw = item.winfo_reqwidth()
            ih = item.winfo_reqheight()
            if x > 0 and x + iw > w:
                x = 0
                y += rowh + self._rgap
                rowh = 0
            item.place(x=x, y=y)
            x += iw + self._gap
            rowh = max(rowh, ih)
        self.configure(height=y + rowh)


class LineChart(tk.Canvas):
    def __init__(self, master, fill=None, parent_bg=None, on_select=None, **kw):
        fill = fill or theme.C("SURFACE")
        pb = parent_bg or _parent_bg(master)
        super().__init__(master, bg=fill, highlightthickness=0, bd=0, **kw)
        self.fill = fill
        self.points = []
        self.series = []
        self.target = None
        self.metric = "time"
        self.on_select = on_select
        self.hover_idx = None
        self.selected_id = None
        self._geom = None
        self.bind("<Configure>", lambda e: self._render())
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", self._leave)
        self.bind("<Button-1>", self._click)

    def set_data(self, points, series, target_min=None, metric="time"):
        self.points = points
        self.series = series
        self.target = target_min
        self.metric = metric
        self.hover_idx = None
        self._render()

    # -------------------------------------------------- geometry
    def _plot_geom(self):
        w, h = self.winfo_width(), self.winfo_height()
        left, right, top, bottom = S(46), S(16), S(18), S(30)
        pw, ph = max(10, w - left - right), max(10, h - top - bottom)
        vals = []
        for s in self.series:
            if s.get("visible"):
                vals.extend(v for v in s["values"] if v is not None)
        if not vals:
            vals = [0, 60]
        lo, hi = min(vals), max(vals)
        if self.target:
            lo, hi = min(lo, self.target), max(hi, self.target)
        pad = 4 if hi - lo < 8 else (hi - lo) * 0.18
        lo, hi = max(0, lo - pad), hi + pad
        step = _nice_step((hi - lo) / 4.0)
        vmin = max(0, math.floor(lo / step) * step)
        vmax = math.ceil(hi / step) * step
        if vmax - vmin < step * 2:
            vmax = vmin + step * 2
        return left, top, pw, ph, vmin, vmax, w, h

    def _x(self, i, n, left, pw):
        if n <= 1:
            return left + pw / 2
        return left + pw * (i / (n - 1))

    def _y(self, v, top, ph, vmin, vmax):
        span = max(1e-6, vmax - vmin)
        return top + ph - ((v - vmin) / span) * ph

    # -------------------------------------------------- rendering
    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 80 or h < 60:
            return
        self.delete("all")
        if not self.points:
            self._empty(w, h)
            return
        left, top, pw, ph, vmin, vmax, w, h = self._plot_geom()
        self._geom = (left, top, pw, ph, vmin, vmax)
        n = len(self.points)

        # horizontal grid + y labels
        step = _nice_step((vmax - vmin) / 4.0)
        value = vmin
        while value <= vmax + 0.01:
            y = self._y(value, top, ph, vmin, vmax)
            self.create_line(left, y, left + pw, y, fill=theme.C("CHART_GRID"))
            self.create_text(left - S(8), y, text=_fmt_axis(value, self.metric), fill=TEXT_FAINT,
                             font=get_font(9), anchor="e")
            value += step
        # baseline
        self.create_line(left, top + ph, left + pw, top + ph, fill=theme.C("CHART_BASELINE"))

        # target line
        if self.target and vmin <= self.target <= vmax:
            ty = self._y(self.target, top, ph, vmin, vmax)
            _dash_line(self, left, ty, left + pw, ty, fill=theme.C("CHART_TARGET_LINE"), dash=(S(4), S(4)))
            target_text = (f"目标 {self.target:g} 分" if self.metric == "score"
                           else f"目标 {fmt(self.target * 60)}")
            self.create_text(left + S(4), ty - S(8), text=target_text,
                             fill=theme.C("CHART_TARGET_TEXT"), font=get_font(9), anchor="w")

        # x labels
        if n <= 8:
            idxs = range(n)
        else:
            k = max(1, n // 5)
            idxs = list(range(0, n, k))
            if idxs[-1] != n - 1:
                idxs.append(n - 1)
        for i in idxs:
            x = self._x(i, n, left, pw)
            self.create_text(x, top + ph + S(12), text=f"#{i + 1}", fill=TEXT_FAINT,
                             font=get_font(9), anchor="n")

        # series lines
        for s in self.series:
            if not s.get("visible"):
                continue
            color = s.get("color", ACCENT)
            width = S(3.0) if s.get("kind") == "total" else S(1.8)
            pts = []
            for i, v in enumerate(s["values"]):
                if v is None:
                    continue
                pts.append((self._x(i, n, left, pw), self._y(v, top, ph, vmin, vmax)))
            if len(pts) >= 2:
                self.create_line([c for p in pts for c in p], fill=color, width=width)
            if n <= 26:
                for i, (x, y) in enumerate(pts):
                    r = S(4.6) if s.get("kind") == "total" else S(3.2)
                    self.create_oval(x - r, y - r, x + r, y + r, fill=color, outline="")

        # value label on the latest available total point
        total = next((s for s in self.series if s.get("kind") == "total" and s.get("visible")), None)
        if total and total["values"]:
            valid = [i for i, v in enumerate(total["values"]) if v is not None]
        else:
            valid = []
        if valid:
            i = valid[-1]
            x, y = self._x(i, n, left, pw), self._y(total["values"][i], top, ph, vmin, vmax)
            label = _fmt_metric(total["values"][i], self.metric)
            tw = get_font(10, "bold").measure(label)
            bx = min(max(x - tw / 2 - S(7), left), left + pw - tw - S(14))
            by = max(y - S(32), top + S(2))
            round_rect(self, bx, by, bx + tw + S(14), by + S(19), S(9), theme.C("SURFACE_3"), outline=BORDER_SOFT)
            self.create_text(bx + tw / 2 + S(7), by + S(9.5), text=label, fill=TEXT,
                             font=get_font(10, "bold"))

        # selected point ring
        if self.selected_id and total and total["values"]:
            idx = next((i for i, p in enumerate(self.points) if p.get("id") == self.selected_id), None)
            if idx is not None and idx < len(total["values"]) and total["values"][idx] is not None:
                x = self._x(idx, n, left, pw)
                y = self._y(total["values"][idx], top, ph, vmin, vmax)
                r = S(9)
                self.create_oval(x - r, y - r, x + r, y + r, outline=theme.C("ACCENT_HOVER"), width=S(2))

        # hover
        if self.hover_idx is not None and 0 <= self.hover_idx < n:
            self._draw_hover(left, top, pw, ph, vmin, vmax, n)

    def _empty(self, w, h):
        cx, cy = w / 2, h / 2
        self.create_line(cx - S(70), cy - S(6), cx + S(70), cy - S(6), fill=theme.C("BORDER"))
        if self.metric == "score":
            self.create_text(cx, cy - S(26), text="这些记录还没有分数", fill=TEXT_DIM, font=get_font(13))
            self.create_text(cx, cy + S(16), text="在右侧详情点「编辑数据」，补上每块的得分即可生成曲线",
                             fill=TEXT_FAINT, font=get_font(10))
        else:
            self.create_text(cx, cy - S(26), text="还没有可绘制的记录", fill=TEXT_DIM, font=get_font(13))
            self.create_text(cx, cy + S(16), text="完成一套计时并保存后，这里会出现你的用时曲线",
                             fill=TEXT_FAINT, font=get_font(10))

    def _draw_hover(self, left, top, pw, ph, vmin, vmax, n):
        i = self.hover_idx
        x = self._x(i, n, left, pw)
        self.create_line(x, top, x, top + ph, fill=theme.C("DOT_MUTED"), dash=(S(2), S(3)))
        rows = []
        for s in self.series:
            if s.get("visible") and s["values"][i] is not None:
                rows.append((s.get("name", ""), _fmt_metric(s["values"][i], self.metric),
                             s.get("color", ACCENT)))
        if not rows:
            return
        f = get_font(10)
        tf = get_font(10, "bold")
        title = (self.points[i].get("title", "") if i < len(self.points) else "") or f"第 {i + 1} 套"
        tw = tf.measure(title)
        bw = max(max(f.measure(f"{a}  {b}") for a, b, _ in rows) + S(34), tw + S(24))
        header_h = S(24)
        bh = S(18) * len(rows) + S(16) + header_h
        bx = x + S(12)
        if bx + bw > left + pw:
            bx = x - bw - S(12)
        bx = max(left + S(2), bx)
        by = top + S(4)
        if by + bh > top + ph:
            by = max(top + S(2), top + ph - bh)
        round_rect(self, bx, by, bx + bw, by + bh, S(9), theme.C("SURFACE_3"), outline=BORDER_SOFT, width=1)
        self.create_text(bx + S(10), by + S(14), text=clip_text(tf, title, int(bw - S(20))),
                         fill=TEXT, font=tf, anchor="w")
        self.create_line(bx + S(8), by + header_h, bx + bw - S(8), by + header_h, fill=BORDER_SOFT)
        yy = by + header_h + S(6)
        for name, val, color in rows:
            self.create_oval(bx + S(10), yy + S(6), bx + S(17), yy + S(13), fill=color, outline="")
            self.create_text(bx + S(24), yy + S(9), text=name, fill=TEXT_DIM, font=f, anchor="w")
            self.create_text(bx + bw - S(10), yy + S(9), text=val, fill=TEXT, font=f, anchor="e")
            yy += S(18)

    def _motion(self, e):
        if not self.points or not self._geom:
            return
        left, top, pw, ph, vmin, vmax = self._geom
        n = len(self.points)
        if e.x < left - S(10) or e.x > left + pw + S(10):
            self._leave(None)
            return
        if n == 1:
            i = 0
        else:
            rel = (e.x - left) / pw
            i = min(n - 1, max(0, int(round(rel * (n - 1)))))
        if i != self.hover_idx:
            self.hover_idx = i
            self.configure(cursor="hand2")
            self._render()

    def _leave(self, _):
        if self.hover_idx is not None:
            self.hover_idx = None
            self.configure(cursor="")
            self._render()

    def _click(self, e):
        if self.hover_idx is not None and 0 <= self.hover_idx < len(self.points):
            p = self.points[self.hover_idx]
            if self.on_select:
                self.on_select(p.get("id"))


def _dash_line(canvas, x1, y1, x2, y2, fill, dash):
    canvas.create_line(x1, y1, x2, y2, fill=fill, dash=dash, width=1)


def _nice_step(raw):
    steps = [1, 2, 5, 10, 15, 20, 30, 60, 120]
    for s in steps:
        if raw <= s:
            return s
    return 180


def _nice_ceiling(raw):
    step = _nice_step(raw / 4.0)
    return math.ceil(raw / step) * step


def _fmt_axis(value, metric):
    if metric == "score":
        return f"{value:.0f}" if abs(value - round(value)) < 0.05 else f"{value:.1f}"
    return _fmt_min_label(value)


def _fmt_metric(value, metric):
    if metric == "score":
        return (f"{float(value):.0f} 分" if abs(float(value) - round(float(value))) < 0.05
                else f"{float(value):.1f} 分")
    return fmt(value * 60)


def _fmt_min_label(value):
    if value == int(value):
        return str(int(value))
    return f"{value:.0f}"


class ModuleRow(tk.Canvas):
    def __init__(self, master, name, color, target_sec, parent_bg=None,
                 on_click=None, on_drag_end=None, height=62, interactive=True,
                 show_grip=True, **kw):
        parent_bg = parent_bg or theme.C("SURFACE")
        super().__init__(master, bg=parent_bg, height=S(height), highlightthickness=0, bd=0, **kw)
        self.name = name
        self.color = color
        self.target = max(1.0, target_sec)
        self.seconds = 0.0
        self._bar_seconds = 0.0
        self._bar_target = 0.0
        self._bar_from = 0.0
        self._bar_start = 0.0
        self._bar_job = None
        self.active = False
        self.hover = False
        self.dragging = False
        self.interactive = interactive
        self.show_grip = bool(interactive and show_grip)
        self.tall = height >= 88
        self._hover_t = 0.0
        self._hover_to = 0.0
        self._hover_from = 0.0
        self._hover_start = 0.0
        self._hover_job = None
        self.on_click = on_click
        self.on_drag_end = on_drag_end
        self._press_xy = None
        self._drag_moved = False
        self.bind("<Configure>", lambda e: self._render())
        if interactive:
            self.bind("<Enter>", self._enter)
            self.bind("<Leave>", self._leave)
            self.bind("<ButtonPress-1>", self._press)
            self.bind("<B1-Motion>", self._motion)
            self.bind("<ButtonRelease-1>", self._release)

    def _press(self, e):
        self._press_xy = (e.x_root, e.y_root)
        self._drag_moved = False

    def _motion(self, e):
        if not self._press_xy:
            return
        if not self.on_drag_end:
            # Click-only rows (timer page) never enter a drag state.
            return
        dx = abs(e.x_root - self._press_xy[0])
        dy = abs(e.y_root - self._press_xy[1])
        if not self._drag_moved and max(dx, dy) > S(5):
            self._drag_moved = True
            self.dragging = True
            self.configure(cursor="fleur")
            self._render()
        elif self._drag_moved:
            self.dragging = True
            self._render()

    def _release(self, e):
        was_drag = self._drag_moved
        self._press_xy = None
        self._drag_moved = False
        self.dragging = False
        self.configure(cursor="hand2" if self.hover else "")
        if was_drag and self.on_drag_end:
            # 先还原本行拖动态，再交给页面重排；重排会重建并销毁本行。
            try:
                self._render()
            except tk.TclError:
                pass
            self.on_drag_end(e.y_root)
            return
        if not was_drag and self.on_click:
            self.on_click()
        self._render()

    def update_data(self, seconds, active=False):
        if abs(seconds - self.seconds) < 0.01 and active == self.active:
            return
        self.seconds = seconds
        self.active = active
        new_bar = max(0.0, min(self.target * 1.08, float(seconds)))
        if abs(new_bar - self._bar_target) > 0.02:
            self._bar_target = new_bar
            self._start_bar_animation()
        self._render()

    def _start_bar_animation(self, duration=0.24):
        self._bar_from = self._bar_seconds
        self._bar_start = time.perf_counter()
        self._bar_duration = duration
        if self._bar_job is None:
            self._bar_job = self.after(16, self._bar_step)

    def _bar_step(self):
        if not self.winfo_exists():
            self._bar_job = None
            return
        ratio = min(1.0, (time.perf_counter() - self._bar_start) / max(0.01, self._bar_duration))
        self._bar_seconds = self._bar_from + (self._bar_target - self._bar_from) * ease_out_cubic(ratio)
        self._render()
        if ratio < 1.0:
            self._bar_job = self.after(16, self._bar_step)
        else:
            self._bar_seconds = self._bar_target
            self._bar_job = None
            self._render()

    def _enter(self, _):
        self.hover = True
        if not self.dragging:
            self.configure(cursor="hand2")
        self._animate_hover(1.0)
        self._render()

    def _leave(self, _):
        self.hover = False
        if not self.dragging:
            self.configure(cursor="")
        self._animate_hover(0.0)
        self._render()

    def _animate_hover(self, target):
        target = float(target)
        self._hover_to = target
        self._hover_from = self._hover_t
        self._hover_start = time.perf_counter()
        if self._hover_job is None:
            self._hover_job = self.after(16, self._hover_step)

    def _hover_step(self):
        if not self.winfo_exists():
            self._hover_job = None
            return
        ratio = min(1.0, (time.perf_counter() - self._hover_start) / 0.14)
        self._hover_t = self._hover_from + (self._hover_to - self._hover_from) * ease_out_cubic(ratio)
        self._render()
        if ratio < 1.0:
            self._hover_job = self.after(16, self._hover_step)
        else:
            self._hover_t = self._hover_to
            self._hover_job = None
            self._render()

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10:
            return
        self.delete("all")
        fill = None
        if self.active:
            fill = theme.C("ROW_ACTIVE_BG")
        elif self.hover or self.dragging or self._hover_t > 0.001:
            fill = blend(theme.C("SURFACE"), theme.C("ROW_HOVER_BG"),
                         max(self._hover_t, 0.55 if self.dragging else 0.0))
        if fill:
            round_rect(self, 1, 1, w - 1, h - 1, S(12), fill, outline=None)
        if self.dragging:
            round_rect(self, 1, 1, w - 1, h - 1, S(12), fill or theme.C("ROW_HOVER_BG"),
                       outline=theme.C("ACCENT"), width=1)
        if self.active:
            round_rect(self, 2, S(11), S(5), h - S(11), S(2), theme.C("ACCENT"), outline="")

        if not self.active:
            self.create_line(S(8), h - 1, w - S(8), h - 1, fill=theme.C("BORDER_SOFT"))

        # small drag grip (only when rows are actually draggable)
        if self.show_grip:
            self.create_text(S(10), S(31), text="⋮", fill=theme.C("TEXT_FAINT"),
                             font=get_font(12), anchor="center")

        dot_x, dot_y = S(26), S(36) if self.tall else S(25)
        self.create_oval(dot_x - S(4), dot_y - S(4), dot_x + S(4), dot_y + S(4),
                         fill=self.color, outline="")
        name_font = get_font(13.5, "bold" if self.active else "normal")
        name = clip_text(name_font, self.name, w - S(142))
        self.create_text(S(38), dot_y - S(1), text=name,
                         fill=TEXT if self.active else theme.C("ROW_INACTIVE_TEXT"), font=name_font, anchor="w")
        sub_y = S(63) if self.tall else S(46)
        self.create_text(S(38), sub_y, text=f"目标 {fmt(self.target)}", fill=TEXT_FAINT,
                         font=get_font(9.5), anchor="w")

        elapsed = fmt(self.seconds)
        over = self.seconds > self.target
        tf = get_font(18, "bold", FONT_MONO)
        self.create_text(w - S(16), dot_y + S(2), text=elapsed,
                         fill=AMBER if over else (theme.C("ACCENT_TEXT") if self.active else TEXT),
                         font=tf, anchor="e")
        if over:
            self.create_text(w - S(16), sub_y, text=f"超 {fmt(self.seconds - self.target)}",
                             fill=AMBER, font=get_font(9), anchor="e")

        bar_x1, bar_x2, bar_y = S(38), w - S(16), h - S(13)
        round_rect(self, bar_x1, bar_y, bar_x2, bar_y + S(4), S(2), theme.C("TRACK"))
        ratio = max(0.0, min(1.0, self._bar_seconds / self.target))
        if ratio > 0:
            fill = AMBER if over else self.color
            round_rect(self, bar_x1, bar_y, bar_x1 + max(S(4), (bar_x2 - bar_x1) * ratio),
                       bar_y + S(4), S(2), fill)
        if self.active and ratio > 0.02:
            # breathing marker at the head of the progress bar
            x = bar_x1 + (bar_x2 - bar_x1) * ratio
            round_rect(self, x - S(2), bar_y - S(1), x + S(2), bar_y + S(5),
                       S(2), self.color, outline="")


class BarsPanel(tk.Canvas):
    """Compact horizontal breakdown bars drawn inside one canvas."""

    def __init__(self, master, fill=None, parent_bg=None, **kw):
        fill = fill or theme.C("SURFACE")
        pb = parent_bg or _parent_bg(master)
        super().__init__(master, bg=fill, highlightthickness=0, bd=0, **kw)
        self.items = []
        self.fill_color = fill
        self.bind("<Configure>", lambda e: self._render())

    def set_items(self, items):
        sig = tuple((i.get("name"), round(i.get("seconds", 0), 1), i.get("active", False))
                    for i in items)
        if sig == getattr(self, "_sig", None):
            return
        self._sig = sig
        self.items = items
        self._render()

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 20 or h < 10:
            return
        self.delete("all")
        if not self.items:
            self.create_text(w / 2, h / 2, text="开始计时后显示分段用时", fill=TEXT_FAINT,
                             font=get_font(10), anchor="center")
            return
        n = len(self.items)
        row_h = min(S(42), h / n)
        max_sec = max([i.get("seconds", 0) for i in self.items] + [1.0])
        bar_h = S(5)
        for idx, item in enumerate(self.items):
            y = idx * row_h + S(6)
            name_f = get_font(10.5, "bold" if item.get("active") else "normal")
            sec_f = get_font(10.5, "bold", FONT_MONO)
            self.create_oval(S(3), y + S(2), S(10), y + S(9), fill=item.get("color", ACCENT), outline="")
            name = clip_text(name_f, item.get("name", ""), w - S(110))
            self.create_text(S(16), y + S(5.5), text=name, fill=TEXT if item.get("active") else TEXT_DIM,
                             font=name_f, anchor="w")
            sec = item.get("seconds", 0)
            self.create_text(w - S(2), y + S(5.5), text=fmt(sec), fill=TEXT if sec else TEXT_FAINT,
                             font=sec_f, anchor="e")
            bar_y = y + S(18)
            round_rect(self, S(3), bar_y, w - S(2), bar_y + bar_h, S(2), theme.C("TRACK"))
            ratio = sec / max_sec if max_sec else 0
            if ratio > 0:
                round_rect(self, S(3), bar_y, max(S(3) + bar_h, S(3) + (w - S(5)) * ratio),
                           bar_y + bar_h, S(2), item.get("color", ACCENT))


class Toast:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, bg=theme.C("BG"), highlightthickness=0, bd=0, height=S(48))
        self._job = None
        self._anim_job = None
        self._current = None

    def show(self, message, kind="info"):
        colors = {
            "info": (theme.C("SURFACE_3"), theme.C("TEXT"), theme.C("ACCENT")),
            "ok": (theme.C("SURFACE_3"), theme.C("TEXT"), theme.C("MINT")),
            "warn": (theme.C("TOAST_WARN_BG"), theme.C("TEXT"), theme.C("AMBER")),
            "error": (theme.C("TOAST_ERR_BG"), theme.C("TEXT"), theme.C("DANGER")),
        }
        bg, fg, dot = colors.get(kind, colors["info"])
        f = get_font(12)
        w = f.measure(message) + S(60)
        h = S(44)
        self.canvas.configure(width=w, height=h)
        self.canvas.delete("all")
        round_rect(self.canvas, 1, 1, w - 1, h - 1, S(12), bg, outline=theme.C("BORDER_SOFT"), width=1)
        self.canvas.create_oval(S(16), h / 2 - S(3), S(22), h / 2 + S(3), fill=dot, outline="")
        self.canvas.create_text(S(32), h / 2, text=message, fill=fg, font=f, anchor="w")
        self.canvas.place(relx=0.5, y=S(72), anchor="n")
        self.canvas.tk.call("raise", self.canvas._w)
        if self._job:
            self.root.after_cancel(self._job)
            self._job = None
        if self._anim_job:
            self.root.after_cancel(self._anim_job)
            self._anim_job = None
        self._current = message
        self._animate_y(S(84), 0.18, hide_after=False, start_y=S(72))
        self._job = self.root.after(2400, self._hide)

    def _animate_y(self, target_y, duration, hide_after=False, start_y=None):
        if self._anim_job:
            try:
                self.root.after_cancel(self._anim_job)
            except Exception:
                pass
            self._anim_job = None
        if start_y is None:
            try:
                start_y = self.canvas.winfo_y()
            except Exception:
                start_y = S(84)
        start = time.perf_counter()
        self._anim_target = target_y
        self._anim_hide = hide_after

        def step():
            if not self.canvas.winfo_exists():
                return
            ratio = min(1.0, (time.perf_counter() - start) / max(0.01, duration))
            y = start_y + (target_y - start_y) * ease_out_cubic(ratio)
            self.canvas.place(relx=0.5, y=int(y), anchor="n")
            if ratio < 1.0:
                self._anim_job = self.root.after(16, step)
            else:
                self._anim_job = None
                if self._anim_hide:
                    self.canvas.place_forget()

        step()

    def _hide(self):
        self._job = None
        if self._anim_job:
            try:
                self.root.after_cancel(self._anim_job)
            except Exception:
                pass
            self._anim_job = None
        if not self.canvas.winfo_ismapped():
            self.canvas.place_forget()
            self._current = None
            return
        self._animate_y(S(72), 0.16, hide_after=True, start_y=S(84))
        self._current = None


class TextDialog(tk.Toplevel):
    def __init__(self, parent, title, message, initial="", ok_text="确定", danger=False,
                 with_entry=True):
        super().__init__(parent)
        self.result = None
        self.with_entry = with_entry
        self.configure(bg=BG)
        self.title(title)
        self.resizable(False, False)
        self.transient(parent)
        frame = tk.Frame(self, bg=SURFACE, padx=S(22), pady=S(20))
        frame.pack(fill="both", expand=True, padx=1, pady=1)
        tk.Label(frame, text=title, bg=SURFACE, fg=TEXT, font=get_font(15, "bold"),
                 anchor="w").pack(fill="x")
        tk.Label(frame, text=message, bg=SURFACE, fg=TEXT_DIM, font=get_font(10.5),
                 anchor="w", justify="left", wraplength=S(340)).pack(fill="x", pady=(S(8), S(14)))
        self.entry = None
        if with_entry:
            self.entry = RoundedEntry(frame, width=360, height=42, font_size=12)
            self.entry.pack(fill="x")
            self.entry.set(initial)
            self.entry.entry.select_range(0, "end")
        row = tk.Frame(frame, bg=SURFACE)
        row.pack(fill="x", pady=(S(16), 0))
        PillButton(row, ok_text, command=self._ok,
                   variant="danger" if danger else "primary", height=36, font_size=12,
                   parent_bg=SURFACE).pack(side="right")
        PillButton(row, "取消", command=self._cancel, variant="ghost", height=36, font_size=12,
                   parent_bg=SURFACE).pack(side="right", padx=(0, S(8)))
        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self._cancel())
        if self.entry:
            self.entry.entry.focus_set()
        else:
            self.focus_set()
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{px + (pw - w) // 2}+{py + (ph - h) // 2}")
        self.grab_set()
        self.wait_window()

    def _ok(self):
        if self.with_entry and self.entry:
            self.result = self.entry.get().strip() or ""
        else:
            self.result = True
        self.destroy()

    def _cancel(self):
        self.result = None
        self.destroy()


def ask_text(parent, title, message, initial=""):
    return TextDialog(parent, title, message, initial).result


def confirm(parent, title, message, ok_text="确定", danger=False):
    return bool(TextDialog(parent, title, message, ok_text=ok_text, danger=danger,
                           with_entry=False).result)


class ToggleSwitch(tk.Canvas):
    """iOS-style on/off switch with a short eased slide."""

    def __init__(self, master, value=False, command=None, width=48, height=28,
                 parent_bg=None, **kw):
        pb = parent_bg or _parent_bg(master)
        super().__init__(master, bg=pb, width=S(width), height=S(height),
                         highlightthickness=0, bd=0, **kw)
        self.value = bool(value)
        self.command = command
        self._t = 1.0 if self.value else 0.0
        self._from = self._t
        self._start = 0.0
        self._job = None
        self.configure(cursor="hand2")
        self.bind("<Button-1>", self._click)
        self.bind("<Configure>", lambda e: self._render())
        self._render()

    def set(self, value, notify=False):
        value = bool(value)
        if value == self.value:
            self._render()
            return
        self.value = value
        self._from = self._t
        self._start = time.perf_counter()
        if self._job is None:
            self._job = self.after(16, self._step)
        if notify and self.command:
            self.command(self.value)

    def _click(self, _):
        self.set(not self.value, notify=True)

    def _step(self):
        if not self.winfo_exists():
            self._job = None
            return
        ratio = min(1.0, (time.perf_counter() - self._start) / 0.18)
        target = 1.0 if self.value else 0.0
        self._t = self._from + (target - self._from) * ease_out_cubic(ratio)
        self._render()
        if ratio < 1.0:
            self._job = self.after(16, self._step)
        else:
            self._t = target
            self._job = None
            self._render()

    def _render(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10:
            return
        self.delete("all")
        track = blend(theme.C("TRACK"), theme.C("MINT"), self._t)
        round_rect(self, 1, 1, w - 1, h - 1, S(h / 2), track,
                   outline=blend(theme.C("BORDER_SOFT"), theme.C("MINT"), self._t), width=1)
        knob = h - S(6)
        y = S(3)
        x = S(3) + (w - S(6) - knob) * self._t
        self.create_oval(x, y, x + knob, y + knob,
                         fill=theme.C("WHITE"), outline="")

