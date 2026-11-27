"""Generate the application icon (dark rounded square + timer ring)."""
from PIL import Image, ImageDraw

SIZE = 512
img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# rounded square background
d.rounded_rectangle([8, 8, SIZE - 8, SIZE - 8], radius=118, fill=(19, 23, 31, 255))
# subtle top highlight border
d.rounded_rectangle([8, 8, SIZE - 8, SIZE - 8], radius=118, outline=(45, 53, 68, 255), width=4)

cx, cy, r = SIZE // 2, SIZE // 2 + 10, 148

# outer ring
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(42, 49, 62, 255), width=26)
# progress arc (accent blue) 250 degrees
d.arc([cx - r, cy - r, cx + r, cy + r], start=-90, end=160, fill=(79, 140, 255, 255), width=26)

# clock hands
d.line([(cx, cy), (cx - 58, cy - 66)], fill=(235, 238, 245, 255), width=20)
d.line([(cx, cy), (cx + 66, cy - 30)], fill=(34, 211, 166, 255), width=20)
d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(255, 176, 32, 255))

img.save("app_icon.png")
img.save("app_icon.ico", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
print("icon written")
