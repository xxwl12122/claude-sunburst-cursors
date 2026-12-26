"""Generate 1280x640 GitHub Social Preview banner for Claude Sunburst Cursors."""

import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW_DIR = os.path.join(ROOT, "build", "frames_preview")
ASSETS_DIR = os.path.join(ROOT, "build", "assets")
OUT_PNG = os.path.join(ROOT, "docs", "social_preview.png")


def load_font(size: int, bold: bool = False):
    for p in [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\simhei.ttf",
    ]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def add_glow(base, cx, cy, r, col):
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    return Image.alpha_composite(base, lay.filter(ImageFilter.GaussianBlur(r * 0.65)))


def main() -> None:
    W, H = 1280, 640
    canvas = Image.new("RGBA", (W, H), (28, 18, 14, 255))
    draw = ImageDraw.Draw(canvas)
    for y in range(H):
        t = y / float(H)
        draw.line([(0, y), (W, y)], fill=(int(28 + t * 32), int(18 + t * 18), int(14 + t * 14), 255))

    canvas = add_glow(canvas, 220, 120, 240, (255, 152, 78, 48))
    canvas = add_glow(canvas, 1080, 180, 260, (238, 184, 96, 44))
    canvas = add_glow(canvas, 760, 560, 260, (218, 108, 42, 42))
    canvas = add_glow(canvas, 240, 550, 180, (255, 214, 148, 28))
    draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle((18, 18, W - 18, H - 18), radius=24, outline=(238, 182, 102, 120), width=2)
    for x in range(18, W - 18):
        t = (x - 18) / float(W - 36)
        r = int(255)
        g = int(158 + t * 56)
        b = int(84 + t * 48)
        draw.line([(x, 18), (x, 22)], fill=(r, g, b, 220))

    def star(cx, cy, rad, fill):
        pts = [(cx + (rad if i % 2 == 0 else rad * 0.28) * math.sin(i * math.pi / 4),
                cy - (rad if i % 2 == 0 else rad * 0.28) * math.cos(i * math.pi / 4)) for i in range(8)]
        draw.polygon(pts, fill=fill)

    star(608, 92, 15, (255, 228, 168, 220))
    star(645, 558, 12, (255, 162, 92, 215))
    star(86, 542, 10, (255, 218, 142, 200))
    star(1206, 74, 11, (255, 178, 106, 210))

    f_title = load_font(54, bold=True)
    f_ver = load_font(20, bold=True)
    f_sub = load_font(24)
    f_sub2 = load_font(19)
    f_chip = load_font(17, bold=True)
    f_url = load_font(18)

    mp = os.path.join(ASSETS_DIR, "busy_happy_idle.png")
    if os.path.exists(mp):
        canvas = add_glow(canvas, 134, 138, 78, (255, 158, 86, 68))
        canvas.alpha_composite(Image.open(mp).convert("RGBA").resize((132, 132), Image.Resampling.LANCZOS), (68, 72))
        draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle((222, 108, 326, 144), radius=18, fill=(246, 186, 102, 255))
    draw.text((242, 112), "v1.2.1", font=f_ver, fill=(42, 24, 14, 255))
    draw.rounded_rectangle((340, 108, 548, 144), radius=18, fill=(58, 36, 24, 220), outline=(246, 194, 118, 180), width=1)
    draw.text((362, 112), "Windows 11 / 10", font=f_ver, fill=(255, 238, 204, 255))

    draw.text((70, 224), "Claude Sunburst", font=f_title, fill=(255, 248, 238, 255))
    draw.text((70, 290), "Cursors", font=f_title, fill=(255, 162, 86, 255))
    draw.text((72, 372), "橘发与菊花纹 · 全 17 状态 4K 鼠标指针套装", font=f_sub, fill=(252, 232, 210, 255))
    draw.text((72, 408), "Amber Chrysanthemum HiDPI Cursor Pack (32–128px)", font=f_sub2, fill=(224, 194, 166, 255))

    chips = [
        ("17 全状态 · 4K 超清", (74, 466, 290, 508), (58, 36, 24, 235), (246, 194, 118, 190)),
        ("暖橘金菊 + 奶杏书卷", (306, 466, 548, 508), (72, 42, 24, 235), (255, 162, 86, 190)),
        ("三套尺寸自由切换", (74, 520, 290, 562), (58, 36, 24, 235), (240, 202, 123, 190)),
        ("在线试玩 · 复制 CSS", (306, 520, 548, 562), (58, 36, 24, 235), (255, 178, 108, 190)),
    ]
    for lbl, box, bg, bd in chips:
        draw.rounded_rectangle(box, radius=12, fill=bg, outline=bd, width=2)
        draw.text((box[0] + 18, box[1] + 9), lbl, font=f_chip, fill=(255, 248, 238, 255))

    draw.text((74, 584), "github.com/xxwl12122/claude-sunburst-cursors", font=f_url, fill=(236, 204, 174, 220))

    draw.rounded_rectangle((608, 108, 1212, 542), radius=24, fill=(46, 30, 22, 220), outline=(232, 176, 98, 135), width=2)
    draw.text((642, 132), "Amber Chrysanthemum & Cream  ·  Dark / Light Contrast", font=f_sub2, fill=(252, 230, 202, 230))

    featured = [
        ("01_normal.png", "常规", False), ("02_help.png", "帮助", False),
        ("03_working_f03.png", "后台", False), ("04_busy_f10.png", "加载", True),
        ("06_text.png", "文本", True), ("08_unavailable.png", "不可用", False),
        ("15_link_f00.png", "链接", False), ("16_pin.png", "位置", True),
    ]
    tw, th, gx, gy, sx, sy = 122, 146, 18, 20, 640, 178
    f_tile = load_font(15, bold=True)
    for i, (fn, lbl, is_light) in enumerate(featured):
        r, c = divmod(i, 4)
        x0, y0 = sx + c * (tw + gx), sy + r * (th + gy)
        bg = (255, 250, 242, 255) if is_light else (28, 18, 14, 255)
        bd = (232, 208, 180, 255) if is_light else (142, 98, 62, 255)
        tc = (56, 32, 20, 255) if is_light else (252, 234, 214, 255)
        draw.rounded_rectangle((x0, y0, x0 + tw, y0 + th), radius=16, fill=bg, outline=bd, width=2)
        p = os.path.join(PREVIEW_DIR, fn)
        if os.path.exists(p):
            canvas.alpha_composite(Image.open(p).convert("RGBA").resize((96, 96), Image.Resampling.LANCZOS), (x0 + 13, y0 + 10))
        lw = draw.textbbox((0, 0), lbl, font=f_tile)[2]
        draw.text((x0 + (tw - lw) // 2, y0 + 114), lbl, font=f_tile, fill=tc)

    pill_box = (660, 558, 1162, 598)
    draw.rounded_rectangle(pill_box, radius=20, fill=(58, 36, 24, 220), outline=(246, 194, 118, 140), width=1)
    pt = "14 Static .cur  +  4 Animated .ani  ·  CC BY-NC-SA 4.0"
    pw = draw.textbbox((0, 0), pt, font=f_chip)[2]
    draw.text((pill_box[0] + (pill_box[2] - pill_box[0] - pw) // 2, 567), pt, font=f_chip, fill=(255, 240, 212, 255))

    canvas.convert("RGB").save(OUT_PNG, quality=95)
    print(f"Saved Social Preview: {OUT_PNG} ({os.path.getsize(OUT_PNG)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
