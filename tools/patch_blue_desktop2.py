import pathlib

SRC = pathlib.Path(r"C:\Users\q1664\Doubao\chats\2026-11-22\new-chat\source")

# ---------------------------------------------------------------- gk_timer.py
g = (SRC / "gk_timer.py").read_text(encoding="utf-8")

g = g.replace(
    '    def __init__(self, master, on_tab, initial=0, theme_mode="dark", on_theme=None):',
    '    def __init__(self, master, on_tab, initial=0):')
g = g.replace("        self.theme_mode = theme_mode\n", "")

btn = """        self.theme_btn = PillButton(right, "日间" if theme_mode == "dark" else "夜间",
                                    on_theme, "ghost", height=30, width=56,
                                    font_size=9.5, parent_bg=HEADER)
        self.theme_btn.pack(side="left")
"""
if btn not in g:
    print("WARN theme button block not matched")
g = g.replace(btn, "")

set_theme = """    def set_theme(self, mode):
        self.theme_mode = mode
        self.theme_btn.set_text("日间" if mode == "dark" else "夜间")

"""
g = g.replace(set_theme, "")

g = g.replace("""        self.theme_mode = self.store.state.get("ui", {}).get("theme", "dark")
        if self.theme_mode not in ("dark", "light"):
            self.theme_mode = "dark"
        theme.set_mode(self.theme_mode)""",
"""        self.theme_mode = "light"  # blue-white is the only theme now
        theme.set_mode("light")""")

g = g.replace("""        self.header = Header(self, self._on_nav, initial=0, theme_mode=self.theme_mode,
                             on_theme=self.toggle_theme)""",
              "        self.header = Header(self, self._on_nav, initial=0)")

g = g.replace("""        want_theme = os.environ.get("GKT_THEME", "")
        if want_theme in ("dark", "light") and want_theme != self.theme_mode:
            self.after(250, self.toggle_theme)
""", "")

start = g.index("    def toggle_theme(self):")
end = g.index("    def show_page(self, name, remember=True):")
g = g[:start] + g[end:]

g = g.replace('c.create_line(S(13), S(2), S(23), S(2), fill="#FF9A93", width=1)',
              'c.create_line(S(13), S(2), S(23), S(2), fill="#9CC9FF", width=1)')

(SRC / "gk_timer.py").write_text(g, encoding="utf-8")
print("gk_timer ok", "toggle_theme" in g, "theme_btn" in g, "GKT_THEME" in g)

# ---------------------------------------------------------------- store.py
s = (SRC / "store.py").read_text(encoding="utf-8")
s = s.replace('"ui": {"theme": "dark"},', '"ui": {"theme": "light"},')
(SRC / "store.py").write_text(s, encoding="utf-8")
print("store ok")

# ---------------------------------------------------------------- widgets docstring
w = (SRC / "widgets.py").read_text(encoding="utf-8")
w = w.replace('"""Reusable dark-theme widgets drawn on tkinter canvases."""',
              '"""Reusable blue-white widgets drawn on tkinter canvases."""')
(SRC / "widgets.py").write_text(w, encoding="utf-8")
print("widgets ok")
