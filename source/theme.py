"""Theme, DPI scaling and small drawing helpers for the KaoGong timer app.

Dark is the default palette.  ``set_mode`` swaps every semantic colour and
``apply_mode`` additionally repaints the already-built Tk widget tree, so the
day/night switch does not reset the timer or discard unsaved settings.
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
DARK = {
    "BG": "#0D1016",
    "HEADER": "#10141B",
    "SURFACE": "#151A23",
    "SURFACE_2": "#1A202B",
    "SURFACE_3": "#222A36",
    "INPUT": "#181E29",
    "BORDER": "#29313F",
    "BORDER_SOFT": "#212834",
    "TEXT": "#E8EDF5",
    "TEXT_DIM": "#A3ADBE",
    "TEXT_FAINT": "#7F899D",
    "ACCENT": "#5B8DFF",
    "ACCENT_HOVER": "#7BA7FF",
    "ACCENT_PRESS": "#4775E6",
    "ACCENT_SOFT": "#172542",
    "MINT": "#2DD4A0",
    "AMBER": "#F3B64B",
    "DANGER": "#FF6B86",
    "PURPLE": "#A78BFA",
    "CYAN": "#45C7F5",
    "PINK": "#FF86A8",
    "GREEN": "#A3D65C",
    "WHITE": "#FFFFFF",
    "GHOST_PRESS": "#2B3444",
    "SOFT_HOVER": "#1F2D4C",
    "SOFT_PRESS": "#253A60",
    "SOFT_TEXT": "#ACC8FF",
    "SOFT_OUTLINE": "#2E436B",
    "DANGER_BG": "#2A1A22",
    "DANGER_HOVER": "#37212A",
    "DANGER_PRESS": "#432832",
    "DANGER_OUTLINE": "#4A2E3A",
    "MINT_BG": "#122A25",
    "MINT_HOVER": "#17362F",
    "MINT_PRESS": "#1C4239",
    "MINT_OUTLINE": "#225144",
    "DISABLED_BG": "#181E28",
    "DISABLED_FG": "#5A6578",
    "ROW_ACTIVE_BG": "#1A2740",
    "ROW_ACTIVE_BORDER": "#2D4160",
    "ROW_HOVER_BG": "#1B222E",
    "ROW_INACTIVE_TEXT": "#C8D0E0",
    "TRACK": "#242B38",
    "CHART_GRID": "#1F2632",
    "CHART_BASELINE": "#303949",
    "CHART_TARGET_LINE": "#8C7333",
    "CHART_TARGET_TEXT": "#D4AE58",
    "TARGET_TICK": "#8A7338",
    "CHART_TOTAL": "#F1F4FA",
    "TOAST_WARN_BG": "#332617",
    "TOAST_ERR_BG": "#3A1E27",
    "TAG": "#8FAFDF",
    "KEY_HINT": "#8B97AA",
    "VERSION_TEXT": "#6F7A8D",
    "DOT_MUTED": "#3A4356",
    "SHADOW": "#080A0F",
    "SHADOW_SOFT": "#0A0D13",
}

LIGHT = {
    "BG": "#F3F6FA",
    "HEADER": "#FBFCFE",
    "SURFACE": "#FDFEFF",
    "SURFACE_2": "#F5F8FC",
    "SURFACE_3": "#ECF1F8",
    "INPUT": "#F9FBFF",
    "BORDER": "#DDE4ED",
    "BORDER_SOFT": "#E8EDF4",
    "TEXT": "#162033",
    "TEXT_DIM": "#4F5B6C",
    "TEXT_FAINT": "#646E7F",
    "ACCENT": "#2F5FE8",
    "ACCENT_HOVER": "#4775F4",
    "ACCENT_PRESS": "#244BC0",
    "ACCENT_SOFT": "#E9F0FE",
    "MINT": "#0E9D77",
    "AMBER": "#A8620A",
    "DANGER": "#D92D20",
    "PURPLE": "#7C3AED",
    "CYAN": "#0284C7",
    "PINK": "#DB2777",
    "GREEN": "#4D7C0F",
    "WHITE": "#FFFFFF",
    "GHOST_PRESS": "#D7E0EC",
    "SOFT_HOVER": "#DFEAFC",
    "SOFT_PRESS": "#CCDDF9",
    "SOFT_TEXT": "#1E51B8",
    "SOFT_OUTLINE": "#C3D8F5",
    "DANGER_BG": "#FBE9ED",
    "DANGER_HOVER": "#F6D5DC",
    "DANGER_PRESS": "#F1C2CC",
    "DANGER_OUTLINE": "#E9AEB9",
    "MINT_BG": "#E6F7F1",
    "MINT_HOVER": "#D8F2E9",
    "MINT_PRESS": "#C6EBDD",
    "MINT_OUTLINE": "#A8DCC9",
    "DISABLED_BG": "#EDF1F6",
    "DISABLED_FG": "#9AA4B4",
    "ROW_ACTIVE_BG": "#EEF4FF",
    "ROW_ACTIVE_BORDER": "#C4D6F7",
    "ROW_HOVER_BG": "#F7FAFE",
    "ROW_INACTIVE_TEXT": "#374356",
    "TRACK": "#E7EDF5",
    "CHART_GRID": "#E5EBF3",
    "CHART_BASELINE": "#D2DBE7",
    "CHART_TARGET_LINE": "#D4A24C",
    "CHART_TARGET_TEXT": "#805C10",
    "TARGET_TICK": "#B08A3A",
    "CHART_TOTAL": "#1D2736",
    "TOAST_WARN_BG": "#FFF4E2",
    "TOAST_ERR_BG": "#FDE8ED",
    "TAG": "#1E4FB8",
    "KEY_HINT": "#5A6578",
    "VERSION_TEXT": "#707A8C",
    "DOT_MUTED": "#A6B0C0",
    "SHADOW": "#DFE6F0",
    "SHADOW_SOFT": "#E9EEF5",
}

PALETTES = {"dark": DARK, "light": LIGHT}
MODE = "dark"


def _install_palette(mode):
    global MODE, MODULE_COLORS
    MODE = mode
    for key, value in PALETTES[mode].items():
        globals()[key] = value
    MODULE_COLORS = [ACCENT, MINT, AMBER, DANGER, PURPLE, CYAN, PINK, GREEN]


_install_palette("dark")


def C(key: str) -> str:
    """Return the current value of a semantic colour."""
    return PALETTES.get(MODE, DARK).get(key, key)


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
        mode = "dark"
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
        mode = "dark"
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
