"""Extract clean transparent RGBA assets for Claude Sunburst Cursors:
1. Four chibi Claude-chan stickers from the 2x2 generated sprite sheet
2. Official black collar bow with chrysanthemum & gold tassel from Row 4 (+ cream/gold variant)
3. Warm amber-brown eye boost + localized chrysanthemum-bow sway variants for 04_busy.ani
"""

import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF_SHEET = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CLAUDE_REF_SHEET", "")
ASSETS_DIR = os.path.join(ROOT, "build", "assets")
CHIBI_RAW = os.path.join(ASSETS_DIR, "chibi_sheet_raw.png")


def remove_outer_white_bg(rgb: np.ndarray, bg_thresh: float = 240.0, soft_band: float = 30.0) -> np.ndarray:
    h, w, _ = rgb.shape
    f = rgb.astype(np.float32)
    dist = np.sqrt(np.mean((255.0 - f) ** 2, axis=2))
    is_bg_candidate = (f.min(axis=2) >= bg_thresh) | (dist <= 16.0)

    labeled, _ = ndimage.label(is_bg_candidate, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    border_labels = set()
    border_labels.update(np.unique(labeled[0, :]))
    border_labels.update(np.unique(labeled[-1, :]))
    border_labels.update(np.unique(labeled[:, 0]))
    border_labels.update(np.unique(labeled[:, -1]))
    border_labels.discard(0)

    bg_mask = np.isin(labeled, list(border_labels))
    dist_from_bg = ndimage.distance_transform_edt(~bg_mask)
    edge_zone = (~bg_mask) & (dist_from_bg <= 2.2)

    alpha = np.where(bg_mask, 0.0, 1.0).astype(np.float32)
    fringe_alpha = np.clip((dist - 10.0) / soft_band, 0.0, 1.0)
    alpha = np.where(edge_zone & (f.min(axis=2) > 205), np.minimum(alpha, fringe_alpha), alpha)

    out_rgb = f.copy()
    semi = (alpha > 0.02) & (alpha < 0.98)
    for c in range(3):
        dec = (f[:, :, c] - (1.0 - alpha) * 255.0) / np.maximum(alpha, 0.08)
        out_rgb[:, :, c] = np.where(semi, np.clip(dec, 0, 255), out_rgb[:, :, c])

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return rgba


def keep_largest_component(rgba: np.ndarray) -> np.ndarray:
    opaque = rgba[:, :, 3] > 20
    dilated = ndimage.binary_dilation(opaque, iterations=3)
    labeled, num = ndimage.label(dilated)
    if num <= 1:
        return rgba
    counts = np.bincount(labeled.ravel())
    counts[0] = 0
    keep_labels = np.where(counts >= counts.max() * 0.04)[0]
    out = rgba.copy()
    out[~np.isin(labeled, keep_labels), 3] = 0
    return out


def trim_and_pad_square(rgba: np.ndarray, pad_ratio: float = 0.05, out_size: int = 256) -> Image.Image:
    ys, xs = np.where(rgba[:, :, 3] > 10)
    if len(xs) == 0:
        return Image.new("RGBA", (out_size, out_size), (0, 0, 0, 0))
    x0, x1 = xs.min(), xs.max() + 1
    y0, y1 = ys.min(), ys.max() + 1
    crop = rgba[y0:y1, x0:x1]
    ch, cw, _ = crop.shape
    side = int(max(cw, ch) * (1.0 + 2.0 * pad_ratio))
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    crop_im = Image.fromarray(crop, mode="RGBA")
    canvas.paste(crop_im, ((side - cw) // 2, (side - ch) // 2), crop_im)
    return canvas.resize((out_size, out_size), Image.Resampling.LANCZOS)


def add_sticker_rim(im: Image.Image, rim_color=(255, 252, 244), rim_alpha=225, radius=3) -> Image.Image:
    arr = np.array(im, dtype=np.float32)
    alpha = arr[:, :, 3] / 255.0
    dist = ndimage.distance_transform_edt(alpha < 0.35)
    rim = np.clip(1.0 - (dist - (radius - 0.8)) / 1.4, 0.0, 1.0)
    rim_a = rim * (rim_alpha / 255.0)
    out_a = alpha + rim_a * (1.0 - alpha)
    out = np.zeros_like(arr)
    for c in range(3):
        fg = arr[:, :, c] * alpha
        bg = rim_color[c] * rim_a * (1.0 - alpha)
        out[:, :, c] = np.where(out_a > 1e-4, (fg + bg) / np.maximum(out_a, 1e-4), 0.0)
    out[:, :, 3] = out_a * 255.0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGBA")


def make_cream_bow(im: Image.Image) -> Image.Image:
    """Recolor black velvet ribbon bow into warm parchment-cream while preserving the terracotta chrysanthemum."""
    arr = np.array(im, dtype=np.float32)
    rgb = arr[:, :, :3] / 255.0
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    is_orange = (rgb[:, :, 0] - rgb[:, :, 2] > 0.20) & (rgb[:, :, 0] > 0.45)
    is_rim = rgb.min(axis=2) > 0.90
    r_out = np.clip(0.84 + 0.16 * lum, 0.0, 1.0)
    g_out = np.clip(0.72 + 0.24 * lum, 0.0, 1.0)
    b_out = np.clip(0.56 + 0.34 * lum, 0.0, 1.0)
    keep = is_orange | is_rim
    out = np.zeros_like(arr)
    out[:, :, 0] = np.where(keep, rgb[:, :, 0], r_out) * 255.0
    out[:, :, 1] = np.where(keep, rgb[:, :, 1], g_out) * 255.0
    out[:, :, 2] = np.where(keep, rgb[:, :, 2], b_out) * 255.0
    out[:, :, 3] = arr[:, :, 3]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGBA")


def extract_props() -> None:
    if not REF_SHEET or not os.path.exists(REF_SHEET):
        print("Skipping prop extraction (pass ref sheet path as argv[1]).")
        return
    ref = Image.open(REF_SHEET).convert("RGB")
    arr = np.array(ref)

    # Row 4 black collar bow with terracotta chrysanthemum: x=[912, 1086], y=[1146, 1368]
    bow_crop = arr[1146:1368, 912:1086]
    bow_rgba = remove_outer_white_bg(bow_crop, bg_thresh=238.0, soft_band=30.0)
    bow_rgba = keep_largest_component(bow_rgba)
    bow_im = trim_and_pad_square(bow_rgba, pad_ratio=0.05, out_size=256)
    bow_im = add_sticker_rim(bow_im, rim_color=(255, 250, 238), rim_alpha=215, radius=3)
    bow_im.save(os.path.join(ASSETS_DIR, "chrys_bow.png"))
    print("Saved chrys_bow.png")

    bow_cr = make_cream_bow(bow_im)
    bow_cr = add_sticker_rim(bow_cr, rim_color=(56, 32, 21), rim_alpha=200, radius=2)
    bow_cr = add_sticker_rim(bow_cr, rim_color=(255, 252, 244), rim_alpha=220, radius=3)
    bow_cr.save(os.path.join(ASSETS_DIR, "chrys_bow_cream.png"))
    print("Saved chrys_bow_cream.png")

    # Row 4 gold tassel earring: x=[722, 792], y=[1140, 1375]
    tas_crop = arr[1140:1375, 722:792]
    tas_rgba = remove_outer_white_bg(tas_crop, bg_thresh=238.0, soft_band=28.0)
    tas_rgba = keep_largest_component(tas_rgba)
    tas_im = trim_and_pad_square(tas_rgba, pad_ratio=0.05, out_size=256)
    tas_im = add_sticker_rim(tas_im, rim_color=(255, 250, 238), rim_alpha=215, radius=3)
    tas_im.save(os.path.join(ASSETS_DIR, "gold_tassel.png"))
    print("Saved gold_tassel.png")


def extract_chibis() -> None:
    sheet = Image.open(CHIBI_RAW).convert("RGB")
    w, h = sheet.size
    arr = np.array(sheet)
    mx, my = w // 2, h // 2
    quads = {
        "chibi_wink.png": arr[0:my, 0:mx],
        "chibi_happy.png": arr[0:my, mx:w],
        "chibi_pout.png": arr[my:h, 0:mx],
        "chibi_curious.png": arr[my:h, mx:w],
    }
    for name, q in quads.items():
        rgba = remove_outer_white_bg(q, bg_thresh=238.0, soft_band=32.0)
        rgba = keep_largest_component(rgba)
        im = trim_and_pad_square(rgba, pad_ratio=0.05, out_size=256)
        im.save(os.path.join(ASSETS_DIR, name))
        print(f"Saved {name}")

    cols = ["chibi_wink.png", "chibi_happy.png", "chibi_pout.png", "chibi_curious.png", "chrys_bow.png", "chrys_bow_cream.png", "gold_tassel.png"]
    cell = 160
    montage = Image.new("RGBA", (cell * len(cols), cell * 2), (34, 22, 18, 255))
    montage.paste(Image.new("RGBA", (cell * len(cols), cell), (255, 250, 240, 255)), (0, cell))
    for i, name in enumerate(cols):
        p = os.path.join(ASSETS_DIR, name)
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGBA").resize((cell - 16, cell - 16), Image.Resampling.LANCZOS)
        montage.alpha_composite(im, (i * cell + 8, 8))
        montage.alpha_composite(im, (i * cell + 8, cell + 8))
    montage.convert("RGB").save(os.path.join(ASSETS_DIR, "assets_check.png"))
    print("Saved assets_check.png")


def boost_amber_eyes(rgba: np.ndarray, both: bool = True) -> np.ndarray:
    out = rgba.astype(np.float32).copy()
    h, w, _ = out.shape
    yy, xx = np.mgrid[0:h, 0:w]
    R, G, B = out[:, :, 0], out[:, :, 1], out[:, :, 2]
    lum = 0.299 * R + 0.587 * G + 0.114 * B

    boxes = [(xx >= 134) & (xx <= 178) & (yy >= 114) & (yy <= 162)]
    if both:
        boxes.append((xx >= 80) & (xx <= 122) & (yy >= 114) & (yy <= 162))
    for bx in boxes:
        # Restrict strictly to saturated amber/gold iris pixels (exclude light peach skin)
        is_amber = bx & (out[:, :, 3] > 200) & (lum > 70) & (lum < 195) & (R - B > 68) & (R > 125)
        bw = np.clip(ndimage.gaussian_filter(is_amber.astype(np.float32), sigma=0.9) * 1.25, 0.0, 1.0) * bx
        out[:, :, 0] = np.clip(out[:, :, 0] + bw * 22.0, 0, 255)
        out[:, :, 1] = np.clip(out[:, :, 1] + bw * 12.0, 0, 255)
        out[:, :, 2] = np.clip(out[:, :, 2] - bw * 14.0, 0, 255)
    return np.clip(out, 0, 255).astype(np.uint8)


def warp_hair_flower(rgba: np.ndarray, right_deg: float = 0.0, right_dy: float = 0.0,
                     hair_deg: float = 0.0) -> np.ndarray:
    """Gentle localized sway on viewer's-right chrysanthemum bow and outer wavy hair."""
    h, w, _ = rgba.shape
    f = rgba.astype(np.float32)
    alpha = f[:, :, 3:4] / 255.0
    prem = np.concatenate([f[:, :, :3] * alpha, f[:, :, 3:4]], axis=2)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    m_r = np.exp(-((xx - 204.0) ** 2 / (2.0 * 32.0 ** 2) + (yy - 82.0) ** 2 / (2.0 * 34.0 ** 2)))
    m_l = np.exp(-((xx - 44.0) ** 2 / (2.0 * 28.0 ** 2) + (yy - 146.0) ** 2 / (2.0 * 36.0 ** 2)))

    src_x, src_y = xx.copy(), yy.copy()
    if abs(right_deg) > 1e-3 or abs(right_dy) > 1e-3:
        px, py = 180.0, 74.0
        ang = np.deg2rad(right_deg) * m_r
        dx, dy = xx - px, yy - py
        ca, sa = np.cos(-ang), np.sin(-ang)
        src_x += (px + dx * ca - dy * sa - xx)
        src_y += (py + dx * sa + dy * ca - right_dy * m_r - yy)
    if abs(hair_deg) > 1e-3:
        px, py = 64.0, 128.0
        ang = np.deg2rad(hair_deg) * m_l
        dx, dy = xx - px, yy - py
        ca, sa = np.cos(-ang), np.sin(-ang)
        src_x += (px + dx * ca - dy * sa - xx)
        src_y += (py + dx * sa + dy * ca - yy)

    warped = np.zeros_like(prem)
    for c in range(4):
        warped[:, :, c] = ndimage.map_coordinates(prem[:, :, c], [src_y, src_x], order=3, mode="constant", cval=0.0)
    wa = np.clip(warped[:, :, 3:4], 0.0, 255.0)
    waf = wa / 255.0
    rgb = np.where(waf > 1e-3, warped[:, :, :3] / np.maximum(waf, 1e-3), 0.0)
    return np.concatenate([np.clip(rgb, 0.0, 255.0), wa], axis=2).astype(np.uint8)


def make_busy_variants() -> None:
    happy_raw = np.array(Image.open(os.path.join(ASSETS_DIR, "chibi_happy.png")).convert("RGBA"))
    wink_raw = np.array(Image.open(os.path.join(ASSETS_DIR, "chibi_wink.png")).convert("RGBA"))
    happy_enh = boost_amber_eyes(happy_raw, both=True)
    wink_enh = boost_amber_eyes(wink_raw, both=False)

    variants = {
        "busy_happy_idle.png": happy_enh,
        "busy_happy_sway_out.png": warp_hair_flower(happy_enh, right_deg=11.0, right_dy=3.0, hair_deg=-7.0),
        "busy_happy_sway_in.png": warp_hair_flower(happy_enh, right_deg=-8.0, right_dy=-1.5, hair_deg=6.0),
        "busy_wink_idle.png": wink_enh,
        "busy_wink_sway_out.png": warp_hair_flower(wink_enh, right_deg=12.0, right_dy=3.0, hair_deg=-7.0),
    }
    for fname, arr in variants.items():
        Image.fromarray(arr, mode="RGBA").save(os.path.join(ASSETS_DIR, fname))
        print(f"Saved {fname}")

    names = list(variants.keys())
    cell = 176
    m = Image.new("RGBA", (cell * len(names), cell * 2 + 48), (34, 22, 18, 255))
    m.paste(Image.new("RGBA", (cell * len(names), cell), (255, 250, 240, 255)), (0, cell))
    d = ImageDraw.Draw(m)
    for i, nm in enumerate(names):
        im = Image.fromarray(variants[nm], mode="RGBA")
        im_b = im.resize((cell - 16, cell - 16), Image.Resampling.LANCZOS)
        m.alpha_composite(im_b, (i * cell + 8, 8))
        m.alpha_composite(im_b, (i * cell + 8, cell + 8))
        m.alpha_composite(im.resize((32, 32), Image.Resampling.LANCZOS), (i * cell + cell // 2 - 16, cell * 2 + 10))
        d.text((i * cell + 6, cell * 2 + 2), nm.replace("busy_", "").replace(".png", ""), fill=(255, 228, 192, 255))
    m.convert("RGB").save(os.path.join(ASSETS_DIR, "busy_variants_check.png"))
    print("Saved busy_variants_check.png")


if __name__ == "__main__":
    extract_props()
    if os.path.exists(CHIBI_RAW):
        extract_chibis()
        make_busy_variants()
    else:
        print("chibi_sheet_raw.png not ready yet.")
