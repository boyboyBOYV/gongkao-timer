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
    "BG": "#141210",
    "HEADER": "#191512",
    "SURFACE": "#1B1714",
    "SURFACE_2": "#221D18",
    "SURFACE_3": "#2D271F",
    "INPUT": "#201B16",
    "BORDER": "#4A4036",
    "BORDER_SOFT": "#2E2821",
    "TEXT": "#F2ECE3",
    "TEXT_DIM": "#C9C0B4",
    "TEXT_FAINT": "#948A7D",
    "ACCENT": "#C03222",
    "ACCENT_HOVER": "#C93A2A",
    "ACCENT_PRESS": "#A42617",
    "ACCENT_SOFT": "#381D16",
    "ACCENT_TEXT": "#F05B45",
    "ACCENT_INK": "#FBF3E8",
    "MINT": "#96AB8C",
    "AMBER": "#F2644C",
    "DANGER": "#E4513B",
    "PURPLE": "#B9A48F",
    "CYAN": "#9D9083",
    "PINK": "#C58D67",
    "GREEN": "#CDB68D",
    "WHITE": "#FFFDF8",
    "GHOST_PRESS": "#332D25",
    "SOFT_HOVER": "#2A251F",
    "SOFT_PRESS": "#332A22",
    "SOFT_TEXT": "#F4745E",
    "SOFT_OUTLINE": "#6B3528",
    "DANGER_BG": "#3D1D16",
    "DANGER_HOVER": "#45241B",
    "DANGER_PRESS": "#52291E",
    "DANGER_OUTLINE": "#73402F",
    "MINT_BG": "#26301F",
    "MINT_HOVER": "#2E3A27",
    "MINT_PRESS": "#37452F",
    "MINT_OUTLINE": "#4A5C3E",
    "DISABLED_BG": "#1C1713",
    "DISABLED_FG": "#968C7F",
    "ROW_ACTIVE_BG": "#2E1D16",
    "ROW_ACTIVE_BORDER": "#5B3527",
    "ROW_HOVER_BG": "#221E1A",
    "ROW_INACTIVE_TEXT": "#D8D0C5",
    "TRACK": "#3A322A",
    "CHART_GRID": "#2B251F",
    "CHART_BASELINE": "#54483C",
    "CHART_TARGET_LINE": "#8C4A37",
    "CHART_TARGET_TEXT": "#E59A85",
    "TARGET_TICK": "#8A4A37",
    "CHART_TOTAL": "#F7F1E8",
    "TOAST_WARN_BG": "#3A2A1E",
    "TOAST_ERR_BG": "#42211A",
    "TAG": "#CBB89B",
    "KEY_HINT": "#8F8578",
    "VERSION_TEXT": "#7C7265",
    "DOT_MUTED": "#3F3931",
    "SHADOW": "#080706",
    "SHADOW_SOFT": "#0B0907",
    "M0": "#DF422D",
    "M1": "#D0B78E",
    "M2": "#A7B29A",
    "M3": "#8FA3AD",
    "M4": "#C08A63",
    "M5": "#B4A08C",
    "M6": "#9C8E7E",
    "M7": "#E8DFD2",
}

LIGHT = {
    "BG": "#F2EDE4",
    "HEADER": "#F7F2E9",
    "SURFACE": "#FAF6EE",
    "SURFACE_2": "#F1EADF",
    "SURFACE_3": "#E7DDCF",
    "INPUT": "#FBF7F0",
    "BORDER": "#D2C6B5",
    "BORDER_SOFT": "#E3D9CA",
    "TEXT": "#1C1813",
    "TEXT_DIM": "#4A4238",
    "TEXT_FAINT": "#6E6457",
    "ACCENT": "#B02418",
    "ACCENT_HOVER": "#C03222",
    "ACCENT_PRESS": "#931D12",
    "ACCENT_SOFT": "#F7DED7",
    "ACCENT_TEXT": "#A42617",
    "ACCENT_INK": "#FFF8EF",
    "MINT": "#55694C",
    "AMBER": "#9E2A1B",
    "DANGER": "#8F2015",
    "PURPLE": "#7A6452",
    "CYAN": "#596D63",
    "PINK": "#9A5B40",
    "GREEN": "#70603F",
    "WHITE": "#FFFDF8",
    "GHOST_PRESS": "#DED2C1",
    "SOFT_HOVER": "#F0D9D2",
    "SOFT_PRESS": "#EAC8BF",
    "SOFT_TEXT": "#9B2417",
    "SOFT_OUTLINE": "#D9A292",
    "DANGER_BG": "#F9E1DA",
    "DANGER_HOVER": "#F1D0C7",
    "DANGER_PRESS": "#EAC0B5",
    "DANGER_OUTLINE": "#D09480",
    "MINT_BG": "#E2E6DA",
    "MINT_HOVER": "#D7DDCC",
    "MINT_PRESS": "#CBD3BE",
    "MINT_OUTLINE": "#B6C2A9",
    "DISABLED_BG": "#EFE8DC",
    "DISABLED_FG": "#655B4F",
    "ROW_ACTIVE_BG": "#F8E0D8",
    "ROW_ACTIVE_BORDER": "#D6A091",
    "ROW_HOVER_BG": "#F5EFE5",
    "ROW_INACTIVE_TEXT": "#33302A",
    "TRACK": "#D9CDBB",
    "CHART_GRID": "#EBE1D4",
    "CHART_BASELINE": "#CCC0AE",
    "CHART_TARGET_LINE": "#C08E78",
    "CHART_TARGET_TEXT": "#8A3A28",
    "TARGET_TICK": "#B0765F",
    "CHART_TOTAL": "#241F19",
    "TOAST_WARN_BG": "#F7E8D2",
    "TOAST_ERR_BG": "#F8DDD5",
    "TAG": "#6C5A47",
    "KEY_HINT": "#5C5348",
    "VERSION_TEXT": "#7C7265",
    "DOT_MUTED": "#C9BDAB",
    "SHADOW": "#DFD5C6",
    "SHADOW_SOFT": "#E8DFD2",
    "M0": "#B53222",
    "M1": "#8A6A2F",
    "M2": "#5E7054",
    "M3": "#486774",
    "M4": "#8A5638",
    "M5": "#6E5B4A",
    "M6": "#7C6F60",
    "M7": "#2B2620",
}

PALETTES = {"dark": DARK, "light": LIGHT}
MODE = "dark"


def _install_palette(mode):
    global MODE, MODULE_COLORS
    MODE = mode
    for key, value in PALETTES[mode].items():
        globals()[key] = value
    MODULE_COLORS = [M0, M1, M2, M3, M4, M5, M6, M7]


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
FONT_DISPLAY = "Bahnschrift Condensed"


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
