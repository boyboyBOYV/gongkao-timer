"""Generate custom Apple-style stopwatch icons for web PWA and Windows EXE.

Uses headless Microsoft Edge (CDP) to rasterize crisp 1024x1024 vector SVG
assets (with optional transparency), then downsamples with PIL LANCZOS.
"""
import base64
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ICONS_DIR = ROOT / "webapp" / "icons"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
ART_DIR = Path(
    r"C:\Users\q1664\.gemini\antigravity\brain\4762122a-f5a5-46ba-bd8e-76ad6748f9ed\scratch"
)


def build_svg(*, rounded: bool = True, scale: float = 1.0) -> str:
    rx_attr = 'rx="230" ry="230"' if rounded else 'rx="0" ry="0"'
    border_svg = (
        '<rect x="3" y="3" width="1018" height="1018" rx="228" ry="228" '
        'fill="none" stroke="rgba(255,255,255,0.18)" stroke-width="6"/>'
        if rounded
        else ""
    )
    cx, cy, r_track, r_hand = 512.0, 558.0, 214.0, 158.0
    ang = math.radians(15.0)  # +15 deg (105 deg sweep from 12:00 / -90 deg)
    ax = cx + r_track * math.cos(ang)
    ay = cy + r_track * math.sin(ang)
    hx = cx + r_hand * math.cos(ang)
    hy = cy + r_hand * math.sin(ang)

    inner = f"""
  <g filter="url(#dialShadow)">
    <rect x="436" y="156" width="152" height="46" rx="23" fill="#FFFFFF"/>
    <rect x="484" y="196" width="56" height="90" rx="14" fill="#FFFFFF"/>
    <g transform="rotate(42 512 558)">
      <rect x="478" y="218" width="68" height="44" rx="22" fill="#FFFFFF"/>
      <rect x="494" y="248" width="36" height="44" rx="10" fill="#FFFFFF"/>
    </g>
    <circle cx="512" cy="558" r="278" fill="#FFFFFF"/>
  </g>
  <circle cx="512" cy="558" r="214" fill="none" stroke="#E6ECF5" stroke-width="30"/>
  <path d="M 512 558 L 512 344 A 214 214 0 0 1 {ax:.2f} {ay:.2f} Z" fill="rgba(0,122,255,0.11)"/>
  <g stroke-linecap="round">
    <line x1="512" y1="308" x2="512" y2="334" stroke="#B6C4D8" stroke-width="18"/>
    <line x1="762" y1="558" x2="736" y2="558" stroke="#CDD6E4" stroke-width="16"/>
    <line x1="512" y1="808" x2="512" y2="782" stroke="#CDD6E4" stroke-width="16"/>
    <line x1="262" y1="558" x2="288" y2="558" stroke="#CDD6E4" stroke-width="16"/>
  </g>
  <path d="M 512 344 A 214 214 0 0 1 {ax:.2f} {ay:.2f}" fill="none" stroke="#007AFF" stroke-width="34" stroke-linecap="round"/>
  <line x1="512" y1="558" x2="{hx:.2f}" y2="{hy:.2f}" stroke="#1D1D1F" stroke-width="26" stroke-linecap="round"/>
  <circle cx="512" cy="558" r="28" fill="#1D1D1F"/>
  <circle cx="512" cy="558" r="13" fill="#FF9500"/>
"""
    if abs(scale - 1.0) > 1e-4:
        inner = (
            f'<g transform="translate(512 512) scale({scale:.4f}) translate(-512 -512)">'
            f"{inner}</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <defs>
    <linearGradient id="bgGrad" x1="0.1" y1="0" x2="0.9" y2="1">
      <stop offset="0%" stop-color="#47B5FF"/>
      <stop offset="52%" stop-color="#007AFF"/>
      <stop offset="100%" stop-color="#0051D5"/>
    </linearGradient>
    <radialGradient id="topGlow" cx="0.28" cy="0.18" r="0.68">
      <stop offset="0%" stop-color="rgba(255,255,255,0.22)"/>
      <stop offset="100%" stop-color="rgba(255,255,255,0)"/>
    </radialGradient>
    <filter id="dialShadow" x="-20%" y="-20%" width="140%" height="145%">
      <feDropShadow dx="0" dy="18" stdDeviation="24" flood-color="#002A80" flood-opacity="0.24"/>
    </filter>
  </defs>
  <rect x="0" y="0" width="1024" height="1024" {rx_attr} fill="url(#bgGrad)"/>
  <rect x="0" y="0" width="1024" height="1024" {rx_attr} fill="url(#topGlow)"/>
  {border_svg}
  {inner}
</svg>"""


def render_svgs_with_edge(svg_jobs):
    """Render a list of (svg_str, out_png_path) at 1024x1024 using Node+CDP."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="gkt_icon_"))
    try:
        manifest = []
        for idx, (svg, out_path) in enumerate(svg_jobs):
            html_path = tmp_dir / f"icon_{idx}.html"
            html_path.write_text(
                "<!doctype html><html><head><meta charset='utf-8'>"
                "<style>html,body{margin:0;padding:0;width:1024px;height:1024px;"
                "overflow:hidden;background:transparent;}"
                "svg{display:block;width:1024px;height:1024px;}</style>"
                f"</head><body>{svg}</body></html>",
                encoding="utf-8",
            )
            manifest.append({"html": html_path.as_uri(), "out": str(out_path)})

        driver = tmp_dir / "render.js"
        driver.write_text(
            f"""
const {{ spawn }} = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const EDGE = {json.dumps(EDGE)};
const JOBS = {json.dumps(manifest)};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function listTarget(port) {{
  for (let i = 0; i < 60; i++) {{
    try {{
      const l = await (await fetch(`http://127.0.0.1:${{port}}/json/list`)).json();
      const p = l.find((t) => t.type === 'page');
      if (p) return p;
    }} catch (_) {{}}
    await sleep(200);
  }}
  throw new Error('devtools not reachable');
}}
(async () => {{
  const port = 9600 + Math.floor(Math.random() * 250);
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'gkt-ico-cdp-'));
  const child = spawn(EDGE, [
    '--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',
    `--remote-debugging-port=${{port}}`,`--user-data-dir=${{profile}}`,
    '--window-size=1024,1024','--hide-scrollbars','about:blank'
  ], {{ stdio: 'ignore' }});
  let ws;
  try {{
    const target = await listTarget(port);
    ws = new WebSocket(target.webSocketDebuggerUrl);
    let id = 0; const pending = new Map();
    ws.addEventListener('message', (ev) => {{
      const m = JSON.parse(ev.data);
      if (m.id && pending.has(m.id)) {{ pending.get(m.id)(m); pending.delete(m.id); }}
    }});
    await new Promise((res, rej) => {{ ws.addEventListener('open', res); ws.addEventListener('error', rej); }});
    const send = (method, params = {{}}) => new Promise((r) => {{
      const mid = ++id; pending.set(mid, r);
      ws.send(JSON.stringify({{ id: mid, method, params }}));
    }});
    await send('Page.enable');
    await send('Emulation.setDeviceMetricsOverride', {{ width: 1024, height: 1024, deviceScaleFactor: 1, mobile: false }});
    await send('Emulation.setDefaultBackgroundColorOverride', {{ color: {{ r: 0, g: 0, b: 0, a: 0 }} }});
    for (const j of JOBS) {{
      await send('Page.navigate', {{ url: j.html }});
      await sleep(300);
      const shot = await send('Page.captureScreenshot', {{ format: 'png', omitBackground: true }});
      fs.writeFileSync(j.out, Buffer.from(shot.result.data, 'base64'));
      console.log('rendered', j.out);
    }}
  }} finally {{
    try {{ ws?.close(); }} catch (_) {{}}
    try {{ child.kill(); }} catch (_) {{}}
    process.exit(0);
  }}
}})().catch((e) => {{ console.error(e); process.exit(1); }});
""",
            encoding="utf-8",
        )
        subprocess.run(["node", str(driver)], check=True)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def make_preview_sheet(rounded_1024: Image.Image, bleed_1024: Image.Image, out_path: Path):
    W, H = 1280, 620
    sheet = Image.new("RGBA", (W, H), (242, 242, 247, 255))
    d = ImageDraw.Draw(sheet)
    font_title = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 22)
    font_lbl = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 15)

    d.text((36, 24), "5ive的考公计时器 · 新版 Apple 秒表图标多尺寸验收", fill=(29, 29, 31, 255), font=font_title)

    # Light background large preview (rounded)
    big = rounded_1024.resize((320, 320), Image.LANCZOS)
    sheet.alpha_composite(big, (40, 86))
    d.text((40, 422), "512 / 320px 桌面圆角版（浅色底）", fill=(110, 110, 115, 255), font=font_lbl)

    # Dark card preview (rounded + full-bleed iOS simulated)
    d.rounded_rectangle([400, 80, 1240, 340], radius=24, fill=(28, 28, 30, 255))
    sheet.alpha_composite(rounded_1024.resize((180, 180), Image.LANCZOS), (434, 112))
    d.text((434, 302), "深色底 180px", fill=(200, 200, 208, 255), font=font_lbl)

    # Simulated iOS squircle mask on dark card
    mask = Image.new("L", (180 * 4, 180 * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 719, 719], radius=160, fill=255)
    mask = mask.resize((180, 180), Image.LANCZOS)
    ios_sim = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
    ios_sim.paste(bleed_1024.resize((180, 180), Image.LANCZOS), (0, 0), mask)
    sheet.alpha_composite(ios_sim, (652, 112))
    d.text((652, 302), "iOS 主屏裁切模拟", fill=(200, 200, 208, 255), font=font_lbl)

    # Full-bleed raw square on dark card
    sheet.alpha_composite(bleed_1024.resize((180, 180), Image.LANCZOS), (870, 112))
    d.text((870, 302), "PWA Full-Bleed 原图", fill=(200, 200, 208, 255), font=font_lbl)

    # Small sizes strip (light background)
    d.rounded_rectangle([400, 366, 1240, 560], radius=24, fill=(255, 255, 255, 255))
    x = 438
    for sz in (128, 64, 48, 32, 24, 16):
        tile = rounded_1024.resize((sz, sz), Image.LANCZOS)
        sheet.alpha_composite(tile, (x, 462 - sz // 2))
        d.text((x, 528), f"{sz}px", fill=(110, 110, 115, 255), font=font_lbl)
        x += max(sz + 48, 92)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(out_path)
    print("preview sheet:", out_path)


def main():
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="gkt_ico_src_"))
    try:
        rounded_png = tmp_dir / "rounded_1024.png"
        bleed_png = tmp_dir / "bleed_1024.png"
        maskable_png = tmp_dir / "maskable_1024.png"

        # Also keep webapp/icons/icon.svg perfectly synced with generator
        (ICONS_DIR / "icon.svg").write_text(build_svg(rounded=True, scale=1.0), encoding="utf-8", newline="\n")

        render_svgs_with_edge([
            (build_svg(rounded=True, scale=1.0), rounded_png),
            (build_svg(rounded=False, scale=1.0), bleed_png),
            (build_svg(rounded=False, scale=0.84), maskable_png),
        ])

        rounded_1024 = Image.open(rounded_png).convert("RGBA")
        bleed_1024 = Image.open(bleed_png).convert("RGBA")
        maskable_1024 = Image.open(maskable_png).convert("RGBA")

        # 1. Desktop rounded PNG & multi-size ICO
        rounded_1024.resize((512, 512), Image.LANCZOS).save(ROOT / "app_icon.png")
        ico_sizes = [16, 24, 32, 48, 64, 128, 256]
        ico_frames = [rounded_1024.resize((s, s), Image.LANCZOS) for s in ico_sizes]
        ico_frames[-1].save(
            ROOT / "app_icon.ico",
            format="ICO",
            append_images=ico_frames[:-1],
            sizes=[(s, s) for s in ico_sizes],
        )

        # 2. PWA full-bleed icons (no transparent corners for iOS home screen)
        bleed_rgb = bleed_1024.convert("RGB")
        bleed_rgb.resize((512, 512), Image.LANCZOS).save(ICONS_DIR / "icon-512.png")
        bleed_rgb.resize((192, 192), Image.LANCZOS).save(ICONS_DIR / "icon-192.png")
        bleed_rgb.resize((180, 180), Image.LANCZOS).save(ICONS_DIR / "apple-touch-icon.png")
        maskable_1024.convert("RGB").resize((512, 512), Image.LANCZOS).save(ICONS_DIR / "icon-maskable-512.png")

        # 3. Verification preview sheet in artifact scratch dir
        make_preview_sheet(rounded_1024, bleed_1024, ART_DIR / "icon-preview-sheet.png")
        print("All Apple stopwatch icons generated successfully.")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
