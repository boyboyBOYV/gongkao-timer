import collections
import pathlib
import sys

p = pathlib.Path(r"C:\Users\q1664\Doubao\chats\2026-11-22\new-chat\source\theme.py")
src = p.read_text(encoding="utf-8")

LIGHT = {
    "BG": "#F4F7FC", "HEADER": "#FBFDFF", "SURFACE": "#FDFEFF",
    "SURFACE_2": "#EEF3FB", "SURFACE_3": "#E2EAF6", "INPUT": "#F7FAFE",
    "BORDER": "#D3DEEF", "BORDER_SOFT": "#E4EBF6",
    "TEXT": "#0C1B33", "TEXT_DIM": "#3B4E6B", "TEXT_FAINT": "#7A8AA3",
    "ACCENT": "#0071E3", "ACCENT_HOVER": "#1A82F0", "ACCENT_PRESS": "#0060BF",
    "ACCENT_SOFT": "#E5F0FD", "ACCENT_TEXT": "#0066CC", "ACCENT_INK": "#FFFFFF",
    "MINT": "#30D158", "AMBER": "#FF9500", "DANGER": "#FF3B30",
    "PURPLE": "#BF5AF2", "CYAN": "#5AC8FA", "PINK": "#FF375F", "GREEN": "#28CD41",
    "WHITE": "#FEFEFE",
    "GHOST_PRESS": "#DCE7F7", "SOFT_HOVER": "#EAF3FE", "SOFT_PRESS": "#DDECFC",
    "SOFT_TEXT": "#0059B3", "SOFT_OUTLINE": "#A9CDF7",
    "DANGER_BG": "#FDE9E7", "DANGER_HOVER": "#FBD9D6", "DANGER_PRESS": "#F6C9C5",
    "DANGER_OUTLINE": "#E9A9A2",
    "MINT_BG": "#E4F7E8", "MINT_HOVER": "#D8F2DE", "MINT_PRESS": "#C9EBD1",
    "MINT_OUTLINE": "#A9DBB5",
    "DISABLED_BG": "#EDF1F8", "DISABLED_FG": "#8A98AD",
    "ROW_ACTIVE_BG": "#E9F2FE", "ROW_ACTIVE_BORDER": "#BBD8FA",
    "ROW_HOVER_BG": "#F2F7FE", "ROW_INACTIVE_TEXT": "#23344E",
    "TRACK": "#DCE4F0", "CHART_GRID": "#E8EEF7", "CHART_BASELINE": "#C8D5E6",
    "CHART_TARGET_LINE": "#E0A97F", "CHART_TARGET_TEXT": "#A65200",
    "TARGET_TICK": "#C08A5E", "CHART_TOTAL": "#0A1729",
    "TOAST_WARN_BG": "#FFF3D6", "TOAST_ERR_BG": "#FFE3E0",
    "TAG": "#5B6B85", "KEY_HINT": "#4A5B75", "VERSION_TEXT": "#93A1B5",
    "DOT_MUTED": "#CBD6E5", "SHADOW": "#D9E2EF", "SHADOW_SOFT": "#E7EEF8",
    "M0": "#FF9F0A", "M1": "#007AFF", "M2": "#AF52DE", "M3": "#32ADE6",
    "M4": "#34C759", "M5": "#8E8E93", "M6": "#FF2D55", "M7": "#5856D6",
}

dups = [c for c, n in collections.Counter(v.lower() for v in LIGHT.values()).items() if n > 1]
if dups:
    print("DUPLICATE", dups)
    sys.exit(1)

lines = ["LIGHT = {"]
for k, v in LIGHT.items():
    lines.append(f'    "{k}": "{v}",')
lines.append("}")
block = "\n".join(lines)

start = src.index("DARK = {") if "DARK = {" in src else src.index("LIGHT = {")
end = src.index("PALETTES = {")
src = src[:start] + block + "\n\n" + src[end:]

src = src.replace('PALETTES = {"dark": DARK, "light": LIGHT}', 'PALETTES = {"light": LIGHT}')
src = src.replace('MODE = "dark"', 'MODE = "light"')
src = src.replace('_install_palette("dark")', '_install_palette("light")')
src = src.replace('return PALETTES.get(MODE, DARK).get(key, key)', 'return PALETTES.get(MODE, LIGHT).get(key, key)')
src = src.replace('    if mode not in PALETTES:\n        mode = "dark"', '    if mode not in PALETTES:\n        mode = "light"')
src = src.replace('''Dark is the default palette.  ``set_mode`` swaps every semantic colour and
``apply_mode`` additionally repaints the already-built Tk widget tree, so the
day/night switch does not reset the timer or discard unsaved settings.''',
'''The blue-white palette is the only one now.  ``set_mode`` is kept so older
call sites still work, and ``apply_mode`` turns into a no-op repaint.''')
p.write_text(src, encoding="utf-8")
print("patched", len(src), "dups", dups)
