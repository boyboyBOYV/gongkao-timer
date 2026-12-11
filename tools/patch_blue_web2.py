import pathlib

ROOT = pathlib.Path(r"C:\Users\q1664\Doubao\chats\2026-11-22\new-chat\webapp\src")
css = (ROOT / "styles.css").read_text(encoding="utf-8")

pairs = [
    ("filter: drop-shadow(0 8px 16px rgba(255, 69, 58, .32));",
     "filter: drop-shadow(0 8px 16px rgba(0, 113, 227, .30));"),
    ("box-shadow: 0 0 0 3px rgba(255, 69, 58, .18);",
     "box-shadow: 0 0 0 3px rgba(0, 113, 227, .18);"),
    ("border-color: rgba(255, 69, 58, .34);",
     "border-color: rgba(0, 113, 227, .34);"),
    ("0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(255, 69, 58, .45); }",
     "0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(0, 113, 227, .45); }"),
    ("50% { opacity: .65; box-shadow: 0 0 0 5px rgba(255, 69, 58, 0); }",
     "50% { opacity: .65; box-shadow: 0 0 0 5px rgba(0, 113, 227, 0); }"),
    ("radial-gradient(110% 150% at 2% 0%, rgba(255, 69, 58, .13), transparent 56%),",
     "radial-gradient(110% 150% at 2% 0%, rgba(0, 113, 227, .14), transparent 56%),"),
    ("radial-gradient(120% 160% at 4% 0%, rgba(255, 59, 48, .09), transparent 58%),",
     "radial-gradient(120% 160% at 4% 0%, rgba(10, 132, 255, .12), transparent 58%),"),
    ("box-shadow: 0 0 0 4px rgba(255, 69, 58, .18); background: var(--accent);",
     "box-shadow: 0 0 0 4px rgba(0, 113, 227, .18); background: var(--accent);"),
    ("background-image: linear-gradient(180deg, #FF7167 0%, #FF453A 52%, #E8382D 100%);",
     "background-image: linear-gradient(180deg, #4AA3FF 0%, #0071E3 52%, #0060BF 100%);"),
    ("0 12px 26px -14px rgba(255, 69, 58, .85);",
     "0 12px 26px -14px rgba(0, 113, 227, .85);"),
    ("background-image: linear-gradient(180deg, #F2554A 0%, #E8382D 52%, #CD2B21 100%);",
     "background-image: linear-gradient(180deg, #3D97F5 0%, #0062C4 52%, #004F9E 100%);"),
    ("border-color: rgba(255, 69, 58, .5);", "border-color: rgba(0, 113, 227, .55);"),
    ("border: 1px solid rgba(255, 69, 58, .36);", "border: 1px solid rgba(0, 113, 227, .36);"),
    ("background: rgba(255, 69, 58, .12);", "background: rgba(0, 113, 227, .10);"),
]
missing = []
for old, new in pairs:
    if old not in css:
        missing.append(old[:50])
    css = css.replace(old, new)

(ROOT / "styles.css").write_text(css, encoding="utf-8")
print("css patched, missing:", missing)

shell = (ROOT / "shell.html").read_text(encoding="utf-8")
shell = shell.replace('stop-color="#FF7167"', 'stop-color="#5AC8FA"')
shell = shell.replace('stop-color="#FF453A"', 'stop-color="#0071E3"')
shell = shell.replace('stop-color="#E8382D"', 'stop-color="#0A5BC4"')
(ROOT / "shell.html").write_text(shell, encoding="utf-8")
print("logo patched", '#0071E3' in shell)
