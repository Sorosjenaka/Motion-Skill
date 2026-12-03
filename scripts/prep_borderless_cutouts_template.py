import os
import shutil
import cv2
import numpy as np
from PIL import Image

OUT_DIR = r"D:\Video Experiment\optimum_popbrutalist_3\cutouts_v4"
STAGE_DIR = r"C:\Users\FATHUR\.agent_repos\open-design\.od\projects\optimum-popbrutalist-3\.hyperframes-cache\pop3\assets\cutouts_v4"
QC_DIR = r"D:\Video Experiment\optimum_popbrutalist_3\qc"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(STAGE_DIR, exist_ok=True)
os.makedirs(QC_DIR, exist_ok=True)

SOURCES = {
    "opt_p1": r"D:\Video Experiment\shortform-9x16-studio\public\assets\amber_punk_squad\optimum_punk_megaphone.png",
    "soros_p1": r"D:\Video Experiment\shortform-9x16-studio\public\assets\aurora_optimum_squad\soros_peace_gourd.png",
    "opt_p2": r"D:\Video Experiment\optimum_cosmos_1\cutouts\act1b_opt_float.png",
    "soros_p2": r"D:\Video Experiment\shortform-9x16-studio\public\assets\amber_punk_squad\soros_punk_torn_stand.png",
    "opt_p3": r"D:\Video Experiment\shortform-9x16-studio\public\assets\cinematic_optimum_baster\opt_pose_finish.png",
    "soros_p3": r"D:\Video Experiment\shortform-9x16-studio\public\assets\aurora_optimum_squad\soros_hero_hd.png",
    "opt_p4": r"D:\Video Experiment\shortform-9x16-studio\public\assets\ios_optimum_sunday\optimum_leap_kick.png",
    "soros_p4": r"D:\Video Experiment\shortform-9x16-studio\public\assets\aurora_optimum_squad\soros_wind_dash.png",
    "opt_p5": r"D:\Video Experiment\shortform-9x16-studio\public\assets\aurora_optimum_squad\optimum_shoulder.png",
    "soros_p5": r"D:\Video Experiment\shortform-9x16-studio\public\assets\amber_punk_squad\soros_punk_skateboard.png",
}


def keep_clean_components(alpha: np.ndarray, min_rel_area: float = 0.05) -> np.ndarray:
    fg = (alpha > 24).astype(np.uint8)
    n_l, lbl, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if n_l <= 1:
        return alpha
    max_a = max(int(st[i, cv2.CC_STAT_AREA]) for i in range(1, n_l))
    keep = np.zeros_like(alpha, dtype=bool)
    for i in range(1, n_l):
        if st[i, cv2.CC_STAT_AREA] >= max_a * min_rel_area:
            keep |= (lbl == i)
    return np.where(keep, alpha, 0).astype(np.uint8)


def decontaminate_edges_rgba(rgba: np.ndarray, solid_thresh: int = 232) -> np.ndarray:
    out = rgba.copy()
    a = out[:, :, 3]
    solid = (a >= solid_thresh).astype(np.uint8)
    if np.count_nonzero(solid) == 0:
        return out
    inv = (1 - solid).astype(np.uint8)
    dist, labels = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys_src, xs_src = np.where(solid > 0)
    edge = (a > 0) & (a < solid_thresh) & (dist <= 6.0)
    ys_e, xs_e = np.where(edge)
    if len(ys_e) > 0:
        idx = labels[ys_e, xs_e] - 1
        valid = (idx >= 0) & (idx < len(ys_src))
        out[ys_e[valid], xs_e[valid], :3] = out[ys_src[idx[valid]], xs_src[idx[valid]], :3]
    return out


def tighten_crop(rgba: np.ndarray, pad: int = 16) -> np.ndarray:
    ys, xs = np.where(rgba[:, :, 3] > 16)
    if len(xs) == 0:
        return rgba
    crop = rgba[int(ys.min()):int(ys.max()) + 1, int(xs.min()):int(xs.max()) + 1]
    h, w = crop.shape[:2]
    out = np.zeros((h + 2 * pad, w + 2 * pad, 4), dtype=np.uint8)
    out[pad:pad + h, pad:pad + w] = crop
    return out


def load_clean_png(path: str, target_h: int = 860) -> np.ndarray:
    bgra = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if bgra is None or bgra.shape[2] != 4:
        raise ValueError(f"Missing or non-RGBA PNG: {path}")
    a = np.where(bgra[:, :, 3] < 28, 0, bgra[:, :, 3]).astype(np.uint8)
    a = keep_clean_components(a, 0.05)
    bgra[:, :, 3] = a
    bgra = decontaminate_edges_rgba(bgra)
    bgra = tighten_crop(bgra, pad=14)
    h, w = bgra.shape[:2]
    scale = target_h / float(h)
    nw = max(1, int(round(w * scale)))
    pil = Image.fromarray(cv2.cvtColor(bgra, cv2.COLOR_BGRA2RGBA), mode="RGBA").resize((nw, target_h), Image.Resampling.LANCZOS)
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGBA2BGRA)


def add_3d_extrusion(bgra: np.ndarray, dx: int = -14, dy: int = 16, steps: int = 14, color_bgr=(10, 10, 14)) -> np.ndarray:
    """Adds TRUE 3D solid block extrusion shadow (matching 3.mp4's 3D extruded typography, NO sticker outline!)."""
    h, w = bgra.shape[:2]
    pad_l = max(12, abs(dx) + 12)
    pad_r = max(12, abs(dx) + 12)
    pad_t = max(12, abs(dy) + 12)
    pad_b = max(12, abs(dy) + 12)
    ch, cw = h + pad_t + pad_b, w + pad_l + pad_r
    ext_a = np.zeros((ch, cw), dtype=np.uint8)
    src_a = bgra[:, :, 3]
    for i in range(1, steps + 1):
        ox = int(round(dx * i / steps))
        oy = int(round(dy * i / steps))
        y0, x0 = pad_t + oy, pad_l + ox
        ext_a[y0:y0 + h, x0:x0 + w] = np.maximum(ext_a[y0:y0 + h, x0:x0 + w], src_a)

    canvas = np.zeros((ch, cw, 4), dtype=np.uint8)
    canvas[:, :, 0] = color_bgr[0]
    canvas[:, :, 1] = color_bgr[1]
    canvas[:, :, 2] = color_bgr[2]
    canvas[:, :, 3] = ext_a

    # Alpha composite foreground cleanly on top of 3D extrusion
    fg_a = (src_a.astype(np.float32) / 255.0)[..., None]
    roi = canvas[pad_t:pad_t + h, pad_l:pad_l + w, :3].astype(np.float32)
    fg = bgra[:, :, :3].astype(np.float32)
    canvas[pad_t:pad_t + h, pad_l:pad_l + w, :3] = np.clip(fg * fg_a + roi * (1.0 - fg_a), 0, 255).astype(np.uint8)
    canvas[pad_t:pad_t + h, pad_l:pad_l + w, 3] = np.maximum(canvas[pad_t:pad_t + h, pad_l:pad_l + w, 3], src_a)
    return tighten_crop(canvas, pad=12)


def style1_3d_pop_extruded(bgra: np.ndarray, rim_bgr=(255, 255, 255)) -> np.ndarray:
    """Act 1: Razor-clean high-contrast 3D vinyl (ZERO messy offset shadow bars, ZERO sticker outline!)."""
    out = bgra.copy()
    hsv = cv2.cvtColor(out[:, :, :3], cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.20, 0, 255)
    hsv[:, :, 2] = np.clip((hsv[:, :, 2] - 118) * 1.14 + 130, 0, 255)
    out[:, :, :3] = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    return tighten_crop(out, pad=12)


def style2_violet_gold_risograph(bgra: np.ndarray, boost_gold: bool = False) -> np.ndarray:
    """Act 2: BORDERLESS Electric Violet / Canary Gold / White Risograph mounted directly onto 3D Street Signs!"""
    out = bgra.copy()
    b, g, r, a = cv2.split(out)
    lum = (0.114 * b + 0.587 * g + 0.299 * r).astype(np.float32) / 255.0
    if boost_gold:
        lum = np.clip(np.power(lum, 0.78) * 1.15, 0, 1)
    orig = out[:, :, :3].astype(np.float32)
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dots = (np.sin(xx * 0.65) * np.sin(yy * 0.65)) * 0.05
    lt = np.clip(lum + dots, 0, 1)[..., None]

    c0 = np.array([28, 8, 22], dtype=np.float32)
    c1 = np.array([252, 24, 120], dtype=np.float32)
    c2 = np.array([0, 204, 252], dtype=np.float32)
    c3 = np.array([255, 255, 255], dtype=np.float32)

    t1 = np.clip(lt / 0.34, 0, 1)
    t2 = np.clip((lt - 0.34) / 0.34, 0, 1)
    t3 = np.clip((lt - 0.68) / 0.32, 0, 1)
    pop = c0 * (1 - t1) + c1 * t1
    pop = pop * (1 - t2) + c2 * t2
    pop = pop * (1 - t3) + c3 * t3
    out[:, :, :3] = np.clip(orig * 0.22 + pop * 0.78, 0, 255).astype(np.uint8)
    return tighten_crop(out, pad=12)


def style3_silkscreen_gold_ink(bgra: np.ndarray) -> np.ndarray:
    """Act 3: BORDERLESS 2-Tone Signal Gold (#F8BA00) + Pitch Black (#09090B) Comic Silkscreen with crisp 4px ink contour!"""
    out = bgra.copy()
    b, g, r, a = cv2.split(out)
    lum = (0.114 * b + 0.587 * g + 0.299 * r).astype(np.float32)
    edges = cv2.Canny(np.clip(lum, 0, 255).astype(np.uint8), 50, 130)
    edges = cv2.dilate(edges, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))

    t = np.clip(lum / 255.0, 0, 1)[..., None]
    ink = np.array([10, 10, 12], dtype=np.float32)
    gold = np.array([0, 186, 248], dtype=np.float32)
    cream = np.array([220, 236, 252], dtype=np.float32)

    w1 = np.clip((t - 0.22) / 0.32, 0, 1)
    w2 = np.clip((t - 0.76) / 0.22, 0, 1)
    comic = ink * (1 - w1) + gold * w1
    comic = comic * (1 - w2) + cream * w2
    comic[edges > 0] = ink
    out[:, :, :3] = np.clip(comic, 0, 255).astype(np.uint8)

    # Crisp 4px black ink hairline around silhouette so pale highlights NEVER vanish on yellow!
    h, w = out.shape[:2]
    pad = 10
    canvas = np.zeros((h + 2 * pad, w + 2 * pad, 4), dtype=np.uint8)
    canvas[pad:pad + h, pad:pad + w] = out
    mask = (canvas[:, :, 3] > 110).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    ring = cv2.GaussianBlur(cv2.dilate(mask, k), (3, 3), 0.5)
    fg_w = (canvas[:, :, 3].astype(np.float32) / 255.0)[..., None]
    ink_arr = np.array([10, 10, 12], dtype=np.float32)
    canvas[:, :, :3] = np.clip(canvas[:, :, :3].astype(np.float32) * fg_w + ink_arr * (1.0 - fg_w), 0, 255).astype(np.uint8)
    canvas[:, :, 3] = np.maximum(canvas[:, :, 3], ring)
    return tighten_crop(canvas, pad=10)


def style4_crt_broadcast_gold(bgra: np.ndarray) -> np.ndarray:
    """Act 4: BORDERLESS Retro CRT Phosphor Broadcast (Heavy Scanlines + RGB Split + Gold/Ink High-Contrast TV Tube)."""
    out = bgra.copy()
    h, w = out.shape[:2]
    b, g, r, a = cv2.split(out)
    r_shift = np.roll(r, -7, axis=1)
    b_shift = np.roll(b, 7, axis=1)
    a_l = np.roll(a, -7, axis=1) > 110
    a_r = np.roll(a, 7, axis=1) > 110
    r_ch = np.where(a_l, r_shift, r).astype(np.float32)
    g_ch = g.astype(np.float32)
    b_ch = np.where(a_r, b_shift, b).astype(np.float32)

    # Punchy broadcast CRT contrast with warm phosphor highlight
    crt_r = np.clip((r_ch - 108) * 1.32 + 126, 0, 255)
    crt_g = np.clip((g_ch - 110) * 1.24 + 122, 0, 255)
    crt_b = np.clip((b_ch - 112) * 1.18 + 114, 0, 255)

    # Strong authentic CRT scanline raster
    yy = np.arange(h)[:, None]
    scan = np.where((yy % 6) < 2, 0.58, np.where((yy % 6) == 3, 1.12, 0.94)).astype(np.float32)
    out[:, :, 0] = np.clip(crt_b * scan, 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip(crt_g * scan, 0, 255).astype(np.uint8)
    out[:, :, 2] = np.clip(crt_r * scan, 0, 255).astype(np.uint8)
    return tighten_crop(out, pad=12)


def style5_chrome_noir_borderless(bgra: np.ndarray) -> np.ndarray:
    """Act 5: BORDERLESS Editorial Liquid-Chrome Silver-Gelatin Noir + Selective Neon Accent (zero outline halo!)."""
    out = bgra.copy()
    b, g, r, a = cv2.split(out)
    lum = (0.114 * b + 0.587 * g + 0.299 * r).astype(np.float32) / 255.0
    chrome = np.clip((lum - 0.44) * 1.58 + 0.50, 0.0, 1.0)
    chrome = np.clip(chrome + np.power(np.clip(lum - 0.65, 0, 1) / 0.35, 1.7) * 0.28, 0, 1) * 255.0
    bw = np.stack([chrome * 1.04, chrome * 1.00, chrome * 0.96], axis=-1)

    hsv = cv2.cvtColor(out[:, :, :3], cv2.COLOR_BGR2HSV)
    is_neon = (hsv[:, :, 1] > 95) & (hsv[:, :, 2] > 75)
    orig = out[:, :, :3].astype(np.float32)
    final_rgb = np.where(is_neon[..., None], np.clip(orig * 1.18, 0, 255), bw)
    out[:, :, :3] = np.clip(final_rgb, 0, 255).astype(np.uint8)
    return tighten_crop(out, pad=12)


def main():
    items = [
        ("v4_p1_opt.png", style1_3d_pop_extruded(load_clean_png(SOURCES["opt_p1"]), (15, 218, 245))),
        ("v4_p1_soros.png", style1_3d_pop_extruded(load_clean_png(SOURCES["soros_p1"]), (252, 4, 100))),
        ("v4_p2_opt.png", style2_violet_gold_risograph(load_clean_png(SOURCES["opt_p2"]))),
        ("v4_p2_soros.png", style2_violet_gold_risograph(load_clean_png(SOURCES["soros_p2"]), boost_gold=True)),
        ("v4_p3_opt.png", style3_silkscreen_gold_ink(load_clean_png(SOURCES["opt_p3"]))),
        ("v4_p3_soros.png", style3_silkscreen_gold_ink(load_clean_png(SOURCES["soros_p3"]))),
        ("v4_p4_opt.png", style4_crt_broadcast_gold(load_clean_png(SOURCES["opt_p4"]))),
        ("v4_p4_soros.png", style4_crt_broadcast_gold(load_clean_png(SOURCES["soros_p4"]))),
        ("v4_p5_opt.png", style5_chrome_noir_borderless(load_clean_png(SOURCES["opt_p5"]))),
        ("v4_p5_soros.png", style5_chrome_noir_borderless(load_clean_png(SOURCES["soros_p5"]))),
    ]
    for fname, img in items:
        p1 = os.path.join(OUT_DIR, fname)
        p2 = os.path.join(STAGE_DIR, fname)
        cv2.imwrite(p1, img)
        shutil.copy2(p1, p2)
        print(f"Wrote {fname}: {img.shape[1]}x{img.shape[0]}")


if __name__ == "__main__":
    main()
