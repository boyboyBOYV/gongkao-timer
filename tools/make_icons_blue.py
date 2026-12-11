"""Regenerate the app icons in the blue-white palette (used by web + exe)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = r"C:\Windows\Fonts\seguisb.ttf"  # Segoe UI Semibold


def gradient(size, top=(90, 200, 250), bottom=(0, 96, 191)):
    img = Image.new("RGB", (1, size))
    px = img.load()
    for y in range(size):
        t = y / max(1, size - 1)
        px[0, y] = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return img.resize((size, size))


def make(size, radius_ratio=0.235, glyph_ratio=0.60, maskable=False):
    ss = 4
    big = size * ss
    base = gradient(big).convert("RGBA")

    mask = Image.new("L", (big, big), 0)
    d = ImageDraw.Draw(mask)
    if maskable:
        # maskable icons keep the art inside the safe zone (80% circle)
        pad = int(big * 0.10)
        d.rounded_rectangle([pad, pad, big - pad, big - pad], radius=int((big - 2 * pad) * radius_ratio), fill=255)
    else:
        d.rounded_rectangle([0, 0, big - 1, big - 1], radius=int(big * radius_ratio), fill=255)

    icon = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    icon.paste(base, (0, 0), mask)

    # soft top highlight (kept very subtle, no hard edge)

    font = ImageFont.truetype(FONT, int(big * glyph_ratio))
    draw = ImageDraw.Draw(icon)
    text = "5"
    box = draw.textbbox((0, 0), text, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    draw.text(((big - tw) / 2 - box[0], (big - th) / 2 - box[1] - big * 0.015), text,
              font=font, fill=(255, 255, 255, 255))
    return icon.resize((size, size), Image.LANCZOS)


ico_sizes = [16, 24, 32, 48, 64, 128, 256]
ico = make(256, glyph_ratio=0.62)
ico.save(os.path.join(ROOT, "app_icon.ico"), sizes=[(s, s) for s in ico_sizes])

icons = os.path.join(ROOT, "webapp", "icons")
os.makedirs(icons, exist_ok=True)
make(192, glyph_ratio=0.62).save(os.path.join(icons, "icon-192.png"))
make(512, glyph_ratio=0.62).save(os.path.join(icons, "icon-512.png"))
make(512, glyph_ratio=0.56, maskable=True).save(os.path.join(icons, "icon-maskable-512.png"))
make(180, glyph_ratio=0.62).save(os.path.join(icons, "apple-touch-icon.png"))

preview = make(512, glyph_ratio=0.62)
prev_dir = os.path.join(ROOT, "preview", "glass")
os.makedirs(prev_dir, exist_ok=True)
preview.save(os.path.join(prev_dir, "_icon-new.png"))
print("icons written")
