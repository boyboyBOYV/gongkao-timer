"""Theme, DPI scaling and small drawing helpers for the KaoGong timer app.

The blue-white palette is the only one now.  ``set_mode`` is kept so older
call sites still work, and ``apply_mode`` turns into a no-op repaint.
"""
import ctypes
import math
import sys

# ---------------------------------------------------------------- DPI scaling


def _applied_dpi() -> int:
    """Windows stores the desktop scaling here even when the process DPI
    awareness call is rejected (frozen builds often ship their own manifest)."""
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Control Panel\Desktop\WindowMetrics",
        )
        try:
            value, _ = winreg.QueryValueEx(key, "AppliedDPI")
        finally:
            key.Close()
        return int(value)
    except Exception:
        return 96


def _init_dpi() -> float:
    if not sys.platform.startswith("win"):
        return 1.0
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
    try:
        dpi = int(ctypes.windll.user32.GetDpiForSystem())
    except Exception:
        dpi = 96
    dpi = max(dpi, _applied_dpi())
    return max(1.0, min(3.0, dpi / 96.0))


SCALE = _init_dpi()


def S(v: float) -> int:
    """Scale a design pixel value to the current display DPI."""
    return int(round(v * SCALE))


# ---------------------------------------------------------------- palettes

# Every value is unique inside a palette.  That makes a colour -> colour
# mapping unambiguous when existing canvases and widgets are repainted.
LIGHT = {
    "BG": "#F2F2F7",
    "HEADER": "#F9F9FB",
    "SURFACE": "#FFFFFF",
    "SURFACE_2": "#F2F2F6",
    "SURFACE_3": "#E5E5EA",
    "INPUT": "#F5F5F8",
    "BORDER": "#D1D1D6",
    "BORDER_SOFT": "#E6E6EB",
    "TEXT": "#1D1D1F",
    "TEXT_DIM": "#515154",
    "TEXT_FAINT": "#8E8E93",
    "ACCENT": "#007AFF",
    "ACCENT_HOVER": "#1A88FF",
    "ACCENT_PRESS": "#0062CC",
    "ACCENT_SOFT": "#EAF3FF",
    "ACCENT_TEXT": "#006EE6",
    "ACCENT_INK": "#FCFCFF",
    "MINT": "#34C759",
    "AMBER": "#FF9500",
    "DANGER": "#FF3B30",
    "PURPLE": "#AF52DE",
    "CYAN": "#32ADE6",
    "PINK": "#FF2D55",
    "GREEN": "#28CD41",
    "WHITE": "#FDFDFE",
    "GHOST_PRESS": "#DCDCE2",
    "SOFT_HOVER": "#DCEBFF",
    "SOFT_PRESS": "#CCE2FF",
    "SOFT_TEXT": "#0061C9",
    "SOFT_OUTLINE": "#B3D4FF",
    "DANGER_BG": "#FFF1F0",
    "DANGER_HOVER": "#FFE5E3",
    "DANGER_PRESS": "#FFD6D3",
    "DANGER_OUTLINE": "#F5B5B0",
    "MINT_BG": "#EAF8EE",
    "MINT_HOVER": "#DCF3E3",
    "MINT_PRESS": "#CBEBD5",
    "MINT_OUTLINE": "#A8DEB8",
    "DISABLED_BG": "#EFEFF4",
    "DISABLED_FG": "#AEAEB2",
    "ROW_ACTIVE_BG": "#EDF5FF",
    "ROW_ACTIVE_BORDER": "#BFD9FF",
    "ROW_HOVER_BG": "#F6F6F9",
    "ROW_INACTIVE_TEXT": "#2C2C2E",
    "TRACK": "#E3E3E8",
    "CHART_GRID": "#ECECF0",
    "CHART_BASELINE": "#D2D2D8",
    "CHART_TARGET_LINE": "#FF9F0A",
    "CHART_TARGET_TEXT": "#B35C00",
    "TARGET_TICK": "#CC7700",
    "CHART_TOTAL": "#1C1C1E",
    "TOAST_WARN_BG": "#FFF5E0",
    "TOAST_ERR_BG": "#FFECEB",
    "TAG": "#6E6E73",
    "KEY_HINT": "#48484A",
    "VERSION_TEXT": "#8D8D92",
    "DOT_MUTED": "#C7C7CC",
    "SHADOW": "#E4E4EA",
    "SHADOW_SOFT": "#ECECF1",
    "M0": "#FF9400",
    "M1": "#0079FF",
    "M2": "#AE52DD",
    "M3": "#30B0C7",
    "M4": "#33C758",
    "M5": "#8F8F94",
    "M6": "#FF2D54",
    "M7": "#5856D6",
}

PALETTES = {"light": LIGHT}
MODE = "light"


def _install_palette(mode):
    global MODE, MODULE_COLORS
    MODE = mode
    for key, value in PALETTES[mode].items():
        globals()[key] = value
    MODULE_COLORS = [M0, M1, M2, M3, M4, M5, M6, M7]


_install_palette("light")


def C(key: str) -> str:
    """Return the current value of a semantic colour."""
    return PALETTES.get(MODE, LIGHT).get(key, key)


def _rgb(color: str):
    color = str(color or "").strip().lstrip("#")
    if len(color) == 3:
        color = "".join(ch * 2 for ch in color)
    if len(color) != 6:
        return None
    try:
        return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def blend(color_a: str, color_b: str, t: float) -> str:
    """Blend two hex colours; used for short, cheap hover transitions."""
    ca, cb = _rgb(color_a), _rgb(color_b)
    if ca is None:
        return color_b
    if cb is None:
        return color_a
    t = max(0.0, min(1.0, float(t)))
    return "#" + "".join(f"{round(a + (b - a) * t):02X}" for a, b in zip(ca, cb))


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, float(t)))
    return 1.0 - (1.0 - t) ** 3


def sync_imports():
    """Push the current palette into modules that used ``from theme import ...``.

    Python's ``from x import name`` binds a copy into the importing module's
    globals.  Functions look that name up at call time, so replacing the
    module global is enough for every subsequent redraw.
    """
    palette = PALETTES[MODE]
    for mod_name in ("widgets", "timer_page", "records_page", "settings_page",
                     "focus_page", "focus_guard", "gk_timer", "__main__"):
        mod = sys.modules.get(mod_name)
        if mod is None:
            continue
        for key, value in palette.items():
            if hasattr(mod, key):
                try:
                    setattr(mod, key, value)
                except Exception:
                    pass
        if hasattr(mod, "MODULE_COLORS"):
            try:
                setattr(mod, "MODULE_COLORS", MODULE_COLORS)
            except Exception:
                pass


def set_mode(mode: str):
    """Change the active palette without repainting existing widgets."""
    if mode not in PALETTES:
        mode = "light"
    _install_palette(mode)
    sync_imports()


# ---------------------------------------------------------------- repaint

_COLOR_OPTIONS = {
    "background", "foreground", "fg", "bg", "activebackground", "activeforeground",
    "disabledbackground", "disabledforeground", "highlightbackground",
    "highlightcolor", "insertbackground", "selectbackground", "selectforeground",
    "troughcolor", "readonlybackground", "inactivebackground", "inactiveforeground",
    "bordercolor", "lightcolor", "darkcolor",
}

_OWN_COLOR_ATTRS = ("fill", "fill_color", "color", "_bg", "items", "series",
                    "modules", "run")


def _map_value(value, mapping):
    if isinstance(value, str):
        return mapping.get(value.lower(), value)
    if isinstance(value, list):
        return [_map_value(v, mapping) for v in value]
    if isinstance(value, dict):
        return {k: _map_value(v, mapping) for k, v in value.items()}
    if isinstance(value, tuple):
        return tuple(_map_value(v, mapping) for v in value)
    return value


def _recolor_tree(widget, mapping):
    import tkinter as tk

    try:
        keys = widget.keys()
    except Exception:
        keys = ()
    for opt in _COLOR_OPTIONS:
        if opt not in keys:
            continue
        try:
            old = str(widget.cget(opt))
        except Exception:
            continue
        new = mapping.get(old.lower())
        if not new:
            continue
        try:
            widget.configure(**{opt: new})
        except Exception:
            pass

    for attr in _OWN_COLOR_ATTRS:
        if attr not in getattr(widget, "__dict__", {}):
            continue
        try:
            old = getattr(widget, attr)
            new = _map_value(old, mapping)
            if new != old:
                setattr(widget, attr, new)
        except Exception:
            pass

    if isinstance(widget, tk.Canvas):
        for item in widget.find_all():
            for opt in ("fill", "outline"):
                try:
                    old = str(widget.itemcget(item, opt))
                except Exception:
                    continue
                new = mapping.get(old.lower())
                if not new:
                    continue
                try:
                    widget.itemconfigure(item, **{opt: new})
                except Exception:
                    pass

    for child in widget.winfo_children():
        _recolor_tree(child, mapping)


def apply_mode(mode: str, root=None):
    """Switch palette and, when ``root`` is given, repaint the live UI."""
    if mode not in PALETTES:
        mode = "light"
    old_palette = PALETTES[MODE]
    new_palette = PALETTES[mode]
    mapping = {}
    for key, new_value in new_palette.items():
        mapping[str(old_palette[key]).lower()] = new_value
    set_mode(mode)
    if root is not None:
        try:
            _recolor_tree(root, mapping)
        except Exception:
            pass


# ---------------------------------------------------------------- fonts

FONT_UI = "Microsoft YaHei UI"
FONT_MONO = "Consolas"
FONT_DISPLAY = "Segoe UI Variable Display"


def font(size: float, weight: str = "normal", family: str = FONT_UI):
    return (family, -S(size), weight)


def mono(size: float, weight: str = "normal"):
    return (FONT_MONO, -S(size), weight)


# ---------------------------------------------------------------- time helpers


def fmt(seconds: float, force_hours: bool = False) -> str:
    seconds = int(round(max(0.0, seconds)))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h or force_hours:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def fmt_hms(seconds: float) -> str:
    return fmt(seconds, force_hours=True) if seconds >= 3600 else fmt(seconds)


def fmt_delta(seconds: float) -> str:
    sign = "+" if seconds >= 0 else "-"
    return sign + fmt(abs(seconds))


def minutes_of(seconds: float) -> float:
    return seconds / 60.0


# ---------------------------------------------------------------- drawing helpers


def rr_points(x1, y1, x2, y2, r, steps=10):
    r = max(0, min(r, abs(x2 - x1) / 2, abs(y2 - y1) / 2))
    pts = []
    corners = (
        (x2 - r, y1 + r, -90),
        (x2 - r, y2 - r, 0),
        (x1 + r, y2 - r, 90),
        (x1 + r, y1 + r, 180),
    )
    for cx, cy, start in corners:
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def round_rect(canvas, x1, y1, x2, y2, r, fill, outline=None, width=1, tags=()):
    pts = rr_points(x1, y1, x2, y2, r)
    flat = [c for p in pts for c in p]
    kw = {}
    if outline:
        kw["outline"] = outline
        kw["width"] = width
    else:
        kw["outline"] = ""
    return canvas.create_polygon(flat, fill=fill, tags=tags, **kw)


def text_width(font_obj, text: str) -> int:
    return font_obj.measure(text)


def clip_text(font_obj, text: str, max_width: int) -> str:
    if font_obj.measure(text) <= max_width:
        return text
    ell = "…"
    while text and font_obj.measure(text + ell) > max_width:
        text = text[:-1]
    return text + ell
