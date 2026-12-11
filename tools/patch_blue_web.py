import io
import pathlib
import re

ROOT = pathlib.Path(r"C:\Users\q1664\Doubao\chats\2026-11-22\new-chat\webapp\src")

# ---------------------------------------------------------------- shell.html
shell = (ROOT / "shell.html").read_text(encoding="utf-8")
shell = shell.replace('<html lang="zh-CN" data-theme="dark">',
                      '<html lang="zh-CN" data-theme="light">')
shell = shell.replace('<meta name="theme-color" content="#05060A" id="themeColorMeta">',
                      '<meta name="theme-color" content="#F4F7FC" id="themeColorMeta">')
start = shell.index('        <button class="icon-btn" id="themeToggle"')
end = shell.index("</button>", start) + len("</button>\n")
shell = shell[:start] + shell[end:]
(ROOT / "shell.html").write_text(shell, encoding="utf-8")
print("shell ok", "themeToggle" in shell)

# ---------------------------------------------------------------- app.js
js = (ROOT / "app.js").read_text(encoding="utf-8")
js = js.replace("ui: { theme: 'dark', wake: true, lastSaved: 0 },",
                "ui: { theme: 'light', wake: true, lastSaved: 0 },")
js = js.replace("theme: ui.theme === 'light' ? 'light' : 'dark',", "theme: 'light',")

old_apply = js[js.index("function applyTheme(mode, announce = false) {"):]
old_apply = old_apply[:old_apply.index("\n}\n") + 3]
new_apply = """function applyTheme() {
  // Blue-white is the only theme: keep the attribute for CSS hooks and stop
  // any saved dark preference from bringing the night palette back.
  state.ui.theme = 'light';
  document.documentElement.dataset.theme = 'light';
  const meta = document.getElementById('themeColorMeta');
  if (meta) meta.setAttribute('content', '#F4F7FC');
}
"""
js = js.replace(old_apply, new_apply)

# settings: drop the 外观 block
appearance = """          <div class="appearance-row">
            <div class="appearance-copy"><strong>外观</strong><span>日间更适合白天，夜间更省眼。</span></div>
            <div class="seg seg-soft" id="themeSeg" role="group" aria-label="主题">
              <button type="button" data-theme-mode="dark" aria-pressed="${state.ui.theme === 'dark'}">夜间</button>
              <button type="button" data-theme-mode="light" aria-pressed="${state.ui.theme === 'light'}">日间</button>
            </div>
          </div>
"""
if appearance in js:
    js = js.replace(appearance, "")
else:
    print("WARN: appearance block not found")

seg_bind = """  $$('#themeSeg button').forEach((btn) => {
    btn.addEventListener('click', () => {
      applyTheme(btn.dataset.themeMode, true);
      renderSettings();
    });
  });
"""
js = js.replace(seg_bind, "")

toggle_bind = """  document.getElementById('themeToggle')?.addEventListener('click', () => {
    applyTheme(state.ui.theme === 'dark' ? 'light' : 'dark', true);
  });
"""
js = js.replace(toggle_bind, "")

js = js.replace("applyTheme(state.ui.theme, false);", "applyTheme();")
js = js.replace("applyTheme(btn.dataset.themeMode, true);", "applyTheme();")
(ROOT / "app.js").write_text(js, encoding="utf-8")
print("app ok", "themeToggle" in js, "themeSeg" in js, js.count("applyTheme()"))
