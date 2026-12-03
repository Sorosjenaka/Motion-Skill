import math
import numpy as np
import cv2
from scipy.signal import lfilter
from PIL import Image, ImageDraw, ImageFont

FONTS = {
    "bold": r"C:\Windows\Fonts\ariblk.ttf",
    "gill_ub": r"C:\Windows\Fonts\GILSANUB.TTF",
    "gill_ub_cd": r"C:\Windows\Fonts\GILLUBCD.TTF",
    "franklin_hv": r"C:\Windows\Fonts\FRAHV.TTF",
    "franklin_hvi": r"C:\Windows\Fonts\FRAHVIT.TTF",
    "segoe_bl": r"C:\Windows\Fonts\seguibl.ttf",
    "segoe_bli": r"C:\Windows\Fonts\seguibli.ttf",
    "berlin_b": r"C:\Windows\Fonts\BRLNSB.TTF",
    "bauhaus": r"C:\Windows\Fonts\BAUHS93.TTF",
    "showcard": r"C:\Windows\Fonts\SHOWG.TTF",
    "rounded": r"C:\Windows\Fonts\ARLRDBD.TTF",
    "cooper": r"C:\Windows\Fonts\COOPBL.TTF",
    "sans_bold": r"C:\Windows\Fonts\arialbd.ttf",
    "sans_italic": r"C:\Windows\Fonts\arialbi.ttf",
    "gothic_bold": r"C:\Windows\Fonts\GOTHICB.TTF",
    "bodoni_r": r"C:\Windows\Fonts\BOD_R.TTF",
    "bodoni_b": r"C:\Windows\Fonts\BOD_B.TTF",
    "bodoni_i": r"C:\Windows\Fonts\BOD_I.TTF",
    "bodoni_bi": r"C:\Windows\Fonts\BOD_BI.TTF",
    "calisto_b": r"C:\Windows\Fonts\CALISTB.TTF",
    "serif": r"C:\Windows\Fonts\times.ttf",
    "serif_bold": r"C:\Windows\Fonts\timesbd.ttf",
    "serif_italic": r"C:\Windows\Fonts\timesi.ttf",
    "serif_bi": r"C:\Windows\Fonts\timesbi.ttf",
    "georgia": r"C:\Windows\Fonts\georgia.ttf",
    "georgia_b": r"C:\Windows\Fonts\georgiab.ttf",
    "georgia_i": r"C:\Windows\Fonts\georgiai.ttf",
    "impact": r"C:\Windows\Fonts\impact.ttf",
}

_FONT_CACHE = {}

def get_font(key: str, size: int) -> ImageFont.FreeTypeFont:
    k = (key, int(max(6, size)))
    if k not in _FONT_CACHE:
        _FONT_CACHE[k] = ImageFont.truetype(FONTS[key], k[1])
    return _FONT_CACHE[k]

def clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)

def ae_ease(u: float, mode: str = "snap") -> float:
    x = clamp01(u)
    if mode == "linear":
        return x
    if mode == "snap":
        return 1.0 - math.pow(1.0 - x, 4.2)
    if mode == "expo_out":
        return 1.0 if x >= 1.0 else 1.0 - math.pow(2.0, -11.0 * x)
    if mode == "expo_in":
        return 0.0 if x <= 0.0 else math.pow(2.0, 11.0 * (x - 1.0))
    if mode == "whip":
        return 16 * x**5 if x < 0.5 else 1.0 - math.pow(-2 * x + 2, 5) / 2.0
    return x * x * (3.0 - 2.0 * x)

def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t

def get_mask_bbox(alpha_f32: np.ndarray, thresh: float = 0.15):
    ys, xs = np.where(alpha_f32 > thresh)
    if len(ys) == 0:
        h, w = alpha_f32.shape[:2]
        return (w * 0.4, h * 0.42, w * 0.6, h * 0.58)
    return (float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max()))

# ==============================================================================
# 1. TRUE AFTER EFFECTS CC LIGHT BURST 2.5 (V6 PRECISION BALANCED VOLUMETRIC BEAMS)
# ==============================================================================
def ae_cc_light_burst_layer(
    src_lin: np.ndarray,
    cx: float,
    cy: float,
    decay: float = 0.885,
    intensity: float = 0.28,
    threshold: float = 0.12,
    tint=(1.0, 1.0, 1.0),
    angular_smooth: int = 5,
) -> np.ndarray:
    h, w = src_lin.shape[:2]
    lum = 0.2126 * src_lin[:, :, 0] + 0.7152 * src_lin[:, :, 1] + 0.0722 * src_lin[:, :, 2]
    mask = np.clip((lum - threshold) / max(1e-4, 1.0 - threshold), 0.0, 1.8)
    src = src_lin * mask[:, :, None]

    max_r = math.hypot(max(cx, w - cx), max(cy, h - cy))
    polar_h = 360
    polar_w = 240
    polar = cv2.warpPolar(src, (polar_w, polar_h), (float(cx), float(cy)), float(max_r), cv2.INTER_LINEAR + cv2.WARP_FILL_OUTLIERS)

    if angular_smooth >= 3:
        k = angular_smooth | 1
        polar = cv2.GaussianBlur(polar, (1, k), 0)

    a = float(np.clip(decay, 0.5, 0.945))
    rays_out = lfilter([1.0 - a], [1.0, -a], polar, axis=1).astype(np.float32)
    rays_cart = cv2.warpPolar(rays_out, (w, h), (float(cx), float(cy)), float(max_r), cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)

    tint_arr = np.array(tint, dtype=np.float32)[None, None, :]
    return rays_cart * tint_arr * intensity

def ae_deep_glow_layer(
    src_lin: np.ndarray,
    intensity: float = 0.36,
    radius_scale: float = 0.85,
    threshold: float = 0.14,
    tint=(1.0, 1.0, 1.0),
) -> np.ndarray:
    lum = 0.2126 * src_lin[:, :, 0] + 0.7152 * src_lin[:, :, 1] + 0.0722 * src_lin[:, :, 2]
    bright = src_lin * np.clip((lum - threshold) / max(1e-4, 1.0 - threshold), 0.0, 2.2)[:, :, None]
    h, w = src_lin.shape[:2]
    sigmas = [2.4 * radius_scale, 7.5 * radius_scale, 20.0 * radius_scale, 46.0 * radius_scale]
    weights = [0.40, 0.32, 0.20, 0.10]
    acc = np.zeros_like(src_lin)
    for s, wt in zip(sigmas, weights):
        if s > 12.0:
            ds = 4 if s > 32.0 else 2
            small = cv2.resize(bright, (max(8, w // ds), max(8, h // ds)), interpolation=cv2.INTER_AREA)
            bl = cv2.GaussianBlur(small, (0, 0), s / ds)
            acc += cv2.resize(bl, (w, h), interpolation=cv2.INTER_LINEAR) * wt
        else:
            acc += cv2.GaussianBlur(bright, (0, 0), s) * wt
    tint_arr = np.array(tint, dtype=np.float32)[None, None, :]
    return acc * tint_arr * intensity

def composite_ae_title(
    fg_rgb: np.ndarray,
    fg_alpha: np.ndarray,
    cx: float,
    cy: float,
    ray_decay: float = 0.885,
    ray_intensity: float = 0.28,
    ray_tint=(1.0, 1.0, 1.0),
    glow_intensity: float = 0.34,
    glow_radius: float = 0.85,
    glow_tint=(1.0, 1.0, 1.0),
    top_bloom: float = 0.10,
    core_bloom: float = 0.04,
) -> np.ndarray:
    """V6 High-Contrast Chrome/Marble Compositing: crisp internal shadows + clean luminous highlights + balanced outer rays."""
    rays = ae_cc_light_burst_layer(fg_rgb, cx, cy, decay=ray_decay, intensity=ray_intensity, tint=ray_tint) if ray_intensity > 0.005 else 0.0
    glow = ae_deep_glow_layer(fg_rgb, intensity=glow_intensity, radius_scale=glow_radius, tint=glow_tint) if glow_intensity > 0.005 else 0.0
    bg_fx = rays + glow
    a = np.clip(fg_alpha, 0.0, 1.0)[:, :, None]

    core = 0.0
    if core_bloom > 0.005:
        lum = 0.2126 * fg_rgb[:, :, 0] + 0.7152 * fg_rgb[:, :, 1] + 0.0722 * fg_rgb[:, :, 2]
        hot = fg_rgb * np.clip((lum - 0.78) / 0.85, 0.0, 1.8)[:, :, None]
        core = cv2.GaussianBlur(hot, (0, 0), 6.0) * core_bloom

    return bg_fx * (1.0 - a * 0.94) + fg_rgb * a + glow * top_bloom + core

def linear_to_srgb_u8(img_lin: np.ndarray, exposure: float = 1.02) -> np.ndarray:
    x = np.maximum(0.0, img_lin * exposure)
    mapped = x / (1.0 + x * 0.35)
    srgb = np.power(np.clip(mapped, 0.0, 1.0), 1.0 / 2.2)
    return np.clip(srgb * 255.0 + 0.5, 0, 255).astype(np.uint8)

# ==============================================================================
# 2. V6 HIGH-CONTRAST CHROME, MARBLE & MULTI-HUE TIE-DYE TEXTURES
# ==============================================================================
_NOISE_BASE = {}

def _get_smooth_clouds(h: int, w: int, seed: int = 42):
    key = (h, w, seed)
    if key in _NOISE_BASE:
        return _NOISE_BASE[key]
    rng = np.random.default_rng(seed)
    n1 = cv2.resize(rng.random((max(4, h // 72), max(6, w // 72)), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(rng.random((max(6, h // 34), max(10, w // 34)), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    n3 = cv2.resize(rng.random((max(10, h // 16), max(16, w // 16)), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    fbm = cv2.GaussianBlur(n1 * 0.55 + n2 * 0.32 + n3 * 0.13, (0, 0), 5.5)
    lo, hi = float(fbm.min()), float(fbm.max())
    fbm = (fbm - lo) / max(1e-4, hi - lo)
    _NOISE_BASE[key] = fbm
    return fbm

def make_fluid_texture(h: int, w: int, style: str, t: float) -> np.ndarray:
    c1 = _get_smooth_clouds(h, w, 17)
    c2 = _get_smooth_clouds(h, w, 53)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = xx / max(1, w)
    ny = yy / max(1, h)

    warp = np.sin(nx * 5.8 + c1 * 6.0 + t * 0.7) * 0.5 + np.cos(ny * 5.2 - c2 * 5.4 - t * 0.6) * 0.5
    v = np.clip(0.5 + 0.5 * np.sin((nx * 3.6 + ny * 3.0 + warp * 1.45) * math.pi), 0.0, 1.0)
    v2 = np.clip(0.5 + 0.5 * np.cos((ny * 4.6 - nx * 2.2 + c1 * 3.8 + t * 0.5) * math.pi), 0.0, 1.0)
    diag = np.exp(-(((ny - 0.48) + (nx - 0.5) * 0.22) / 0.085) ** 2)
    out = np.zeros((h, w, 3), dtype=np.float32)

    if style == "marin_pink_glass":
        # Vivid saturated hot-magenta neon (#FF1EC8) + bright glossy marbled internal highlights!
        cloud = np.clip((v * 0.60 + c2 * 0.40 - 0.18) / 0.62, 0.0, 1.0)
        hi = (cloud ** 2.0) * 0.72 + diag * 0.38
        out[:, :, 0] = 0.72 + 0.78 * cloud + hi * 0.88
        out[:, :, 1] = 0.04 + 0.24 * (cloud ** 1.6) + hi * 0.76
        out[:, :, 2] = 0.54 + 0.68 * cloud + hi * 0.92

    elif style == "slax_icy_chrome":
        # Already 86%! Sharpened dark-navy chrome band + icy-white upper mirror!
        horizon = 0.495 + 0.025 * np.sin(nx * 14.0 + c1 * 3.2)
        upper = np.clip((horizon - ny) / 0.048, 0.0, 1.0)
        glint = np.exp(-((ny - (horizon + 0.036)) / 0.024) ** 2) * 0.76
        out[:, :, 0] = 0.02 + 0.94 * upper + glint * 0.48
        out[:, :, 1] = 0.14 + 0.92 * upper + glint * 0.92 + 0.14 * v2
        out[:, :, 2] = 0.38 + 0.84 * upper + glint * 1.08 + 0.20 * v2

    elif style == "cobalt_marble":
        # High-contrast dark-cobalt/violet chrome valleys + bright icy cyan-white veins (kxrlzv & tritranvn!)
        vein = np.clip((v * 0.60 + v2 * 0.40 - 0.30) / 0.50, 0.0, 1.0)
        out[:, :, 0] = 0.04 + 0.28 * (vein ** 1.6) + 0.62 * (vein ** 3.0)
        out[:, :, 1] = 0.12 + 0.48 * (vein ** 1.2) + 0.68 * (vein ** 2.6)
        out[:, :, 2] = 0.34 + 0.64 * vein + 0.58 * (vein ** 2.0)

    elif style == "lilouvi_ice":
        # Bright icy sky-blue & snow-white high-contrast marbled chrome (zero muted steel-grey!)
        cloud = np.clip((c1 * 0.50 + v * 0.50 - 0.18) / 0.54, 0.0, 1.0)
        out[:, :, 0] = 0.20 + 1.18 * (cloud ** 1.50)
        out[:, :, 1] = 0.54 + 0.96 * (cloud ** 1.12)
        out[:, :, 2] = 0.92 + 0.72 * (cloud ** 0.88)

    elif style == "dave_ocean_chrome":
        # SOLID BRIGHT MIRROR CHROME: blazing snow-white upper reflection + vivid electric-cobalt lower reflection!
        horizon = 0.505 + 0.020 * np.sin(nx * 12.0 + c2 * 2.5)
        upper = np.clip((horizon - ny) / 0.045, 0.0, 1.0)
        lower_band = np.exp(-((ny - (horizon + 0.044)) / 0.026) ** 2) * 0.95
        out[:, :, 0] = 0.08 + 1.38 * (upper ** 1.15) + lower_band * 0.45
        out[:, :, 1] = 0.34 + 1.24 * (upper ** 1.05) + lower_band * 0.96
        out[:, :, 2] = 0.86 + 0.92 * upper + lower_band * 1.22

    elif style == "vani_purple_silk":
        # Already 89% — keep exact winning formula!
        v_streak = np.clip(0.5 + 0.5 * np.sin((nx * 18.0 + c1 * 3.8) * math.pi), 0.0, 1.0)
        silk = v_streak * 0.50 + v * 0.50
        hi = (silk ** 2.4) * 0.65 + diag * 0.32
        out[:, :, 0] = 0.32 + 0.58 * silk + hi * 0.90
        out[:, :, 1] = 0.05 + 0.22 * (silk ** 1.6) + hi * 0.65
        out[:, :, 2] = 0.56 + 0.64 * silk + hi * 1.02

    elif style == "ethan_lavender_glass":
        # High-contrast dark-purple mottled interior + bright lavender-silver specular veins!
        swirl = np.clip((v * 0.55 + c2 * 0.45 - 0.30) / 0.48, 0.0, 1.0)
        hi = (swirl ** 2.6) * 0.55
        out[:, :, 0] = 0.08 + 0.38 * swirl + hi * 0.82
        out[:, :, 1] = 0.04 + 0.26 * swirl + hi * 0.78
        out[:, :, 2] = 0.22 + 0.58 * swirl + hi * 0.96

    elif style == "leo_emerald_marble":
        # Uniformly bright white-green neon marble across ALL letters L-e-o (never dark L!)
        cloud = np.clip((c1 * 0.45 + v * 0.55 - 0.15) / 0.58, 0.0, 1.0)
        hi = (cloud ** 1.8) * 0.78 + diag * 0.35
        out[:, :, 0] = 0.26 + 0.62 * cloud + hi * 0.88
        out[:, :, 1] = 0.82 + 0.82 * cloud + hi * 0.95
        out[:, :, 2] = 0.20 + 0.50 * cloud + hi * 0.80

    elif style == "tvdaepx_holo_pearl":
        # RICH MULTI-HUE TIE-DYE MARBLED SWIRLS INSIDE EVERY LETTER (cyan, gold, hot magenta, deep violet!)
        ang = (nx * 4.5 + ny * 2.4 + warp * 1.9 + c1 * 2.8) * math.tau
        r = 0.58 + 0.56 * np.sin(ang + 0.2)
        g = 0.52 + 0.54 * np.sin(ang + 2.2)
        b = 0.60 + 0.56 * np.sin(ang + 4.2)
        contrast = 0.35 + 0.85 * (v2 ** 1.3)
        out[:, :, 0] = np.clip(r, 0.08, 1.35) * contrast
        out[:, :, 1] = np.clip(g, 0.08, 1.35) * contrast
        out[:, :, 2] = np.clip(b, 0.08, 1.35) * contrast
    else:
        out[:, :, :] = 1.0

    return np.clip(out, 0.0, 1.9)

# ==============================================================================
# 3. SOLID HIGH-CONTRAST 3D AE BEVEL & CHROME SHADER
# ==============================================================================
def ae_cc_glass_bevel(
    alpha_u8: np.ndarray,
    fluid_lin: np.ndarray,
    bevel_px: float = 8.5,
    spec_strength: float = 0.95,
    spec_power: float = 26.0,
    rim_color=(1.0, 1.0, 1.0),
    rim_strength: float = 0.72,
    refract_px: float = 5.0,
    stroke_px: int = 3,
):
    h, w = alpha_u8.shape
    a = alpha_u8.astype(np.float32) / 255.0
    bin_mask = (alpha_u8 > 24).astype(np.uint8)
    dist = cv2.distanceTransform(bin_mask, cv2.DIST_L2, 5)
    height = np.clip(dist / max(1.0, bevel_px), 0.0, 1.0)
    height = np.sqrt(np.maximum(0.0, 1.0 - (1.0 - height) ** 2))
    height = cv2.GaussianBlur(height, (0, 0), 1.4)

    gx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=3) * 1.30
    gy = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=3) * 1.30
    gz = np.ones_like(gx) * 0.56
    n_len = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-6
    nx, ny, nz = -gx / n_len, -gy / n_len, gz / n_len

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    map_x = np.clip(xx + nx * refract_px, 0, w - 1)
    map_y = np.clip(yy + ny * refract_px, 0, h - 1)
    refracted = cv2.remap(fluid_lin, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    lx, ly, lz = -0.45, -0.65, 0.61
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0.0, 1.0)
    hx, hy, hz = lx, ly, lz + 1.0
    hl = math.sqrt(hx * hx + hy * hy + hz * hz)
    ndh = np.clip(nx * (hx / hl) + ny * (hy / hl) + nz * (hz / hl), 0.0, 1.0)
    spec = (ndh ** spec_power) * spec_strength

    k_sz = max(3, int(stroke_px) | 1)
    eroded = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_sz, k_sz)))
    edge_stroke = np.clip(a - eroded, 0.0, 1.0)
    fresnel = np.clip(1.0 - nz, 0.0, 1.0) ** 2.6
    rim_mask = np.clip(edge_stroke * 0.58 + fresnel * 0.45, 0.0, 1.0)
    rim_arr = np.array(rim_color, dtype=np.float32)[None, None, :]

    body_lit = 0.72 + 0.48 * diff + 0.14 * (height ** 0.65)
    shaded = refracted * body_lit[:, :, None] + spec[:, :, None] + rim_mask[:, :, None] * rim_arr * rim_strength
    return shaded * a[:, :, None], a

def ae_warp_3d(
    img: np.ndarray,
    rx_deg: float = 0.0,
    ry_deg: float = 0.0,
    rz_deg: float = 0.0,
    tx: float = 0.0,
    ty: float = 0.0,
    tz: float = 0.0,
    scale: float = 1.0,
    fov: float = 920.0,
    cx: float = None,
    cy: float = None,
) -> np.ndarray:
    h, w = img.shape[:2]
    if cx is None:
        cx = w * 0.5
    if cy is None:
        cy = h * 0.5
    rx, ry, rz = map(math.radians, (rx_deg, ry_deg, rz_deg))
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]], dtype=np.float64)
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]], dtype=np.float64)
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]], dtype=np.float64)
    R = Rz @ Ry @ Rx
    src_pts = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)
    dst_pts = []
    for px, py in src_pts:
        p = np.array([(px - cx) * scale, (py - cy) * scale, 0.0], dtype=np.float64)
        pr = R @ p
        z_cam = max(60.0, fov + tz - pr[2])
        dst_pts.append([cx + (pr[0] + tx) * (fov / z_cam), cy + (pr[1] + ty) * (fov / z_cam)])
    M = cv2.getPerspectiveTransform(src_pts, np.array(dst_pts, dtype=np.float32))
    return cv2.warpPerspective(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

def ae_wave_warp(img: np.ndarray, amp_x: float = 3.5, amp_y: float = 4.5, freq_x: float = 0.028, freq_y: float = 0.026, phase: float = 0.0) -> np.ndarray:
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    map_x = np.clip(xx + np.sin(yy * freq_y + phase) * amp_x, 0, w - 1)
    map_y = np.clip(yy + np.sin(xx * freq_x + phase * 1.2) * amp_y, 0, h - 1)
    return cv2.remap(img, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

def ae_chromatic_aberration(img_lin: np.ndarray, shift_x: float = 3.0, shift_y: float = 0.0) -> np.ndarray:
    if abs(shift_x) < 0.2 and abs(shift_y) < 0.2:
        return img_lin
    h, w = img_lin.shape[:2]
    out = img_lin.copy()
    out[:, :, 0] = cv2.warpAffine(img_lin[:, :, 0], np.float32([[1, 0, -shift_x], [0, 1, -shift_y]]), (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
    out[:, :, 2] = cv2.warpAffine(img_lin[:, :, 2], np.float32([[1, 0, shift_x], [0, 1, shift_y]]), (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
    return out

def ae_directional_blur(img_lin: np.ndarray, length: int = 18, angle_deg: float = 0.0) -> np.ndarray:
    if length <= 1:
        return img_lin
    k = int(length) | 1
    kernel = np.zeros((k, k), dtype=np.float32)
    kernel[k // 2, :] = 1.0 / k
    if abs(angle_deg) > 0.5:
        M = cv2.getRotationMatrix2D((k / 2.0, k / 2.0), angle_deg, 1.0)
        kernel = cv2.warpAffine(kernel, M, (k, k))
        s = kernel.sum()
        if s > 1e-6:
            kernel /= s
    return cv2.filter2D(img_lin, -1, kernel)

def draw_4point_star(img_lin: np.ndarray, cx: float, cy: float, radius: float, color=(1.35, 1.35, 1.35)):
    """Razor-crisp 4-point optical cross star flare (ZERO soft round blob!)."""
    h, w = img_lin.shape[:2]
    r = int(max(4, radius * 1.4))
    x0, x1 = max(0, int(cx - r)), min(w, int(cx + r + 1))
    y0, y1 = max(0, int(cy - r)), min(h, int(cy + r + 1))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx = np.abs(xx - cx) / max(1.0, radius)
    dy = np.abs(yy - cy) / max(1.0, radius)
    # Sharp needle cross spikes (vertical + horizontal blades) + tiny hot pinpoint center!
    h_blade = np.exp(-dx * 2.8) * np.exp(-(dy * 9.5) ** 2)
    v_blade = np.exp(-dy * 2.8) * np.exp(-(dx * 9.5) ** 2)
    core = 1.05 * np.exp(-(dx * dx + dy * dy) * 32.0)
    star = h_blade + v_blade + core
    col = np.array(color, dtype=np.float32)[None, None, :]
    img_lin[y0:y1, x0:x1] += star[:, :, None] * col

def draw_bokeh_orb(img_lin: np.ndarray, cx: float, cy: float, radius: float, color=(0.9, 0.25, 0.12), softness: float = 0.65):
    h, w = img_lin.shape[:2]
    pad = int(radius * (1.8 + softness))
    x0, x1 = max(0, int(cx - pad)), min(w, int(cx + pad + 1))
    y0, y1 = max(0, int(cy - pad)), min(h, int(cy + pad + 1))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1.0, radius)
    val = np.exp(-(d * d) * (1.4 / max(0.25, softness)))
    col = np.array(color, dtype=np.float32)[None, None, :]
    img_lin[y0:y1, x0:x1] += val[:, :, None] * col

def draw_chromatic_ember(img_lin: np.ndarray, cx: float, cy: float, radius: float, color=(1.6, 0.22, 0.04), fringe_px: float = 2.0):
    """Crisp high-contrast red-orange/white-core spark ember with subtle RGB edge split."""
    h, w = img_lin.shape[:2]
    pad = int(radius * 2.5 + abs(fringe_px) + 4)
    x0, x1 = max(0, int(cx - pad)), min(w, int(cx + pad + 1))
    y0, y1 = max(0, int(cy - pad)), min(h, int(cy + pad + 1))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    for ch_idx, dx_f in [(0, -fringe_px), (1, 0.0), (2, fringe_px)]:
        d = np.sqrt((xx - (cx + dx_f)) ** 2 + (yy - cy) ** 2) / max(0.8, radius)
        hot_core = np.exp(-(d * d) * 4.5)
        halo = np.exp(-(d * d) * 0.90) * 0.30
        img_lin[y0:y1, x0:x1, ch_idx] += (hot_core * 1.10 + halo) * float(color[ch_idx])

def render_text_mask_pil(
    w: int,
    h: int,
    text: str,
    font_key: str,
    font_size: int,
    cx: float,
    cy: float,
    tracking: float = 0.0,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
    jitter_y: list = None,
) -> np.ndarray:
    im = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(im)
    fnt = get_font(font_key, font_size)
    ascent, descent = fnt.getmetrics()
    base_y = cy - (ascent - descent) * 0.5

    if abs(tracking) < 0.1 and abs(scale_x - 1.0) < 0.01 and abs(scale_y - 1.0) < 0.01 and not jitter_y:
        bbox = draw.textbbox((0, 0), text, font=fnt)
        tw = bbox[2] - bbox[0]
        draw.text((cx - tw / 2 - bbox[0], base_y), text, fill=255, font=fnt)
        return np.array(im, dtype=np.uint8)

    boxes = [draw.textbbox((0, 0), ch, font=fnt) for ch in text]
    widths = [max(8, b[2] - b[0]) for b in boxes]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    x = cx - total_w / 2.0
    for idx, (ch, bb, cw) in enumerate(zip(text, boxes, widths)):
        jy = jitter_y[idx % len(jitter_y)] if jitter_y else 0.0
        draw.text((x - bb[0], base_y + jy), ch, fill=255, font=fnt)
        x += cw + tracking
    arr = np.array(im, dtype=np.uint8)
    if abs(scale_x - 1.0) >= 0.01 or abs(scale_y - 1.0) >= 0.01:
        M = np.float32([[scale_x, 0, cx * (1.0 - scale_x)], [0, scale_y, cy * (1.0 - scale_y)]])
        arr = cv2.warpAffine(arr, M, (w, h), flags=cv2.INTER_LINEAR)
    return arr

def render_per_char_3d_mask(
    w: int,
    h: int,
    text: str,
    font_key: str,
    font_size: int,
    cx: float,
    cy: float,
    char_fn,
    tracking: float = 0.0,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
    jitter_y: list = None,
) -> np.ndarray:
    fnt = get_font(font_key, font_size)
    ascent, descent = fnt.getmetrics()
    base_y = cy - (ascent - descent) * 0.5
    tmp = Image.new("L", (16, 16), 0)
    td = ImageDraw.Draw(tmp)
    boxes = [td.textbbox((0, 0), ch, font=fnt) for ch in text]
    widths = [max(10, b[2] - b[0]) for b in boxes]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    x = cx - total_w / 2.0

    acc = np.zeros((h, w), dtype=np.float32)
    for idx, (ch, bb, cw) in enumerate(zip(text, boxes, widths)):
        ch_cx = x + cw * 0.5
        ch_cy = cy + (jitter_y[idx % len(jitter_y)] if jitter_y else 0.0)
        x += cw + tracking
        if ch == " ":
            continue
        params = char_fn(idx, len(text), ch, ch_cx, ch_cy)
        alpha = float(params.get("alpha", 1.0))
        if alpha <= 0.01:
            continue
        im = Image.new("L", (w, h), 0)
        dr = ImageDraw.Draw(im)
        jy = jitter_y[idx % len(jitter_y)] if jitter_y else 0.0
        dr.text((ch_cx - cw * 0.5 - bb[0], base_y + jy), ch, fill=255, font=fnt)
        arr = np.array(im, dtype=np.float32)
        if abs(scale_x - 1.0) >= 0.01 or abs(scale_y - 1.0) >= 0.01:
            M = np.float32([[scale_x, 0, ch_cx * (1.0 - scale_x)], [0, scale_y, ch_cy * (1.0 - scale_y)]])
            arr = cv2.warpAffine(arr, M, (w, h), flags=cv2.INTER_LINEAR)

        warped = ae_warp_3d(
            arr,
            rx_deg=params.get("rx", 0.0),
            ry_deg=params.get("ry", 0.0),
            rz_deg=params.get("rz", 0.0),
            tx=params.get("tx", 0.0),
            ty=params.get("ty", 0.0),
            tz=params.get("tz", 0.0),
            scale=params.get("scale", 1.0),
            cx=ch_cx,
            cy=ch_cy,
        )
        mblur = int(params.get("motion_blur", 0))
        if mblur > 2:
            warped = ae_directional_blur(warped, mblur, params.get("blur_angle", 0.0))
        acc = np.maximum(acc, warped * alpha)

    return np.clip(acc, 0, 255).astype(np.uint8)
