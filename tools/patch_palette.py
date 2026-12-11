import re, pathlib, collections, sys

p = pathlib.Path(r"C:\Users\q1664\Doubao\chats\2026-11-22\new-chat\source\theme.py")
src = p.read_text(encoding="utf-8")

DARK = {
    "BG": "#0A0B10", "HEADER": "#0E0F15", "SURFACE": "#16171E",
    "SURFACE_2": "#1E2027", "SURFACE_3": "#2A2C35", "INPUT": "#1A1C23",
    "BORDER": "#3B3E48", "BORDER_SOFT": "#272932",
    "TEXT": "#F5F5F7", "TEXT_DIM": "#C7C7CC", "TEXT_FAINT": "#8E8E93",
    "ACCENT": "#FF453A", "ACCENT_HOVER": "#FF5F55", "ACCENT_PRESS": "#D93A31",
    "ACCENT_SOFT": "#3A1D1B", "ACCENT_TEXT": "#FF6F66", "ACCENT_INK": "#FFFFFF",
    "MINT": "#34C759", "AMBER": "#FF9F0A", "DANGER": "#FF3B30",
    "PURPLE": "#AF52DE", "CYAN": "#64D2FF", "PINK": "#FF2D55", "GREEN": "#32D74B",
    "WHITE": "#FAFAFC",
    "GHOST_PRESS": "#2E3038", "SOFT_HOVER": "#24262E", "SOFT_PRESS": "#33353E",
    "SOFT_TEXT": "#FF8177", "SOFT_OUTLINE": "#4A2420",
    "DANGER_BG": "#3A1E1C", "DANGER_HOVER": "#452322", "DANGER_PRESS": "#512927",
    "DANGER_OUTLINE": "#6B322D",
    "MINT_BG": "#16281A", "MINT_HOVER": "#1B3220", "MINT_PRESS": "#214026",
    "MINT_OUTLINE": "#2C5236",
    "DISABLED_BG": "#1A1B21", "DISABLED_FG": "#6E6E73",
    "ROW_ACTIVE_BG": "#2A1B1A", "ROW_ACTIVE_BORDER": "#5A2C26",
    "ROW_HOVER_BG": "#1D1E25", "ROW_INACTIVE_TEXT": "#D1D1D6",
    "TRACK": "#2C2E37", "CHART_GRID": "#24262D", "CHART_BASELINE": "#444751",
    "CHART_TARGET_LINE": "#7A3B35", "CHART_TARGET_TEXT": "#FF8A80",
    "TARGET_TICK": "#8A4A42", "CHART_TOTAL": "#F2F2F5",
    "TOAST_WARN_BG": "#33290F", "TOAST_ERR_BG": "#3F211E",
    "TAG": "#AEAEB2", "KEY_HINT": "#A1A1A6", "VERSION_TEXT": "#636366",
    "DOT_MUTED": "#3F4149", "SHADOW": "#000000", "SHADOW_SOFT": "#05060A",
    "M0": "#FF9500", "M1": "#0A84FF", "M2": "#BF5AF2", "M3": "#5AC8FA",
    "M4": "#30D158", "M5": "#98989D", "M6": "#FF375F", "M7": "#FFD60A",
}

LIGHT = {
    "BG": "#F2F3F7", "HEADER": "#FBFCFE", "SURFACE": "#FDFDFE",
    "SURFACE_2": "#F2F2F7", "SURFACE_3": "#E9E9EF", "INPUT": "#F7F7FA",
    "BORDER": "#D5D5DB", "BORDER_SOFT": "#E6E6EB",
    "TEXT": "#1D1D1F", "TEXT_DIM": "#48484A", "TEXT_FAINT": "#8A8A8E",
    "ACCENT": "#FF3B30", "ACCENT_HOVER": "#FF5449", "ACCENT_PRESS": "#D92B21",
    "ACCENT_SOFT": "#FFE8E6", "ACCENT_TEXT": "#D70015", "ACCENT_INK": "#FFFFFF",
    "MINT": "#30D158", "AMBER": "#FF9F0A", "DANGER": "#E5352B",
    "PURPLE": "#BF5AF2", "CYAN": "#5AC8FA", "PINK": "#FF375F", "GREEN": "#28CD41",
    "WHITE": "#FEFEFE",
    "GHOST_PRESS": "#E4E4EA", "SOFT_HOVER": "#FFF0EE", "SOFT_PRESS": "#FFE2DF",
    "SOFT_TEXT": "#C81B12", "SOFT_OUTLINE": "#F0B3AD",
    "DANGER_BG": "#FDE7E5", "DANGER_HOVER": "#FBD9D6", "DANGER_PRESS": "#F6C9C5",
    "DANGER_OUTLINE": "#E9A9A2",
    "MINT_BG": "#E4F7E8", "MINT_HOVER": "#D8F2DE", "MINT_PRESS": "#C9EBD1",
    "MINT_OUTLINE": "#A9DBB5",
    "DISABLED_BG": "#EFEFF3", "DISABLED_FG": "#7C7C82",
    "ROW_ACTIVE_BG": "#FFEDEA", "ROW_ACTIVE_BORDER": "#F2B8B2",
    "ROW_HOVER_BG": "#F6F6FA", "ROW_INACTIVE_TEXT": "#2C2C2E",
    "TRACK": "#E3E3E9", "CHART_GRID": "#ECECF1", "CHART_BASELINE": "#CFCFD6",
    "CHART_TARGET_LINE": "#D98F86", "CHART_TARGET_TEXT": "#B33A2E",
    "TARGET_TICK": "#C48A80", "CHART_TOTAL": "#111114",
    "TOAST_WARN_BG": "#FFF3D6", "TOAST_ERR_BG": "#FFE3E0",
    "TAG": "#6E6E73", "KEY_HINT": "#5C5C61", "VERSION_TEXT": "#9A9AA0",
    "DOT_MUTED": "#D2D2D8", "SHADOW": "#E2E2E8", "SHADOW_SOFT": "#EDEDF2",
    "M0": "#FF9500", "M1": "#007AFF", "M2": "#AF52DE", "M3": "#32ADE6",
    "M4": "#34C759", "M5": "#8E8E8E", "M6": "#FF2D55", "M7": "#FFCC00",
}

for name, pal in (("DARK", DARK), ("LIGHT", LIGHT)):
    dup = [c for c, n in collections.Counter(v.lower() for v in pal.values()).items() if n > 1]
    if dup:
        print("DUPLICATE in", name, dup)
        sys.exit(1)

def render(name, pal):
    lines = [f"{name} = {{"]
    for k, v in pal.items():
        lines.append(f'    "{k}": "{v}",')
    lines.append("}")
    return "\n".join(lines)

start = src.index("DARK = {")
end = src.index("PALETTES = {")
block = render("DARK", DARK) + "\n\n" + render("LIGHT", LIGHT) + "\n\n"
src = src[:start] + block + src[end:]
src = src.replace('FONT_DISPLAY = "Bahnschrift Condensed"', 'FONT_DISPLAY = "Segoe UI Variable Display"')
p.write_text(src, encoding="utf-8")
print("patched", len(src))
