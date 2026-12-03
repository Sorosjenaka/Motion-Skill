import os
import sys
import math
import time
import argparse
import subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FPS = 60
DUR = 19.000
N_FRAMES = int(round(DUR * FPS))  # 1140 frames
BPM = 40.0 * 60.0 / DUR           # 126.3158 BPM -> 0.475s per beat
BEAT = 60.0 / BPM

SCRATCH_DIR = r'C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f\scratch\optimum_olaf_phonk_glass'
WEB_AST = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Official_Web'
DARK_AST = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps'
PREV_DIR = os.path.join(SCRATCH_DIR, 'previews_v2')
VIDEO_ONLY = os.path.join(SCRATCH_DIR, 'Optimum_OlafUI_V2_PhonkGlass_1080p60_VideoOnly.mp4')
os.makedirs(PREV_DIR, exist_ok=True)

# === THEME: DRIFT PHONK × TRUE OPTICAL LIQUID GLASS × ULTRA-HD CHROME ===
COL_VOID        = (9, 6, 15)          # #09060F Midnight Phonk Void
COL_VOID_GRID   = (34, 20, 56)        # #221438 Smoked Ultraviolet Grid
COL_FROST_BG    = (233, 229, 242)     # #E9E5F2 Smoked Platinum-Ice Frost
COL_FROST_GRID  = (204, 196, 222)     # #CCC4DE Frosted Lavender-Silver Grid
COL_INK         = (16, 11, 26)        # #100B1A Deep Smoked Ink
COL_INK_MUTED   = (104, 94, 128)      # #685E80 Muted Violet-Slate
COL_CRIMSON     = (255, 28, 88)       # #FF1C58 Neon Phonk Crimson
COL_VIOLET      = (168, 38, 255)      # #A826FF Electric Drift Violet
COL_CYAN_ICE    = (102, 236, 255)     # #66ECFF Prismatic Ice Fresnel
COL_CHROME      = (224, 232, 244)     # #E0E8F4 Liquid Mercury Chrome
COL_WHITE       = (250, 248, 255)     # #FAF8FF Pure Glass Specular White
COL_BLACK       = (7, 5, 11)          # #07050B Obsidian Studio Lockup

F_BOLD     = r'C:\Windows\Fonts\segoeuib.ttf'
F_SEMI     = r'C:\Windows\Fonts\seguisb.ttf' if os.path.exists(r'C:\Windows\Fonts\seguisb.ttf') else r'C:\Windows\Fonts\segoeuib.ttf'
F_REG      = r'C:\Windows\Fonts\segoeui.ttf'
F_SERIF_I  = r'C:\Windows\Fonts\georgiai.ttf'
F_MONO_B   = r'C:\Windows\Fonts\consolab.ttf'
F_MONO     = r'C:\Windows\Fonts\consola.ttf'

_G = {}


def clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else float(x))


def ease_out_cubic(x):
    x = clamp01(x)
    return 1.0 - (1.0 - x) ** 3


def ease_in_cubic(x):
    x = clamp01(x)
    return x ** 3


def ease_in_out_cubic(x):
    x = clamp01(x)
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_out_expo(x):
    x = clamp01(x)
    return 1.0 if x >= 1.0 else 1.0 - (2.0 ** (-10.0 * x))


def ease_out_back(x, s=1.45):
    x = clamp01(x)
    t = x - 1.0
    return 1.0 + (s + 1.0) * (t ** 3) + s * (t ** 2)


def lerp(a, b, t):
    return a + (b - a) * t


def beat_kick_pulse(t):
    """Returns 0..1 smooth optical glow/badge pulse strictly on heavy downbeats (beats 1 & 3),
    cleanly muted during vinyl tape-stop brakes (1.84-2.06s, 8.26-8.49s, 16.18-16.42s) & finale hold.
    Used ONLY for lighting/caustic glow & subtle badge breathing — NEVER nonstop camera shake!"""
    if (1.82 <= t < 2.06) or (8.24 <= t < 8.49) or (16.16 <= t < 16.42):
        return 0.0
    if t >= 17.20:
        dt = t - 17.20
        return math.exp(-dt * 5.0) if dt < 0.55 else 0.0
    bi = int(t // (4.0 * BEAT))
    bt = (t % (4.0 * BEAT)) / (BEAT * 0.25)  # 16th-note step 0..16
    # Heavy musical downbeats only (beat 1 & beat 3; bar 0 enters at beat 2 = step 4)
    down_steps = [4, 8] if bi == 0 else [0, 8]
    best = 0.0
    for ks in down_steps:
        d = bt - ks
        if 0.0 <= d < 2.8:
            val = math.exp(-d * 1.9)
            if val > best:
                best = val
    return best


def impact_hit(t, t_hit, dur=0.26, power=2.6):
    """Sharp single-hit physical impact envelope (1.0 -> 0.0 strictly within [t_hit, t_hit + dur]).
    Guarantees 0.000 residual camera vibration outside deliberate heavy drop / click moments!"""
    dt = t - t_hit
    if dt < 0.0 or dt >= dur:
        return 0.0
    return (1.0 - (dt / dur)) ** power


def multi_impact(t, events):
    """Evaluates a list of (t_hit, dur, shake_max, rgb_max, zoom_max) events, returning
    the active (shake, rgb, zoom, hit_origin) cleanly clamped to 0.0 when no drop is active."""
    sh, rgb, zm, origin = 0.0, 0.0, 0.0, 0.0
    for t_hit, dur, s_max, r_max, z_max in events:
        e = impact_hit(t, t_hit, dur=dur)
        if e > 0.0:
            if s_max * e > sh:
                sh = s_max * e
                origin = t_hit
            rgb = max(rgb, r_max * e)
            zm = max(zm, z_max * e)
    return sh, rgb, zm, origin


def _load_rgba_crisp(path, max_dim=None, sharpen=0.32):
    im = Image.open(path).convert('RGBA')
    if max_dim is not None and max(im.size) > max_dim:
        im.thumbnail((max_dim, max_dim), Image.LANCZOS)
    if sharpen > 0.01:
        arr = np.array(im)
        rgb = arr[:, :, :3].astype(np.float32)
        blur = cv2.GaussianBlur(rgb, (0, 0), 1.0)
        sharp = np.clip(rgb + (rgb - blur) * sharpen, 0, 255).astype(np.uint8)
        arr[:, :, :3] = sharp
        im = Image.fromarray(arr, 'RGBA')
    return im


def _make_procedural_chrome_orb(size=420, tint_a=COL_CRIMSON, tint_b=COL_VIOLET):
    """True 4K-crisp ray-shaded specular liquid-chrome & glass sphere (zero blurry low-res upscaling!)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (xx - size * 0.5) / (size * 0.45)
    ny = (yy - size * 0.5) / (size * 0.45)
    r2 = nx * nx + ny * ny
    inside = r2 <= 1.0
    nz = np.sqrt(np.maximum(0.0, 1.0 - r2))

    # Crisp environment reflection vector + Fresnel rim
    fresnel = (1.0 - nz) ** 2.6
    # Dual studio key lights (top-left cool white + right neon crimson + bottom-left violet bounce)
    l1 = np.clip(nx * -0.55 + ny * -0.62 + nz * 0.56, 0.0, 1.0)
    l2 = np.clip(nx * 0.78 + ny * 0.15 + nz * 0.60, 0.0, 1.0)
    l3 = np.clip(nx * -0.45 + ny * 0.72 + nz * 0.52, 0.0, 1.0)
    spec1 = l1 ** 18.0
    spec2 = l2 ** 8.0

    # Metallic curved horizon reflection band
    band = np.exp(-((ny + 0.18 * nx) / 0.24) ** 2) * 0.55
    base = np.zeros((size, size, 3), dtype=np.float32)
    base[:, :, :] = np.array([26, 22, 38], dtype=np.float32)
    base += (l1[:, :, None] * 145.0 + band[:, :, None] * 95.0) * np.array([0.92, 0.95, 1.0], dtype=np.float32)
    base += (l2[:, :, None] ** 2.2) * np.array(tint_a, dtype=np.float32) * 0.72
    base += (l3[:, :, None] ** 2.2) * np.array(tint_b, dtype=np.float32) * 0.68
    base += fresnel[:, :, None] * (np.array(COL_CYAN_ICE, dtype=np.float32) * 0.55 + np.array(tint_a, dtype=np.float32) * 0.45)
    base += spec1[:, :, None] * 255.0 + spec2[:, :, None] * np.array(tint_a, dtype=np.float32) * 0.85

    alpha = np.clip((1.0 - np.sqrt(r2)) * (size * 0.14), 0.0, 1.0) * 255.0
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(base, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.where(inside, np.clip(alpha, 0, 255), 0).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def _make_hd_infinity_badge(inf_rgba, size=240, dark_glass=True, ring_col=COL_CRIMSON):
    """Builds an Ultra-HD liquid-glass circular badge containing Optimum's 7K extracted ∞ emblem."""
    ss = 2
    s = size * ss
    out = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    pad = 8 * ss
    # Deep smoked glass interior circle with radial crimson/violet inner glow
    bg_c = (18, 12, 30, 245) if dark_glass else (246, 242, 254, 245)
    dr.ellipse([pad, pad, s - pad, s - pad], fill=bg_c)

    # Inner Fresnel gloss arc (top half glass sheen)
    sh = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([pad + 14*ss, pad + 6*ss, s - pad - 14*ss, s // 2 + 10*ss],
                               fill=(255, 255, 255, 42 if dark_glass else 110))
    out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(radius=6 * ss)))

    # Crisp 7K ∞ emblem scaled cleanly DOWN (never upscaled!)
    icon = inf_rgba.copy()
    if not dark_glass:
        # Tint ∞ dark smoked ink for light frost hub
        arr = np.array(icon)
        arr[:, :, 0] = COL_INK[0]
        arr[:, :, 1] = COL_INK[1]
        arr[:, :, 2] = COL_INK[2]
        icon = Image.fromarray(arr, 'RGBA')
    icon.thumbnail((int(s * 0.62), int(s * 0.62)), Image.LANCZOS)
    out.alpha_composite(icon, dest=((s - icon.width) // 2, (s - icon.height) // 2))

    # Crisp prismatic outer neon glass ring
    dr = ImageDraw.Draw(out)
    dr.ellipse([pad, pad, s - pad, s - pad], outline=ring_col + (255,), width=5 * ss)
    dr.ellipse([pad + 4*ss, pad + 4*ss, s - pad - 4*ss, s - pad - 4*ss], outline=COL_WHITE + (125,), width=2 * ss)
    return out.resize((size, size), Image.LANCZOS)


def _make_hd_partner_chip(im_rgba, size=96, ring_col=COL_VIOLET, cover_portrait=False):
    """High-res supersampled glass circular partner/avatar badge (zero blurry edges, natural 1:1 framing!)."""
    ss = 2
    s = size * ss
    out = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    pad = 4 * ss
    dr = ImageDraw.Draw(out)
    dr.ellipse([pad, pad, s - pad, s - pad], fill=(18, 14, 28, 245))
    src = im_rgba.copy()
    mask = Image.new('L', (s, s), 0)
    ImageDraw.Draw(mask).ellipse([pad + 2*ss, pad + 2*ss, s - pad - 2*ss, s - pad - 2*ss], fill=255)
    tmp = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    if cover_portrait:
        inner_full = s - (pad + 2 * ss) * 2
        sc = max(inner_full / max(1, src.width), inner_full / max(1, src.height))
        nw, nh = int(round(src.width * sc)), int(round(src.height * sc))
        src = src.resize((nw, nh), Image.LANCZOS)
        x0 = (nw - inner_full) // 2
        y0 = int((nh - inner_full) * 0.14)  # anchor naturally on upper-center face!
        src = src.crop((x0, y0, x0 + inner_full, y0 + inner_full))
        tmp.paste(src, (pad + 2 * ss, pad + 2 * ss), src)
    else:
        inner = int(s * 0.66)
        src.thumbnail((inner, inner), Image.LANCZOS)
        tmp.paste(src, ((s - src.width) // 2, (s - src.height) // 2), src)
    tmp_arr = np.array(tmp)
    tmp_arr[:, :, 3] = np.minimum(tmp_arr[:, :, 3], np.array(mask))
    out = Image.alpha_composite(out, Image.fromarray(tmp_arr, 'RGBA'))
    dr = ImageDraw.Draw(out)
    dr.ellipse([pad, pad, s - pad, s - pad], outline=ring_col + (220,), width=3 * ss)
    return out.resize((size, size), Image.LANCZOS)


def _make_hd_glass_card(im_rgba, cw, ch, radius=32, tint_rgb=(20, 14, 34), border_a=COL_CRIMSON, border_b=COL_CYAN_ICE, pad=18, fit='contain', light_inner=False):
    """Ultra-HD beveled prismatic liquid-glass card containing a crisp official Optimum visual."""
    card = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    m2 = Image.new('L', (cw * 2, ch * 2), 0)
    ImageDraw.Draw(m2).rounded_rectangle([0, 0, cw * 2 - 1, ch * 2 - 1], radius=radius * 2, fill=255)
    mask = m2.resize((cw, ch), Image.LANCZOS)

    # Glass translucent body with subtle diagonal specular reflection sheen
    yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
    nx, ny = xx / cw, yy / ch
    diag = np.exp(-(((nx * 0.8 + ny * 0.6) - 0.36) / 0.22) ** 2)
    base = np.zeros((ch, cw, 4), dtype=np.float32)
    if light_inner:
        base[:, :, :3] = np.array([248, 246, 254], dtype=np.float32)
        base[:, :, 3] = 248.0
    else:
        base[:, :, :3] = np.array(tint_rgb, dtype=np.float32) + diag[:, :, None] * 48.0
        base[:, :, 3] = 216.0
    bg = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGBA')

    src = im_rgba.copy()
    inner_w, inner_h = max(16, cw - pad * 2), max(16, ch - pad * 2)
    if fit == 'cover':
        sc = max(inner_w / src.width, inner_h / src.height)
        nw, nh = int(round(src.width * sc)), int(round(src.height * sc))
        src = src.resize((nw, nh), Image.LANCZOS)
        x0, y0 = (nw - inner_w) // 2, (nh - inner_h) // 2
        src = src.crop((x0, y0, x0 + inner_w, y0 + inner_h))
        bg.alpha_composite(src, dest=(pad, pad))
    else:
        src.thumbnail((inner_w, inner_h), Image.LANCZOS)
        bg.alpha_composite(src, dest=((cw - src.width) // 2, (ch - src.height) // 2))

    # Top glass highlight streak
    sh = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([14, 8, cw - 14, int(ch * 0.22)], radius=radius // 2, fill=(255, 255, 255, 36))
    bg = Image.alpha_composite(bg, sh)

    bg_arr = np.array(bg)
    bg_arr[:, :, 3] = np.minimum(bg_arr[:, :, 3], np.array(mask))
    card = Image.fromarray(bg_arr, 'RGBA')

    # Prismatic 2-tone chromatic glass rim border (left-top crimson/white -> right-bottom ice-cyan/violet)
    b2 = Image.new('L', (cw * 2, ch * 2), 0)
    ImageDraw.Draw(b2).rounded_rectangle([2, 2, cw * 2 - 3, ch * 2 - 3], radius=radius * 2, outline=255, width=6)
    b_mask = np.array(b2.resize((cw, ch), Image.LANCZOS)).astype(np.float32) / 255.0
    rim = np.zeros((ch, cw, 4), dtype=np.uint8)
    g_mix = np.clip(nx * 0.65 + ny * 0.35, 0.0, 1.0)
    top_hi = np.exp(-((ny / 0.16) ** 2)) * 0.55
    col_r = (
        np.array(border_a, dtype=np.float32)[None, None, :] * (1.0 - g_mix[:, :, None])
        + np.array(border_b, dtype=np.float32)[None, None, :] * g_mix[:, :, None]
        + top_hi[:, :, None] * 255.0
    )
    rim[:, :, :3] = np.clip(col_r, 0, 255).astype(np.uint8)
    rim[:, :, 3] = np.clip(b_mask * 238.0, 0, 255).astype(np.uint8)
    card = Image.alpha_composite(card, Image.fromarray(rim, 'RGBA'))
    return card


def draw_true_liquid_glass_panel(bg_rgb_arr, x0, y0, x1, y1, radius=32,
                                 blur_sigma=22.0, tint_rgb=(20, 13, 34), tint_alpha=0.46,
                                 refract_px=12.0, rim_a=COL_CRIMSON, rim_b=COL_CYAN_ICE,
                                 sheen_phase=0.35, glow_col=COL_CRIMSON, glow_str=0.32, dark_mode=True):
    """
    TRUE OPTICAL LIQUID-GLASS REFRACTION COMPOSITOR:
    1) Samples real live pixels directly behind the panel
    2) Applies convex optical lens refraction displacement around glass bevel rim
    3) Applies velvety frosted backdrop Gaussian blur + chromatic glass tint
    4) Composites animated diagonal specular sheen + crisp prismatic Fresnel rim + ambient caustics glow!
    """
    ix0, iy0 = max(0, int(round(x0))), max(0, int(round(y0)))
    ix1, iy1 = min(W, int(round(x1))), min(H, int(round(y1)))
    pw, ph = ix1 - ix0, iy1 - iy0
    if pw < 8 or ph < 8:
        return bg_rgb_arr

    # 1. Ambient colored glass caustic glow & drop shadow underneath panel
    pad_g = 46
    gx0, gy0 = max(0, ix0 - pad_g), max(0, iy0 - pad_g)
    gx1, gy1 = min(W, ix1 + pad_g), min(H, iy1 + pad_g)
    gw, gh = gx1 - gx0, gy1 - gy0
    g_mask = Image.new('L', (gw, gh), 0)
    ImageDraw.Draw(g_mask).rounded_rectangle(
        [ix0 - gx0, iy0 - gy0 + 10, ix1 - gx0, iy1 - gy0 + 10], radius=radius, fill=255
    )
    g_blur = cv2.GaussianBlur(np.array(g_mask).astype(np.float32) / 255.0, (0, 0), 22.0)
    roi_g = bg_rgb_arr[gy0:gy1, gx0:gx1].astype(np.float32)
    if dark_mode:
        # Neon glass under-glow caustic
        roi_g = np.clip(roi_g + g_blur[:, :, None] * np.array(glow_col, dtype=np.float32) * glow_str, 0, 255)
    else:
        # Crisp frosted studio shadow + subtle lavender-crimson ambient tint
        roi_g = np.clip(roi_g * (1.0 - g_blur[:, :, None] * 0.24) + g_blur[:, :, None] * np.array(glow_col, dtype=np.float32) * (glow_str * 0.22), 0, 255)
    bg_rgb_arr[gy0:gy1, gx0:gx1] = roi_g.astype(np.uint8)

    # 2. Sample expanded live backdrop patch for zero-edge-artifact optical blur & convex refraction
    pad_b = int(math.ceil(blur_sigma * 2.0)) + 16
    bx0, by0 = max(0, ix0 - pad_b), max(0, iy0 - pad_b)
    bx1, by1 = min(W, ix1 + pad_b), min(H, iy1 + pad_b)
    patch = bg_rgb_arr[by0:by1, bx0:bx1].astype(np.float32)
    blurred = cv2.GaussianBlur(patch, (0, 0), blur_sigma)
    sub = blurred[(iy0 - by0):(iy0 - by0 + ph), (ix0 - bx0):(ix0 - bx0 + pw)]

    # Convex lens rim refraction displacement (bends live blurred background near curved glass bevel!)
    if refract_px > 0.5:
        yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
        nx = (xx / max(1.0, pw - 1)) * 2.0 - 1.0
        ny = (yy / max(1.0, ph - 1)) * 2.0 - 1.0
        edge_pow = np.clip((nx * nx + ny * ny) ** 1.4, 0.0, 1.4)
        map_x = np.clip(xx - nx * edge_pow * refract_px, 0, pw - 1)
        map_y = np.clip(yy - ny * edge_pow * refract_px, 0, ph - 1)
        sub = cv2.remap(sub, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # Subtle optical chromatic dispersion right at the curved bevel edge!
        disp = np.clip(edge_pow * 2.2, 0.0, 3.0)
        sub[:, :, 0] = cv2.remap(sub[:, :, 0], np.clip(xx + disp, 0, pw - 1), yy, cv2.INTER_LINEAR)
        sub[:, :, 2] = cv2.remap(sub[:, :, 2], np.clip(xx - disp, 0, pw - 1), yy, cv2.INTER_LINEAR)

    # 3. Frosted glass body tint + animated diagonal specular light sweep + top caustic rim
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    nx, ny = xx / max(1.0, pw), yy / max(1.0, ph)
    glass = sub * (1.0 - tint_alpha) + np.array(tint_rgb, dtype=np.float32)[None, None, :] * tint_alpha

    # Sweeping specular highlight band
    sweep = np.exp(-(((nx * 0.72 + ny * 0.45) - sheen_phase) / 0.14) ** 2)
    top_gloss = np.exp(-((ny / 0.15) ** 2)) * (0.34 if dark_mode else 0.52)
    glass += (sweep[:, :, None] * (52.0 if dark_mode else 45.0) + top_gloss[:, :, None] * 110.0)

    # Anti-aliased 2x rounded rectangle alpha mask + prismatic Fresnel bevel border
    m2 = Image.new('L', (pw * 2, ph * 2), 0)
    ImageDraw.Draw(m2).rounded_rectangle([0, 0, pw * 2 - 1, ph * 2 - 1], radius=min(radius, min(pw, ph) // 2) * 2, fill=255)
    p_mask = np.array(m2.resize((pw, ph), Image.LANCZOS)).astype(np.float32) / 255.0

    b2 = Image.new('L', (pw * 2, ph * 2), 0)
    ImageDraw.Draw(b2).rounded_rectangle([2, 2, pw * 2 - 3, ph * 2 - 3], radius=min(radius, min(pw, ph) // 2) * 2, outline=255, width=5)
    b_mask = np.array(b2.resize((pw, ph), Image.LANCZOS)).astype(np.float32) / 255.0

    g_mix = np.clip(nx * 0.62 + ny * 0.38, 0.0, 1.0)
    rim_col = (
        np.array(rim_a, dtype=np.float32)[None, None, :] * (1.0 - g_mix[:, :, None])
        + np.array(rim_b, dtype=np.float32)[None, None, :] * g_mix[:, :, None]
        + np.exp(-((ny / 0.18) ** 2))[:, :, None] * 175.0
    )
    glass = glass * (1.0 - b_mask[:, :, None] * 0.85) + np.clip(rim_col, 0, 255) * (b_mask[:, :, None] * 0.85)

    # Composite cleanly back onto live frame
    orig = bg_rgb_arr[iy0:iy1, ix0:ix1].astype(np.float32)
    out = orig * (1.0 - p_mask[:, :, None]) + np.clip(glass, 0, 255) * p_mask[:, :, None]
    bg_rgb_arr[iy0:iy1, ix0:ix1] = np.clip(out, 0, 255).astype(np.uint8)
    return bg_rgb_arr


def _make_phonk_void_bg(rays=True):
    """Deep Midnight Drift Phonk background with neon crimson/violet atmospheric depth & perspective grid."""
    arr = np.zeros((H, W, 3), dtype=np.float32)
    arr[:, :] = np.array(COL_VOID, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.5)
    ny = (yy - H * 0.5) / (H * 0.5)
    r2 = nx * nx + ny * ny

    # Atmospheric Phonk neon volumetric glows (Crimson top-left, Ultraviolet bottom-right, Ice core)
    g1 = np.exp(-(((xx - W * 0.18) / 680.0) ** 2 + ((yy - H * 0.16) / 520.0) ** 2))
    g2 = np.exp(-(((xx - W * 0.84) / 720.0) ** 2 + ((yy - H * 0.82) / 540.0) ** 2))
    g3 = np.exp(-(((xx - W * 0.50) / 560.0) ** 2 + ((yy - H * 0.50) / 420.0) ** 2))
    arr += g1[:, :, None] * np.array([76.0, 12.0, 38.0], dtype=np.float32)
    arr += g2[:, :, None] * np.array([48.0, 14.0, 96.0], dtype=np.float32)
    arr += g3[:, :, None] * np.array([18.0, 12.0, 34.0], dtype=np.float32)

    if rays:
        ang = np.arctan2(yy - H * 0.5, xx - W * 0.5)
        beam = (0.5 + 0.5 * np.sin(ang * 16.0)) ** 4.0 * np.exp(-r2 * 0.30)
        arr += beam[:, :, None] * np.array([34.0, 8.0, 44.0], dtype=np.float32)

    # Crisp neon architectural grid
    step = 64
    gc = np.array(COL_VOID_GRID, dtype=np.float32)
    arr[::step, :] = arr[::step, :] * 0.45 + gc * 0.72
    arr[:, ::step] = arr[:, ::step] * 0.45 + gc * 0.72
    # Subtle micro scanline depth (pure Phonk cyber polish)
    arr[::4, :] *= 0.96
    rng = np.random.default_rng(707)
    arr += rng.normal(0.0, 1.8, (H, W, 1)).astype(np.float32)
    return np.clip(arr, 0, 255).astype(np.uint8)


def _make_phonk_frost_bg():
    """High-contrast Smoked Platinum-Ice Frost canvas with subtle glowing crimson/violet perimeter aurora."""
    arr = np.zeros((H, W, 3), dtype=np.float32)
    arr[:, :] = np.array(COL_FROST_BG, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Soft iridescent corner auroras visible through frosted glass refraction!
    g1 = np.exp(-(((xx - W * 0.14) / 620.0) ** 2 + ((yy - H * 0.22) / 480.0) ** 2))
    g2 = np.exp(-(((xx - W * 0.86) / 620.0) ** 2 + ((yy - H * 0.78) / 480.0) ** 2))
    g3 = np.exp(-(((xx - W * 0.50) / 520.0) ** 2 + ((yy - H * 0.50) / 380.0) ** 2))
    arr += g1[:, :, None] * np.array([22.0, -14.0, 8.0], dtype=np.float32)
    arr += g2[:, :, None] * np.array([4.0, -16.0, 24.0], dtype=np.float32)
    arr += g3[:, :, None] * np.array([10.0, 10.0, 12.0], dtype=np.float32)

    step = 64
    gc = np.array(COL_FROST_GRID, dtype=np.float32)
    arr[::step, :] = arr[::step, :] * 0.48 + gc * 0.52
    arr[:, ::step] = arr[:, ::step] * 0.48 + gc * 0.52
    rng = np.random.default_rng(808)
    arr += rng.normal(0.0, 1.6, (H, W, 1)).astype(np.float32)
    return np.clip(arr, 0, 255).astype(np.uint8)


def _catmull_rom_chain(pts, n_per_seg=28):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = [np.array(p, dtype=np.float32) for p in P[i - 1:i + 3]]
        ts = np.linspace(0.0, 1.0, n_per_seg, endpoint=(i == len(P) - 3))
        for t in ts:
            t2, t3 = t * t, t * t * t
            pt = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out.append(pt)
    return np.array(out, dtype=np.float32)


def _build_cursive_optimum_strokes():
    cx, cy = 960.0, 505.0
    sc = 1.08

    def tr(pts):
        return [(cx + (x - 420.0) * sc, cy + y * sc) for (x, y) in pts]

    s_O = _catmull_rom_chain(tr([
        (108, -72), (74, -84), (30, -64), (10, -14), (18, 44),
        (54, 72), (102, 56), (126, 8), (118, -50), (88, -74), (66, -42), (96, -12), (144, 18)
    ]), 24)
    s_ptimum = _catmull_rom_chain(tr([
        (144, 18), (176, -34), (168, 36), (156, 104), (158, 114), (168, 102), (174, 42), (182, -24),
        (214, -36), (236, -12), (224, 34), (190, 44), (176, 30),
        (232, 34), (274, -18), (300, -108), (288, -26), (280, 32), (304, 42),
        (338, 12), (354, -26), (344, 30), (366, 42),
        (398, 10), (416, -28), (408, 36), (418, -6), (446, -28), (464, -4), (456, 38),
        (468, -6), (498, -28), (518, -2), (512, 36), (534, 42),
        (566, 8), (582, -26), (572, 26), (594, 42), (624, 14), (636, -26), (626, 32), (648, 42),
        (680, 10), (698, -28), (690, 36), (700, -6), (728, -28), (746, -4), (738, 38),
        (750, -6), (780, -28), (800, -2), (794, 36), (824, 40), (854, 14)
    ]), 16)
    s_tbar = _catmull_rom_chain(tr([(262, -64), (294, -68), (328, -64)]), 16)
    s_idot = _catmull_rom_chain(tr([(359, -62), (362, -59), (358, -56), (355, -59), (359, -62)]), 8)
    s_under = _catmull_rom_chain(tr([(30, 118), (240, 134), (480, 132), (720, 114), (868, 92)]), 28)

    strokes = [s_O, s_ptimum, s_tbar, s_idot, s_under]
    slens = []
    for st in strokes:
        d = np.sqrt(np.sum(np.diff(st, axis=0) ** 2, axis=1))
        slens.append(np.concatenate([[0.0], np.cumsum(d)]))
    return strokes, slens


def _init_assets():
    if _G.get('ready'):
        return

    _G['bg_void']      = _make_phonk_void_bg(rays=False)
    _G['bg_void_rays'] = _make_phonk_void_bg(rays=True)
    _G['bg_frost']     = _make_phonk_frost_bg()

    # Load ONLY crisp HIGH-RES official Optimum assets (ZERO blurry low-res upscales!)
    _G['blob_asset']     = _load_rgba_crisp(os.path.join(WEB_AST, 'blob_asset.png'), None, sharpen=0.35)      # 643x778 RGBA
    _G['rlnc_diagram']   = _load_rgba_crisp(os.path.join(WEB_AST, 'rlnc_diagram.png'), 1400, sharpen=0.40)    # 2K RGBA
    _G['chart_spread']   = _load_rgba_crisp(os.path.join(WEB_AST, 'x_chart_spread.webp'), 1400, sharpen=0.45) # 2K RGB
    _G['chart_slots']    = _load_rgba_crisp(os.path.join(WEB_AST, 'x_chart_slots.webp'), 1400, sharpen=0.45)  # 2K RGB
    _G['mainnet_gfx']    = _load_rgba_crisp(os.path.join(WEB_AST, 'x_mainnet_launch.webp'), 1200, sharpen=0.35)
    _G['founder_muriel'] = _load_rgba_crisp(os.path.join(WEB_AST, 'founder_muriel.webp'), 764, sharpen=0.30)  # 764x1018 RGBA

    # Official 7K Wordmark ('docs_logo_dark.png' 7200x1700) -> Extract razor-sharp native ∞ emblem + full wordmark!
    dl_raw = Image.open(os.path.join(WEB_AST, 'docs_logo_dark.png')).convert('RGBA')
    dl_a = np.array(dl_raw)[:, :, 3]
    dys, dxs = np.where(dl_a > 20)
    dl_tight = dl_raw.crop((int(dxs.min()), int(dys.min()), int(dxs.max()) + 1, int(dys.max()) + 1))
    # Extract left ∞ emblem (~22.8% of wordmark width -> ~1580x900 native ULTRA-HD!)
    inf_x1 = int(dl_tight.width * 0.228)
    inf_crop = dl_tight.crop((0, 0, inf_x1, dl_tight.height))
    ia = np.array(inf_crop)[:, :, 3]
    iys, ixs = np.where(ia > 20)
    inf_tight = inf_crop.crop((int(ixs.min()), int(iys.min()), int(ixs.max()) + 1, int(iys.max()) + 1))
    inf_tight.thumbnail((600, 600), Image.LANCZOS)
    _G['inf_hd'] = inf_tight

    wm_hd = dl_tight.copy()
    wm_hd.thumbnail((720, 190), Image.LANCZOS)
    _G['wordmark_hd'] = wm_hd

    # Procedural Ultra-HD Ray-Shaded Liquid-Chrome & Smoked-Glass 3D Orbs (420px native!)
    _G['orb_crimson'] = _make_procedural_chrome_orb(420, COL_CRIMSON, COL_VIOLET)
    _G['orb_violet']  = _make_procedural_chrome_orb(360, COL_VIOLET, COL_CYAN_ICE)

    # Ultra-HD Circular Glass Badges from 7K ∞ emblem
    _G['badge_inf_dark']  = _make_hd_infinity_badge(_G['inf_hd'], size=168, dark_glass=True, ring_col=COL_CRIMSON)
    _G['badge_inf_light'] = _make_hd_infinity_badge(_G['inf_hd'], size=156, dark_glass=False, ring_col=COL_CRIMSON)
    _G['badge_muriel_hd'] = _make_hd_partner_chip(_G['founder_muriel'], size=112, ring_col=COL_CRIMSON, cover_portrait=True)

    # Sharpest Official High-Res Validator Partner Logos (strictly downscaled, zero upscaling!)
    p_files = ['partner_gfm.png', 'partner_evr.jpg', 'partner_blk.png', 'partner_obl.png', 'partner_lug.png', 'partner_tws.png']
    _G['partners_raw'] = [_load_rgba_crisp(os.path.join(WEB_AST, pf), None, sharpen=0.35) for pf in p_files]
    _G['partner_chips'] = [_make_hd_partner_chip(im, size=68, ring_col=(COL_CRIMSON if i % 2 == 0 else COL_VIOLET))
                           for i, im in enumerate(_G['partners_raw'])]

    # Smiling 3D Optimum Mascot Bust (native HD crop + silky 40px bottom alpha feather!)
    hero_full = _load_rgba_crisp(os.path.join(DARK_AST, 'pose_hero.png'), None, sharpen=0.28)
    ha = np.array(hero_full)[:, :, 3]
    ys, xs = np.where(ha > 25)
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    bust = hero_full.crop((max(0, x0 - 10), max(0, y0 - 10), min(hero_full.width, x1 + 10), min(hero_full.height, y0 + int((y1 - y0) * 0.56))))
    bust.thumbnail((360, 360), Image.LANCZOS)
    ba = np.array(bust)
    fh = min(44, ba.shape[0] // 4)
    ba[-fh:, :, 3] = np.clip(ba[-fh:, :, 3].astype(np.float32) * (np.linspace(1.0, 0.0, fh)[:, None] ** 1.4), 0, 255).astype(np.uint8)
    _G['mascot_bust'] = Image.fromarray(ba, 'RGBA')

    # Shot 3: 10 ULTRA-HD Crisp Beveled Liquid-Glass Optimum Cards (440px native, ZERO heavy blur!)
    card_specs = [
        (_G['blob_asset'],     (400, 400), (22, 14, 38), COL_CRIMSON, COL_CYAN_ICE, False, 'contain', 20),
        (_G['chart_spread'],   (460, 290), (248, 246, 254), COL_VIOLET, COL_CRIMSON, True,  'contain', 14),
        (_G['rlnc_diagram'],   (460, 320), (248, 246, 254), COL_CYAN_ICE, COL_VIOLET, True,  'contain', 14),
        (_G['partners_raw'][0],(340, 340), (18, 12, 34), COL_VIOLET, COL_CYAN_ICE, False, 'contain', 32),
        (_G['orb_crimson'],    (360, 360), (22, 12, 34), COL_CRIMSON, COL_VIOLET,   False, 'contain', 18),
        (_G['chart_slots'],    (460, 290), (248, 246, 254), COL_CRIMSON, COL_CYAN_ICE, True,  'contain', 14),
        (_G['founder_muriel'], (340, 380), (24, 16, 38), COL_CRIMSON, COL_VIOLET,   False, 'contain', 16),
        (_G['partners_raw'][3],(340, 340), (14, 24, 32), COL_CYAN_ICE, COL_CRIMSON, False, 'contain', 30),
        (_G['partners_raw'][2],(340, 340), (20, 14, 42), COL_VIOLET, COL_CRIMSON,   False, 'contain', 30),
        (_G['mainnet_gfx'],    (460, 300), (248, 246, 254), COL_CRIMSON, COL_VIOLET, True,  'contain', 12),
    ]
    _G['orbit_cards'] = [
        _make_hd_glass_card(im, sz[0], sz[1], radius=34, tint_rgb=bgc, border_a=ba_c, border_b=bb_c, pad=pd, fit=ft, light_inner=li)
        for (im, sz, bgc, ba_c, bb_c, li, ft, pd) in card_specs
    ]

    # Shot 6: Ultra-HD Prism Plate Chart Cards (2K downscaled cleanly with crisp glass bevel!)
    _G['plate_chart_spread'] = _make_hd_glass_card(_G['chart_spread'], 440, 236, radius=24, border_a=COL_CRIMSON, border_b=COL_CYAN_ICE, pad=10, light_inner=True)
    _G['plate_rlnc_diag']    = _make_hd_glass_card(_G['rlnc_diagram'], 440, 316, radius=24, border_a=COL_VIOLET,  border_b=COL_CYAN_ICE, pad=10, light_inner=True)
    _G['plate_chart_slots']  = _make_hd_glass_card(_G['chart_slots'],  440, 236, radius=24, border_a=COL_CYAN_ICE,border_b=COL_CRIMSON,  pad=10, light_inner=True)

    # Shot 7: Ultra-HD Telemetry Chart Preview Card (4K-ready crisp)
    _G['dock_chart_hd'] = _make_hd_glass_card(_G['chart_spread'], 680, 280, radius=28, border_a=COL_CRIMSON, border_b=COL_VIOLET, pad=14, light_inner=True)

    _G['cursive_strokes'], _G['cursive_lens'] = _build_cursive_optimum_strokes()
    _G['ready'] = True


# === COMPOSITING, VFX & 4K SUPERSAMPLED HELPERS ===

def paste_centered(canvas_pil, sprite_rgba, cx, cy, scale=1.0, angle_deg=0.0, alpha=1.0, blur_px=0.0):
    if alpha <= 0.004 or scale <= 0.01:
        return
    im = sprite_rgba
    if abs(scale - 1.0) > 1e-3:
        nw = max(2, int(round(im.width * scale)))
        nh = max(2, int(round(im.height * scale)))
        im = im.resize((nw, nh), Image.LANCZOS)
    if abs(angle_deg) > 0.05:
        im = im.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    if blur_px > 0.25:
        pad = int(math.ceil(blur_px * 2.5))
        padded = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
        padded.paste(im, (pad, pad))
        im = padded.filter(ImageFilter.GaussianBlur(radius=blur_px))
    if alpha < 0.996:
        arr = np.array(im)
        arr[:, :, 3] = np.clip(arr[:, :, 3].astype(np.float32) * alpha, 0, 255).astype(np.uint8)
        im = Image.fromarray(arr, 'RGBA')
    px = int(round(cx - im.width * 0.5))
    py = int(round(cy - im.height * 0.5))
    canvas_pil.alpha_composite(im, dest=(px, py))


def draw_text_centered(dr, cx, cy, text, font, fill):
    tb = dr.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    dr.text((cx - tw * 0.5 - tb[0], cy - th * 0.5 - tb[1]), text, font=font, fill=fill)
    return tw, th


def add_phonk_anamorphic_flare(arr_rgb, cx, cy, rad, col_rgb, intensity=0.85):
    """Crisp neon horizontal anamorphic streak + optical core flare."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (xx - cx), (yy - cy)
    core = np.exp(-((dx / (rad * 0.45)) ** 2 + (dy / (rad * 0.45)) ** 2))
    streak = np.exp(-((dx / (rad * 3.8)) ** 2 + (dy / max(3.0, rad * 0.08)) ** 2)) * 0.72
    glow = (core + streak) * intensity
    res = arr_rgb.astype(np.float32) + glow[:, :, None] * np.array(col_rgb, dtype=np.float32)
    return np.clip(res, 0, 255).astype(np.uint8)


def add_phonk_particles_and_speedlines(arr_rgb, t, count=28, speedlines=True, dark_mode=True):
    """Floating glowing Phonk ember sparks (dark mode) or luminous pastel glass bokeh glints (light mode)."""
    out = arr_rgb.copy()
    if speedlines and dark_mode:
        # Subtle diagonal neon speed streaks drifting across edges
        for si in range(8):
            y_pos = int(((si * 139 + t * (190 + (si % 3) * 80)) % (H + 200)) - 100)
            x0 = int(((si * 317 + t * 520 * (1 if si % 2 == 0 else -1)) % (W + 400)) - 200)
            ln = 180 + (si % 3) * 110
            col = COL_CRIMSON if si % 2 == 0 else COL_VIOLET
            cv2.line(out, (x0, y_pos), (x0 + ln, y_pos - 22), (int(col[0]*0.32), int(col[1]*0.32), int(col[2]*0.32)), 2, cv2.LINE_AA)
    if dark_mode:
        for i in range(count):
            px = int(((i * 193 + 64) + math.sin(t * (1.2 + (i % 4) * 0.3) + i) * 44.0) % W)
            py = int(((i * 127 + 90) - t * (58.0 + (i % 5) * 18.0)) % H)
            # Keep hero center footer/caption corridor clean so sparks frame edges instead of poking text!
            if 440 <= px <= 1480 and 695 <= py <= 820:
                continue
            rad = 2 + (i % 3)
            col = COL_CRIMSON if i % 3 == 0 else (COL_VIOLET if i % 3 == 1 else COL_CYAN_ICE)
            c_draw = (int(col[0]*0.72), int(col[1]*0.72), int(col[2]*0.72))
            cv2.circle(out, (px, py), rad, c_draw, -1, cv2.LINE_AA)
    else:
        # Luminous soft pastel glass bokeh glints for frosted light scenes (ZERO dark pepper specks!)
        overlay = out.copy()
        for i in range(count):
            px = int(((i * 211 + 88) + math.sin(t * (0.95 + (i % 4) * 0.25) + i) * 38.0) % W)
            py = int(((i * 137 + 110) - t * (46.0 + (i % 5) * 14.0)) % H)
            rad = 5 + (i % 4) * 3
            pastel = (255, 198, 224) if i % 3 == 0 else ((220, 196, 255) if i % 3 == 1 else (255, 255, 255))
            cv2.circle(overlay, (px, py), rad, pastel, -1, cv2.LINE_AA)
            cv2.circle(overlay, (px, py), max(2, rad // 2), (255, 255, 255), -1, cv2.LINE_AA)
        out = cv2.addWeighted(out, 0.72, overlay, 0.28, 0)
    return out


def apply_phonk_post_fx(rgb_arr, t, shake_amp=0.0, rgb_split_px=0.0, pulse_zoom=0.0, hit_t=0.0):
    """Selective drop-synced Phonk impact punch, damped spring shake & chromatic RGB split.
    Passes calm frames straight through untouched (ZERO warp softening -> maximum 1:1 HD clarity!)."""
    out = rgb_arr
    if pulse_zoom >= 0.0008 or shake_amp >= 0.35:
        sc = 1.0 + max(0.0, pulse_zoom)
        dt = max(0.0, t - hit_t)
        dx = math.sin(dt * 54.0 + 0.35) * shake_amp if shake_amp >= 0.35 else 0.0
        dy = math.cos(dt * 43.0 + 0.90) * (shake_amp * 0.72) if shake_amp >= 0.35 else 0.0
        M = np.array([[sc, 0, W * 0.5 * (1.0 - sc) + dx],
                      [0, sc, H * 0.5 * (1.0 - sc) + dy]], dtype=np.float32)
        out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if rgb_split_px >= 0.85:
        sh = int(round(rgb_split_px))
        if sh >= 1:
            res = out.copy()
            res[:, :, 0] = np.roll(out[:, :, 0], -sh, axis=1)
            res[:, :, 2] = np.roll(out[:, :, 2], sh, axis=1)
            out = res
    return out


def draw_multiplayer_cursor_glass(canvas_pil, tip_x, tip_y, label, pill_col=COL_CRIMSON, scale=1.0, glow_col=COL_CRIMSON):
    if glow_col is not None:
        gs = int(190 * scale)
        g = Image.new('RGBA', (gs, gs), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([gs // 4, gs // 4, gs * 3 // 4, gs * 3 // 4], fill=glow_col + (165,))
        g = g.filter(ImageFilter.GaussianBlur(radius=24 * scale))
        canvas_pil.alpha_composite(g, dest=(int(tip_x - gs // 2), int(tip_y - gs // 2)))

    pts = np.array([[0, 0], [0, 36], [10, 28], [18, 42], [24, 38], [16, 24], [29, 24]], dtype=np.float32) * scale
    pts[:, 0] += tip_x
    pts[:, 1] += tip_y
    dr = ImageDraw.Draw(canvas_pil)
    dr.polygon([(float(p[0]), float(p[1])) for p in pts], fill=pill_col + (255,), outline=COL_WHITE + (255,))

    if label:
        f = ImageFont.truetype(F_BOLD, max(14, int(round(21 * scale))))
        tb = dr.textbbox((0, 0), label, font=f)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        px0, py0 = tip_x + 24 * scale, tip_y + 28 * scale
        pad_x, pad_y = 15 * scale, 8 * scale
        rx1, ry1 = px0 + tw + pad_x * 2, py0 + th + pad_y * 2
        # Glassy glowing pill label
        dr.rounded_rectangle([px0, py0, rx1, ry1], radius=int(13 * scale),
                             fill=pill_col + (240,), outline=COL_WHITE + (185,), width=2)
        dr.text((px0 + pad_x - tb[0], py0 + pad_y - tb[1]), label, font=f, fill=COL_WHITE + (255,))


def draw_precision_pointer_hd(canvas_pil, tip_x, tip_y, scale=1.0, pressed=False):
    sc = scale * (0.88 if pressed else 1.0)
    pts = np.array([[0, 0], [0, 44], [12, 34], [21, 50], [28, 46], [19, 29], [34, 29]], dtype=np.float32) * sc
    pts[:, 0] += tip_x
    pts[:, 1] += tip_y
    dr = ImageDraw.Draw(canvas_pil)
    dr.polygon([(float(p[0] + 3 * sc), float(p[1] + 5 * sc)) for p in pts], fill=(0, 0, 0, 115))
    dr.polygon([(float(p[0]), float(p[1])) for p in pts], fill=(16, 11, 26, 255), outline=(250, 248, 255, 255))


def warp_25d_rgba(img_rgba, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0, zoom=1.0, tx=0.0, ty=0.0, out_w=W, out_h=H, src_scale=1.0):
    """Pinhole 3D perspective warp supporting 4K (src_scale=0.5) supersampled input for laser-sharp macro zooms!"""
    arr = np.array(img_rgba)
    sh, sw = arr.shape[:2]
    f = 1550.0
    cx, cy = out_w * 0.5, out_h * 0.5

    rx, ry, rz = math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg)
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]], dtype=np.float32)
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]], dtype=np.float32)
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]], dtype=np.float32)
    R = Rz @ Ry @ Rx

    hw, hh = (sw * src_scale) * 0.5, (sh * src_scale) * 0.5
    corners_3d = np.array([[-hw, -hh, 0], [hw, -hh, 0], [hw, hh, 0], [-hw, hh, 0]], dtype=np.float32)
    rot = corners_3d @ R.T
    tz = f / max(0.05, zoom)
    zs = np.maximum(220.0, rot[:, 2] + tz)
    dst = np.zeros((4, 2), dtype=np.float32)
    dst[:, 0] = cx + tx + (rot[:, 0] * f) / zs
    dst[:, 1] = cy + ty + (rot[:, 1] * f) / zs

    src = np.array([[0, 0], [sw - 1, 0], [sw - 1, sh - 1], [0, sh - 1]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(arr, M, (out_w, out_h), flags=cv2.INTER_AREA if zoom * src_scale < 1.0 else cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return Image.fromarray(warped, 'RGBA')


# === SHOTS 1, 2 & 3 (0.00 - 3.433s): PHONK LIQUID-GLASS WORDMARK + CRISP HD GLASS CARDS BURST ===

def draw_phonk_wordmark_layer(t, scale_mul=1.0, alpha_mul=1.0, include_cursor=True):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    base_y = 540.0
    xs = [495, 656, 795, 902, 1052, 1218, 1384]

    f_heavy  = ImageFont.truetype(F_BOLD, 198)
    f_sans   = ImageFont.truetype(F_SEMI, 192)
    f_italic = ImageFont.truetype(F_SERIF_I, 214)
    f_mono_s = ImageFont.truetype(F_MONO_B, 21)
    f_mono_t = ImageFont.truetype(F_MONO, 19)

    # Dual Phonk Halftone + Neon Shockwave Ring on drop (0.48 - 1.25s)
    if 0.48 <= t <= 1.28:
        hu = clamp01((t - 0.48) / 0.80)
        ring_r = 110.0 + 490.0 * ease_out_expo(hu)
        ring_a = int(205 * math.sin(hu * math.pi))
        if ring_a > 4:
            dr.ellipse([1052 - ring_r, base_y - ring_r, 1052 + ring_r, base_y + ring_r],
                       outline=COL_CRIMSON + (ring_a,), width=4)
            for deg in range(0, 360, 6):
                rad = math.radians(deg)
                for dr_off, dot_r, col_d in [(-24, 4, COL_VIOLET), (0, 6, COL_CRIMSON), (24, 4, COL_CYAN_ICE)]:
                    rr = ring_r + dr_off
                    dx, dy = 1052 + rr * math.cos(rad), base_y + rr * math.sin(rad)
                    dr.ellipse([dx - dot_r, dy - dot_r, dx + dot_r, dy + dot_r], fill=col_d + (ring_a,))

    ent = [ease_out_back(clamp01((t - i * 0.05) / 0.32), s=1.42) for i in range(7)]

    # 1. 'O' inside Neon Crimson Glass Bounding Frame
    o_y = base_y + (1.0 - max(0.01, ent[0])) * 45.0
    bx0, by0, bx1, by1 = xs[0] - 84, o_y - 102, xs[0] + 84, o_y + 92
    dr.rectangle([bx0, by0, bx1, by1], fill=(255, 28, 88, 34), outline=COL_CRIMSON + (250,), width=3)
    for hx, hy in [(bx0, by0), (bx1, by0), (bx0, by1), (bx1, by1)]:
        dr.rectangle([hx - 6, hy - 6, hx + 6, hy + 6], fill=COL_WHITE + (255,), outline=COL_CRIMSON + (255,), width=2)
    dr.text((bx0 + 2, by0 - 28), "Slot #50,256", font=f_mono_t, fill=COL_CYAN_ICE + (225,))
    dr.rounded_rectangle([bx0 + 6, by1 + 10, bx0 + 150, by1 + 42], radius=8, fill=COL_CRIMSON + (250,), outline=COL_WHITE + (150,), width=1)
    draw_text_centered(dr, bx0 + 78, by1 + 26, "182ms P95", f_mono_s, COL_WHITE + (255,))
    draw_text_centered(dr, xs[0], o_y - 8, "O", f_heavy, COL_WHITE + (255,))

    # 2. 'p' Electric Violet with Vector Handle
    p_y = base_y + (1.0 - max(0.01, ent[1])) * -42.0
    draw_text_centered(dr, xs[1], p_y - 4, "p", f_heavy, COL_VIOLET + (255,))
    vx = xs[1] - 58
    dr.line([(vx, p_y - 114), (vx, p_y + 104)], fill=COL_CYAN_ICE + (200,), width=2)
    for hy in [p_y - 114, p_y + 104]:
        dr.ellipse([vx - 5, hy - 5, vx + 5, hy + 5], fill=COL_VIOLET + (255,), outline=COL_WHITE + (255,), width=2)

    # 3. 't' Prismatic Ice Wireframe Outline + Bezier Scrubber
    t_y = base_y + (1.0 - max(0.01, ent[2])) * 38.0
    tb_t = dr.textbbox((0, 0), "t", font=f_sans)
    dr.text((xs[2] - (tb_t[2]-tb_t[0])*0.5 - tb_t[0], t_y - 12 - (tb_t[3]-tb_t[1])*0.5 - tb_t[1]), "t",
            font=f_sans, fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=COL_CYAN_ICE + (250,))
    for nx, ny in [(xs[2] - 28, t_y - 46), (xs[2] + 34, t_y - 46), (xs[2] - 4, t_y + 72)]:
        dr.ellipse([nx - 4, ny - 4, nx + 4, ny + 4], fill=COL_CRIMSON + (255,), outline=COL_WHITE + (255,), width=1)
    sl_x0, sl_x1, sl_y = xs[2] - 50, xs[3] + 44, base_y + 114
    dr.line([(sl_x0, sl_y), (sl_x1, sl_y)], fill=COL_CYAN_ICE + (250,), width=4)
    knob_x = lerp(sl_x0 + 18, sl_x1 - 24, 0.5 + 0.45 * math.sin(t * 3.5))
    dr.ellipse([knob_x - 8, sl_y - 8, knob_x + 8, sl_y + 8], fill=COL_WHITE + (255,), outline=COL_CRIMSON + (255,), width=3)

    # 4. 'i' Liquid Chrome Sans
    i_y = base_y + (1.0 - max(0.01, ent[3])) * -36.0
    draw_text_centered(dr, xs[3], i_y - 14, "i", f_heavy, COL_CHROME + (255,))

    # 5. 'm' Morph -> Glowing Neon Crimson Italic Serif 'm'
    if 0.50 <= t < 0.78:
        fu = (t - 0.50) / 0.28
        bw = lerp(52, 174, ease_out_cubic(fu))
        bh = lerp(225, 96, ease_out_cubic(fu))
        col_f = COL_WHITE if fu < 0.42 else COL_CRIMSON
        dr.rounded_rectangle([xs[4] - bw*0.5, base_y - bh*0.5, xs[4] + bw*0.5, base_y + bh*0.5], radius=14, fill=col_f + (255,))
    else:
        draw_text_centered(dr, xs[4], base_y - 10 + (1.0 - max(0.01, ent[4])) * 28.0, "m", f_italic, COL_CRIMSON + (255,))

    # 6. 'u' Crisp Chrome Outline
    u_y = base_y + (1.0 - max(0.01, ent[5])) * -34.0
    tb_u = dr.textbbox((0, 0), "u", font=f_sans)
    dr.text((xs[5] - (tb_u[2]-tb_u[0])*0.5 - tb_u[0], u_y - 4 - (tb_u[3]-tb_u[1])*0.5 - tb_u[1]), "u",
            font=f_sans, fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=COL_WHITE + (245,))

    # 7. Final 'm' inside Dashed Electric-Violet Shard Frame
    m2_y = base_y + (1.0 - max(0.01, ent[6])) * 38.0
    dx0, dy0, dx1, dy1 = xs[6] - 88, m2_y - 78, xs[6] + 88, m2_y + 84
    for x in range(int(dx0), int(dx1), 16):
        dr.line([(x, dy0), (min(int(dx1), x + 9), dy0)], fill=COL_VIOLET + (240,), width=2)
        dr.line([(x, dy1), (min(int(dx1), x + 9), dy1)], fill=COL_VIOLET + (240,), width=2)
    for y in range(int(dy0), int(dy1), 16):
        dr.line([(dx0, y), (dx0, min(int(dy1), y + 9))], fill=COL_VIOLET + (240,), width=2)
        dr.line([(dx1, y), (dx1, min(int(dy1), y + 9))], fill=COL_VIOLET + (240,), width=2)
    draw_text_centered(dr, xs[6], m2_y - 4, "m", f_heavy, COL_VIOLET + (255,))

    cap_a = int(225 * clamp01((t - 0.30) / 0.42))
    draw_text_centered(dr, W * 0.5, 290, "UNIVERSAL DATA ACCELERATION NETWORK  •  POWERED BY MIT RLNC",
                       ImageFont.truetype(F_MONO_B, 21), COL_CHROME + (cap_a,))

    if include_cursor and t >= 0.42:
        cu = ease_out_cubic(clamp01((t - 0.42) / 0.62))
        cx_c = lerp(1260, xs[4] + 22, cu) + math.sin(t * 3.2) * 4.0
        cy_c = lerp(810, base_y + 38, cu) + math.cos(t * 2.7) * 3.0
        draw_multiplayer_cursor_glass(layer, cx_c, cy_c, "mump2p", pill_col=COL_CRIMSON, scale=1.08, glow_col=COL_CRIMSON)

    if abs(scale_mul - 1.0) > 1e-3 or alpha_mul < 0.996:
        out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        paste_centered(out, layer, W * 0.5, H * 0.5, scale=scale_mul, alpha=alpha_mul)
        return out
    return layer


def render_shot_1_2_3(t):
    kp = beat_kick_pulse(t)
    arr = add_phonk_particles_and_speedlines(_G['bg_void_rays'], t, count=30, speedlines=True, dark_mode=True)
    # Optical neon flare pulse on every kick!
    arr = add_phonk_anamorphic_flare(arr, W * 0.5, H * 0.5, 220 + 70 * kp, COL_CRIMSON if int(t / BEAT) % 2 == 0 else COL_VIOLET, intensity=0.22 + 0.18 * kp)

    # Crisp native-HD 3D Liquid-Chrome Metaballs floating in background (ZERO blurry upscaling!)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')
    paste_centered(canvas, _G['blob_asset'], 1615 + math.sin(t * 1.4) * 18, 465 + math.cos(t * 1.1) * 16,
                   scale=0.88, angle_deg=t * 6.0, alpha=0.45, blur_px=1.2)
    paste_centered(canvas, _G['orb_crimson'], 260 - math.sin(t * 1.5) * 16, 745,
                   scale=0.72, alpha=0.52, blur_px=1.0)
    arr = np.array(canvas.convert('RGB'))

    # True Optical Smoked Liquid-Glass Backdrop Stage behind "Optimum" wordmark!
    stage_al = ease_out_cubic(clamp01(t / 0.38)) if t < 3.05 else max(0.0, 1.0 - ease_in_cubic((t - 3.05) / 0.32))
    if stage_al > 0.05:
        sw, sh = 1140 * (0.94 + 0.06 * stage_al), 390 * (0.94 + 0.06 * stage_al)
        arr = draw_true_liquid_glass_panel(
            arr, W * 0.5 - sw * 0.5, H * 0.5 - sh * 0.5 - 8, W * 0.5 + sw * 0.5, H * 0.5 + sh * 0.5 - 8,
            radius=48, blur_sigma=20.0, tint_rgb=(16, 10, 28), tint_alpha=0.46, refract_px=13.0,
            rim_a=COL_CRIMSON, rim_b=COL_CYAN_ICE, sheen_phase=(t * 0.42) % 1.2,
            glow_col=COL_VIOLET, glow_str=0.36 + 0.20 * kp, dark_mode=True
        )
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

    if t < 2.067:
        zoom = 0.96 + 0.06 * ease_out_cubic(clamp01(t / 1.95))
        wm = draw_phonk_wordmark_layer(t, scale_mul=zoom, alpha_mul=1.0, include_cursor=True)
        canvas.alpha_composite(wm)
        rgb = np.array(canvas.convert('RGB'))
        if t >= 1.95:
            fu = clamp01((t - 1.95) / 0.117)
            fa = math.sin(fu * math.pi)
            rgb = np.clip(rgb.astype(np.float32) * (1.0 - fa) + np.array(COL_FROST_BG, dtype=np.float32) * fa, 0, 255).astype(np.uint8)
        # Selective hits ONLY on 0.00s intro sub-boom & 0.50s halftone morph drop -> dead-still glass rest (0.76-2.06s)!
        sh, rgb_s, zm, ht = multi_impact(t, [
            (0.00, 0.24, 7.5, 6.0, 0.024),
            (0.50, 0.26, 9.0, 8.0, 0.028),
        ])
        return apply_phonk_post_fx(rgb, t, shake_amp=sh, rgb_split_px=rgb_s, pulse_zoom=zm, hit_t=ht)
    else:
        # Shot 3 (2.067 - 3.433s): ULTRA-HD Crisp Beveled Liquid-Glass Optimum Cards Burst -> Vacuum Implode!
        tl = t - 2.067
        u = clamp01(tl / (3.433 - 2.067))
        if u < 0.68:
            eu = ease_out_cubic(u / 0.68)
            r_mul = 0.28 + 1.02 * eu
            wm_sc = 0.88 + 0.14 * eu
            wm_al = 1.0
        else:
            iu = ease_in_cubic((u - 0.68) / 0.32)
            r_mul = 1.30 * (1.0 - 0.96 * iu)
            wm_sc = 1.02 * (1.0 - 0.84 * iu)
            wm_al = max(0.0, 1.0 - iu * 1.15)

        wm = draw_phonk_wordmark_layer(2.05 + tl * 0.2, scale_mul=max(0.08, wm_sc), alpha_mul=wm_al, include_cursor=(u < 0.72))
        canvas.alpha_composite(wm)

        angles = np.linspace(0.0, 2 * math.pi, 10, endpoint=False) + 0.20
        radii  = [555, 665, 610, 710, 565, 670, 595, 700, 560, 650]
        tilts  = [-14, 11, -9, 16, -18, 12, -11, 15, -8, 14]
        for idx, card in enumerate(_G['orbit_cards']):
            ang = angles[idx] + tl * 0.34 * (1 if idx % 2 == 0 else -1)
            rad = radii[idx] * r_mul
            cx = W * 0.5 + math.cos(ang) * rad * 1.15
            cy = H * 0.5 + math.sin(ang) * rad * 0.76
            # Strictly <= 0.72x scale on 460px native cards -> ALWAYS DOWNSAMPLED, 100% RAZOR-SHARP HD!
            sc = (0.56 + 0.16 * (idx % 3) * 0.5) * (0.35 + 0.72 * min(1.0, r_mul))
            if u >= 0.68:
                sc *= max(0.08, 1.0 - 0.85 * ease_in_cubic((u - 0.68) / 0.32))
            # ZERO muddy blur! Only tiny 1.0px optical depth on extreme outer cards!
            b_px = 0.0 if idx in (0, 1, 2, 5, 6, 9) else 0.8
            paste_centered(canvas, card, cx, cy, scale=sc, angle_deg=tilts[idx] + tl * 12.0, alpha=0.96, blur_px=b_px)

        rgb = np.array(canvas.convert('RGB'))
        if u > 0.80:
            wu = ease_in_cubic((u - 0.80) / 0.20)
            rgb = (rgb.astype(np.float32) * (1.0 - wu) + _G['bg_frost'].astype(np.float32) * wu).astype(np.uint8)
        # HUGE post-tape-stop explosion slam right at 2.067s; smooth ZERO-shake zoom-thump only on 2.85s downbeat!
        sh, rgb_s, zm, ht = multi_impact(t, [
            (2.067, 0.27, 10.5, 8.5, 0.034),
            (2.850, 0.20,  0.0, 0.0, 0.015),
        ])
        return apply_phonk_post_fx(rgb, t, shake_amp=sh, rgb_split_px=rgb_s, pulse_zoom=zm, hit_t=ht)


# === SHOT 4 (3.433 - 5.633s): SMOKED PLATINUM-FROST OPTICAL LIQUID-GLASS RADIAL WHEEL -> PILL MORPH ===

def render_shot_4(t):
    tl = t - 3.433
    kp = beat_kick_pulse(t)
    arr = add_phonk_particles_and_speedlines(_G['bg_frost'], t, count=22, speedlines=False, dark_mode=False)
    # Floating high-res liquid-chrome orbs right behind the frosted glass wheel so you SEE glass refraction!
    bg_pil = Image.fromarray(arr, 'RGB').convert('RGBA')
    paste_centered(bg_pil, _G['orb_crimson'], 340 + tl * 28, 250 + math.sin(tl * 1.5) * 20, scale=0.68, alpha=0.42)
    paste_centered(bg_pil, _G['orb_violet'], 1580 - tl * 26, 820 - math.cos(tl * 1.4) * 20, scale=0.72, alpha=0.42)
    arr = np.array(bg_pil.convert('RGB'))

    cx, cy = W * 0.5, H * 0.5

    # Seamless Liquid-Glass Match-Cut Morph (1.88s -> 2.20s): Center glass hub extrudes into Optical Magnifying Glass Pill!
    if tl >= 1.88:
        mu = ease_in_out_cubic(clamp01((tl - 1.88) / 0.32))
        px0 = lerp(cx - 84, cx - 455, mu)
        px1 = lerp(cx + 84, cx + 455, mu)
        arr = draw_true_liquid_glass_panel(
            arr, px0, cy - 86, px1, cy + 86, radius=86, blur_sigma=20.0,
            tint_rgb=(250, 248, 255), tint_alpha=0.52, refract_px=15.0,
            rim_a=COL_CRIMSON, rim_b=COL_VIOLET, sheen_phase=lerp(0.15, 0.85, mu),
            glow_col=COL_CRIMSON, glow_str=0.45, dark_mode=False
        )
        canvas = Image.fromarray(arr, 'RGB').convert('RGBA')
        paste_centered(canvas, _G['badge_inf_dark'], px0 + 86, cy, scale=0.78 * (0.4 + 0.6 * mu), alpha=1.0)
        # ZERO shake during silky glass pill morph!
        return np.array(canvas.convert('RGB'))

    bloom = ease_out_back(clamp01(tl / 0.40), s=1.35)
    ret   = 1.0 - ease_in_cubic(clamp01((tl - 1.66) / 0.22))
    ring_sc = bloom * ret
    R_outer = 260.0 * ring_sc
    R_inner = 82.0 * clamp01(tl / 0.25)

    # True Optical Frosted Glass Circular Dial Plate behind the radial wheel!
    if R_outer > 45:
        arr = draw_true_liquid_glass_panel(
            arr, cx - R_outer - 28, cy - R_outer - 28, cx + R_outer + 28, cy + R_outer + 28,
            radius=int(R_outer + 28), blur_sigma=16.0, tint_rgb=(252, 250, 255), tint_alpha=0.46,
            refract_px=12.0, rim_a=COL_VIOLET, rim_b=COL_CRIMSON, sheen_phase=(tl * 0.45) % 1.2,
            glow_col=COL_VIOLET, glow_str=0.28 + 0.16 * kp, dark_mode=False
        )

    # Rotating Neon Crimson-Violet Selector Wedge
    wedge_stops = [205.0, 180.0, -25.0, 0.0, 25.0]
    step_t = [0.0, 0.38, 0.80, 1.22, 1.64]
    ang_deg = wedge_stops[0]
    for si in range(len(step_t) - 1):
        if tl >= step_t[si]:
            su = ease_in_out_cubic(clamp01((tl - step_t[si]) / max(0.01, step_t[si + 1] - step_t[si])))
            ang_deg = lerp(wedge_stops[si], wedge_stops[si + 1], su)

    nodes = [
        (205, 'R', 'RLNC Coding',  -440, -146),
        (180, 'M', 'mump2p',       -470,    0),
        (155, 'S', 'Signal',       -440,  146),
        (-25, 'A', 'Accelerate',    440, -146),
        (  0, 'L', 'libp2p Mesh',   470,    0),
        ( 25, 'P', '27+ Partners',  440,  146),
    ]

    # Render optical frosted glass pills ONLY once wheel clears center (zero left/right pill overlap on bloom!)
    pill_in = ease_out_cubic(clamp01((tl - 0.18) / 0.24))
    pill_vis = pill_in * ret
    pill_spread = lerp(0.84, 1.0, pill_in) * (0.78 + 0.22 * ret)
    if R_outer > 25 and pill_vis > 0.08:
        for ndeg, kchar, lbl, pdx, pdy in nodes:
            is_hi = (abs(((ang_deg - ndeg + 180) % 360) - 180) < 13.5) and (tl > 0.25)
            px, py = cx + pdx * pill_spread, cy + pdy * pill_spread
            pw, ph = 260, 58
            arr = draw_true_liquid_glass_panel(
                arr, px - pw*0.5, py - ph*0.5, px + pw*0.5, py + ph*0.5, radius=29,
                blur_sigma=14.0, tint_rgb=((255, 232, 240) if is_hi else (252, 250, 255)),
                tint_alpha=(0.68 if is_hi else 0.56) * pill_vis, refract_px=8.0 * pill_vis,
                rim_a=(COL_CRIMSON if is_hi else COL_VIOLET), rim_b=(COL_VIOLET if is_hi else COL_CYAN_ICE),
                sheen_phase=0.35, glow_col=COL_CRIMSON, glow_str=(0.55 if is_hi else 0.16) * pill_vis, dark_mode=False
            )
        # Bottom glass pill
        bp_y = cy + 332 * pill_spread
        arr = draw_true_liquid_glass_panel(
            arr, cx - 145, bp_y - 28, cx + 145, bp_y + 28, radius=28, blur_sigma=14.0,
            tint_rgb=(252, 250, 255), tint_alpha=0.58 * pill_vis, refract_px=7.0 * pill_vis,
            rim_a=COL_VIOLET, rim_b=COL_CRIMSON, sheen_phase=0.45, glow_col=COL_VIOLET, glow_str=0.22 * pill_vis, dark_mode=False
        )

    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')
    dr = ImageDraw.Draw(canvas)
    draw_text_centered(dr, cx, 94, "OPTIMUM ARCHITECTURE  •  MODULAR ACCELERATION STACK",
                       ImageFont.truetype(F_MONO_B, 21), COL_INK_MUTED + (int(215 * clamp01(tl / 0.35) * ret),))

    if R_outer > 25:
        dr.ellipse([cx - R_outer, cy - R_outer, cx + R_outer, cy + R_outer], outline=COL_VIOLET + (int(145 * ret),), width=3)
        w_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        wdr = ImageDraw.Draw(w_layer)
        wdr.pieslice([cx - R_outer, cy - R_outer, cx + R_outer, cy + R_outer], start=ang_deg - 19, end=ang_deg + 19,
                     fill=COL_CRIMSON + (int(115 * ret),))
        wdr.pieslice([cx - R_outer * 0.90, cy - R_outer * 0.90, cx + R_outer * 0.90, cy + R_outer * 0.90], start=ang_deg - 16, end=ang_deg + 16,
                     fill=COL_VIOLET + (int(55 * ret),))
        canvas.alpha_composite(w_layer)
        dr = ImageDraw.Draw(canvas)

        f_pill = ImageFont.truetype(F_BOLD, 25)
        f_key  = ImageFont.truetype(F_MONO_B, 18)
        for ndeg, kchar, lbl, pdx, pdy in nodes:
            nrad = math.radians(ndeg)
            nx, ny = cx + math.cos(nrad) * R_outer, cy + math.sin(nrad) * R_outer
            is_hi = (abs(((ang_deg - ndeg + 180) % 360) - 180) < 13.5) and (tl > 0.25)
            dot_r = 28 * ring_sc
            dr.ellipse([nx - dot_r, ny - dot_r, nx + dot_r, ny + dot_r],
                       fill=(COL_CRIMSON if is_hi else COL_WHITE) + (int(250 * ret),),
                       outline=(COL_CRIMSON if is_hi else COL_VIOLET) + (int(240 * ret),), width=3)
            draw_text_centered(dr, nx, ny, kchar, f_key, (COL_WHITE if is_hi else COL_INK) + (int(255 * ret),))

            if pill_vis > 0.08:
                px, py = cx + pdx * pill_spread, cy + pdy * pill_spread
                kx0 = px - 130 + 16
                dr.rounded_rectangle([kx0, py - 15, kx0 + 30, py + 15], radius=8,
                                     fill=(COL_CRIMSON if is_hi else (222, 216, 236)) + (int(255 * pill_vis),))
                draw_text_centered(dr, kx0 + 15, py, kchar, f_key, (COL_WHITE if is_hi else COL_INK) + (int(255 * pill_vis),))
                dr.text((kx0 + 42, py - 16), lbl, font=f_pill, fill=(COL_CRIMSON if is_hi else COL_INK) + (int(255 * pill_vis),))

        if pill_vis > 0.08:
            draw_text_centered(dr, cx, cy + 332 * pill_spread, "MIT Research  •••", ImageFont.truetype(F_BOLD, 22), COL_INK + (int(245 * pill_vis),))

    # Razor-Sharp 7K ∞ Center Hub Badge pulsing gently ONLY on the 4 wheel click stops!
    click_pop = max(impact_hit(t, wt, dur=0.18, power=2.0) for wt in (3.82, 4.24, 4.66, 5.08))
    paste_centered(canvas, _G['badge_inf_light'], cx, cy, scale=(1.02 + 0.06 * click_pop) * clamp01(tl / 0.25), alpha=1.0)
    # Brief crisp polarity-flip settle ONLY on 3.433s entry -> 100% ROCK-STEADY ZERO-SHAKE wheel precision (3.60-5.63s)!
    sh, rgb_s, zm, ht = multi_impact(t, [(3.433, 0.16, 4.0, 3.0, 0.016)])
    return apply_phonk_post_fx(np.array(canvas.convert('RGB')), t, shake_amp=sh, rgb_split_px=rgb_s, pulse_zoom=zm, hit_t=ht)


# === SHOT 5 (5.633 - 8.500s): TRUE OPTICAL CONVEX-LENS LIQUID GLASS MAGNIFYING PILL ===

def render_shot_5(t):
    tl = t - 5.633
    dur = 8.500 - 5.633
    u_all = clamp01(tl / dur)
    kp = beat_kick_pulse(t)

    pan_x, pan_y = int(round(-34.0 * u_all)), int(round(-22.0 * u_all))
    arr = np.roll(np.roll(_G['bg_frost'], pan_y, axis=0), pan_x, axis=1)
    arr = add_phonk_particles_and_speedlines(arr, t, count=24, speedlines=False, dark_mode=False)

    # Crisp native-HD 3D Chrome Orbs & Neon Ribbons passing right behind the optical glass lens!
    bg_pil = Image.fromarray(arr, 'RGB').convert('RGBA')
    paste_centered(bg_pil, _G['orb_crimson'], 260 + 120 * u_all, 260 + 35 * math.sin(tl * 1.8), scale=0.78, alpha=0.52)
    paste_centered(bg_pil, _G['orb_violet'], 1660 - 130 * u_all, 810 - 30 * math.cos(tl * 1.6), scale=0.82, alpha=0.52)
    paste_centered(bg_pil, _G['blob_asset'], 1460 - 80 * u_all, 340 + 20 * math.sin(tl * 1.3), scale=0.45, angle_deg=tl * 8.0, alpha=0.35)

    cx, cy = W * 0.5, H * 0.5
    items = [
        "Encode Shards",
        "mump2p · 2–4x Faster",
        "93% Blocks First",
        "$7.7B+ ETH Boosted",
        "234ms P95 Lead",
        "Zero Consensus Change",
    ]
    kf_t   = [0.00, 0.25, 0.72, 0.96, 1.42, 1.66, 2.12, 2.38, 2.87]
    kf_idx = [0.65, 1.00, 1.00, 2.00, 2.00, 3.00, 3.00, 4.00, 4.00]
    scroll_idx = kf_idx[-1]
    for k in range(len(kf_t) - 1):
        if tl < kf_t[k + 1]:
            u = ease_in_out_cubic(clamp01((tl - kf_t[k]) / max(0.001, kf_t[k + 1] - kf_t[k])))
            scroll_idx = lerp(kf_idx[k], kf_idx[k + 1], u)
            break

    # 1. Background tilted 2.5D vertical ladder (partially visible & REFRACTING through the curved glass pill!)
    ladder = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ldr = ImageDraw.Draw(ladder)
    f_lad = ImageFont.truetype(F_SEMI, 68)
    for idx, txt in enumerate(items):
        dy = (idx - scroll_idx) * 156.0
        if abs(dy) > 540:
            continue
        al = int(clamp01(1.0 - abs(dy) / 460.0) * 155)
        ldr.text((cx - 260, cy + dy - 38), txt, font=f_lad, fill=COL_INK_MUTED + (al,))
    ladder_3d = warp_25d_rgba(ladder, rx_deg=8.0, ry_deg=-10.0 + 4.0 * u_all, rz_deg=-6.5 + 1.4 * math.sin(tl * 1.2), zoom=1.01 + 0.03 * u_all)
    bg_pil.alpha_composite(ladder_3d)
    arr = np.array(bg_pil.convert('RGB'))

    # 2. TRUE OPTICAL CONVEX LIQUID-GLASS MAGNIFYING PILL BAR!
    pw, ph = 920, 174
    pill_dy = math.sin(tl * 2.4) * 4.0
    px0, py0, px1, py1 = cx - pw * 0.5, cy - ph * 0.5 + pill_dy, cx + pw * 0.5, cy + ph * 0.5 + pill_dy
    arr = draw_true_liquid_glass_panel(
        arr, px0, py0, px1, py1, radius=87, blur_sigma=22.0,
        tint_rgb=(252, 249, 255), tint_alpha=0.62, refract_px=18.0,
        rim_a=COL_CRIMSON, rim_b=COL_CYAN_ICE, sheen_phase=((tl * 0.55) % 1.15),
        glow_col=COL_CRIMSON, glow_str=0.45 + 0.22 * kp, dark_mode=False
    )

    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')
    dr = ImageDraw.Draw(canvas)
    draw_text_centered(dr, cx, 98, "ETHEREUM MAINNET TELEMETRY  •  3.44M ETH TVB  •  50,256 SLOTS",
                       ImageFont.truetype(F_MONO_B, 21), COL_INK_MUTED + (215,))

    # Crisp magnified headline strictly clipped inside glass pill
    pill_txt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pdr = ImageDraw.Draw(pill_txt)
    f_mag = ImageFont.truetype(F_BOLD, 62)
    for idx, txt in enumerate(items):
        dy = (idx - scroll_idx) * 145.0
        if abs(dy) > 170:
            continue
        pdr.text((px0 + 190, cy + pill_dy + dy - 36), txt, font=f_mag, fill=COL_INK + (255,))
    pmask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(pmask).rounded_rectangle([px0 + 172, py0 + 14, px1 - 24, py1 - 14], radius=72, fill=255)
    pt_arr = np.array(pill_txt)
    pt_arr[:, :, 3] = np.minimum(pt_arr[:, :, 3], np.array(pmask))
    canvas.alpha_composite(Image.fromarray(pt_arr, 'RGBA'))

    # Razor-Sharp 7K ∞ Dark-Glass Badge bouncing subtly ONLY on exact metric snaps (ZERO screen shake!)
    snap_pop = max(impact_hit(t, pt, dur=0.18, power=2.2) for pt in (5.90, 6.55, 7.25, 7.95))
    paste_centered(canvas, _G['badge_inf_dark'], px0 + 88, cy + pill_dy, scale=0.80 + 0.06 * snap_pop, angle_deg=math.sin(tl * 2.5) * 4.5)

    dr = ImageDraw.Draw(canvas)
    draw_text_centered(dr, cx, 962, "LIVE BENCHMARK  •  HUB.GETOPTIMUM.XYZ",
                       ImageFont.truetype(F_MONO_B, 21), COL_CRIMSON + (235,))

    # 100% ZERO-SHAKE crystal-clear telemetry reading! Tiny optical micro-zoom settle ONLY on metric snaps!
    return apply_phonk_post_fx(np.array(canvas.convert('RGB')), t, shake_amp=0.0, rgb_split_px=0.0, pulse_zoom=0.007 * snap_pop)


# === SHOT 6 (8.500 - 9.500s): 5 TRANSLUCENT PRISM LIQUID-GLASS CURTAIN SLABS + REAL 2K CHARTS ===

def render_shot_6(t):
    tl = t - 8.500
    u = clamp01(tl / 1.000)
    kp = beat_kick_pulse(t)

    arr = render_shot_5(8.499) if u < 0.48 else add_phonk_particles_and_speedlines(_G['bg_void'], t, count=28, speedlines=True, dark_mode=True)

    # 5 Full-Bleed Translucent Prismatic Liquid-Glass Slabs with neon glowing bevels & 2K Optimum charts!
    plates = [
        (  -20,  415, (235, 22, 82),  0.80,  1, 0.00, 0.84, None,                 "mump2p",      "2–4X FASTER",   COL_CYAN_ICE),
        (  385,  815, (218, 226, 244),0.84, -1, 0.04, 0.84, 'plate_chart_spread', "182.2ms P95", "2.2x TIGHTER",  COL_CRIMSON),
        (  785, 1185, (148, 28, 240), 0.80,  1, 0.08, 0.84, None,                 "93% FIRST",   "234ms P95 LEAD",COL_CYAN_ICE),
        ( 1155, 1575, (18, 12, 34),   0.86, -1, 0.12, 0.84, 'plate_rlnc_diag',    "MIT RLNC",    "LINEAR CODING", COL_VIOLET),
        ( 1545, 1940, (28, 20, 48),   0.86,  1, 0.16, 0.84, 'plate_chart_slots',  "$7.7B+ TVB",  "50,256 SLOTS",  COL_CRIMSON),
    ]
    f_pl  = ImageFont.truetype(F_BOLD, 44)
    f_sub = ImageFont.truetype(F_MONO_B, 22)
    for x0, x1, ptint, t_al, dir_y, dly, pdur, ekey, lbl, sub_lbl, rim_c in plates:
        pu = clamp01((u - dly) / pdur)
        if pu <= 0.001 or pu >= 0.999:
            continue
        pos_u = ease_in_out_cubic(pu)
        py_center = lerp(-H * 0.78, H * 1.78, pos_u) if dir_y > 0 else lerp(H * 1.78, -H * 0.78, pos_u)
        ph = H * 1.50
        y0, y1 = int(py_center - ph * 0.5), int(py_center + ph * 0.5)
        arr = draw_true_liquid_glass_panel(
            arr, x0, y0, x1, y1, radius=18, blur_sigma=18.0, tint_rgb=ptint, tint_alpha=t_al,
            refract_px=10.0, rim_a=rim_c, rim_b=COL_WHITE, sheen_phase=(pu * 1.1) % 1.0,
            glow_col=rim_c, glow_str=0.42, dark_mode=True
        )
        canvas = Image.fromarray(arr, 'RGB').convert('RGBA')
        dr = ImageDraw.Draw(canvas)
        pcx = (x0 + x1) * 0.5
        is_light_slab = (ptint[0] > 180 and ptint[1] > 180)
        txt_col = COL_INK if is_light_slab else COL_WHITE
        sub_col = COL_CRIMSON if is_light_slab else COL_CYAN_ICE
        if ekey is not None:
            draw_text_centered(dr, pcx, py_center - 168, lbl, f_pl, txt_col + (250,))
            draw_text_centered(dr, pcx, py_center - 122, sub_lbl, f_sub, sub_col + (235,))
            paste_centered(canvas, _G[ekey], pcx, py_center + 44, scale=0.86)
        else:
            # High-impact Swiss × Phonk typographic + native 7K emblem poster slab
            paste_centered(canvas, _G['inf_hd'], pcx, py_center - 140, scale=0.22, alpha=0.92)
            draw_text_centered(dr, pcx, py_center - 20, lbl, ImageFont.truetype(F_BOLD, 56), txt_col + (255,))
            draw_text_centered(dr, pcx, py_center + 46, sub_lbl, ImageFont.truetype(F_MONO_B, 24), sub_col + (245,))
        arr = np.array(canvas.convert('RGB'))

    # Trailing Liquid-Glass Square Tile previewing Shot 7 (holding razor-sharp 7K ∞ emblem!)
    if u > 0.78:
        tu = ease_out_back((u - 0.78) / 0.22, s=1.25)
        tile_sz = int(176 * tu)
        if tile_sz > 20:
            arr = draw_true_liquid_glass_panel(
                arr, W * 0.5 - tile_sz*0.5, H * 0.5 - tile_sz*0.5, W * 0.5 + tile_sz*0.5, H * 0.5 + tile_sz*0.5,
                radius=40, blur_sigma=18.0, tint_rgb=(28, 18, 46), tint_alpha=0.58, refract_px=12.0,
                rim_a=COL_CRIMSON, rim_b=COL_CYAN_ICE, sheen_phase=0.35, glow_col=COL_CRIMSON, glow_str=0.55, dark_mode=True
            )
            canvas = Image.fromarray(arr, 'RGB').convert('RGBA')
            paste_centered(canvas, _G['inf_hd'], W * 0.5, H * 0.5, scale=0.20 * tu)
            arr = np.array(canvas.convert('RGB'))

    # HUGE post-tape-stop drop slam right at 8.500s -> ZERO-SHAKE razor-sharp prism glass glide (8.77-9.50s)!
    sh, rgb_s, zm, ht = multi_impact(t, [(8.500, 0.26, 9.5, 8.0, 0.030)])
    return apply_phonk_post_fx(arr, t, shake_amp=sh, rgb_split_px=rgb_s, pulse_zoom=zm, hit_t=ht)


# === SHOT 7 (9.500 - 12.067s): TRUE 4K (3840x2160) SUPERSAMPLED LIQUID-GLASS DOCK + 2.5D MACRO CLICK ===

def _draw_dock_icon_4k(canvas_4k, cx, cy, kind, active=False):
    """Draws vector icons natively at 2x 4K scale (3840x2160) so 1.88x macro zoom is 100% RAZOR-SHARP!"""
    s = 2
    dr = ImageDraw.Draw(canvas_4k)
    col = COL_WHITE + (255,) if active else COL_CHROME + (245,)
    if kind == 'cursor':
        pts = [(cx - 11*s, cy - 16*s), (cx - 11*s, cy + 16*s), (cx - 1*s, cy + 9*s),
               (cx + 8*s, cy + 18*s), (cx + 13*s, cy + 14*s), (cx + 4*s, cy + 5*s), (cx + 14*s, cy + 5*s)]
        dr.polygon(pts, fill=col)
    elif kind == 'grid':
        for dx in (-13, 3):
            for dy in (-13, 3):
                dr.rounded_rectangle([cx + dx*s, cy + dy*s, cx + (dx+10)*s, cy + (dy+10)*s], radius=3*s, outline=col, width=2*s)
    elif kind == 'rlnc':
        dr.line([(cx - 14*s, cy - 10*s), (cx + 14*s, cy + 10*s)], fill=col, width=3*s)
        dr.line([(cx - 14*s, cy + 10*s), (cx + 14*s, cy - 10*s)], fill=col, width=3*s)
        for ox, oy in [(-14, -10), (14, 10), (-14, 10), (14, -10)]:
            dr.ellipse([cx + (ox-4)*s, cy + (oy-4)*s, cx + (ox+4)*s, cy + (oy+4)*s], fill=col)
    elif kind == 'bolt':
        pts = [(cx + 2*s, cy - 18*s), (cx - 12*s, cy + 2*s), (cx - 1*s, cy + 2*s),
               (cx - 4*s, cy + 18*s), (cx + 12*s, cy - 3*s), (cx + 1*s, cy - 3*s)]
        dr.polygon(pts, fill=col)
    elif kind == 'infinity':
        # Use razor-sharp 7K extracted Optimum ∞ emblem scaled cleanly inside 4K canvas!
        paste_centered(canvas_4k, _G['inf_hd'], cx, cy, scale=0.185)
    elif kind == 'chart':
        dr.rectangle([cx - 16*s, cy + 2*s, cx - 8*s, cy + 15*s], fill=col)
        dr.rectangle([cx - 4*s, cy - 7*s, cx + 4*s, cy + 15*s], fill=col)
        dr.rectangle([cx + 8*s, cy - 16*s, cx + 16*s, cy + 15*s], fill=col)
    elif kind == 'nodes':
        dr.ellipse([cx - 16*s, cy - 16*s, cx + 16*s, cy + 16*s], outline=col, width=3*s)
        dr.ellipse([cx - 5*s, cy - 5*s, cx + 5*s, cy + 5*s], fill=col)


def _render_dock_4k_layer(tl, exp_u, clicked, include_lower_row=True, include_pointer=True):
    """Renders the entire Phonk Smoked-Glass Dock + 4K icons natively on a 3840x2160 RGBA canvas!"""
    W4, H4 = W * 2, H * 2
    ui4 = Image.new('RGBA', (W4, H4), (0, 0, 0, 0))
    cx, dock_y = W4 * 0.5, 495.0 * 2.0
    dock_w = lerp(176, 880, exp_u) * 2.0
    dock_h = lerp(172, 120, exp_u) * 2.0

    # Smoked Translucent Glass Hardware Dock body + specular sheen + crimson-cyan Fresnel rim!
    dr = ImageDraw.Draw(ui4)
    x0, y0, x1, y1 = cx - dock_w * 0.5, dock_y - dock_h * 0.5, cx + dock_w * 0.5, dock_y + dock_h * 0.5
    rad = int(lerp(40, 34, exp_u) * 2)
    # Soft outer neon glass glow
    gl = Image.new('RGBA', (W4, H4), (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle([x0 - 12, y0 - 12, x1 + 12, y1 + 12], radius=rad + 10, fill=COL_VIOLET + (72,))
    ui4.alpha_composite(gl.filter(ImageFilter.GaussianBlur(radius=32)))

    dr = ImageDraw.Draw(ui4)
    dr.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=(24, 16, 40, 224), outline=COL_CYAN_ICE + (205,), width=4)
    dr.rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=rad - 3, outline=COL_CRIMSON + (155,), width=3)
    # Top crystal glass specular gloss bar
    dr.rounded_rectangle([x0 + 26, y0 + 10, x1 - 26, y0 + 54], radius=22, fill=(255, 255, 255, 36))

    if exp_u < 0.25:
        paste_centered(ui4, _G['inf_hd'], cx, dock_y, scale=0.40 * (1.0 - exp_u * 2.5))
    else:
        icons = ['cursor', 'grid', 'rlnc', 'bolt', 'infinity', 'chart', 'nodes']
        spacing = 110 * 2
        start_x = cx - spacing * 3
        for idx, kind in enumerate(icons):
            ix = start_x + idx * spacing
            is_active = (kind == 'infinity') and (tl >= 1.48)
            if is_active:
                # Expanding impact shockwave ring when pointer clicks at tl = 1.72s!
                if tl >= 1.72:
                    ru = clamp01((tl - 1.72) / 0.55)
                    rr = (54 + 145 * ease_out_expo(ru)) * 2
                    ra = int(235 * (1.0 - ru))
                    dr.ellipse([ix - rr, dock_y - rr, ix + rr, dock_y + rr], outline=COL_CRIMSON + (ra,), width=8)
                    dr.ellipse([ix - rr*0.72, dock_y - rr*0.72, ix + rr*0.72, dock_y + rr*0.72], outline=COL_CYAN_ICE + (ra,), width=4)
                gb = Image.new('RGBA', (W4, H4), (0, 0, 0, 0))
                ImageDraw.Draw(gb).rounded_rectangle([ix - 96, dock_y - 96, ix + 96, dock_y + 96], radius=44,
                                                     fill=COL_CRIMSON + (175 if clicked else 105,))
                ui4.alpha_composite(gb.filter(ImageFilter.GaussianBlur(radius=28)))
                dr = ImageDraw.Draw(ui4)
                bw = (44 * (0.91 if 1.72 <= tl <= 1.88 else 1.0)) * 2
                dr.rounded_rectangle([ix - bw, dock_y - bw, ix + bw, dock_y + bw], radius=40,
                                     fill=COL_CRIMSON + (255,), outline=COL_WHITE + (220,), width=4)
            elif kind == 'cursor' and tl < 1.48:
                dr.rounded_rectangle([ix - 82, dock_y - 82, ix + 82, dock_y + 82], radius=36,
                                     fill=COL_VIOLET + (245,), outline=COL_WHITE + (180,), width=3)
            _draw_dock_icon_4k(ui4, ix, dock_y, kind, active=(is_active or (kind == 'cursor' and tl < 1.48)))
            dr = ImageDraw.Draw(ui4)

        if tl >= 1.45:
            la = int(245 * clamp01((tl - 1.45) / 0.25))
            draw_text_centered(dr, start_x + 4 * spacing, dock_y + 174, "MUMP2P  •  SIGNAL",
                               ImageFont.truetype(F_MONO_B, 34), COL_CYAN_ICE + (la,))

    # Lower Smoked-Glass Live Telemetry Row (rendered natively in 4K!)
    row_a = clamp01((tl - 0.45) / 0.35) * (1.0 - clamp01((tl - 1.25) / 0.40)) if include_lower_row else 0.0
    if row_a > 0.02:
        ry = 708.0 * 2.0
        dr.rounded_rectangle([510*2, ry - 92*2, 1090*2, ry + 92*2], radius=48,
                             fill=(22, 14, 38, int(235 * row_a)), outline=COL_VIOLET + (int(210 * row_a),), width=4)
        paste_centered(ui4, _G['dock_chart_hd'], 702*2, ry, scale=0.98, alpha=row_a)
        dr = ImageDraw.Draw(ui4)
        dr.text((892*2, ry - 64*2), "p95 SPREAD", font=ImageFont.truetype(F_MONO_B, 36), fill=COL_CYAN_ICE + (int(225 * row_a),))
        dr.text((892*2, ry - 36*2), "182.2ms", font=ImageFont.truetype(F_BOLD, 78), fill=COL_CRIMSON + (int(255 * row_a),))
        dr.text((892*2, ry + 16*2), "vs 391.9ms", font=ImageFont.truetype(F_MONO, 38), fill=COL_CHROME + (int(210 * row_a),))
        dr.text((892*2, ry + 44*2), "2.2x TIGHTER", font=ImageFont.truetype(F_MONO_B, 38), fill=COL_CYAN_ICE + (int(255 * row_a),))

        paste_centered(ui4, _G['badge_muriel_hd'], 1152*2, ry - 34*2, scale=1.35, alpha=row_a)
        for pi in range(4):
            paste_centered(ui4, _G['partner_chips'][pi], (1126 + pi * 46)*2, ry + 48*2, scale=1.22, alpha=row_a)

        dr.rounded_rectangle([1218*2, ry - 66*2, 1412*2, ry + 4*2], radius=36,
                             fill=COL_CRIMSON + (int(255 * row_a),), outline=COL_WHITE + (int(195 * row_a),), width=4)
        draw_text_centered(dr, 1315*2, ry - 31*2, "Deploy", ImageFont.truetype(F_BOLD, 56), COL_WHITE + (int(255 * row_a),))

    if include_pointer and tl >= 0.65:
        pu = ease_in_out_cubic(clamp01((tl - 0.65) / 0.92))
        target_x = (W4 * 0.5 - 110 * 2 * 3) + 4 * (110 * 2) + 20
        px = lerp(435 * 2, target_x, pu)
        py = lerp(575 * 2, dock_y + 32, pu)
        draw_precision_pointer_hd(ui4, px, py, scale=2.45, pressed=(1.72 <= tl <= 1.92))

    return ui4


def render_shot_7(t):
    tl = t - 9.500
    kp = beat_kick_pulse(t)
    arr = add_phonk_particles_and_speedlines(_G['bg_void'], t, count=30, speedlines=True, dark_mode=True)
    if 1.72 <= tl <= 2.10:
        arr = add_phonk_anamorphic_flare(arr, 1080, 620, 260 * math.exp(-(tl - 1.72) * 5.0), COL_CRIMSON, intensity=0.85)

    # Background high-res chrome orb visible behind translucent smoked-glass dock
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')
    paste_centered(canvas, _G['orb_violet'], 1560, 290 + math.sin(tl * 1.6) * 18, scale=0.68, alpha=0.45)

    exp_u = ease_out_expo(clamp01((tl - 0.25) / 0.60))
    z_u   = ease_in_out_cubic(clamp01((tl - 1.02) / 0.88))
    clicked = tl >= 1.72

    ui4 = _render_dock_4k_layer(tl, exp_u, clicked, include_lower_row=True, include_pointer=True)
    # 4K -> 1080p pinhole 2.5D macro warp (100% RAZOR-SHARP 1:1 native pixels even at 1.88x zoom!)
    ui_3d = warp_25d_rgba(ui4, rx_deg=lerp(0.0, 6.0, z_u), ry_deg=lerp(0.0, -14.0, z_u), rz_deg=lerp(0.0, 5.2, z_u),
                          zoom=lerp(1.00, 1.88, z_u), tx=lerp(0.0, -175.0, z_u), ty=lerp(0.0, 145.0, z_u), src_scale=0.5)
    canvas.alpha_composite(ui_3d)

    if tl >= 2.02:
        mu = ease_out_cubic(clamp01((tl - 2.02) / 0.50))
        draw_multiplayer_cursor_glass(canvas, lerp(520, 650, mu), lerp(240, 360, mu),
                                      "@get_optimum", pill_col=COL_CRIMSON, scale=0.98, glow_col=COL_CRIMSON)

    # 100% LOCKED ZERO-SHAKE 4K dock glide -> MASSIVE single-hit impact slam right on 11.22s click (tl=1.72s)!
    sh, rgb_s, zm, ht = multi_impact(t, [
        ( 9.500, 0.15,  3.5,  2.5, 0.012),
        (11.220, 0.30, 12.0, 10.0, 0.036),
    ])
    return apply_phonk_post_fx(np.array(canvas.convert('RGB')), t, shake_amp=sh, rgb_split_px=rgb_s, pulse_zoom=zm, hit_t=ht)


# === SHOT 8 (12.067 - 16.433s): NEON PLASMA-GLASS CURSIVE HANDWRITING -> PRISM LIQUID IRIS ===

def render_shot_8(t):
    tl = t - 12.067
    kp = beat_kick_pulse(t)
    arr = add_phonk_particles_and_speedlines(_G['bg_void'], t, count=36, speedlines=True, dark_mode=True)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

    # Seamless orb continuity from Shot 7 (top-right violet orb drifts/fades out while Shot 8 orbs fade in!)
    if tl < 0.42:
        ex_orb = ease_in_cubic(tl / 0.42)
        paste_centered(canvas, _G['orb_violet'], 1560 + ex_orb * 90, 290 + math.sin((tl + 2.567) * 1.6) * 18 - ex_orb * 60,
                       scale=0.68, alpha=0.45 * (1.0 - ex_orb))
    orb_in = ease_out_cubic(clamp01(tl / 0.48))
    paste_centered(canvas, _G['blob_asset'], 235, 255 + math.sin(tl * 1.4) * 16, scale=0.44, angle_deg=tl * 7.0, alpha=0.45 * orb_in)
    paste_centered(canvas, _G['orb_crimson'], 1690, 815 + math.cos(tl * 1.3) * 16, scale=0.62, alpha=0.52 * orb_in)

    # Seamless 4K tilted glass dock exit downward (0.00 - 0.36s)
    if tl < 0.36:
        ex = ease_in_cubic(tl / 0.36)
        ui4_ex = _render_dock_4k_layer(2.50, 1.0, True, include_lower_row=False, include_pointer=True)
        ui_ex_3d = warp_25d_rgba(ui4_ex, rx_deg=6.0, ry_deg=-14.0, rz_deg=5.2, zoom=1.88,
                                 tx=-175.0, ty=145.0 + ex * 610.0, src_scale=0.5)
        canvas.alpha_composite(ui_ex_3d)

    # Continuous monoline neon-plasma cursive 'Optimum' + underline
    strokes, slens = _G['cursive_strokes'], _G['cursive_lens']
    s_windows = [(0.18, 0.72), (0.75, 2.55), (2.58, 2.76), (2.79, 2.90), (2.94, 3.55)]
    stroke_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    # Glide @get_optimum cursor seamlessly from Shot 7 endpoint (650, 360) directly into stroke 'O' start!
    if tl < 0.18:
        gu = ease_in_out_cubic(clamp01(tl / 0.18))
        tip_pos = (lerp(650.0, float(strokes[0][0][0]), gu), lerp(360.0, float(strokes[0][0][1]), gu))
        active_writing = False
    else:
        tip_pos = None
        active_writing = False
    for si, (t0, t1) in enumerate(s_windows):
        if tl < t0:
            continue
        prog = clamp01((tl - t0) / max(0.01, t1 - t0))
        st, cum = strokes[si], slens[si]
        tot = cum[-1]
        target_d = prog * tot
        idx = int(np.searchsorted(cum, target_d))
        pts_draw = st[:max(2, min(len(st), idx + 1))].copy()
        if 0 < idx < len(st) and prog < 1.0:
            frac = clamp01((target_d - cum[idx - 1]) / max(1e-5, cum[idx] - cum[idx - 1]))
            pts_draw[-1] = st[idx - 1] * (1.0 - frac) + st[idx] * frac
        tip_pos = (float(pts_draw[-1][0]), float(pts_draw[-1][1]))
        if prog < 1.0:
            active_writing = True
        pts_i = np.round(pts_draw).astype(np.int32).reshape(-1, 1, 2)
        if si == 3:
            cv2.circle(stroke_rgba, (int(round(st[0][0])), int(round(st[0][1]))), 6, COL_WHITE + (255,), -1, cv2.LINE_AA)
        else:
            cv2.polylines(stroke_rgba, [pts_i], False, COL_WHITE + (255,), 6 if si < 4 else 4, cv2.LINE_AA)

    # Dual Crimson + Ultraviolet neon plasma halo around cursive strokes!
    glow_a = cv2.GaussianBlur(stroke_rgba[:, :, 3], (0, 0), 14.0)
    glow_b = cv2.GaussianBlur(stroke_rgba[:, :, 3], (0, 0), 6.0)
    gl_l = np.zeros((H, W, 4), dtype=np.uint8)
    gl_l[:, :, 0] = np.clip(COL_CRIMSON[0] * 0.7 + COL_VIOLET[0] * 0.3, 0, 255)
    gl_l[:, :, 1] = np.clip(COL_CRIMSON[1] * 0.7 + COL_VIOLET[1] * 0.3, 0, 255)
    gl_l[:, :, 2] = np.clip(COL_CRIMSON[2] * 0.7 + COL_VIOLET[2] * 0.3, 0, 255)
    gl_l[:, :, 3] = np.clip(glow_a.astype(np.float32) * (0.62 + 0.22 * kp) + glow_b.astype(np.float32) * 0.45, 0, 255).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(gl_l, 'RGBA'))
    canvas.alpha_composite(Image.fromarray(stroke_rgba, 'RGBA'))

    if tl >= 2.75:
        sa = int(240 * clamp01((tl - 2.75) / 0.50))
        dr = ImageDraw.Draw(canvas)
        draw_text_centered(dr, W * 0.5, 720, "DATA MOVEMENT SETS THE CEILING.  OPTIMUM RAISES IT.",
                           ImageFont.truetype(F_MONO_B, 25), COL_WHITE + (sa,))
        draw_text_centered(dr, W * 0.5, 762, "2–4X FASTER  •  93% BLOCKS FIRST  •  $7.7B+ ETH BOOSTED  •  MIT RLNC",
                           ImageFont.truetype(F_MONO_B, 20), COL_CYAN_ICE + (int(sa * 0.92),))

    if tip_pos is not None:
        cx_p, cy_p = tip_pos
        if not active_writing and tl > 3.55:
            cx_p += math.sin((tl - 3.55) * 4.5) * 5.0
        draw_multiplayer_cursor_glass(canvas, cx_p, cy_p, "@get_optimum", pill_col=COL_CRIMSON, scale=1.06,
                                      glow_col=(COL_CYAN_ICE if active_writing else COL_CRIMSON))

    arr = np.array(canvas.convert('RGB'))

    # Glowing Liquid-Glass 'Deploy Signal' Pill -> Prismatic Organic Iris Explosion!
    if tl >= 3.58:
        pu = ease_out_back(clamp01((tl - 3.58) / 0.34), s=1.35)
        bw, bh = 270 * pu, 76 * pu
        arr = draw_true_liquid_glass_panel(
            arr, W * 0.5 - bw*0.5, H * 0.5 - bh*0.5, W * 0.5 + bw*0.5, H * 0.5 + bh*0.5,
            radius=int(38 * pu), blur_sigma=14.0, tint_rgb=COL_CRIMSON, tint_alpha=0.78, refract_px=10.0,
            rim_a=COL_WHITE, rim_b=COL_CYAN_ICE, sheen_phase=0.4, glow_col=COL_CRIMSON, glow_str=0.85, dark_mode=True
        )
        if pu > 0.45:
            c2 = Image.fromarray(arr, 'RGB').convert('RGBA')
            draw_text_centered(ImageDraw.Draw(c2), W * 0.5, H * 0.5, "Deploy Signal",
                               ImageFont.truetype(F_BOLD, max(12, int(29 * pu))), COL_WHITE + (255,))
            arr = np.array(c2.convert('RGB'))

    if tl >= 3.92:
        iu = ease_in_cubic(clamp01((tl - 3.92) / 0.446))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dx, dy = xx - W * 0.5, yy - H * 0.5
        ang, dist = np.arctan2(dy, dx), np.sqrt(dx * dx + dy * dy)
        wobble = 1.0 + 0.045 * np.sin(ang * 5.0 + tl * 7.0) + 0.03 * np.cos(ang * 3.0 - tl * 5.0)
        rad = (120.0 + 1360.0 * iu) * wobble
        mask = np.clip((rad - dist) / 68.0, 0.0, 1.0)[:, :, None]
        # Glowing Neon Crimson-Violet prismatic shockwave rim right on the iris edge!
        edge_ring = np.exp(-(((dist - rad) / 28.0) ** 2))[:, :, None]
        arr_f = arr.astype(np.float32) * (1.0 - mask) + _G['bg_frost'].astype(np.float32) * mask
        arr_f += edge_ring * np.array(COL_CRIMSON, dtype=np.float32) * 0.85
        return np.clip(arr_f, 0, 255).astype(np.uint8)

    # 100% ZERO-SHAKE silky neon handwriting (glow breathes on downbeats without shaking camera!)
    return arr


# === SHOT 9 (16.433 - 17.200s): 3D WAVE-WARPING PRISMATIC LIQUID-GLASS RIBBON CTA ===

def render_shot_9(t):
    tl = t - 16.433
    kp = beat_kick_pulse(t)
    arr = add_phonk_particles_and_speedlines(_G['bg_frost'], t, count=22, speedlines=False, dark_mode=False)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

    # Floating chrome orbs in corners
    paste_centered(canvas, _G['orb_crimson'], 260, 260, scale=0.62, alpha=0.38)
    paste_centered(canvas, _G['orb_violet'], 1660, 810, scale=0.66, alpha=0.38)

    pw, ph = 940, 192
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    nx, ny = xx / pw, yy / ph
    w1 = np.exp(-(((nx - (0.24 + 0.07 * math.sin(tl * 7.0))) / 0.25) ** 2 + ((ny - 0.55) / 0.55) ** 2))
    w2 = np.exp(-(((nx - (0.76 - 0.07 * math.cos(tl * 6.0))) / 0.25) ** 2 + ((ny - 0.45) / 0.55) ** 2))
    w3 = np.exp(-(((nx - 0.50) / 0.28) ** 2 + ((ny - 0.24) / 0.48) ** 2))
    flat_u = ease_out_cubic(clamp01(tl / 0.45))
    sat = lerp(1.0, 0.48, flat_u)

    col = np.zeros((ph, pw, 3), dtype=np.float32)
    col[:, :] = np.array(COL_WHITE, dtype=np.float32)
    col += w1[:, :, None] * (np.array(COL_CRIMSON, dtype=np.float32) - col) * (0.76 * sat)
    col += w2[:, :, None] * (np.array(COL_VIOLET, dtype=np.float32) - col) * (0.72 * sat)
    col += w3[:, :, None] * (np.array(COL_CYAN_ICE, dtype=np.float32) - col) * (0.68 * sat)
    # Specular liquid-glass gloss across top of ribbon
    col += np.exp(-((ny / 0.16) ** 2))[:, :, None] * 95.0
    col = np.clip(col, 0, 255).astype(np.uint8)

    pmask = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(pmask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=96, fill=255)
    pill_rgb = Image.fromarray(col, 'RGB').convert('RGBA')
    pill_rgb.putalpha(pmask)
    pdr = ImageDraw.Draw(pill_rgb)
    pdr.rounded_rectangle([3, 3, pw - 4, ph - 4], radius=96, outline=COL_WHITE + (235,), width=5)
    draw_text_centered(pdr, pw * 0.5, ph * 0.5, "Start on getoptimum.xyz", ImageFont.truetype(F_BOLD, 64), COL_INK + (255,))

    wave_amp = 46.0 * ((1.0 - flat_u) ** 1.35)
    pad_y = 75
    padded = np.zeros((ph + pad_y * 2, pw, 4), dtype=np.uint8)
    padded[pad_y:pad_y + ph, :] = np.array(pill_rgb)
    if wave_amp > 0.35:
        map_y, map_x = np.mgrid[0:padded.shape[0], 0:pw].astype(np.float32)
        wave_dy = wave_amp * np.sin((map_x / pw) * 2.5 * math.pi + tl * 9.5)
        warped = cv2.remap(padded, map_x, map_y - wave_dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    else:
        warped = padded

    # Glowing chromatic under-shadow + click shockwave ripple at tl=0.45s!
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([W * 0.5 - 410, H * 0.5 + 88, W * 0.5 + 410, H * 0.5 + 154], fill=COL_VIOLET + (70,))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=28)))

    click_sc = 0.95 if (0.45 <= tl <= 0.58) else 1.0
    paste_centered(canvas, Image.fromarray(warped, 'RGBA'), W * 0.5, H * 0.5, scale=click_sc)
    if tl >= 0.45:
        ru = clamp01((tl - 0.45) / 0.25)
        rr = 30 + 185 * ease_out_expo(ru)
        ImageDraw.Draw(canvas).ellipse([1215 - rr, 560 - rr, 1215 + rr, 560 + rr], outline=COL_CRIMSON + (int(220 * (1 - ru)),), width=4)

    cu = ease_out_cubic(clamp01(tl / 0.44))
    draw_precision_pointer_hd(canvas, lerp(1390, 1215, cu), lerp(690, 560, cu), scale=1.22, pressed=(0.45 <= tl <= 0.58))
    rgb = np.array(canvas.convert('RGB'))

    if tl > 0.64:
        su = ease_in_cubic((tl - 0.64) / 0.127)
        rgb = (rgb.astype(np.float32) * (1.0 - su) + np.array(COL_BLACK, dtype=np.float32) * su).astype(np.uint8)
    # Crisp post-tape-stop iris land (16.433s) & tactile CTA click pop (16.88s) — rock-steady between hits!
    sh, rgb_s, zm, ht = multi_impact(t, [
        (16.433, 0.16, 4.5, 3.5, 0.016),
        (16.880, 0.13, 3.2, 2.0, 0.012),
    ])
    return apply_phonk_post_fx(rgb, t, shake_amp=sh, rgb_split_px=rgb_s, pulse_zoom=zm, hit_t=ht)


# === SHOT 10 (17.200 - 19.000s): PHONK OBSIDIAN LIQUID-GLASS LOCKUP FINALE ===

def render_shot_10(t):
    tl = t - 17.200
    dur = 19.000 - 17.200
    kp = beat_kick_pulse(t)
    out_u = ease_in_cubic(clamp01((tl - 1.50) / 0.30))
    g_al  = 1.0 - out_u
    g_sc  = (1.0 + 0.045 * (tl / dur)) * (1.0 - 0.12 * out_u)

    arr = add_phonk_particles_and_speedlines(_G['bg_void'], t, count=36, speedlines=True, dark_mode=True)
    # Explosive Crimson + Violet Phonk anamorphic flare at finale drop (tl = 0.0 -> 0.5s)
    arr = add_phonk_anamorphic_flare(arr, W * 0.5, H * 0.48, 320.0, COL_CRIMSON, intensity=(0.85 * math.exp(-tl * 4.5) + 0.18) * g_al)
    arr = add_phonk_anamorphic_flare(arr, W * 0.5, H * 0.48, 260.0, COL_VIOLET,  intensity=(0.65 * math.exp(-tl * 3.5) + 0.16) * g_al)

    # Crisp High-Res Liquid-Chrome Orbs drifting smoothly in studio obsidian depth
    bg_pil = Image.fromarray(arr, 'RGB').convert('RGBA')
    paste_centered(bg_pil, _G['orb_crimson'], 215 + tl * 34, 245 - tl * 24, scale=0.72, alpha=0.45 * g_al)
    paste_centered(bg_pil, _G['orb_violet'], 1705 - tl * 34, 825 - tl * 22, scale=0.68, alpha=0.45 * g_al)
    paste_centered(bg_pil, _G['blob_asset'], 1680 - tl * 18, 250 + tl * 15, scale=0.38, angle_deg=tl * 9.0, alpha=0.34 * g_al)
    arr = np.array(bg_pil.convert('RGB'))

    # True Optical Frosted Liquid-Glass Hero Showcase Plaque framing official ∞ptimum + 3D Mascot!
    in_u    = ease_out_back(clamp01(tl / 0.40), s=1.35)
    split_u = ease_in_out_cubic(clamp01((tl - 0.50) / 0.38))
    pw_card = lerp(680, 1140, split_u) * in_u * g_sc
    ph_card = 330 * in_u * g_sc
    if pw_card > 40 and g_al > 0.05:
        arr = draw_true_liquid_glass_panel(
            arr, W * 0.5 - pw_card * 0.5, 495 - ph_card * 0.5, W * 0.5 + pw_card * 0.5, 495 + ph_card * 0.5,
            radius=48, blur_sigma=22.0, tint_rgb=(16, 10, 28), tint_alpha=0.52, refract_px=16.0,
            rim_a=COL_CRIMSON, rim_b=COL_CYAN_ICE, sheen_phase=((tl * 0.55) % 1.2),
            glow_col=COL_CRIMSON, glow_str=0.48 * g_al, dark_mode=True
        )

    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')
    logo_cx = lerp(W * 0.5, W * 0.5 - 235.0, split_u)
    logo_cy = 495.0

    # Razor-sharp 7K official wordmark ('∞ptimum')
    paste_centered(canvas, _G['wordmark_hd'], logo_cx, logo_cy, scale=0.78 * in_u * g_sc, alpha=g_al)

    # Neon Crimson vertical glass divider
    if split_u > 0.15:
        div_a = int(215 * clamp01((split_u - 0.15) / 0.65) * g_al)
        ImageDraw.Draw(canvas).line([(W * 0.5 + 115, logo_cy - 84), (W * 0.5 + 115, logo_cy + 84)], fill=COL_CRIMSON + (div_a,), width=4)

    # Crisp 3D Optimum Mascot Bust popping in on the right with cheeky elastic bounce
    if tl >= 0.52:
        mu = ease_out_back(clamp01((tl - 0.52) / 0.40), s=1.55)
        nod_deg = 7.5 * math.sin(max(0.0, tl - 0.82) * 7.5) * math.exp(-max(0.0, tl - 0.82) * 3.5)
        paste_centered(canvas, _G['mascot_bust'], W * 0.5 + 315.0, logo_cy - 4.0,
                       scale=0.80 * mu * g_sc, angle_deg=nod_deg, alpha=min(1.0, mu) * g_al)

    if tl >= 0.70:
        fa = int(240 * clamp01((tl - 0.70) / 0.32) * g_al)
        dr = ImageDraw.Draw(canvas)
        draw_text_centered(dr, W * 0.5, 742, "GETOPTIMUM.XYZ   •   @GET_OPTIMUM   •   HUB.GETOPTIMUM.XYZ",
                           ImageFont.truetype(F_MONO_B, 26), COL_WHITE + (fa,))
        draw_text_centered(dr, W * 0.5, 786, "UNIVERSAL DATA ACCELERATION  •  MIT RLNC  •  $7.7B+ ETH BOOSTED",
                           ImageFont.truetype(F_MONO_B, 21), COL_CYAN_ICE + (int(fa * 0.92),))

    rgb = np.array(canvas.convert('RGB'))
    # Smooth final fade to pure obsidian black
    if out_u > 0.001:
        rgb = (rgb.astype(np.float32) * (1.0 - out_u) + np.array(COL_BLACK, dtype=np.float32) * out_u).astype(np.uint8)
    # MASSIVE final 808 drop impact right at 17.200s -> 100% LOCKED DEAD-STILL LUXURY HOLD (17.50-19.00s)!
    sh, rgb_s, zm, ht = multi_impact(t, [(17.200, 0.30, 11.0, 9.5, 0.036)])
    return apply_phonk_post_fx(rgb, t, shake_amp=sh, rgb_split_px=rgb_s, pulse_zoom=zm, hit_t=ht)


def render_frame(fi):
    t = fi / float(FPS)
    if t < 3.433:
        return render_shot_1_2_3(t)
    elif t < 5.633:
        return render_shot_4(t)
    elif t < 8.500:
        return render_shot_5(t)
    elif t < 9.500:
        return render_shot_6(t)
    elif t < 12.067:
        return render_shot_7(t)
    elif t < 16.433:
        return render_shot_8(t)
    elif t < 17.200:
        return render_shot_9(t)
    else:
        return render_shot_10(t)


def _worker_init():
    _init_assets()


def _worker_render(fi):
    return fi, render_frame(fi).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview-only', action='store_true')
    ap.add_argument('--workers', type=int, default=4)
    args = ap.parse_args()

    if args.preview_only:
        _init_assets()
        tests = [
            ('P01_WordmarkDrop',     0.66),
            ('P02_WordmarkGlass',    1.40),
            ('P03_HDCardsBurst',     2.62),
            ('P04_GlassWheel',       4.35),
            ('P05_GlassPillMorph',   5.50),
            ('P06_OpticalLens',      6.85),
            ('P07_PrismSlabs2K',     8.96),
            ('P08_GlassDock4K',     10.25),
            ('P09_MacroClick4K',    11.45),
            ('P10_NeonCursive',     15.55),
            ('P11_PrismRibbonCTA',  16.82),
            ('P12_PhonkGlassEnd',   18.25),
        ]
        thumbs = []
        for name, ts in tests:
            fi = min(N_FRAMES - 1, int(round(ts * FPS)))
            rgb = render_frame(fi)
            out_p = os.path.join(PREV_DIR, f'{name}.png')
            cv2.imwrite(out_p, cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
            th = cv2.resize(rgb, (640, 360), interpolation=cv2.INTER_AREA)
            cv2.rectangle(th, (0, 0), (310, 28), (12, 8, 20), -1)
            cv2.putText(th, f'{name} ({ts:.2f}s)', (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (250, 248, 255), 1, cv2.LINE_AA)
            thumbs.append(th)

        cols, rows = 4, 3
        sheet = np.zeros((rows * 360, cols * 640, 3), dtype=np.uint8)
        for i, th in enumerate(thumbs):
            r, c = divmod(i, cols)
            sheet[r * 360:(r + 1) * 360, c * 640:(c + 1) * 640] = th
        sheet_p = os.path.join(PREV_DIR, 'CHECKPOINT2_PHONK_GLASS_12PREVIEWS.jpg')
        cv2.imwrite(sheet_p, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])
        print(f"Saved {sheet_p}")
        return

    print(f"Rendering Optimum V2 PhonkGlass {N_FRAMES} frames ({DUR:.3f}s @ {FPS}fps, {W}x{H}) with {args.workers} CPU-Safe workers...")
    t0 = time.time()
    ff_cmd = [
        'ffmpeg', '-y', '-threads', '4',
        '-f', 'rawvideo', '-vcodec', 'rawvideo',
        '-s', f'{W}x{H}', '-pix_fmt', 'rgb24', '-r', str(FPS),
        '-i', '-',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '14',
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
        VIDEO_ONLY,
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    batch = 96
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_worker_init) as ex:
        for b0 in range(0, N_FRAMES, batch):
            b1 = min(N_FRAMES, b0 + batch)
            results = list(ex.map(_worker_render, range(b0, b1)))
            results.sort(key=lambda x: x[0])
            for _, raw in results:
                proc.stdin.write(raw)
            el = time.time() - t0
            print(f"  Rendered {b1:4d}/{N_FRAMES} frames ({b1/FPS:5.2f}s) | {b1/max(0.1,el):.1f} fps | elapsed {el:.1f}s", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with code {rc}")
    print(f"DONE! Full HD 60fps PhonkGlass VideoOnly -> {VIDEO_ONLY} in {time.time()-t0:.1f}s")


if __name__ == '__main__':
    main()
