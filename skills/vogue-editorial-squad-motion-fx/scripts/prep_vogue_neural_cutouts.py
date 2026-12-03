import os
import sys
import time
import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image
from rembg import new_session, remove
from scipy.ndimage import binary_fill_holes

STUDIO_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(STUDIO_DIR, "public", "assets", "vogue_squad")
QA_DIR = os.path.join(STUDIO_DIR, "out", "qa")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)

USER_UPLOADED = (
    r"C:\Users\FATHUR\.gemini\antigravity\brain\a6f85481-b240-4163-af7a-417c3e1c288b\.user_uploaded"
)
BRAIN_ROOT = r"C:\Users\FATHUR\.gemini\antigravity\brain\a6f85481-b240-4163-af7a-417c3e1c288b"
WL_ASSETS = (
    r"C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f\scratch\when_lambo_v3\web\assets"
)
VIDEO_EXP_ROOT = r"c:\Users\FATHUR\Downloads\Video Experiment"

BASTER_CHAD_RAW = os.path.join(BRAIN_ROOT, "baster_chad_raw_1795546461359.jpg")
FROSTY_CHAD_RAW = os.path.join(BRAIN_ROOT, "sunday_euro_raw_v3_1795554364932.jpg")
DIKZY_CHAD_RAW = os.path.join(BRAIN_ROOT, "dikzy_clean_raw_1795554339344.jpg")
PHANTOM_SHEET = os.path.join(USER_UPLOADED, "media_1795540995030_0cfde577.jpg")
SOROS_GAYA = os.path.join(VIDEO_EXP_ROOT, "Gaya Soros.jpg")
SOROS_SOLO = os.path.join(VIDEO_EXP_ROOT, "Aset Karakter Soros 1 karakter.jpg")
OPT_GAYA = os.path.join(VIDEO_EXP_ROOT, "Mascot Optimum Gaya.jpg")
OPT_SHOULDER_DARK = os.path.join(VIDEO_EXP_ROOT, "Assets", "Optimum_Dark_60fps", "pose_over_shoulder.png")
DIKZY_WIDE = os.path.join(WL_ASSETS, "dikzyy_wide.png")


def keep_clean_components(alpha: np.ndarray, min_rel_area: float = 0.08) -> np.ndarray:
    fg = (alpha > 24).astype(np.uint8)
    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if n_labels <= 1:
        return alpha
    areas = [int(stats[i, cv2.CC_STAT_AREA]) for i in range(1, n_labels)]
    max_area = max(areas)
    keep = np.zeros_like(alpha, dtype=bool)
    for i in range(1, n_labels):
        if stats[i, cv2.CC_STAT_AREA] >= max_area * min_rel_area:
            keep |= labels == i
    return np.where(keep, alpha, 0).astype(np.uint8)


def decontaminate_edges_rgba(rgba: np.ndarray, solid_thresh: int = 235) -> np.ndarray:
    """Replace semi-transparent edge RGB with nearest opaque interior RGB so zero studio halo bleeds."""
    out = rgba.copy()
    a = out[:, :, 3]
    solid = (a >= solid_thresh).astype(np.uint8)
    if np.count_nonzero(solid) == 0:
        return out
    inv = (1 - solid).astype(np.uint8)
    dist, labels = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys_src, xs_src = np.where(solid > 0)
    # In DIST_LABEL_PIXEL, labels[y, x] is 1-based index into zero pixels in raster order
    edge = (a > 0) & (a < solid_thresh) & (dist <= 6.5)
    ys_e, xs_e = np.where(edge)
    if len(ys_e) > 0:
        idx = labels[ys_e, xs_e] - 1
        valid = (idx >= 0) & (idx < len(ys_src))
        out[ys_e[valid], xs_e[valid], :3] = out[ys_src[idx[valid]], xs_src[idx[valid]], :3]
    return out


def polish_smooth_texture_rgba(
    rgba: np.ndarray,
    target_h: int = 1350,
    denoise_d: int = 7,
    sigma_color: float = 16.0,
    sharp_amount: float = 0.28,
) -> np.ndarray:
    """Upscale smoothly (never magnify grain), bilateral-smooth compression noise, micro-sharpen RGB only."""
    h, w = rgba.shape[:2]
    if h != target_h:
        scale = target_h / float(h)
        new_w = max(1, int(round(w * scale)))
        pil = Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA), mode="RGBA")
        resized = pil.resize((new_w, target_h), Image.Resampling.LANCZOS)
        rgba = cv2.cvtColor(np.array(resized), cv2.COLOR_RGBA2BGRA)

    rgb_u8 = rgba[:, :, :3].copy()
    if denoise_d > 0 and sigma_color > 0:
        rgb_u8 = cv2.bilateralFilter(rgb_u8, d=denoise_d, sigmaColor=sigma_color, sigmaSpace=sigma_color)

    rgb = rgb_u8.astype(np.float32)
    if sharp_amount > 0:
        blur = cv2.GaussianBlur(rgb, (0, 0), 1.05)
        rgb = np.clip(rgb + sharp_amount * (rgb - blur), 0, 255)

    out = rgba.copy()
    out[:, :, :3] = rgb.astype(np.uint8)
    return decontaminate_edges_rgba(out)


def tighten_crop_rgba(rgba: np.ndarray, pad: int = 24) -> np.ndarray:
    ys, xs = np.where(rgba[:, :, 3] > 16)
    if len(xs) == 0:
        return rgba
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    crop = rgba[y0:y1, x0:x1]
    h, w = crop.shape[:2]
    out = np.zeros((h + 2 * pad, w + 2 * pad, 4), dtype=np.uint8)
    out[pad:pad + h, pad:pad + w] = crop
    return out


def rembg_matte_bgr(
    bgr: np.ndarray,
    session,
    trim_px: int = 1,
    alpha_floor: int = 28,
    min_rel_area: float = 0.14,
    post_mask_fn=None,
) -> np.ndarray:
    """Neural BiRefNet CPU matte + fringe trim + smooth AA + RGB edge decontamination + tight crop."""
    pil_rgb = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), mode="RGB")
    out_pil = remove(pil_rgb, session=session, post_process_mask=True)
    alpha = np.array(out_pil.convert("RGBA"))[:, :, 3].copy()

    if post_mask_fn is not None:
        alpha = post_mask_fn(bgr, alpha)

    alpha = keep_clean_components(alpha, min_rel_area=min_rel_area)
    if trim_px > 0:
        k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        alpha = cv2.erode(alpha, k3, iterations=trim_px)

    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.45)
    alpha = np.where(alpha < alpha_floor, 0, alpha).astype(np.uint8)
    alpha = keep_clean_components(alpha, min_rel_area=min_rel_area)

    bgra = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA)
    bgra[:, :, 3] = alpha
    bgra = decontaminate_edges_rgba(bgra, solid_thresh=232)
    return tighten_crop_rgba(bgra, pad=22)


def despill_green_rgba(rgba: np.ndarray) -> np.ndarray:
    """Eliminate all green-screen spill along white plush fur and skin fingertips."""
    out = rgba.copy()
    b = out[:, :, 0].astype(np.float32)
    g = out[:, :, 1].astype(np.float32)
    r = out[:, :, 2].astype(np.float32)
    a = out[:, :, 3]

    fg = (a > 12).astype(np.uint8)
    inner = cv2.erode(fg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)), iterations=1)
    edge_ring = (fg > 0) & (inner == 0)
    green_dom = g > np.maximum(r, b) + 4.0

    avg_rb = 0.5 * (r + b)
    replace_g = np.minimum(g, avg_rb + 2.0)
    mask = (edge_ring & (g > avg_rb)) | green_dom
    out[:, :, 1] = np.clip(np.where(mask, replace_g, g), 0, 255).astype(np.uint8)
    eroded = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    a_clean = cv2.GaussianBlur(eroded, (3, 3), 0.45)
    out[:, :, 3] = np.where(a_clean < 22, 0, a_clean).astype(np.uint8)
    return decontaminate_edges_rgba(out)


def detect_dikzy_crimson_hair_mask(rgba: np.ndarray) -> np.ndarray:
    """
    Precision RGB-ratio + HSV forehead hair-lock detector separating crimson hair
    (G < 95, R/max(G,B) >= 1.90) cleanly from warm peach forehead skin (G >= 101).
    """
    h, w = rgba.shape[:2]
    b = rgba[:, :, 0].astype(np.float32)
    g = rgba[:, :, 1].astype(np.float32)
    r = rgba[:, :, 2].astype(np.float32)
    a = rgba[:, :, 3]

    max_gb = np.maximum(g, b)
    ratio = r / (max_gb + 1.0)
    yy, xx = np.mgrid[0:h, 0:w]
    roi = (yy >= int(h * 0.115)) & (yy <= int(h * 0.295)) & (xx >= int(w * 0.390)) & (xx <= int(w * 0.620))
    is_red_seed = (
        roi
        & (a > 40)
        & (r >= 42.0)
        & (ratio >= 1.90)
        & (g < 95.0)
        & (b < 98.0)
    )

    n_lbl, lbl, st, _ = cv2.connectedComponentsWithStats(is_red_seed.astype(np.uint8), connectivity=8)
    if n_lbl <= 1:
        return np.zeros((h, w), dtype=np.float32)

    areas = [int(st[i, cv2.CC_STAT_AREA]) for i in range(1, n_lbl)]
    max_a = max(areas)
    seed = np.zeros((h, w), dtype=np.uint8)
    for i in range(1, n_lbl):
        if st[i, cv2.CC_STAT_AREA] >= max_a * 0.12:
            seed[lbl == i] = 1

    closed = cv2.morphologyEx(seed, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    filled = binary_fill_holes(closed > 0).astype(np.uint8)
    keep_hair = filled & (ratio >= 1.65) & (g < 102.0) & (b < 104.0)
    weight = cv2.GaussianBlur(keep_hair.astype(np.float32), (3, 3), 0.70)
    return np.clip(weight, 0.0, 1.0)


def enrich_dikzy_crimson_color(rgba: np.ndarray) -> np.ndarray:
    """Keep Dikzy's signature red hair lock richly saturated while keeping natural hair texture."""
    out = rgba.copy()
    w_red = detect_dikzy_crimson_hair_mask(out)
    b = out[:, :, 0].astype(np.float32)
    g = out[:, :, 1].astype(np.float32)
    r = out[:, :, 2].astype(np.float32)
    lum = np.clip((0.299 * r + 0.587 * g + 0.114 * b) / 255.0, 0.0, 1.0)

    t_r = np.clip(62.0 + (lum ** 0.72) * 204.0, 0, 255)
    t_g = np.clip(np.maximum(0.0, (lum - 0.54) * 52.0), 0, 48)
    t_b = np.clip(np.maximum(0.0, (lum - 0.58) * 56.0), 0, 52)

    blend = np.clip(w_red * 0.72, 0.0, 1.0)
    out[:, :, 2] = np.clip(r * (1.0 - blend) + t_r * blend, 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip(g * (1.0 - blend) + t_g * blend, 0, 255).astype(np.uint8)
    out[:, :, 0] = np.clip(b * (1.0 - blend) + t_b * blend, 0, 255).astype(np.uint8)
    return out


def make_vogue_bw_hq(rgba: np.ndarray, selective_crimson: bool = False) -> np.ndarray:
    """Smooth silver-gelatin Vogue B&W; optional smooth non-fading crimson hair lock for Dikzy."""
    out = rgba.copy()
    b = out[:, :, 0].astype(np.float32)
    g = out[:, :, 1].astype(np.float32)
    r = out[:, :, 2].astype(np.float32)
    a = out[:, :, 3]

    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    lum_sc = np.clip((lum - 0.07) / 0.87, 0.0, 1.0)
    lum_sc = lum_sc * lum_sc * (3.0 - 2.0 * lum_sc)
    bw = np.clip(8.0 + lum_sc * 244.0, 0, 255)

    out_b = bw.copy()
    out_g = bw.copy()
    out_r = bw.copy()

    if selective_crimson:
        w_red = detect_dikzy_crimson_hair_mask(out)
        t_r = np.clip(64.0 + (lum ** 0.70) * 208.0, 0, 255)
        t_g = np.clip(np.maximum(0.0, (lum - 0.52) * 52.0), 0, 50)
        t_b = np.clip(np.maximum(0.0, (lum - 0.56) * 56.0), 0, 54)
        out_r = out_r * (1.0 - w_red) + t_r * w_red
        out_g = out_g * (1.0 - w_red) + t_g * w_red
        out_b = out_b * (1.0 - w_red) + t_b * w_red

    return cv2.merge([out_b.astype(np.uint8), out_g.astype(np.uint8), out_r.astype(np.uint8), a])


def segment_baster_chad(bgr: np.ndarray, session) -> np.ndarray:
    """Neural BiRefNet matte for Baster 8K render."""
    rgba = rembg_matte_bgr(bgr, session, trim_px=1, alpha_floor=30, min_rel_area=0.14)
    return polish_smooth_texture_rgba(rgba, target_h=1350, denoise_d=5, sigma_color=10.0, sharp_amount=0.22)


def _frosty_post_mask(img_bgr: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """Ensure zero dark cast floor shadow puddle under Frosty's white feet."""
    h, _ = img_bgr.shape[:2]
    lum = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    yn = (np.arange(h, dtype=np.float32)[:, None]) / float(h)
    out = alpha.copy()
    out[(yn > 0.88) & (lum < 72.0)] = 0
    return out


def segment_frosty_chad(bgr: np.ndarray, session) -> np.ndarray:
    """Neural BiRefNet matte for Frosty 8K render with bottom floor-shadow guard."""
    rgba = rembg_matte_bgr(
        bgr,
        session,
        trim_px=1,
        alpha_floor=32,
        min_rel_area=0.14,
        post_mask_fn=_frosty_post_mask,
    )
    return polish_smooth_texture_rgba(rgba, target_h=1350, denoise_d=5, sigma_color=10.0, sharp_amount=0.22)


def segment_phantom_clean(quad_bgr: np.ndarray, session) -> np.ndarray:
    """Upscale 3x + bilateral smooth BEFORE neural BiRefNet matting (zero rectangular box noise)."""
    h0, w0 = quad_bgr.shape[:2]
    bgr = cv2.resize(quad_bgr, (w0 * 3, h0 * 3), interpolation=cv2.INTER_LANCZOS4)
    bgr = cv2.bilateralFilter(bgr, d=9, sigmaColor=20, sigmaSpace=20)
    rgba = rembg_matte_bgr(bgr, session, trim_px=1, alpha_floor=36, min_rel_area=0.14)
    return polish_smooth_texture_rgba(rgba, target_h=1350, denoise_d=7, sigma_color=14.0, sharp_amount=0.30)


def clean_soros_hair_bg_pockets(rgba: np.ndarray) -> np.ndarray:
    """Erase trapped dark studio slivers between outer hair spikes without touching hat brim or purple tassel."""
    out = rgba.copy()
    hh, ww = out.shape[:2]
    b, g, r, a = [out[:, :, i].astype(np.float32) for i in range(4)]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = np.max(out[:, :, :3], axis=2).astype(np.float32) - np.min(out[:, :, :3], axis=2).astype(np.float32)
    warm = r - b
    yy, xx = np.mgrid[0:hh, 0:ww]
    yn, xn = yy / float(hh), xx / float(ww)

    zone_a = (xn >= 0.138) & (xn <= 0.275) & (yn >= 0.318) & (yn <= 0.520) & ~((xn < 0.178) & (yn < 0.328))
    zone_bell_pocket = (xn >= 0.178) & (xn <= 0.225) & (yn >= 0.296) & (yn <= 0.330)
    zone_b = (xn >= 0.295) & (xn <= 0.365) & (yn >= 0.495) & (yn <= 0.558)
    zone_c = (xn >= 0.710) & (xn <= 0.788) & (yn >= 0.378) & (yn <= 0.482)
    zone_d = (xn >= 0.638) & (xn <= 0.785) & (yn >= 0.455) & (yn <= 0.580)

    bad_dark = (zone_a | zone_bell_pocket | zone_c | zone_d) & (a > 0) & (lum < 58.0) & (sat < 36.0)
    bad_tassel_gap = zone_b & (a > 0) & (lum < 74.0) & (sat < 16.0) & (np.abs(warm) < 16.0)

    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    fg = (a > 24).astype(np.uint8)
    edge_outer = (fg > 0) & (cv2.erode(fg, k3, iterations=2) == 0)
    bad_edge = (zone_a | zone_bell_pocket | zone_c | zone_d) & edge_outer & (lum < 88.0) & (sat < 36.0)

    kill = cv2.dilate((bad_dark | bad_tassel_gap | bad_edge).astype(np.uint8), k3, iterations=1) > 0
    alpha = out[:, :, 3].copy()
    alpha[kill] = 0

    # Clean tiny broken hairline fragments in zone_c narrow gap
    zc_fg = ((alpha > 20) & zone_c).astype(np.uint8)
    zc_open = cv2.morphologyEx(zc_fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    alpha[zone_c & (zc_fg > 0) & (zc_open == 0)] = 0

    # Seal tiny pinpoint holes (< 45 px) inside solid hair while keeping open pockets clear
    filled = binary_fill_holes(alpha > 20)
    pinholes = (filled & (alpha <= 20)).astype(np.uint8)
    nh, lbh, sth, _ = cv2.connectedComponentsWithStats(pinholes, connectivity=8)
    for ih in range(1, nh):
        if sth[ih, cv2.CC_STAT_AREA] < 45:
            alpha[lbh == ih] = 255

    alpha = keep_clean_components(alpha, min_rel_area=0.14)
    out[:, :, 3] = alpha
    return decontaminate_edges_rgba(out, solid_thresh=232)


def segment_soros_gaya_pose1(sheet_bgr: np.ndarray, session) -> np.ndarray:
    """Pre-mask Pose 2 ponytail/arm, then neural BiRefNet + hair-pocket cleanup for zero studio crust."""
    crop = sheet_bgr[:, :965].copy()
    bg_col = np.median(crop[:35, :35], axis=(0, 1)).astype(np.uint8)

    poly_ponytail = np.array([[748, 0], [965, 0], [965, 595], [922, 592], [835, 512], [748, 432]], dtype=np.int32)
    cv2.fillPoly(crop, [poly_ponytail], tuple(int(c) for c in bg_col))
    crop[675:, 828:] = bg_col
    crop[:, 928:] = bg_col

    rgba = rembg_matte_bgr(crop, session, trim_px=2, alpha_floor=42, min_rel_area=0.15)
    rgba = polish_smooth_texture_rgba(rgba, target_h=1350, denoise_d=5, sigma_color=11.0, sharp_amount=0.24)
    return clean_soros_hair_bg_pockets(rgba)


def segment_dikzy_chad(bgr: np.ndarray, session) -> np.ndarray:
    """Neural BiRefNet matte for new 8K clean-hand Dikzy render + crimson bangs enrichment."""
    rgba = rembg_matte_bgr(bgr, session, trim_px=1, alpha_floor=30, min_rel_area=0.14)
    rgba = polish_smooth_texture_rgba(rgba, target_h=1350, denoise_d=5, sigma_color=11.0, sharp_amount=0.24)
    return enrich_dikzy_crimson_color(rgba)


def segment_uniform_studio_solo(bgr: np.ndarray, session) -> np.ndarray:
    """Neural BiRefNet matte for standalone HD studio render."""
    rgba = rembg_matte_bgr(bgr, session, trim_px=2, alpha_floor=36, min_rel_area=0.15)
    return polish_smooth_texture_rgba(rgba, target_h=1350, denoise_d=5, sigma_color=11.0, sharp_amount=0.22)


def segment_optimum_gaya_pose1(sheet_bgr: np.ndarray, session) -> np.ndarray:
    """Pre-mask Pose 2 outstretched fingertips (`x=652..700`), then neural BiRefNet matte."""
    crop = sheet_bgr[:, :700].copy()
    bg_col = np.median(crop[:30, :30], axis=(0, 1)).astype(np.uint8)
    crop[600:830, 652:] = bg_col
    rgba = rembg_matte_bgr(crop, session, trim_px=2, alpha_floor=36, min_rel_area=0.15)
    return polish_smooth_texture_rgba(rgba, target_h=1350, denoise_d=5, sigma_color=11.0, sharp_amount=0.22)


def clean_existing_rgba(rgba: np.ndarray, despill_green: bool = False, polish_d: int = 7, sharp: float = 0.28) -> np.ndarray:
    out = rgba.copy()
    if despill_green:
        out = despill_green_rgba(out)
    else:
        a = out[:, :, 3]
        eroded = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
        a_clean = cv2.GaussianBlur(eroded, (3, 3), 0.45)
        out[:, :, 3] = np.where(a_clean < 22, 0, a_clean).astype(np.uint8)
        out[:, :, 3] = keep_clean_components(out[:, :, 3], min_rel_area=0.12)
        out = decontaminate_edges_rgba(out)
    out = tighten_crop_rgba(out, pad=22)
    return polish_smooth_texture_rgba(out, target_h=1350, denoise_d=polish_d, sigma_color=18.0, sharp_amount=sharp)


def composite_on_bg(rgba: np.ndarray, bg_bgr: tuple[int, int, int], box_w: int, box_h: int) -> np.ndarray:
    h, w = rgba.shape[:2]
    scale = min((box_w - 24) / float(w), (box_h - 24) / float(h))
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    pil = Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA), mode="RGBA").resize((nw, nh), Image.Resampling.LANCZOS)
    fg = cv2.cvtColor(np.array(pil), cv2.COLOR_RGBA2BGRA).astype(np.float32)
    canvas = np.full((box_h, box_w, 3), bg_bgr, dtype=np.float32)
    ox, oy = (box_w - nw) // 2, (box_h - nh) // 2
    a = fg[:, :, 3:4] / 255.0
    canvas[oy:oy + nh, ox:ox + nw] = fg[:, :, :3] * a + canvas[oy:oy + nh, ox:ox + nw] * (1.0 - a)
    return np.clip(canvas, 0, 255).astype(np.uint8)


def make_zoom_crop(rgba: np.ndarray, rx0: float, ry0: float, rx1: float, ry1: float, bg_bgr: tuple[int, int, int], box: int = 440) -> np.ndarray:
    h, w = rgba.shape[:2]
    sub = rgba[int(h * ry0):int(h * ry1), int(w * rx0):int(w * rx1)]
    return composite_on_bg(sub, bg_bgr, box, box)


def write_cutout_pair(name: str, rgba: np.ndarray, selective_crimson: bool = False) -> tuple[np.ndarray, np.ndarray]:
    color_path = os.path.join(OUT_DIR, f"{name}.png")
    bw_path = os.path.join(OUT_DIR, f"{name}_bw.png")
    bw = make_vogue_bw_hq(rgba, selective_crimson=selective_crimson)
    cv2.imwrite(color_path, rgba)
    cv2.imwrite(bw_path, bw)
    return rgba, bw


def main() -> None:
    skip_names: set[str] = set()
    if "--skip" in sys.argv:
        idx = sys.argv.index("--skip")
        if idx + 1 < len(sys.argv):
            skip_names = {s.strip() for s in sys.argv[idx + 1].split(",") if s.strip()}

    sess_opts = ort.SessionOptions()
    sess_opts.enable_cpu_mem_arena = False
    sess_opts.enable_mem_pattern = False
    sess_opts.intra_op_num_threads = 4
    sess_opts.inter_op_num_threads = 1
    print("Loading CPU-safe BiRefNet-General-Lite session...", flush=True)
    session = new_session("birefnet-general-lite", sess_opts=sess_opts, providers=["CPUExecutionProvider"])

    def _log_step(label: str, t_start: float) -> None:
        print(f"  [ok] {label} in {time.time() - t_start:.1f}s", flush=True)

    # 1. Baster 8K Giga-Chad
    if "baster" in skip_names and os.path.isfile(os.path.join(OUT_DIR, "baster_chad.png")):
        baster_chad = cv2.imread(os.path.join(OUT_DIR, "baster_chad.png"), cv2.IMREAD_UNCHANGED)
        print("  [reuse] baster_chad.png", flush=True)
    else:
        t0 = time.time()
        baster_raw = cv2.imread(BASTER_CHAD_RAW)
        if baster_raw is None:
            raise FileNotFoundError(BASTER_CHAD_RAW)
        baster_chad, _ = write_cutout_pair("baster_chad", segment_baster_chad(baster_raw, session))
        _log_step("baster_chad", t0)

    # 2. Frosty 8K Giga-Chad
    if "frosty" in skip_names and os.path.isfile(os.path.join(OUT_DIR, "frosty_chad.png")):
        frosty_chad = cv2.imread(os.path.join(OUT_DIR, "frosty_chad.png"), cv2.IMREAD_UNCHANGED)
        print("  [reuse] frosty_chad.png", flush=True)
    else:
        t0 = time.time()
        frosty_raw = cv2.imread(FROSTY_CHAD_RAW)
        if frosty_raw is None:
            raise FileNotFoundError(FROSTY_CHAD_RAW)
        frosty_chad, _ = write_cutout_pair("frosty_chad", segment_frosty_chad(frosty_raw, session))
        _log_step("frosty_chad", t0)

    # 3. Soros High-Res Fist-Up Ronin + 2048px Studio Hero
    if "soros" in skip_names and os.path.isfile(os.path.join(OUT_DIR, "soros_chad.png")):
        soros_chad = cv2.imread(os.path.join(OUT_DIR, "soros_chad.png"), cv2.IMREAD_UNCHANGED)
        print("  [reuse] soros_chad.png", flush=True)
    else:
        t0 = time.time()
        soros_sheet = cv2.imread(SOROS_GAYA)
        if soros_sheet is None:
            raise FileNotFoundError(SOROS_GAYA)
        soros_chad, _ = write_cutout_pair("soros_chad", segment_soros_gaya_pose1(soros_sheet, session))
        _log_step("soros_chad", t0)

    if "soros_hd" in skip_names and os.path.isfile(os.path.join(OUT_DIR, "soros_hero_hd.png")):
        print("  [reuse] soros_hero_hd.png", flush=True)
    else:
        t0 = time.time()
        soros_solo_raw = cv2.imread(SOROS_SOLO)
        if soros_solo_raw is not None:
            soros_hd = segment_uniform_studio_solo(soros_solo_raw, session)
            cv2.imwrite(os.path.join(OUT_DIR, "soros_hero_hd.png"), soros_hd)
            _log_step("soros_hero_hd", t0)

    # 4. Optimum CEO Lapel-Hold + Katana Over-Shoulder Swagger
    if "optimum" in skip_names and os.path.isfile(os.path.join(OUT_DIR, "optimum_chad.png")):
        opt_chad = cv2.imread(os.path.join(OUT_DIR, "optimum_chad.png"), cv2.IMREAD_UNCHANGED)
        print("  [reuse] optimum_chad.png", flush=True)
    else:
        t0 = time.time()
        opt_sheet = cv2.imread(OPT_GAYA)
        if opt_sheet is None:
            raise FileNotFoundError(OPT_GAYA)
        opt_chad, _ = write_cutout_pair("optimum_chad", segment_optimum_gaya_pose1(opt_sheet, session))
        _log_step("optimum_chad", t0)

    opt_sh_raw = cv2.imread(OPT_SHOULDER_DARK, cv2.IMREAD_UNCHANGED)
    if opt_sh_raw is not None and "optimum" not in skip_names:
        opt_katana = clean_existing_rgba(opt_sh_raw, despill_green=False, polish_d=7, sharp=0.28)
        cv2.imwrite(os.path.join(OUT_DIR, "optimum_katana_chad.png"), opt_katana)
        cv2.imwrite(os.path.join(OUT_DIR, "optimum_katana_chad_bw.png"), make_vogue_bw_hq(opt_katana))

    # 5. Phantom / Jultoshi Suit Chibi (3x bilateral + BiRefNet neural matting)
    if (
        "phantom" in skip_names
        and os.path.isfile(os.path.join(OUT_DIR, "phantom_chad.png"))
        and os.path.isfile(os.path.join(OUT_DIR, "phantom_front_clean.png"))
    ):
        phantom_chad = cv2.imread(os.path.join(OUT_DIR, "phantom_chad.png"), cv2.IMREAD_UNCHANGED)
        ph_front_rgba = cv2.imread(os.path.join(OUT_DIR, "phantom_front_clean.png"), cv2.IMREAD_UNCHANGED)
        print("  [reuse] phantom_chad.png & phantom_front_clean.png", flush=True)
    else:
        t0 = time.time()
        ph_sheet = cv2.imread(PHANTOM_SHEET)
        if ph_sheet is None:
            raise FileNotFoundError(PHANTOM_SHEET)
        ph_persp_rgba = segment_phantom_clean(ph_sheet[382:738, 512:1024], session)
        _log_step("phantom_chad", t0)
        t0 = time.time()
        ph_front_rgba = segment_phantom_clean(ph_sheet[0:356, 0:512], session)
        _log_step("phantom_front_clean", t0)
        phantom_chad, _ = write_cutout_pair("phantom_chad", ph_persp_rgba)
        cv2.imwrite(os.path.join(OUT_DIR, "phantom_front_clean.png"), ph_front_rgba)

    # 6. Dikzy (8K clean-hand Vogue pose + rich crimson hair streak in BOTH color and B&W)
    if "dikzy" in skip_names and os.path.isfile(os.path.join(OUT_DIR, "dikzy_chad.png")):
        dikzy_chad = cv2.imread(os.path.join(OUT_DIR, "dikzy_chad.png"), cv2.IMREAD_UNCHANGED)
        dikzy_bw = cv2.imread(os.path.join(OUT_DIR, "dikzy_chad_bw.png"), cv2.IMREAD_UNCHANGED)
        print("  [reuse] dikzy_chad.png", flush=True)
    else:
        t0 = time.time()
        dk_raw = cv2.imread(DIKZY_CHAD_RAW)
        if dk_raw is None:
            raise FileNotFoundError(DIKZY_CHAD_RAW)
        dikzy_clean = segment_dikzy_chad(dk_raw, session)
        dikzy_chad, dikzy_bw = write_cutout_pair("dikzy_chad", dikzy_clean, selective_crimson=True)
        _log_step("dikzy_chad", t0)

    # Build comprehensive Checkpoint 1 Zoomed Neural Audit Sheet
    cell_w, cell_h = 360, 440
    row1 = np.hstack([
        composite_on_bg(baster_chad, (56, 12, 56), cell_w, cell_h),
        composite_on_bg(frosty_chad, (56, 12, 56), cell_w, cell_h),
        composite_on_bg(soros_chad, (56, 12, 56), cell_w, cell_h),
        composite_on_bg(opt_chad, (56, 12, 56), cell_w, cell_h),
        composite_on_bg(phantom_chad, (56, 12, 56), cell_w, cell_h),
        composite_on_bg(dikzy_chad, (56, 12, 56), cell_w, cell_h),
    ])
    row2 = np.hstack([
        composite_on_bg(baster_chad, (245, 244, 244), cell_w, cell_h),
        composite_on_bg(frosty_chad, (245, 244, 244), cell_w, cell_h),
        composite_on_bg(soros_chad, (245, 244, 244), cell_w, cell_h),
        composite_on_bg(opt_chad, (245, 244, 244), cell_w, cell_h),
        composite_on_bg(phantom_chad, (245, 244, 244), cell_w, cell_h),
        composite_on_bg(dikzy_chad, (245, 244, 244), cell_w, cell_h),
    ])
    z_cells = [
        make_zoom_crop(soros_chad, 0.10, 0.25, 0.30, 0.43, (245, 244, 244), cell_w),     # Soros L brim/hair
        make_zoom_crop(soros_chad, 0.67, 0.35, 0.85, 0.52, (245, 244, 244), cell_w),     # Soros R arc/ofuda
        make_zoom_crop(soros_chad, 0.58, 0.45, 0.79, 0.59, (245, 244, 244), cell_w),     # Soros R lower hair
        make_zoom_crop(frosty_chad, 0.08, 0.05, 0.92, 0.65, (28, 28, 185), cell_w),      # Sunday eyes & European coat
        make_zoom_crop(dikzy_chad, 0.08, 0.34, 0.92, 0.78, (15, 16, 10), cell_w),        # Dikzy hands/fingers color
        make_zoom_crop(dikzy_bw, 0.15, 0.08, 0.85, 0.72, (245, 244, 244), cell_w),       # Dikzy B&W hair + hands
    ]
    z_resized = [cv2.resize(c, (cell_w, cell_h)) for c in z_cells]
    row3 = np.hstack(z_resized)
    audit = np.vstack([row1, row2, row3])
    audit_path = os.path.join(QA_DIR, "neural_cutout_zoom_audit.png")
    cv2.imwrite(audit_path, audit)
    fix_path = os.path.join(QA_DIR, "fix_v4_zoom_audit.png")
    cv2.imwrite(fix_path, np.vstack([row2, row3]))

    print("Generated all BiRefNet Neural Matte cutouts cleanly:")
    for fn in sorted(os.listdir(OUT_DIR)):
        if "chad" in fn or "phantom_front_clean" in fn or "soros_hero_hd" in fn:
            im_c = cv2.imread(os.path.join(OUT_DIR, fn), cv2.IMREAD_UNCHANGED)
            print(f"  {fn:28s} -> {im_c.shape[1]}x{im_c.shape[0]}")
    print(f"Saved Checkpoint 1 Neural Audit -> {audit_path}")


if __name__ == "__main__":
    main()
