"""把 webapp/src 下的外壳、样式、脚本内联成单文件 index.html，并同步根目录发布产物。仅用标准库。"""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "webapp"
SRC = WEB / "src"


def main() -> None:
    shell = (SRC / "shell.html").read_text(encoding="utf-8")
    tokens = (SRC / "tokens.css").read_text(encoding="utf-8")
    css = (SRC / "styles.css").read_text(encoding="utf-8")
    js = (SRC / "app.js").read_text(encoding="utf-8")
    if "/*__CSS__*/" not in shell or "/*__JS__*/" not in shell:
        raise SystemExit("shell.html 缺少 /*__CSS__*/ 或 /*__JS__*/ 占位符")
    if "</script" in js.lower():
        raise SystemExit("app.js 含有 </script，内联会破坏 HTML")
    bundled_css = tokens.rstrip() + "\n\n" + css
    out = shell.replace("/*__CSS__*/", bundled_css, 1).replace("/*__JS__*/", js, 1)

    for target in (WEB / "index.html", ROOT / "index.html"):
        target.write_text(out, encoding="utf-8", newline="\n")
        print(f"built {target} ({target.stat().st_size:,} bytes)")

    # 同步 manifest、sw.js 与 icons 到仓库根目录，避免 GitHub Pages 根路径部署 404
    src_manifest = WEB / "manifest.webmanifest"
    if src_manifest.exists():
        shutil.copy2(src_manifest, ROOT / "manifest.webmanifest")
    src_sw = WEB / "sw.js"
    if src_sw.exists():
        shutil.copy2(src_sw, ROOT / "sw.js")
    src_icons = WEB / "icons"
    dst_icons = ROOT / "icons"
    if src_icons.is_dir():
        if dst_icons.exists():
            shutil.rmtree(dst_icons)
        shutil.copytree(src_icons, dst_icons)
    print("synced manifest.webmanifest, sw.js & icons/ to repo root")


if __name__ == "__main__":
    main()
