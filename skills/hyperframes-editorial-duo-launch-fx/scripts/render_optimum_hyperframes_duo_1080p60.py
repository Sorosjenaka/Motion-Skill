import os
import sys
import json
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
DUR = 41.320
N_FRAMES = int(round(DUR * FPS))  # 2479 frames @ 60fps

SCR = r'C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f\scratch\optimum_hyperframes_duo'
CUT_DIR = os.path.join(SCR, 'cutouts_v2')
BG_DIR = os.path.join(SCR, 'backdrops')
PREV_DIR = os.path.join(SCR, 'previews_hf')
VIDEO_ONLY = os.path.join(SCR, 'Optimum_HyperFrames_Duo_1080p60_VideoOnly.mp4')

RONIN_AST = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\User_Ronin_Chibi'
OPT_DARK  = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps'
OPT_WEB   = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Official_Web'
os.makedirs(PREV_DIR, exist_ok=True)

# === A1 FAITHFUL HYPERFRAMES EDITORIAL PALETTE ===
C_CREAM       = (236, 232, 228)   # #ECE8E4 Cyclorama studio paper
C_CRIMSON     = (198, 28, 46)     # #C61C2E Editorial crimson red
C_VELVET_DK   = (68, 8, 14)       # #44080E Deep crimson velvet
C_MUSTARD     = (214, 178, 44)    # #D6B22C Graphic mustard yellow
C_MINT        = (64, 228, 154)    # #40E49A HyperFrames electric mint green
C_MINT_GLOW   = (92, 246, 174)    # #5CF6AE Glowing mint highlight
C_INK         = (16, 17, 20)      # #101114 Graphic silhouette black
C_WHITE       = (248, 249, 250)   # #F8F9FA Editorial crisp white
C_PAPER       = (232, 206, 162)   # #E8CEA2 Vintage sunlit calendar paper
C_PAPER_GOLD  = (216, 160, 52)    # #D8A034 Warm amber deadline text
C_CYAN_MOOD   = (34, 92, 108)     # #225C6C Moody apartment teal

F_IMPACT   = r'C:\Windows\Fonts\impact.ttf'
F_COND_B   = r'C:\Windows\Fonts\ARIALNB.TTF'
F_BOLD     = r'C:\Windows\Fonts\segoeuib.ttf'
F_BOLD_I   = r'C:\Windows\Fonts\segoeuiz.ttf'
F_SEMI     = r'C:\Windows\Fonts\seguisb.ttf' if os.path.exists(r'C:\Windows\Fonts\seguisb.ttf') else r'C:\Windows\Fonts\segoeuib.ttf'
F_REG      = r'C:\Windows\Fonts\segoeui.ttf'
F_MONO_B   = r'C:\Windows\Fonts\consolab.ttf'
F_MONO     = r'C:\Windows\Fonts\consola.ttf'
F_SERIF_B  = r'C:\Windows\Fonts\georgiab.ttf'

_G = {}


def clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else float(x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out_cubic(x):
    x = clamp01(x)
    return 1.0 - (1.0 - x) ** 3


def ease_in_cubic(x):
    x = clamp01(x)
    return x ** 3


def ease_in_out_cubic(x):
    x = clamp01(x)
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_out_back(x, s=1.45):
    x = clamp01(x)
    t = x - 1.0
    return 1.0 + (s + 1.0) * (t ** 3) + s * (t ** 2)


def ease_out_expo(x):
    x = clamp01(x)
    return 1.0 if x >= 1.0 else 1.0 - (2.0 ** (-10.0 * x))


# === PROCEDURAL HIGH-CRAFT TEXTURES & ASSET LOADER ===

def _make_cyclorama_bg():
    arr = np.zeros((H, W, 3), dtype=np.float32)
    arr[:, :] = np.array(C_CREAM, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r2 = ((xx - W * 0.5) / (W * 0.65)) ** 2 + ((yy - H * 0.5) / (H * 0.68)) ** 2
    arr *= np.clip(1.03 - r2 * 0.14, 0.86, 1.03)[:, :, None]
    rng = np.random.default_rng(101)
    arr += rng.normal(0.0, 1.3, (H, W, 1)).astype(np.float32)
    return np.clip(arr, 0, 255).astype(np.uint8)


def _make_crimson_velvet_bg():
    """Rich deep plush crimson velvet texture with soft directional spotlight (matching Shot #2!)."""
    rng = np.random.default_rng(202)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Multi-scale velvety plush grain
    n1 = cv2.resize(rng.standard_normal((135, 240)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(rng.standard_normal((360, 640)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    n3 = rng.standard_normal((H, W)).astype(np.float32)
    velvet = n1 * 0.45 + n2 * 0.35 + n3 * 0.20
    # Warm diagonal spotlight from upper-center-left fading deeply into plush dark corners
    spot = np.exp(-(((xx - W * 0.46) / 690.0) ** 2 + ((yy - H * 0.38) / 560.0) ** 2))
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :, 0] = 36.0 + spot * 88.0 + velvet * 14.0
    base[:, :, 1] = 4.0 + spot * 11.0 + velvet * 2.5
    base[:, :, 2] = 7.0 + spot * 15.0 + velvet * 3.0
    return np.clip(base, 0, 255).astype(np.uint8)


def _make_sunlit_vintage_desk():
    """Warm walnut desk with dramatic afternoon sunlit window-frame shadow across the right side (Shots #10-#11)."""
    rng = np.random.default_rng(303)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Rich warm oak/walnut grain
    grain = cv2.resize(rng.standard_normal((1080, 48)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    fine = rng.standard_normal((H, W)).astype(np.float32)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :, 0] = 112.0 + grain * 14.0 + fine * 3.0
    base[:, :, 1] = 72.0  + grain * 9.0  + fine * 2.0
    base[:, :, 2] = 42.0  + grain * 6.0  + fine * 1.5

    # Diagonal golden window-pane sunlit shafts falling across desk right side!
    rot_x = (xx - 1350.0) * 0.78 + (yy - 420.0) * 0.62
    rot_y = -(xx - 1350.0) * 0.62 + (yy - 420.0) * 0.78
    pane1 = (np.abs(rot_x + 155) < 130) & (np.abs(rot_y + 140) < 120)
    pane2 = (np.abs(rot_x - 155) < 130) & (np.abs(rot_y + 140) < 120)
    pane3 = (np.abs(rot_x + 155) < 130) & (np.abs(rot_y - 140) < 120)
    pane4 = (np.abs(rot_x - 155) < 130) & (np.abs(rot_y - 140) < 120)
    sun = cv2.GaussianBlur((pane1 | pane2 | pane3 | pane4).astype(np.float32), (0, 0), 22.0)
    # Warm directional sunlight wash
    wash = np.exp(-(((xx - 1420) / 520.0) ** 2 + ((yy - 460) / 480.0) ** 2))
    base += sun[:, :, None] * np.array([105, 72, 30], dtype=np.float32) + wash[:, :, None] * np.array([42, 26, 10], dtype=np.float32)
    # Deep moody vignette on edges
    vig = np.clip(1.0 - (((xx - W * 0.5) / (W * 0.68)) ** 2 + ((yy - H * 0.5) / (H * 0.72)) ** 2) * 0.45, 0.42, 1.0)
    return np.clip(base * vig[:, :, None], 0, 255).astype(np.uint8)


def _make_vintage_calendar_page():
    """High-res vintage parchment November 2026 calendar sheet with spiral binding & crisp printed grid!"""
    cw, ch = 1040, 1040
    rng = np.random.default_rng(404)
    yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
    n1 = cv2.resize(rng.standard_normal((64, 64)).astype(np.float32), (cw, ch), interpolation=cv2.INTER_CUBIC)
    n2 = rng.standard_normal((ch, cw)).astype(np.float32)
    parch = np.zeros((ch, cw, 3), dtype=np.float32)
    parch[:, :, 0] = 234.0 + n1 * 11.0 + n2 * 4.5
    parch[:, :, 1] = 205.0 + n1 * 10.0 + n2 * 4.0
    parch[:, :, 2] = 158.0 + n1 * 8.0  + n2 * 3.5
    # Subtle warm tea-aged border darkening
    edge_d = np.maximum(np.abs(xx / cw - 0.5), np.abs(yy / ch - 0.5)) * 2.0
    parch -= np.clip((edge_d - 0.72) / 0.28, 0, 1)[:, :, None] * np.array([32, 28, 22], dtype=np.float32)
    im = Image.fromarray(np.clip(parch, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    dr = ImageDraw.Draw(im)

    # Top metal wire spiral binding loops
    dr.rectangle([0, 0, cw, 34], fill=(42, 28, 18, 255))
    for rx in range(44, cw - 30, 34):
        dr.rounded_rectangle([rx - 5, 4, rx + 5, 46], radius=4, fill=(96, 72, 48, 255), outline=(36, 22, 14, 255), width=2)
        dr.ellipse([rx - 7, 36, rx + 7, 50], fill=(42, 26, 16, 255))

    # Crisp calendar typography
    ink = (46, 30, 18, 240)
    f_mon = ImageFont.truetype(F_IMPACT, 88)
    f_yr  = ImageFont.truetype(F_SERIF_B, 34)
    f_dow = ImageFont.truetype(F_COND_B, 28)
    f_num = ImageFont.truetype(F_IMPACT, 54)
    tb = dr.textbbox((0, 0), "NOVEMBER", font=f_mon)
    dr.text(((cw - (tb[2] - tb[0])) // 2, 66), "NOVEMBER", font=f_mon, fill=ink)
    tb2 = dr.textbbox((0, 0), "2026  •  SLOT #50,256", font=f_yr)
    dr.text(((cw - (tb2[2] - tb2[0])) // 2, 164), "2026  •  SLOT #50,256", font=f_yr, fill=(84, 56, 34, 220))

    gx0, gy0, gw, gh = 48, 226, cw - 96, 760
    col_w = gw / 7.0
    row_h = (gh - 42) / 5.0
    dows = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
    for ci, d in enumerate(dows):
        cx = gx0 + (ci + 0.5) * col_w
        tb_d = dr.textbbox((0, 0), d, font=f_dow)
        dr.text((cx - (tb_d[2] - tb_d[0]) * 0.5, gy0 + 4), d, font=f_dow, fill=ink)

    gy1 = gy0 + 42
    dr.rectangle([gx0, gy1, gx0 + gw, gy1 + 5 * row_h], outline=ink, width=4)
    for ci in range(1, 7):
        x = int(gx0 + ci * col_w)
        dr.line([(x, gy1), (x, gy1 + 5 * row_h)], fill=ink, width=3)
    for ri in range(1, 5):
        y = int(gy1 + ri * row_h)
        dr.line([(gx0, y), (gx0 + gw, y)], fill=ink, width=3)

    # Fill dates 1..30 (Nov 2026 starts on Sunday -> 17 is Row 2, Col 2, centered cleanly in cell!)
    cell_17_center = (0, 0)
    for day in range(1, 31):
        r, c = divmod(day - 1, 7)
        cell_cx = gx0 + (c + 0.5) * col_w
        cell_cy = gy1 + (r + 0.5) * row_h
        d_str = str(day)
        tb_n = dr.textbbox((0, 0), d_str, font=f_num)
        tx = cell_cx - (tb_n[2] - tb_n[0]) * 0.5 - tb_n[0]
        ty = cell_cy - (tb_n[3] - tb_n[1]) * 0.5 - tb_n[1]
        dr.text((tx, ty), d_str, font=f_num, fill=ink)
        if day == 17:
            cell_17_center = (cell_cx, cell_cy)

    return im, cell_17_center


def _make_backlit_window_bg():
    """Bright airy modern glass window with soft sunlit green trees outside (matching Bin Liu Shots #19-#20!)."""
    rng = np.random.default_rng(505)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Soft backlit overcast sky + lush out-of-focus sunlit green tree canopy outside glass
    arr = np.zeros((H, W, 3), dtype=np.float32)
    arr[:, :] = np.array([218.0, 224.0, 228.0], dtype=np.float32)
    fol = np.zeros((H, W), dtype=np.float32)
    for gw, gh, amp in [(8, 5, 0.55), (18, 12, 0.35), (40, 26, 0.25)]:
        fol += cv2.resize(rng.random((gh, gw)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * amp
    fol = (fol - fol.min()) / (fol.max() - fol.min() + 1e-6)
    tree_mask = np.clip((yy / H - 0.12) * 1.45, 0, 1) * np.clip((fol - 0.32) * 2.6, 0, 1)
    tree_col = np.array([76.0, 96.0, 62.0], dtype=np.float32) + fol[:, :, None] * np.array([32.0, 44.0, 22.0], dtype=np.float32)
    arr = arr * (1.0 - tree_mask[:, :, None] * 0.78) + tree_col * (tree_mask[:, :, None] * 0.78)
    arr = cv2.GaussianBlur(arr, (0, 0), 14.0)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB')
    dr = ImageDraw.Draw(im)
    # Crisp dark charcoal architectural window mullions (exact Bin Liu Shot #19-#20 geometry!)
    dr.rectangle([0, 0, 32, H], fill=(24, 26, 28))
    dr.rectangle([W - 32, 0, W, H], fill=(24, 26, 28))
    dr.rectangle([912, 0, 958, H], fill=(22, 24, 26))
    dr.rectangle([0, 895, W, 945], fill=(38, 42, 46))
    dr.rectangle([0, 945, W, H], fill=(115, 118, 122))
    return np.array(im)


def _make_smartphone_prop_rgba():
    """Sleek 3D-lit dark obsidian smartphone cutout for Shot #15 spinning phone throw impact!"""
    pw, ph = 300, 580
    im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Aluminum metallic outer frame + bevel
    dr.rounded_rectangle([8, 8, pw - 9, ph - 9], radius=48, fill=(28, 30, 36, 255), outline=(145, 152, 165, 255), width=5)
    # Sleek glossy off-white/silver display screen reflecting ambient room light
    dr.rounded_rectangle([22, 22, pw - 23, ph - 23], radius=38, fill=(214, 218, 224, 255))
    # Subtle diagonal specular reflection across glass screen
    arr = np.array(im, dtype=np.float32)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    sheen = np.exp(-(((xx / pw * 0.75 + yy / ph * 0.45) - 0.48) / 0.18) ** 2) * 38.0
    scr_m = (xx > 22) & (xx < pw - 23) & (yy > 22) & (yy < ph - 23)
    arr[:, :, :3] = np.where(scr_m[:, :, None], np.clip(arr[:, :, :3] + sheen[:, :, None], 0, 255), arr[:, :, :3])
    im = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    dr = ImageDraw.Draw(im)
    # Dynamic Island pill at top
    dr.rounded_rectangle([pw // 2 - 42, 34, pw // 2 + 42, 54], radius=10, fill=(18, 20, 24, 255))
    return im


def _make_silhouette_rgba(rgba_pil, color_rgb=C_INK, rim_col=None):
    """Converts any zero-halo RGBA cutout into a crisp graphic silhouette (with optional subtle rim light!)."""
    arr = np.array(rgba_pil)
    a = arr[:, :, 3]
    out = np.zeros_like(arr)
    out[:, :, 0] = color_rgb[0]
    out[:, :, 1] = color_rgb[1]
    out[:, :, 2] = color_rgb[2]
    out[:, :, 3] = a
    if rim_col is not None:
        # Subtle backlit rim light along outer silhouette contour!
        er = cv2.erode((a > 120).astype(np.uint8), np.ones((7, 7), np.uint8), iterations=1)
        rim = np.clip((a.astype(np.float32) / 255.0) - er.astype(np.float32), 0.0, 1.0)
        rim = cv2.GaussianBlur(rim, (0, 0), 2.5)
        for c in range(3):
            out[:, :, c] = np.clip(out[:, :, c].astype(np.float32) + rim * rim_col[c] * 0.65, 0, 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def _tint_character_to_scene(rgba_pil, tint_rgb, strength=0.28, brightness=1.0):
    """Harmonizes a 3D character cutout into warm/cool cinematic scene lighting seamlessly."""
    arr = np.array(rgba_pil).astype(np.float32)
    rgb = arr[:, :, :3] * brightness
    rgb = rgb * (1.0 - strength) + np.array(tint_rgb, dtype=np.float32)[None, None, :] * strength
    arr[:, :, :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')


# === AUDIO-DRIVEN 60FPS PIXAR 3D LIP-SYNC ENGINE ===

# Exact pixel mouth coordinates calibrated on cutouts_v2/ mouth_grid.jpg:
# (cx, cy, patch_rx, patch_ry, mouth_rx, mouth_ry, style)
MOUTH_SPECS = {
    'ronin_overhead':    (380, 476, 44, 22, 32, 20, 'worried'),
    'ronin_tired_phone': (376, 444, 38, 19, 27, 16, 'tired'),
    'ronin_rug':         (376, 444, 38, 19, 27, 16, 'tired'),
    'ronin_cyan':        (376, 444, 38, 19, 27, 16, 'tired'),
    'ronin_throw_phone': (382, 424, 40, 19, 29, 17, 'determined'),
    'ronin_happy':       (368, 426, 76, 32, 44, 23, 'happy'),
    'ronin_backlit':     (368, 426, 76, 32, 44, 23, 'happy'),
    'optimum_warm':      (404, 437, 54, 26, 36, 22, 'porcelain'),
    'optimum_hero':      (388, 316, 46, 22, 31, 18, 'porcelain'),
    'optimum_backlit':   (388, 316, 46, 22, 31, 18, 'porcelain'),
}


def _precompute_mouth_rig(pil_rgba, spec):
    """Precomputes seamless 3D-lit inpainted chin/mouth base ROI so animated lips match exact porcelain/skin shading!"""
    cx, cy, prx, pry, mrx, mry, style = spec
    arr = np.array(pil_rgba)
    h, w = arr.shape[:2]
    rw, rh = 192, 120
    x0 = max(0, min(w - rw, cx - rw // 2))
    y0 = max(0, min(h - rh, cy - rh // 2))
    roi = arr[y0:y0 + rh, x0:x0 + rw].copy()
    lcx, lcy = cx - x0, cy - y0

    # Inpaint over the static painted mouth curve so the 3D gradient of the chin/cheek stays 100% seamless!
    m_mask = np.zeros((rh, rw), dtype=np.uint8)
    cv2.ellipse(m_mask, (lcx, lcy), (prx, pry), 0, 0, 360, 255, -1)
    bgr = cv2.cvtColor(roi[:, :, :3], cv2.COLOR_RGB2BGR)
    clean_bgr = cv2.inpaint(bgr, m_mask, inpaintRadius=9, flags=cv2.INPAINT_TELEA)
    clean_bgr = cv2.GaussianBlur(clean_bgr, (0, 0), 2.4)
    clean_rgb = cv2.cvtColor(clean_bgr, cv2.COLOR_BGR2RGB).astype(np.float32)

    # Smooth feathered oval blend weight (1.0 inside mouth patch, 0.0 outside)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    r_el = np.sqrt(((xx - lcx) / float(prx)) ** 2 + ((yy - lcy) / float(pry)) ** 2)
    patch_w = np.clip((1.05 - r_el) / 0.35, 0.0, 1.0)
    patch_w = cv2.GaussianBlur(patch_w, (0, 0), 2.0)

    # Sample local ambient skin/porcelain tone just below mouth for realistic rim shadow & specular lower-lip bounce!
    sy = min(rh - 6, lcy + int(pry * 0.85))
    skin_ref = clean_rgb[max(0, sy - 4):min(rh, sy + 5), max(0, lcx - 10):min(rw, lcx + 11)].mean(axis=(0, 1))
    return {
        'x0': x0, 'y0': y0, 'rw': rw, 'rh': rh,
        'lcx': lcx, 'lcy': lcy, 'mrx': mrx, 'mry': mry, 'style': style,
        'orig_roi': roi[:, :, :3].astype(np.float32),
        'orig_alpha': roi[:, :, 3].copy(),
        'clean_rgb': clean_rgb,
        'patch_w': patch_w,
        'skin_ref': skin_ref,
    }


def get_lipsync_state(t):
    fi = min(N_FRAMES - 1, max(0, int(round(t * FPS))))
    return float(_G['lip_open'][fi]), float(_G['lip_wide'][fi])


def get_talking_character(key, t, intensity=1.0):
    """Returns a PIL RGBA cutout with 4x supersampled 3D-shaded audio-driven animated mouth synced to voiceover!"""
    base_im = _G[key]
    rig = _G['mouth_rigs'].get(key)
    if rig is None or intensity <= 0.01:
        return base_im
    open_v, wide_v = get_lipsync_state(t)
    open_v = clamp01(open_v * intensity)
    if open_v < 0.06:
        return base_im

    rw, rh = rig['rw'], rig['rh']
    lcx, lcy = rig['lcx'], rig['lcy']
    mrx, mry = rig['mrx'], rig['mry']
    style = rig['style']
    skin_ref = rig['skin_ref']

    # 1. Crossfade original static mouth to seamless 3D-lit inpainted chin base!
    erase_w = clamp01((open_v - 0.04) / 0.14) * rig['patch_w'][:, :, None]
    roi_rgb = rig['orig_roi'] * (1.0 - erase_w) + rig['clean_rgb'] * erase_w

    # 2. Sculpt 4x supersampled 3D-shaded animated viseme polygon!
    SS = 4
    sw, sh = rw * SS, rh * SS
    scx, scy = lcx * SS, lcy * SS
    rx = mrx * lerp(0.56, 1.04, wide_v) * lerp(0.62, 1.02, open_v) * SS
    ry = mry * (0.20 + 0.88 * (open_v ** 0.85)) * SS

    # Organic expressive upper & lower lip spline points (32 vertices around mouth opening)
    pts = []
    n_arc = 18
    for i in range(n_arc):
        u = -1.0 + 2.0 * (i / float(n_arc - 1))  # -1 .. +1 (left corner -> right corner)
        x = scx + u * rx
        if style in ('porcelain', 'happy'):
            # Cheerful Pixar talking smile: gentle flat/slightly dipping upper lip, upbeat corners!
            y_top = scy - ry * (0.38 - 0.14 * (u * u)) - (0.08 * ry if style == 'happy' else 0.0)
        elif style in ('worried', 'determined', 'tired'):
            # Expressive slight worried/determined arch on upper lip!
            y_top = scy - ry * (0.48 * (1.0 - 0.72 * u * u))
        else:
            y_top = scy - ry * 0.42 * math.sqrt(max(0.0, 1.0 - u * u))
        pts.append((int(round(x)), int(round(y_top))))

    for i in range(n_arc - 1, -1, -1):
        u = -1.0 + 2.0 * (i / float(n_arc - 1))
        x = scx + u * rx
        # Deep expressive lower jaw opening!
        jaw_curve = math.sqrt(max(0.0, 1.0 - u * u * 0.96))
        if style in ('porcelain', 'happy'):
            y_bot = scy + ry * (0.82 * jaw_curve - 0.10 * (u * u))
        else:
            y_bot = scy + ry * (0.68 * jaw_curve + 0.14 * (u * u))
        pts.append((int(round(x)), int(round(y_bot))))

    pts_np = np.array(pts, dtype=np.int32)
    mouth_m = np.zeros((sh, sw), dtype=np.uint8)
    cv2.fillPoly(mouth_m, [pts_np], 255)
    mouth_a = cv2.GaussianBlur(mouth_m.astype(np.float32) / 255.0, (0, 0), 2.0)

    # Outer recessed 3D lip bevel shadow (grounds mouth seamlessly into 3D vinyl/porcelain head!)
    rim_dil = cv2.dilate(mouth_m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)), iterations=1)
    rim_a = cv2.GaussianBlur(np.clip(rim_dil.astype(np.float32) / 255.0 - mouth_a, 0.0, 1.0), (0, 0), 3.6)

    # Subtle lower-lip 3D catchlight crescent directly beneath bottom lip!
    low_m = np.zeros((sh, sw), dtype=np.uint8)
    low_pts = [(p[0], min(sh - 2, p[1] + int(3.2 * SS))) for p in pts[n_arc + 2:-2]]
    if len(low_pts) >= 3:
        cv2.polylines(low_m, [np.array(low_pts, dtype=np.int32)], False, 255, thickness=int(2.2 * SS), lineType=cv2.LINE_AA)
    low_hi = cv2.GaussianBlur(low_m.astype(np.float32) / 255.0, (0, 0), 4.0) * (1.0 - mouth_a)

    # Build 4x shaded interior (oral cavity gradient + sculpted tongue + pearly upper teeth!)
    yy4, xx4 = np.mgrid[0:sh, 0:sw].astype(np.float32)
    ny = np.clip((yy4 - (scy - ry * 0.5)) / max(4.0, ry * 1.45), 0.0, 1.0)
    # Harmonize cavity brightness with backlit/dark scene shading via skin_ref luminance!
    l_scale = clamp01(float(skin_ref.mean()) / 210.0)
    if style == 'porcelain':
        cav_top = np.array([38.0, 32.0, 58.0], dtype=np.float32) * lerp(0.45, 1.0, l_scale)
        cav_bot = np.array([76.0, 56.0, 102.0], dtype=np.float32) * lerp(0.45, 1.0, l_scale)
        tongue_col = np.array([174.0, 118.0, 158.0], dtype=np.float32) * lerp(0.45, 1.0, l_scale)
    else:
        cav_top = np.array([62.0, 22.0, 28.0], dtype=np.float32) * lerp(0.45, 1.0, l_scale)
        cav_bot = np.array([116.0, 42.0, 52.0], dtype=np.float32) * lerp(0.45, 1.0, l_scale)
        tongue_col = np.array([196.0, 96.0, 108.0], dtype=np.float32) * lerp(0.45, 1.0, l_scale)

    cav_rgb = cav_top * (1.0 - ny[:, :, None]) + cav_bot * ny[:, :, None]

    # Soft sculpted tongue cushion at lower center of cavity when open_v > 0.24
    if open_v > 0.24:
        t_vis = clamp01((open_v - 0.22) / 0.35)
        tx = (xx4 - scx) / max(4.0, rx * 0.66)
        ty = (yy4 - (scy + ry * 0.66)) / max(4.0, ry * 0.52)
        t_m = np.clip((1.0 - (tx * tx + ty * ty)) * 3.0, 0.0, 1.0) * t_vis
        cav_rgb = cav_rgb * (1.0 - t_m[:, :, None]) + tongue_col * t_m[:, :, None]

    # Crisp pearly upper teeth bar following the smooth curved upper lip arch (zero fang corners!)
    if open_v > 0.20 and (wide_v > 0.25 or style in ('porcelain', 'happy')):
        te_vis = clamp01((open_v - 0.18) / 0.25) * (0.92 if style == 'happy' else 0.80)
        ux_t = np.clip((xx4 - scx) / max(4.0, rx), -1.0, 1.0)
        # Follow curved smile upper lip smoothly with constant curved tooth height!
        if style in ('porcelain', 'happy'):
            y_lip_top = scy - ry * (0.38 - 0.14 * (ux_t * ux_t)) - (0.08 * ry if style == 'happy' else 0.0)
        else:
            y_lip_top = scy - ry * (0.48 * (1.0 - 0.72 * ux_t * ux_t))
        te_h = max(3.5, ry * (0.30 if style == 'happy' else 0.24)) * np.sqrt(np.maximum(0.0, 1.0 - (ux_t / 0.82) ** 2))
        te_m = ((np.abs(ux_t) < 0.78) & (yy4 >= y_lip_top - 2.0) & (yy4 <= y_lip_top + te_h)).astype(np.float32)
        te_m = cv2.GaussianBlur(te_m, (0, 0), 2.2) * te_vis
        teeth_col = np.array([248.0, 245.0, 244.0], dtype=np.float32) * lerp(0.45, 1.0, l_scale)
        cav_rgb = cav_rgb * (1.0 - te_m[:, :, None]) + teeth_col * te_m[:, :, None]

    # Downsample 4x mouth layers cleanly via INTER_AREA onto the 1x ROI!
    ma_1 = cv2.resize(mouth_a, (rw, rh), interpolation=cv2.INTER_AREA)[:, :, None]
    ra_1 = cv2.resize(rim_a,   (rw, rh), interpolation=cv2.INTER_AREA)[:, :, None]
    lh_1 = cv2.resize(low_hi,  (rw, rh), interpolation=cv2.INTER_AREA)[:, :, None]
    cav_1 = cv2.resize(cav_rgb, (rw, rh), interpolation=cv2.INTER_AREA)

    rim_col = skin_ref * 0.62
    hi_col = np.clip(skin_ref * 1.18 + 14.0, 0.0, 255.0)
    vis_al = clamp01((open_v - 0.05) / 0.10)

    out_roi = roi_rgb * (1.0 - ra_1 * 0.42 * vis_al) + rim_col[None, None, :] * (ra_1 * 0.42 * vis_al)
    out_roi = out_roi * (1.0 - lh_1 * 0.34 * vis_al) + hi_col[None, None, :] * (lh_1 * 0.34 * vis_al)
    out_roi = out_roi * (1.0 - ma_1 * vis_al) + cav_1 * (ma_1 * vis_al)

    patch_rgba = np.zeros((rh, rw, 4), dtype=np.uint8)
    patch_rgba[:, :, :3] = np.clip(np.round(out_roi), 0, 255).astype(np.uint8)
    patch_rgba[:, :, 3] = rig['orig_alpha']

    res = base_im.copy()
    res.paste(Image.fromarray(patch_rgba, 'RGBA'), (rig['x0'], rig['y0']))
    return res


def _init_assets():
    if _G.get('ready'):
        return

    # 1. Load all SURGICALLY REPAIRED, 3D-POLISHED zero-halo/zero-hole cutouts from cutouts_v2/!
    _G['ronin_overhead']      = Image.open(os.path.join(CUT_DIR, 'ronin_overhead_rgba.png')).convert('RGBA')
    _G['ronin_profile_phone'] = Image.open(os.path.join(CUT_DIR, 'ronin_profile_phone_rgba.png')).convert('RGBA')
    _G['ronin_tired_phone']   = Image.open(os.path.join(CUT_DIR, 'ronin_tired_phone_rgba.png')).convert('RGBA')
    _G['ronin_throw_phone']   = Image.open(os.path.join(CUT_DIR, 'ronin_throw_phone_rgba.png')).convert('RGBA')
    _G['ronin_happy']         = Image.open(os.path.join(CUT_DIR, 'ronin_happy_rgba.png')).convert('RGBA')
    _G['ronin_avatar']        = Image.open(os.path.join(RONIN_AST, 'ronin_avatar_circle_hd.png')).convert('RGBA')
    _G['optimum_presenting']  = Image.open(os.path.join(CUT_DIR, 'optimum_presenting_rgba.png')).convert('RGBA')
    _G['optimum_hero']        = Image.open(os.path.join(CUT_DIR, 'optimum_hero_rgba.png')).convert('RGBA')

    # 4x Supersampled Vector-Smooth Silhouettes (0% jagged edges, 0% phone hook, 0% stray specks!)
    _G['ronin_sil_left']   = Image.open(os.path.join(CUT_DIR, 'ronin_sil_left_vec_rgba.png')).convert('RGBA')
    _G['ronin_sil_right']  = _G['ronin_sil_left'].transpose(Image.FLIP_LEFT_RIGHT)
    _G['ronin_sil_loft']   = Image.open(os.path.join(CUT_DIR, 'ronin_sil_loft_vec_rgba.png')).convert('RGBA')

    # Scene-graded variants
    _G['ronin_cyan']       = _tint_character_to_scene(_G['ronin_tired_phone'], (24, 96, 118), strength=0.36, brightness=0.80)
    _G['ronin_rug']        = _tint_character_to_scene(_G['ronin_tired_phone'], (92, 46, 36), strength=0.18, brightness=0.92)
    _G['ronin_night_desk'] = _tint_character_to_scene(_G['ronin_profile_phone'], (165, 108, 52), strength=0.28, brightness=0.84)
    _G['ronin_backlit']    = _tint_character_to_scene(_G['ronin_happy'], (22, 26, 30), strength=0.68, brightness=0.45)
    _G['optimum_backlit']  = _tint_character_to_scene(_G['optimum_hero'], (22, 26, 30), strength=0.68, brightness=0.45)
    _G['optimum_warm']     = _tint_character_to_scene(_G['optimum_presenting'], (255, 206, 148), strength=0.10, brightness=1.02)

    # Load 60fps Audio-Driven Lip-Sync Curve & precompute seamless 3D mouth rigs for all talking sprites!
    lip_data = json.load(open(os.path.join(SCR, 'lipsync_60fps.json'), 'r', encoding='utf-8'))
    _G['lip_open'] = lip_data['open']
    _G['lip_wide'] = lip_data['wide']
    _G['mouth_rigs'] = {k: _precompute_mouth_rig(_G[k], sp) for k, sp in MOUTH_SPECS.items() if k in _G}

    # Official 7K Optimum wordmark & real mainnet charts
    dl = Image.open(os.path.join(OPT_WEB, 'docs_logo_dark.png')).convert('RGBA')
    da = np.array(dl)[:, :, 3]
    dys, dxs = np.where(da > 20)
    dl_t = dl.crop((int(dxs.min()), int(dys.min()), int(dxs.max()) + 1, int(dys.max()) + 1))
    inf_crop = dl_t.crop((0, 0, int(dl_t.width * 0.228), dl_t.height))
    ia = np.array(inf_crop)[:, :, 3]
    iys, ixs = np.where(ia > 20)
    inf_t = inf_crop.crop((int(ixs.min()), int(iys.min()), int(ixs.max()) + 1, int(iys.max()) + 1))
    inf_t.thumbnail((240, 240), Image.LANCZOS)
    _G['inf_white'] = inf_t
    wm = dl_t.copy()
    wm.thumbnail((520, 140), Image.LANCZOS)
    _G['wordmark_white'] = wm
    _G['wordmark_shadow'] = _make_silhouette_rgba(wm, (10, 22, 42))
    _G['chart_spread'] = Image.open(os.path.join(OPT_WEB, 'x_chart_spread.webp')).convert('RGBA')
    _G['chart_slots']  = Image.open(os.path.join(OPT_WEB, 'x_chart_slots.webp')).convert('RGBA')

    # 2. Load & size all photographic + procedural backdrops
    def load_bg(name, sz=(W, H)):
        im = Image.open(os.path.join(BG_DIR, name)).convert('RGB')
        if im.size != sz:
            im = im.resize(sz, Image.LANCZOS)
        return np.array(im)

    _G['bg_cyclorama']  = _make_cyclorama_bg()
    _G['bg_velvet']     = _make_crimson_velvet_bg()
    _G['bg_rug']        = load_bg('bg_persian_rug.jpg')
    _G['bg_cyan']       = load_bg('bg_cyan_couch.jpg')
    _G['bg_rooftop']    = load_bg('bg_rooftop_city.jpg')
    _G['bg_loft']       = load_bg('bg_industrial_window.jpg')
    _G['bg_desk']       = load_bg('bg_warm_studio_desk.jpg')
    _G['bg_studio']     = load_bg('bg_warm_bookshelf_studio.jpg')
    _G['bg_sky_tall']   = load_bg('bg_blue_sky_clouds.jpg', (1920, 1440))
    _G['bg_win_duo']    = _make_backlit_window_bg()
    _G['bg_cal_desk']   = _make_sunlit_vintage_desk()
    _G['cal_page'], _G['cal_17'] = _make_vintage_calendar_page()
    _G['phone_prop']    = _make_smartphone_prop_rgba()

    # Deterministic pixel-mosaic flip thresholds (12 cols x 7 rows for Shot #4 wipe!)
    rng_m = np.random.default_rng(606)
    _G['mosaic_thr'] = rng_m.uniform(0.0, 0.72, (7, 12))
    _G['mosaic_col'] = rng_m.integers(0, 4, (7, 12))
    _G['ready'] = True


# === COMPOSITING & KINETIC TYPOGRAPHY PRIMITIVES ===

def paste_centered(canvas, im_rgba, cx, cy, scale=1.0, angle_deg=0.0, alpha=1.0, blur_px=0.0):
    if alpha <= 0.004 or scale <= 0.01:
        return
    im = im_rgba
    if abs(scale - 1.0) > 1e-3:
        im = im.resize((max(2, int(round(im.width * scale))), max(2, int(round(im.height * scale)))), Image.LANCZOS)
    if abs(angle_deg) > 0.05:
        im = im.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    if blur_px > 0.25:
        pad = int(math.ceil(blur_px * 2.5))
        p = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
        p.paste(im, (pad, pad))
        im = p.filter(ImageFilter.GaussianBlur(radius=blur_px))
    if alpha < 0.996:
        arr = np.array(im)
        arr[:, :, 3] = np.clip(arr[:, :, 3].astype(np.float32) * alpha, 0, 255).astype(np.uint8)
        im = Image.fromarray(arr, 'RGBA')
    canvas.alpha_composite(im, dest=(int(round(cx - im.width * 0.5)), int(round(cy - im.height * 0.5))))


def render_text_sprite(text, font_path, size, color_rgb, alpha=1.0, stroke_w=0, stroke_rgb=(0, 0, 0), shadow=False):
    f = ImageFont.truetype(font_path, int(size))
    tmp = Image.new('RGBA', (4, 4), (0, 0, 0, 0))
    tb = ImageDraw.Draw(tmp).textbbox((0, 0), text, font=f, stroke_width=stroke_w)
    pad = 24 + stroke_w * 2
    w, h = max(4, (tb[2] - tb[0]) + pad * 2), max(4, (tb[3] - tb[1]) + pad * 2)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    if shadow:
        dr.text((pad - tb[0] + 4, pad - tb[1] + 6), text, font=f, fill=(0, 0, 0, int(125 * alpha)))
    dr.text((pad - tb[0], pad - tb[1]), text, font=f, fill=color_rgb + (int(255 * alpha),),
            stroke_width=stroke_w, stroke_fill=stroke_rgb + (int(255 * alpha),))
    return im


def draw_kinetic_word(canvas, text, cx, cy, font_path, size, color_rgb, t_now, t_in,
                      angle_deg=0.0, blur_in=0.0, pop_scale=True, shadow=False, max_alpha=1.0, dur_in=0.22):
    if t_now < t_in:
        return
    u = clamp01((t_now - t_in) / max(0.01, dur_in))
    sc = ease_out_back(u, s=1.35) if pop_scale else lerp(0.92, 1.0, ease_out_cubic(u))
    al = clamp01(u * 1.8) * max_alpha
    bl = blur_in * ((1.0 - ease_out_cubic(u)) ** 1.4)
    sp = render_text_sprite(text, font_path, size, color_rgb, alpha=1.0, shadow=shadow)
    paste_centered(canvas, sp, cx, cy, scale=sc, angle_deg=angle_deg, alpha=al, blur_px=bl)


def draw_curved_arc_text(canvas, text, center_x, center_y, radius, mid_deg, track_px,
                         font_path, size, color_rgb, t_now, t_in, dur_in=0.35, shadow=True, bottom_arc=False):
    """Renders optically-kerned Type-on-a-Path curved circular-arc typography (Shots #12, #18, #21!)."""
    if t_now < t_in:
        return
    u = clamp01((t_now - t_in) / max(0.01, dur_in))
    n_chars = len(text)
    f = ImageFont.truetype(font_path, int(size))
    tmp_dr = ImageDraw.Draw(Image.new('RGBA', (4, 4), (0, 0, 0, 0)))
    advances = []
    for ch in text:
        if ch == ' ':
            advances.append(size * 0.34)
        else:
            tb = tmp_dr.textbbox((0, 0), ch, font=f)
            advances.append(max(size * 0.20, float(tb[2] - tb[0])))
    total_w = sum(advances) + track_px * max(0, n_chars - 1)
    # Center text cleanly around mid_deg; direction +1 for top-of-circle dome, -1 for bottom-of-circle smile
    sign = -1.0 if bottom_arc else 1.0
    cur_s = -total_w * 0.5
    for i, ch in enumerate(text):
        w_i = advances[i]
        ch_center_s = cur_s + w_i * 0.5
        cur_s += w_i + track_px
        cu = clamp01((u * (n_chars + 3) - i) / 3.0)
        if cu <= 0.01 or ch == ' ':
            continue
        ang_deg = mid_deg + sign * math.degrees(ch_center_s / float(radius))
        rad = math.radians(ang_deg)
        r_cur = radius + (1.0 - ease_out_cubic(cu)) * 24.0
        px = center_x + math.cos(rad) * r_cur
        py = center_y + math.sin(rad) * r_cur
        glyph_rot = -(ang_deg - 90.0) if bottom_arc else -(ang_deg + 90.0)
        sp = render_text_sprite(ch, font_path, size, color_rgb, alpha=1.0, shadow=shadow)
        paste_centered(canvas, sp, px, py, scale=0.82 + 0.18 * ease_out_back(cu, s=1.2), angle_deg=glyph_rot, alpha=cu)


def draw_margin_credit(canvas, top_text="Optimum  •  mump2p", dark_text=False, side_credits=False):
    dr = ImageDraw.Draw(canvas)
    col = (30, 32, 36, 175) if dark_text else (245, 246, 248, 175)
    f_sm = ImageFont.truetype(F_MONO, 15)
    if top_text:
        tb = dr.textbbox((0, 0), top_text, font=f_sm)
        dr.text(((W - (tb[2] - tb[0])) * 0.5, 22), top_text, font=f_sm, fill=col)
    if side_credits:
        s1 = render_text_sprite("OPTIMUM  •  UNIVERSAL DATA ACCELERATION", F_MONO, 14, col[:3], alpha=0.72)
        s2 = render_text_sprite("MUMP2P  •  MIT RLNC", F_MONO, 14, col[:3], alpha=0.72)
        paste_centered(canvas, s1, 34, H * 0.5, angle_deg=90.0)
        paste_centered(canvas, s2, W - 34, H * 0.5, angle_deg=-90.0)


def zoom_crop_bg(bg_arr, zoom=1.0, tx=0.0, ty=0.0, rot_deg=0.0):
    M = cv2.getRotationMatrix2D((W * 0.5, H * 0.5), rot_deg, zoom)
    M[0, 2] += tx
    M[1, 2] += ty
    return cv2.warpAffine(bg_arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# === ALL 21 SHOTS (A1 FAITHFUL HYPERFRAMES × 3D CHIBI DUO!) ===

def render_shot_01(t):
    """0.00 - 3.16s: Bird's-eye studio cyclorama + diagonal red kinetic marquee STREAMING BEHIND Ronin!"""
    canvas = Image.fromarray(_G['bg_cyclorama'], 'RGB').convert('RGBA')
    u = clamp01(t / 3.16)

    # 1. DIAGONAL RED HYPERFRAMES KINETIC TEXT LAYER (STRICTLY BEHIND RONIN!)
    txt_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lines = [
        (0.05, -315, "I HAVE  I HAVE  I HAVE",                 C_CRIMSON, 0.24, 148, -140),
        (0.20, -142, "I HAVE  I HAVE  I HAVE",                 C_CRIMSON, 0.92, 152, -90),
        (0.55,   64, "THOUSANDS  OF  THOUSANDS",               C_CRIMSON, 0.96, 178, -220),
        (1.05,  254, "OF VALIDATOR ALERTS OF VALIDATOR",       C_CRIMSON, 0.92, 134, -180),
        (1.60,  416, "ON ETHEREUM TELLING ON ETH",             C_CRIMSON, 0.94, 128, -260),
        (2.15,  566, "ME TO CATCH UP.  ME TO CATCH UP.",       C_CRIMSON, 0.90, 122, -160),
    ]
    for t_in, dy, txt, col, al_m, fsz, x_off in lines:
        if t < t_in:
            continue
        lu = ease_out_cubic(clamp01((t - t_in) / 0.28))
        drift = (t - t_in) * 42.0
        sp = render_text_sprite(txt, F_BOLD, fsz, col, alpha=al_m)
        # Project along -27 deg diagonal plane
        ang = -27.0
        rad = math.radians(ang)
        cx = W * 0.5 + x_off + math.cos(rad) * (drift - (1.0 - lu) * 240.0) - math.sin(rad) * dy
        cy = H * 0.5 + math.sin(rad) * (drift - (1.0 - lu) * 240.0) + math.cos(rad) * dy
        paste_centered(txt_layer, sp, cx, cy, scale=1.0, angle_deg=-ang, alpha=clamp01(lu * 1.4))
    canvas.alpha_composite(txt_layer)

    # 2. Physically grounded two-layer studio occlusion shadow directly beneath Ronin's sandals!
    r_sc = lerp(0.76, 0.56, ease_out_cubic(u))
    open_v, _ = get_lipsync_state(t)
    wob = math.sin(t * 4.2) * 2.0 + math.sin(t * 11.0) * 0.6 * open_v
    bob = math.sin(t * 3.0) * 4.5 - open_v * 3.5
    foot_y = H * 0.48 + bob + 448.0 * r_sc
    sh_wide = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh_wide).ellipse([W * 0.48 - 170 * r_sc, foot_y - 42 * r_sc, W * 0.48 + 170 * r_sc, foot_y + 44 * r_sc],
                                    fill=(28, 24, 22, 46))
    canvas.alpha_composite(sh_wide.filter(ImageFilter.GaussianBlur(radius=28)))
    sh_tight = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh_tight).ellipse([W * 0.48 - 98 * r_sc, foot_y - 16 * r_sc, W * 0.48 + 98 * r_sc, foot_y + 22 * r_sc],
                                     fill=(20, 18, 16, 68))
    canvas.alpha_composite(sh_tight.filter(ImageFilter.GaussianBlur(radius=11)))

    # 3. FOREGROUND RONIN SHRUGGING & SPEAKING (audio-driven 60fps 3D lip-sync!)
    ronin_sp = get_talking_character('ronin_overhead', t, intensity=1.0)
    paste_centered(canvas, ronin_sp, W * 0.48, H * 0.48 + bob, scale=r_sc * (1.0 + 0.008 * open_v), angle_deg=wob)
    return np.array(canvas.convert('RGB'))


def render_shot_02(t):
    """3.16 - 4.60s: Deep Crimson Velvet + Angled Dark Smartphone Counter (2,871 -> 2,914) + Tilted Bold NEVER!"""
    tl = t - 3.16
    u = clamp01(tl / 1.44)
    arr = zoom_crop_bg(_G['bg_velvet'], zoom=1.0 + 0.04 * u)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

    # Build crisp high-res smartphone UI sprite (rendered straight at 540x940 then tilted -8.5 deg!)
    pw, ph = 520, 920
    ph_im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ph_im)
    # Soft phone drop shadow & metallic obsidian chassis
    dr.rounded_rectangle([10, 10, pw - 10, ph - 10], radius=58, fill=(14, 15, 19, 255), outline=(72, 74, 84, 255), width=5)
    dr.rounded_rectangle([26, 26, pw - 26, ph - 26], radius=46, fill=(18, 19, 24, 255))
    dr.rounded_rectangle([pw // 2 - 54, 42, pw // 2 + 54, 62], radius=10, fill=(8, 8, 10, 255))

    # Rolling live validator alert counter: 2,871 -> 2,914!
    count_val = int(round(lerp(2871, 2914, ease_out_cubic(u))))
    f_cnt = ImageFont.truetype(F_BOLD, 74)
    f_sub = ImageFont.truetype(F_SEMI, 22)
    f_nt  = ImageFont.truetype(F_BOLD, 21)
    f_nb  = ImageFont.truetype(F_REG, 19)
    cnt_str = f"{count_val:,}"
    tb = dr.textbbox((0, 0), cnt_str, font=f_cnt)
    dr.text(((pw - (tb[2] - tb[0])) * 0.5, 92), cnt_str, font=f_cnt, fill=C_WHITE + (255,))
    tb_s = dr.textbbox((0, 0), "Validator alerts on ETH", font=f_sub)
    dr.text(((pw - (tb_s[2] - tb_s[0])) * 0.5, 182), "Validator alerts on ETH", font=f_sub, fill=(160, 166, 178, 240))

    # Stacking alert notification cards sliding cleanly into phone!
    alerts = [
        ("gossipsub · now", "Slot #50,256 missed — 391.9ms P95"),
        ("gossipsub · 1m",  "Peer propagation lagging behind"),
        ("gossipsub · 2m",  "Proposal timeout — reorg risk"),
        ("gossipsub · 4m",  "Redundant mesh hops bottleneck"),
        ("gossipsub · 7m",  "Missed block reward on Mainnet"),
    ]
    for idx, (hdr, body) in enumerate(alerts):
        cu = ease_out_back(clamp01((tl - idx * 0.14) / 0.28), s=1.1)
        if cu <= 0.01:
            continue
        cy0 = 242 + idx * 124 + (1.0 - cu) * 45
        al = int(245 * clamp01(cu * 1.4))
        dr.rounded_rectangle([46, cy0, pw - 46, cy0 + 106], radius=22,
                             fill=(30, 32, 40, al), outline=(66, 70, 84, al), width=2)
        dr.ellipse([66, cy0 + 22, 102, cy0 + 58], fill=(198, 28, 46, al))
        dr.text((79, cy0 + 26), "!", font=f_nt, fill=C_WHITE + (al,))
        dr.text((118, cy0 + 20), hdr, font=f_nt, fill=(242, 244, 248, al))
        dr.text((118, cy0 + 54), body, font=f_nb, fill=(176, 182, 194, al))

    # Cast soft drop shadow onto crimson velvet
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([1070, 140, 1610, 995], radius=55, fill=(0, 0, 0, 155))
    sh = sh.rotate(-8.5, resample=Image.BICUBIC, center=(1340, 560)).filter(ImageFilter.GaussianBlur(radius=32))
    canvas.alpha_composite(sh)
    paste_centered(canvas, ph_im, 1345, 550 + (1.0 - ease_out_cubic(clamp01(tl / 0.35))) * 55, scale=0.92, angle_deg=-8.5)

    # Left-side bold kinetic narration text ("and most of them" -> "will" -> giant tilted "NEVER")
    draw_kinetic_word(canvas, "and most of them", 585, 458, F_BOLD, 54, C_WHITE, tl, 0.05, pop_scale=False, shadow=True, dur_in=0.22)
    draw_kinetic_word(canvas, "will", 748, 526, F_BOLD, 48, C_WHITE, tl, 0.56, pop_scale=False, shadow=True, dur_in=0.18)
    draw_kinetic_word(canvas, "NEVER", 575, 615, F_BOLD_I, 152, C_WHITE, tl, 0.78, angle_deg=-8.0, pop_scale=True, shadow=True, dur_in=0.22)

    # Editorial micro footer captions (exact Bin Liu styling!)
    dr_m = ImageDraw.Draw(canvas)
    f_cap = ImageFont.truetype(F_REG, 19)
    dr_m.text((465, 972), "Most of my blocks are slots I never landed.", font=f_cap, fill=(235, 224, 224, 190))
    dr_m.text((895, 996), "Gossip couldn't propagate in time.", font=f_cap, fill=(235, 224, 224, 175))
    draw_margin_credit(canvas, "Optimum  •  mump2p", dark_text=False)
    return np.array(canvas.convert('RGB'))


def render_shot_03(t):
    """4.60 - 5.36s: Warm cozy late-night desk beat with Ronin hunched checking screen."""
    tl = t - 4.60
    u = clamp01(tl / 0.76)
    arr = zoom_crop_bg(_G['bg_desk'], zoom=1.08 + 0.05 * u, tx=-40)
    arr = np.clip(arr.astype(np.float32) * 0.78, 0, 255).astype(np.uint8)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')
    paste_centered(canvas, _G['ronin_night_desk'], 1120 - u * 18, 665, scale=0.82)
    draw_kinetic_word(canvas, "land first.", 610, 560, F_BOLD, 92, C_WHITE, tl, 0.05, blur_in=6.0, shadow=True, dur_in=0.20)
    draw_margin_credit(canvas, "Optimum  •  mump2p", dark_text=False)
    return np.array(canvas.convert('RGB'))


def render_shot_04(t):
    """5.36 - 8.00s: Mustard Yellow Silhouette -> Retro Pixel Mosaic Wipe (6.24-6.52s) -> Electric Mint Silhouette!"""
    tl = t - 5.36

    def make_yellow_frame():
        im = Image.new('RGBA', (W, H), C_MUSTARD + (255,))
        # Subtle warm studio radial falloff
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        arr = np.array(im, dtype=np.float32)
        arr[:, :, :3] *= np.clip(1.04 - (((xx - W * 0.45) / W) ** 2 + ((yy - H * 0.45) / H) ** 2) * 0.25, 0.80, 1.04)[:, :, None]
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
        # Iconic crisp black Ronin kasa+phone silhouette on right!
        paste_centered(im, _G['ronin_sil_left'], 1390, 620 + math.sin(t * 2.5) * 4, scale=1.05)
        draw_kinetic_word(im, "NOT",      320, 215, F_IMPACT, 245, C_INK, t, 5.38, pop_scale=True, dur_in=0.16)
        draw_kinetic_word(im, "BECAUSE",  695, 215, F_IMPACT, 88,  C_INK, t, 5.62, pop_scale=False, dur_in=0.16)
        draw_kinetic_word(im, "THE CODE", 425, 455, F_IMPACT, 145, C_INK, t, 5.82, pop_scale=True, dur_in=0.16)
        draw_kinetic_word(im, "IS BAD,",  445, 725, F_IMPACT, 250, C_INK, t, 6.02, pop_scale=True, dur_in=0.18)
        dr = ImageDraw.Draw(im)
        f_sm = ImageFont.truetype(F_REG, 19)
        dr.text((1615, 54), "There are no slow chains.\nJust slow gossip.", font=f_sm, fill=(24, 24, 24, 200))
        return np.array(im.convert('RGB'))

    def make_mint_frame():
        im = Image.new('RGBA', (W, H), C_MINT + (255,))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        arr = np.array(im, dtype=np.float32)
        arr[:, :, :3] *= np.clip(1.04 - (((xx - W * 0.55) / W) ** 2 + ((yy - H * 0.45) / H) ** 2) * 0.22, 0.82, 1.04)[:, :, None]
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
        # Flipped Ronin kasa+phone silhouette facing RIGHT on left side!
        paste_centered(im, _G['ronin_sil_right'], 430, 620 + math.sin(t * 2.5) * 4, scale=1.05)
        draw_kinetic_word(im, "BECAUSE",  915, 225, F_IMPACT, 108, C_INK, t, 6.46, pop_scale=False, dur_in=0.16)
        draw_kinetic_word(im, "GOSSIP",  1315, 225, F_IMPACT, 128, C_INK, t, 6.66, pop_scale=True, dur_in=0.16)
        draw_kinetic_word(im, "NEVER",   1065, 410, F_IMPACT, 118, C_INK, t, 6.88, pop_scale=False, dur_in=0.16)
        draw_kinetic_word(im, "MOVES",   1425, 410, F_IMPACT, 118, C_INK, t, 7.05, pop_scale=False, dur_in=0.16)
        # Rack-focus giant FAST ENOUGH! (matching Bin Liu's rack-focusing ENOUGH!)
        draw_kinetic_word(im, "FAST ENOUGH.", 1285, 675, F_IMPACT, 205, C_INK, t, 7.22, blur_in=14.0, pop_scale=True, dur_in=0.38)
        dr = ImageDraw.Draw(im)
        f_sm = ImageFont.truetype(F_REG, 19)
        dr.text((1615, 54), "There are no slow chains.\nJust slow gossip.", font=f_sm, fill=(18, 32, 24, 200))
        return np.array(im.convert('RGB'))

    if t < 6.22:
        return make_yellow_frame()
    elif t > 6.56:
        return make_mint_frame()
    else:
        # ICONIC RETRO PIXEL-BLOCK MOSAIC WIPE (12x7 grid of Mustard/Mint/Black/Teal blocks flipping across frame!)
        wu = clamp01((t - 6.22) / 0.34)
        a_y = make_yellow_frame()
        a_m = make_mint_frame()
        out = a_y.copy()
        cols, rows = 12, 7
        cw, ch = W // cols, H // rows
        palette = [C_MUSTARD, C_MINT, C_INK, (42, 168, 126)]
        for r in range(rows):
            for c in range(cols):
                thr = _G['mosaic_thr'][r, c]
                y0, y1 = r * ch, (H if r == rows - 1 else (r + 1) * ch)
                x0, x1 = c * cw, (W if c == cols - 1 else (c + 1) * cw)
                if wu > thr + 0.24:
                    out[y0:y1, x0:x1] = a_m[y0:y1, x0:x1]
                elif wu > thr:
                    out[y0:y1, x0:x1] = palette[_G['mosaic_col'][r, c]]
        return out


def render_shot_05(t):
    """8.00 - 11.52s: Ornate Persian Rug Overhead + Rack-Focusing Mint/White Kinetic Text -> Zoom into 'it's here'."""
    tl = t - 8.00
    u = clamp01(tl / 3.52)
    z = lerp(1.04, 1.32, ease_in_out_cubic(u))
    rot = lerp(-5.0, 2.0, u)
    arr = zoom_crop_bg(_G['bg_rug'], zoom=z, rot_deg=rot)
    # Soft moody room lighting vignette
    arr = np.clip(arr.astype(np.float32) * 0.84, 0, 255).astype(np.uint8)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

    # Ronin tiredly scrolling phone & speaking on the Persian rug (60fps audio-driven lip-sync!)
    ronin_sp = get_talking_character('ronin_rug', t, intensity=0.95)
    paste_centered(canvas, ronin_sp, 960 - u * 45, 545 + math.sin(t * 2.2) * 5, scale=lerp(0.84, 1.06, ease_in_out_cubic(u)), angle_deg=rot * 0.7)

    if tl < 2.05:
        # Phase A: rack-focus tilted mint & white words floating around Ronin
        fade_a = 1.0 - clamp01((tl - 1.72) / 0.32)
        draw_kinetic_word(canvas, "and I",    465, 295, F_BOLD, 88,  C_WHITE, tl, 0.08, angle_deg=6.0, blur_in=10.0, shadow=True, max_alpha=fade_a, dur_in=0.28)
        draw_kinetic_word(canvas, "know",     465, 425, F_BOLD, 162, C_MINT,  tl, 0.28, angle_deg=-7.0, blur_in=12.0, shadow=True, max_alpha=fade_a, dur_in=0.28)
        draw_kinetic_word(canvas, "exactly",  695, 765, F_BOLD, 152, C_MINT,  tl, 0.62, angle_deg=11.0, blur_in=14.0, shadow=True, max_alpha=fade_a, dur_in=0.30)
        draw_kinetic_word(canvas, "where it", 1425, 465, F_BOLD, 82, C_WHITE, tl, 1.02, angle_deg=-4.0, blur_in=8.0, shadow=True, max_alpha=fade_a, dur_in=0.24)
        draw_kinetic_word(canvas, "went,",    1445, 565, F_BOLD, 92, C_WHITE, tl, 1.24, angle_deg=-4.0, blur_in=8.0, shadow=True, max_alpha=fade_a, dur_in=0.24)
    else:
        # Phase B (10.05 - 11.52s): Blurred foreground ghost echo + sharp 'it's here' + tilted 'waiting on hops.'
        tb = tl - 2.05
        # Soft blurred giant mint echo in foreground edges (matching Bin Liu 00:10!)
        sp_gh = render_text_sprite("exactly", F_BOLD, 240, C_MINT, alpha=0.36)
        paste_centered(canvas, sp_gh, 1080, 820, angle_deg=12.0, blur_px=14.0)
        draw_kinetic_word(canvas, "it's",             730, 495, F_BOLD, 128, C_WHITE, tb, 0.02, angle_deg=5.0, shadow=True, dur_in=0.20)
        draw_kinetic_word(canvas, "here",             735, 625, F_BOLD, 178, C_MINT,  tb, 0.14, angle_deg=6.0, shadow=True, dur_in=0.22)
        draw_kinetic_word(canvas, "waiting on hops.", 1295, 535, F_BOLD, 96, C_WHITE, tb, 0.45, angle_deg=-24.0, blur_in=8.0, shadow=True, dur_in=0.28)
    return np.array(canvas.convert('RGB'))


def render_shot_06(t):
    """11.52 - 13.44s: Dim Cyan Apartment Couch + Floating X/Validator Cards BEHIND Ronin + Crimson/Mint Type!"""
    tl = t - 11.52
    u = clamp01(tl / 1.92)
    arr = zoom_crop_bg(_G['bg_cyan'], zoom=1.03 + 0.04 * u)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

    # 1. FLOATING DARK-MODE X / TELEMETRY CARDS SWARMING BEHIND RONIN!
    cards_data = [
        (0.05, 315, 250, -5.0, "@eth_validator · 2m",  "gossipsub P95 hit 391.9ms again... missed another proposal."),
        (0.16, 755, 195, -2.5, "@mev_builder · 4m",    "lost the block race by 180ms on Slot #50,256."),
        (0.26, 365, 420, -4.0, "@rollup_ops · 8m",     "redundant mesh hops eating 4x bandwidth every epoch."),
        (0.36, 1180, 210, 3.0, "@staker_hub · 11m",    "why is my validator always catching up? #ethereum"),
        (0.46, 735, 375, -3.0, "@node_runner · 15m",   "waiting on slow gossip propagation takes forever."),
    ]
    f_ch = ImageFont.truetype(F_BOLD, 18)
    f_cb = ImageFont.truetype(F_REG, 17)
    for dly, cx, cy, ang, handle, msg in cards_data:
        cu = ease_out_back(clamp01((tl - dly) / 0.28), s=1.15)
        if cu <= 0.01:
            continue
        cw, ch = 435, 108
        cim = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        cdr = ImageDraw.Draw(cim)
        cdr.rounded_rectangle([2, 2, cw - 3, ch - 3], radius=18, fill=(18, 28, 38, 224), outline=(72, 138, 158, 175), width=2)
        cdr.ellipse([18, 18, 52, 52], fill=(42, 154, 168, 255))
        cdr.text((66, 18), handle, font=f_ch, fill=(148, 226, 238, 255))
        # Wrap short message cleanly across 2 lines
        words = msg.split()
        mid = len(words) // 2 + 1
        cdr.text((66, 46), " ".join(words[:mid]), font=f_cb, fill=(232, 240, 246, 235))
        cdr.text((66, 70), " ".join(words[mid:]), font=f_cb, fill=(232, 240, 246, 235))
        paste_centered(canvas, cim, cx, cy + (1.0 - cu) * 28, scale=0.88 + 0.12 * cu, angle_deg=ang, alpha=clamp01(cu * 1.3))

    # 2. FOREGROUND RONIN SEATED ON COUCH (Cyan mood graded + 60fps audio-driven lip-sync!)
    ronin_sp = get_talking_character('ronin_cyan', t, intensity=0.95)
    paste_centered(canvas, ronin_sp, 1020, 650 + math.sin(t * 2.0) * 4, scale=0.84)

    # 3. BOLD CRIMSON & ELECTRIC MINT KINETIC TYPOGRAPHY!
    draw_kinetic_word(canvas, "Chasing",  1485, 425, F_BOLD, 128, C_CRIMSON, tl, 0.08, angle_deg=7.0, blur_in=8.0, shadow=True, dur_in=0.22)
    draw_kinetic_word(canvas, "blocks,",  1465, 565, F_BOLD, 132, C_CRIMSON, tl, 0.34, angle_deg=7.0, blur_in=6.0, shadow=True, dur_in=0.22)
    draw_kinetic_word(canvas, "and",       845, 675, F_BOLD, 74,  C_WHITE,   tl, 0.85, shadow=True, dur_in=0.18)
    draw_kinetic_word(canvas, "missing",   985, 815, F_BOLD, 146, C_MINT,    tl, 0.98, angle_deg=6.0, blur_in=10.0, shadow=True, dur_in=0.24)
    draw_kinetic_word(canvas, "slots.",    425, 765, F_BOLD, 108, C_WHITE,   tl, 1.24, angle_deg=-34.0, shadow=True, dur_in=0.22)

    dr = ImageDraw.Draw(canvas)
    dr.text((92, 955), "This alone takes hours.\nOn top of that, I miss the best slots.", font=ImageFont.truetype(F_REG, 19), fill=(210, 234, 242, 195))
    return np.array(canvas.convert('RGB'))


def render_shot_07_08_09(t):
    """13.44 - 16.20s: Rooftop Cityscape -> Giant BEHIND-Subject TIME -> Seamless 180-deg Upside-Down Blue-Sky Flip BLOCK!"""
    if t < 14.72:
        # Shots #7 & #8: Rooftop -> Giant Mint TIME behind Ronin -> Rotate 0 -> 90 deg!
        tl = t - 13.44
        arr = zoom_crop_bg(_G['bg_rooftop'], zoom=1.02 + 0.06 * clamp01(tl / 1.28))
        canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

        # Giant behind-subject TIME rising from 13.84s!
        if t >= 13.84:
            tu = ease_out_cubic(clamp01((t - 13.84) / 0.34))
            draw_kinetic_word(canvas, "TIME", W * 0.5, 615 + (1.0 - tu) * 45, F_IMPACT, 480, C_MINT, t, 13.84, blur_in=10.0, pop_scale=False, dur_in=0.30)
            draw_kinetic_word(canvas, "by",   240, 645, F_BOLD, 68, C_WHITE, t, 13.94, shadow=True, dur_in=0.18)
            draw_kinetic_word(canvas, "the", 1680, 645, F_BOLD, 68, C_WHITE, t, 14.02, shadow=True, dur_in=0.18)
            draw_kinetic_word(canvas, "my node wakes up", W * 0.5, 295, F_BOLD, 74, C_WHITE, t, 14.12, blur_in=8.0, shadow=True, dur_in=0.24)

        # Ronin standing cleanly IN FRONT OF giant TIME on the brick parapet (lip-sync!)
        paste_centered(canvas, get_talking_character('ronin_happy', t, intensity=0.85), W * 0.5, 890, scale=0.38)
        draw_margin_credit(canvas, "Optimum  •  mump2p", dark_text=False, side_credits=True)
        rgb = np.array(canvas.convert('RGB'))

        # Seamless camera roll 0 -> 88 deg at end of Shot #8 (14.34 - 14.72s)!
        if t >= 14.34:
            ru = ease_in_cubic(clamp01((t - 14.34) / 0.38))
            rgb = zoom_crop_bg(rgb, zoom=1.0 + 0.38 * ru, rot_deg=88.0 * ru)
        return rgb
    else:
        # Shot #9 (14.72 - 16.20s): Seamless 92 -> 180 deg landing UPSIDE-DOWN in sunny blue sky & clouds (continuous living drift!)
        tl = t - 14.72
        u9 = clamp01(tl / 1.48)
        sky_base = _G['bg_sky_tall'][220:220 + H, :]
        sky_crop = zoom_crop_bg(sky_base, zoom=1.01 + 0.055 * u9, tx=-26.0 * u9, ty=-14.0 * u9)
        canvas = Image.fromarray(sky_crop, 'RGB').convert('RGBA')

        # Giant mint BLOCK rising BEHIND inverted Ronin!
        draw_kinetic_word(canvas, "BLOCK", W * 0.5, 655, F_IMPACT, 430, C_MINT, tl, 0.14, blur_in=10.0, pop_scale=False, dur_in=0.28)
        draw_kinetic_word(canvas, "that",         420, 445, F_BOLD, 76, C_WHITE, tl, 0.24, shadow=True, dur_in=0.20)
        draw_kinetic_word(canvas, "is",           340, 625, F_BOLD, 74, C_WHITE, tl, 0.42, shadow=True, dur_in=0.20)
        draw_kinetic_word(canvas, "already gone", 1430, 485, F_BOLD, 68, C_WHITE, tl, 0.62, blur_in=9.0, shadow=True, dur_in=0.28)

        # Ronin UPSIDE-DOWN at top looking at phone & talking with continuous subtle floating motion!
        r_bob = math.sin(tl * 4.2) * 10.0
        r_sway = math.sin(tl * 2.8) * 2.4
        paste_centered(canvas, get_talking_character('ronin_tired_phone', t, intensity=0.95), W * 0.5, 295 + r_bob, scale=0.72 + 0.02 * u9, angle_deg=180.0 + r_sway)
        draw_margin_credit(canvas, "Optimum  •  mump2p", dark_text=False, side_credits=True)
        rgb = np.array(canvas.convert('RGB'))

        if tl < 0.34:
            ru = 1.0 - ease_out_cubic(tl / 0.34)
            rgb = zoom_crop_bg(rgb, zoom=1.0 + 0.36 * ru, rot_deg=-86.0 * ru)
        return rgb


def render_shot_10_11(t):
    """16.20 - 18.84s: Sunlit Vintage Desk Calendar + Animated Hand-Drawn Red Marker Circle -> Crash Zoom 'MISSED yesterday.'!"""
    if t < 17.56:
        tl = t - 16.20
        u = clamp01(tl / 1.36)
        canvas = Image.fromarray(_G['bg_cal_desk'], 'RGB').convert('RGBA')
        cal = _G['cal_page'].copy()

        # Animated hand-drawn organic red Sharpie circle around date 17 (16.78 - 17.28s)!
        if t >= 16.78:
            cu = ease_out_cubic(clamp01((t - 16.78) / 0.48))
            cx17, cy17 = _G['cal_17']
            pts = []
            n_seg = max(2, int(cu * 72))
            for i in range(n_seg):
                ang = -math.pi * 0.65 + (i / 71.0) * (2.18 * math.pi)
                rx = 66.0 + 5.0 * math.sin(ang * 3.0)
                ry = 58.0 + 4.0 * math.cos(ang * 2.0)
                pts.append((cx17 + math.cos(ang) * rx, cy17 + math.sin(ang) * ry))
            if len(pts) >= 2:
                ImageDraw.Draw(cal).line(pts, fill=(192, 24, 34, 238), width=11, joint='curve')

        # Subtle calendar drop shadow on sunlit desk
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([70, 32, 1110, 1072], fill=(24, 14, 6, 130))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=22)))
        paste_centered(canvas, cal, 575, 540, scale=0.98 + 0.03 * u)

        # Right-side bold warm-gold editorial typography!
        draw_kinetic_word(canvas, "and    the",     1515, 215, F_BOLD,   58, C_WHITE,      tl, 0.08, blur_in=7.0, shadow=True, dur_in=0.24)
        draw_kinetic_word(canvas, "SLOT",           1515, 445, F_IMPACT, 275, C_PAPER_GOLD, tl, 0.36, pop_scale=True, shadow=True, dur_in=0.24)
        draw_kinetic_word(canvas, "DEADLINE",       1515, 705, F_IMPACT, 195, C_PAPER_GOLD, tl, 0.72, pop_scale=True, shadow=True, dur_in=0.24)
        draw_kinetic_word(canvas, "for that block", 1515, 865, F_BOLD,   54, C_WHITE,      tl, 0.96, shadow=True, dur_in=0.20)
        return np.array(canvas.convert('RGB'))
    else:
        # Shot #11 (17.56 - 18.84s): CRASH-ZOOM MACRO right onto red-circled '17' + 'was MISSED yesterday.'!
        tl = t - 17.56
        u = clamp01(tl / 1.28)
        cal = _G['cal_page'].copy()
        cx17, cy17 = _G['cal_17']
        pts = [(cx17 + math.cos(-math.pi * 0.65 + (i / 71.0) * 2.18 * math.pi) * (66 + 5 * math.sin(i * 0.3)),
                cy17 + math.sin(-math.pi * 0.65 + (i / 71.0) * 2.18 * math.pi) * (58 + 4 * math.cos(i * 0.2))) for i in range(72)]
        ImageDraw.Draw(cal).line(pts, fill=(192, 24, 34, 242), width=11, joint='curve')

        # Crop macro zoom centered tightly on '17' shifted left + smooth sunlit parchment veil on right half!
        cal_arr = np.array(cal.convert('RGB'))
        sc = lerp(4.65, 5.15, ease_out_cubic(u))
        M = np.array([[sc, 0, 560 - cx17 * sc], [0, sc, 540 - cy17 * sc]], dtype=np.float32)
        macro = cv2.warpAffine(cal_arr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        # Smooth sunlit parchment wash over right half (x > 870) so neighboring '18'/'19' never peek behind text!
        vx = np.clip((xx - 865.0) / 185.0, 0.0, 1.0)
        veil = vx * vx * (3.0 - 2.0 * vx)
        paper_bg = np.array([232.0, 204.0, 158.0], dtype=np.float32)[None, None, :]
        # Warm subtle radial parchment depth on right side
        paper_bg = paper_bg - np.clip((yy / H - 0.55) * 28.0, -10.0, 22.0)[:, :, None]
        macro = macro * (1.0 - veil[:, :, None]) + paper_bg * veil[:, :, None]
        # Warm golden sunset glow on top-left corner
        g_sun = np.exp(-(((xx - 160) / 520.0) ** 2 + ((yy - 160) / 420.0) ** 2))
        macro = np.clip(macro + g_sun[:, :, None] * np.array([54, 34, 12], dtype=np.float32), 0, 255).astype(np.uint8)
        canvas = Image.fromarray(macro, 'RGB').convert('RGBA')

        draw_kinetic_word(canvas, "was",        1505, 345, F_BOLD,   64,  (46, 30, 18),  tl, 0.06, dur_in=0.18)
        draw_kinetic_word(canvas, "MISSED",     1505, 535, F_IMPACT, 210, C_PAPER_GOLD,  tl, 0.18, pop_scale=True, shadow=True, dur_in=0.22)
        draw_kinetic_word(canvas, "yesterday.", 1505, 715, F_BOLD,   68,  (46, 30, 18),  tl, 0.45, dur_in=0.22)
        return np.array(canvas.convert('RGB'))


def render_shot_12(t):
    """18.84 - 21.12s: Backlit Industrial Loft Window Silhouette + Curved Mint Arc 'somewhere in there' + Giant BEHIND 'BUILDER'!"""
    tl = t - 18.84
    u = clamp01(tl / 2.28)
    arr = zoom_crop_bg(_G['bg_loft'], zoom=1.02 + 0.05 * u)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

    # 1. Giant BEHIND-SUBJECT typography on the bright frosted loft window!
    draw_kinetic_word(canvas, "I stopped", 585, 295, F_BOLD, 66, C_WHITE, tl, 0.85, shadow=True, dur_in=0.24)
    draw_kinetic_word(canvas, "being a",  1335, 295, F_BOLD, 66, C_WHITE, tl, 1.12, shadow=True, dur_in=0.24)
    draw_kinetic_word(canvas, "BUILDER",   960, 495, F_IMPACT, 310, C_MINT, tl, 1.38, blur_in=8.0, pop_scale=True, dur_in=0.26)

    # 2. Backlit Ronin Silhouette seated right on the loft wooden chair!
    paste_centered(canvas, _G['ronin_sil_loft'], 960, 725, scale=0.60)

    # 3. Signature upright concave curved mint arc sweeping across lower foreground ('somewhere' + 'in there,')!
    draw_curved_arc_text(canvas, "somewhere", 960, -185, 1140, 90.0, 14.0, F_BOLD, 132, C_MINT, tl, 0.15, dur_in=0.45, bottom_arc=True)
    draw_kinetic_word(canvas, "in",     495, 742, F_BOLD, 64, C_WHITE, tl, 0.48, shadow=True, dur_in=0.20)
    draw_kinetic_word(canvas, "there,", 655, 742, F_BOLD, 68, C_WHITE, tl, 0.62, shadow=True, dur_in=0.20)

    dr = ImageDraw.Draw(canvas)
    dr.text((1515, 42), "Prioritize building over waiting.\nFocus on shipping, accelerate the rest.",
            font=ImageFont.truetype(F_REG, 17), fill=(215, 232, 236, 185))
    return np.array(canvas.convert('RGB'))


def render_shot_13(t):
    """21.12 - 22.92s: Ghostly Multi-Screen Double-Exposure Latency Overload!"""
    tl = t - 21.12
    u = clamp01(tl / 1.80)
    # Dark moody warm-amber base + drifting ghostly double-exposure mainnet charts & Ronin face echoes!
    base = zoom_crop_bg(_G['bg_desk'], zoom=1.18 + 0.08 * u, tx=80)
    base = cv2.GaussianBlur(base, (0, 0), 9.0)
    canvas = Image.fromarray((base.astype(np.float32) * 0.65).astype(np.uint8), 'RGB').convert('RGBA')

    # Layer ghostly double-exposure drifting charts & alert feeds!
    paste_centered(canvas, _G['chart_spread'], 420 + u * 160, 420, scale=0.48, alpha=0.28, blur_px=3.5)
    paste_centered(canvas, _G['chart_slots'], 1460 - u * 150, 520, scale=0.50, alpha=0.26, blur_px=4.0)
    paste_centered(canvas, _G['ronin_tired_phone'], 1540 - u * 90, 560, scale=0.92, alpha=0.22, blur_px=6.0)
    # Center tilted smartphone with Ronin holding/scrolling
    paste_centered(canvas, _G['ronin_profile_phone'], 880 + u * 30, 610, scale=0.98, angle_deg=-4.0, alpha=0.92)
    # Foreground translucent feed veil (true double-exposure cinema aesthetic!)
    paste_centered(canvas, _G['chart_spread'], 960 - u * 120, 460, scale=0.68, alpha=0.16, blur_px=5.0)

    draw_kinetic_word(canvas, "and I",   340, 275, F_BOLD, 74, C_WHITE, tl, 0.08, angle_deg=-7.0, shadow=True, dur_in=0.20)
    draw_kinetic_word(canvas, "just",   1280, 290, F_BOLD, 120, C_MINT, tl, 0.30, shadow=True, dur_in=0.22)
    draw_kinetic_word(canvas, "let",    1540, 445, F_BOLD, 74, C_WHITE, tl, 0.48, shadow=True, dur_in=0.18)
    draw_kinetic_word(canvas, "latency", 510, 488, F_BOLD, 118, C_MINT, tl, 0.68, angle_deg=-8.0, blur_in=8.0, shadow=True, dur_in=0.24)
    draw_kinetic_word(canvas, "consume",1115, 588, F_BOLD, 122, C_WHITE,tl, 0.96, angle_deg=-5.0, shadow=True, dur_in=0.22)
    draw_kinetic_word(canvas, "me.",    1355, 765, F_BOLD, 124, C_WHITE,tl, 1.24, angle_deg=-6.0, shadow=True, dur_in=0.20)
    return np.array(canvas.convert('RGB'))


def render_shot_14_15(t):
    """22.92 - 24.76s: Fed-up Ronin throws laggy phone -> HARD GRAPHIC CUT: Spinning 3D Phone flying across 'OLD NODE AWAY.'!"""
    if t < 24.00:
        tl = t - 22.92
        u = clamp01(tl / 1.08)
        # Bright neutral living-room wall (lightened warm daylight grade of apartment)
        arr = zoom_crop_bg(_G['bg_cyan'], zoom=1.18 + 0.06 * u, tx=-120)
        arr = np.clip(arr.astype(np.float32) * np.array([1.85, 1.45, 1.35]) + 65.0, 0, 255).astype(np.uint8)
        canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

        # Dynamic wind-up & throw snap at end of Shot #14 + audio-driven talking lip-sync!
        swing = ease_in_cubic(clamp01((tl - 0.62) / 0.46))
        ronin_sp = get_talking_character('ronin_throw_phone', t, intensity=1.0)
        paste_centered(canvas, ronin_sp, 1160 + swing * 85, 600 - swing * 18, scale=0.92, angle_deg=-4.0 + swing * 18.0)
        draw_kinetic_word(canvas, "I threw", 385, 295, F_BOLD, 74, C_INK, tl, 0.08, dur_in=0.18)
        draw_kinetic_word(canvas, "So",      685, 495, F_BOLD, 215, C_MINT, tl, 0.25, pop_scale=True, shadow=True, dur_in=0.22)
        dr = ImageDraw.Draw(canvas)
        dr.text((1515, 44), "Drop legacy gossip bottlenecks.\nUpgrade to MIT RLNC.", font=ImageFont.truetype(F_REG, 18), fill=(36, 40, 46, 200))
        return np.array(canvas.convert('RGB'))
    else:
        # Shot #15 (24.00 - 24.76s): ICONIC GRAPHIC IMPACT CUT — Giant Mint 'OLD NODE AWAY.' + Spinning 3D Cutout Phone!
        tl = t - 24.00
        u = clamp01(tl / 0.76)
        bg_b = cv2.GaussianBlur(zoom_crop_bg(_G['bg_desk'], zoom=1.15), (0, 0), 16.0)
        bg_b = np.clip(bg_b.astype(np.float32) * 0.70, 0, 255).astype(np.uint8)
        canvas = Image.fromarray(bg_b, 'RGB').convert('RGBA')

        # Crisp single-hit micro punch ONLY on first 0.18s of impact cut (zero continuous shaking!)
        hit_u = max(0.0, 1.0 - tl / 0.18) ** 2.2
        draw_kinetic_word(canvas, "I threw my", 445, 215, F_BOLD,   74,  C_WHITE, tl, -0.05, shadow=True, dur_in=0.14)
        draw_kinetic_word(canvas, "OLD NODE",   960, 505, F_IMPACT, 375, C_MINT,  tl, -0.05, pop_scale=True, shadow=True, dur_in=0.18)
        draw_kinetic_word(canvas, "AWAY.",     1345, 845, F_BOLD_I, 182, C_WHITE, tl, 0.14, pop_scale=True, shadow=True, dur_in=0.18)

        # Spinning 3D smartphone cutout tumbling right across 'OLD NODE'!
        ph_x = lerp(1280, 935, ease_out_cubic(clamp01(u * 1.35)))
        ph_y = lerp(740, 515, ease_out_cubic(clamp01(u * 1.35)))
        ph_rot = lerp(-24.0, -78.0, ease_out_cubic(u))
        paste_centered(canvas, _G['phone_prop'], ph_x, ph_y, scale=lerp(0.86, 0.68, ease_out_cubic(u)), angle_deg=ph_rot)

        rgb = np.array(canvas.convert('RGB'))
        if hit_u > 0.02:
            sc = 1.0 + 0.028 * hit_u
            dx = math.sin(tl * 55.0) * 8.0 * hit_u
            M = np.array([[sc, 0, W * 0.5 * (1 - sc) + dx], [0, sc, H * 0.5 * (1 - sc)]], dtype=np.float32)
            rgb = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return rgb


def _render_optimum_hub_screen(tl_total, w_s=1360, h_s=820):
    """Renders the LIVE INTERACTIVE OPTIMUM HUB / mump2p WORKSPACE UI (Shots #16-#17) with real charts & Ronin+Optimum avatars!"""
    im = Image.new('RGBA', (w_s, h_s), (250, 251, 253, 255))
    dr = ImageDraw.Draw(im)

    # Top sleek dark title bar (inspired by Slack/Hub workspace)
    dr.rectangle([0, 0, w_s, 54], fill=(42, 22, 54, 255))
    dr.rounded_rectangle([w_s // 2 - 220, 12, w_s // 2 + 220, 42], radius=10, fill=(68, 42, 84, 255))
    f_top = ImageFont.truetype(F_SEMI, 17)
    dr.text((w_s // 2 - 120, 17), "Search Optimum Mainnet Hub", font=f_top, fill=(215, 205, 224, 230))

    # Left Sidebar (Deep Plum-Obsidian with Ronin + Optimum channels!)
    sb_w = 278
    dr.rectangle([0, 54, sb_w, h_s], fill=(56, 26, 66, 255))
    f_sb_h = ImageFont.truetype(F_BOLD, 22)
    f_sb   = ImageFont.truetype(F_SEMI, 18)
    dr.text((22, 74), "Optimum Studio", font=f_sb_h, fill=C_WHITE + (255,))
    dr.text((22, 126), "Channels", font=ImageFont.truetype(F_REG, 15), fill=(195, 175, 208, 200))
    for i, ch in enumerate(["# mainnet-p95", "# rlnc-coding", "# validators"]):
        dr.text((30, 154 + i * 32), ch, font=f_sb, fill=(224, 212, 232, 225))
    dr.text((22, 272), "Direct messages", font=ImageFont.truetype(F_REG, 15), fill=(195, 175, 208, 200))
    # Highlighted active channel: Optimum mump2p!
    dr.rounded_rectangle([12, 300, sb_w - 12, 342], radius=10, fill=(38, 122, 168, 255))
    dr.text((30, 310), "∞  Optimum mump2p", font=f_sb, fill=C_WHITE + (255,))
    dr.text((30, 354), "●  Ronin Node (You)", font=f_sb, fill=(224, 212, 232, 225))
    dr.text((30, 388), "●  MIT RLNC Engine", font=f_sb, fill=(224, 212, 232, 225))

    # Main Workspace Header
    dr.line([(sb_w, 114), (w_s, 114)], fill=(226, 228, 234, 255), width=2)
    dr.rounded_rectangle([sb_w + 26, 70, sb_w + 60, 102], radius=8, fill=(22, 28, 36, 255))
    paste_centered(im, _G['inf_white'], sb_w + 43, 86, scale=0.11)
    dr.text((sb_w + 72, 72), "Optimum mump2p", font=ImageFont.truetype(F_BOLD, 22), fill=(22, 24, 30, 255))
    dr.rounded_rectangle([sb_w + 298, 74, sb_w + 364, 98], radius=6, fill=(224, 248, 238, 255))
    dr.text((sb_w + 309, 77), "LIVE", font=ImageFont.truetype(F_MONO_B, 16), fill=(18, 148, 92, 255))
    dr.text((sb_w + 380, 76), "MIT RLNC Mesh Accelerator", font=ImageFont.truetype(F_REG, 17), fill=(118, 124, 136, 255))

    # Animated live messages & telemetry cards appearing cleanly across 24.76 -> 29.24s!
    f_name = ImageFont.truetype(F_BOLD, 19)
    f_time = ImageFont.truetype(F_REG, 15)
    f_msg  = ImageFont.truetype(F_REG, 19)
    mx = sb_w + 34

    # Message 1 (Ronin avatar + question, visible from start)
    paste_centered(im, _G['ronin_avatar'], mx + 24, 162, scale=0.10)
    dr.text((mx + 62, 138), "Ronin", font=f_name, fill=(24, 26, 32, 255))
    dr.text((mx + 128, 142), "9:41 AM", font=f_time, fill=(138, 144, 156, 255))
    dr.text((mx + 62, 166), "Morning! Our gossipsub P95 hit 391.9ms again — missing blocks.", font=f_msg, fill=(46, 50, 58, 255))

    # Message 2 (Optimum mump2p instant reply at tl_total >= 0.45s)
    if tl_total >= 0.45:
        m2u = ease_out_cubic(clamp01((tl_total - 0.45) / 0.30))
        y2 = 228 + (1.0 - m2u) * 18
        dr.rounded_rectangle([mx + 2, y2 + 4, mx + 46, y2 + 48], radius=10, fill=(20, 24, 34, 255))
        paste_centered(im, _G['inf_white'], mx + 24, y2 + 26, scale=0.13)
        dr.text((mx + 62, y2), "Optimum mump2p", font=f_name, fill=(24, 26, 32, 255))
        dr.text((mx + 235, y2 + 4), "APP  9:41 AM", font=f_time, fill=(18, 148, 92, 255))
        dr.text((mx + 62, y2 + 28), "Plugged into 27+ Ethereum validators. Switching your mesh to MIT RLNC.", font=f_msg, fill=(46, 50, 58, 255))

    # Message 3 — LIVE MAINNET BENCHMARK CARD WITH REAL OPTIMUM CHART (appears at tl_total >= 1.95s -> 26.71s!)
    if tl_total >= 1.95:
        m3u = ease_out_back(clamp01((tl_total - 1.95) / 0.34), s=1.12)
        y3 = 312 + (1.0 - m3u) * 24
        dr.rounded_rectangle([mx + 62, y3, w_s - 48, y3 + 210], radius=18,
                             fill=(248, 251, 252, 255), outline=(212, 222, 230, 255), width=2)
        dr.rectangle([mx + 62, y3 + 12, mx + 69, y3 + 198], fill=C_MINT + (255,))
        dr.text((mx + 88, y3 + 16), "Mainnet Telemetry • Slot #50,256", font=ImageFont.truetype(F_BOLD, 21), fill=(20, 24, 30, 255))
        dr.text((mx + 88, y3 + 48), "P95 Spread: 182.2ms vs 391.9ms (2.2x tighter)", font=ImageFont.truetype(F_SEMI, 19), fill=(18, 148, 92, 255))
        dr.text((mx + 88, y3 + 78), "93% Blocks First  •  $7.7B+ ETH Boosted  •  Zero Consensus Change", font=f_msg, fill=(76, 84, 96, 255))

        # Embed REAL crisp Optimum chart right inside the card!
        ch_im = _G['chart_spread'].copy()
        ch_im.thumbnail((320, 165), Image.LANCZOS)
        im.alpha_composite(ch_im, (w_s - ch_im.width - 72, int(y3 + 22)))

        # Interactive Deploy button + animated progress bar once clicked at tl_total >= 3.62s (t=28.38s)!
        clicked = tl_total >= 3.62
        btn_col = (24, 162, 102, 255) if not clicked else (18, 128, 80, 255)
        dr.rounded_rectangle([mx + 88, y3 + 128, mx + 224, y3 + 174], radius=10, fill=btn_col)
        f_btn = ImageFont.truetype(F_BOLD, 20)
        lbl_btn = "Deploy" if not clicked else "Deployed"
        tb_b = dr.textbbox((0, 0), lbl_btn, font=f_btn)
        dr.text((mx + 88 + (136 - (tb_b[2] - tb_b[0])) * 0.5, y3 + 139), lbl_btn, font=f_btn, fill=C_WHITE + (255,))
        dr.rounded_rectangle([mx + 238, y3 + 128, mx + 374, y3 + 174], radius=10, fill=(242, 244, 248, 255), outline=(206, 212, 220, 255), width=2)
        dr.text((mx + 256, y3 + 139), "View Hub", font=ImageFont.truetype(F_SEMI, 19), fill=(48, 54, 64, 255))

        if clicked:
            pu = ease_out_cubic(clamp01((tl_total - 3.62) / 0.72))
            dr.rounded_rectangle([mx + 394, y3 + 144, mx + 604, y3 + 158], radius=7, fill=(224, 234, 232, 255))
            dr.rounded_rectangle([mx + 394, y3 + 144, mx + 394 + int(210 * pu), y3 + 158], radius=7, fill=C_MINT + (255,))

    # Message 4 — Live RLNC Sparkline Card (appears at tl_total >= 2.85s -> 27.61s!)
    if tl_total >= 2.85:
        m4u = ease_out_cubic(clamp01((tl_total - 2.85) / 0.35))
        y4 = 548 + (1.0 - m4u) * 20
        dr.rounded_rectangle([mx + 62, y4, w_s - 48, y4 + 146], radius=18,
                             fill=(248, 252, 250, 255), outline=(194, 232, 214, 255), width=2)
        dr.text((mx + 88, y4 + 18), "Speedup verified: 2–4x Faster Propagation across Mainnet", font=ImageFont.truetype(F_BOLD, 20), fill=(18, 24, 30, 255))
        dr.text((mx + 88, y4 + 50), "234ms P95 Lead  •  3.44M ETH TVB  •  Drop-in libp2p layer", font=f_msg, fill=(84, 92, 102, 255))
        # Animated crisp mint rising sparkline drawing itself live (matching Bin Liu's green sparkline at 00:28!)
        sp_u = ease_out_cubic(clamp01((tl_total - 2.95) / 0.85))
        spts = [(w_s - 340 + i * 24, y4 + 108 - int((i ** 1.35) * 4.5 + math.sin(i * 1.1) * 8)) for i in range(12)]
        n_s = max(2, int(sp_u * len(spts)))
        dr.line(spts[:n_s], fill=(28, 198, 124, 255), width=5, joint='curve')
        dr.ellipse([spts[n_s - 1][0] - 6, spts[n_s - 1][1] - 6, spts[n_s - 1][0] + 6, spts[n_s - 1][1] + 6], fill=C_MINT + (255,))

    # Bottom message input bar
    dr.rounded_rectangle([mx, h_s - 76, w_s - 40, h_s - 20], radius=14, fill=C_WHITE + (255,), outline=(214, 218, 226, 255), width=2)
    dr.text((mx + 22, h_s - 58), "Message Optimum mump2p...", font=f_msg, fill=(148, 154, 166, 255))

    # Crisp interactive mouse pointer gliding to click 'Deploy' at tl_total = 3.62s!
    if tl_total >= 2.75:
        cu = ease_in_out_cubic(clamp01((tl_total - 2.75) / 0.85))
        px = lerp(mx + 420, mx + 154, cu)
        py = lerp(680, 464, cu)
        pts = [(px, py), (px, py + 32), (px + 9, py + 24), (px + 16, py + 36), (px + 21, py + 33), (px + 14, py + 21), (px + 24, py + 21)]
        dr.polygon(pts, fill=(18, 20, 24, 255), outline=C_WHITE + (255,))

    return im


def render_shot_16_17(t):
    """24.76 - 29.24s: Warm Brass-Lamp Moody Studio Desk -> Smooth Push-In to Live Interactive Optimum Hub Monitor!"""
    tl = t - 24.76
    # Build full 1920x1080 desk scene with sleek dark monitor sitting physically on the walnut desk!
    desk_canvas = Image.fromarray(_G['bg_desk'], 'RGB').convert('RGBA')
    dr = ImageDraw.Draw(desk_canvas)

    # Monitor stand & slim dark aluminum bezel positioned cleanly on center-right walnut desk!
    mx0, my0, mx1, my1 = 560, 108, 1740, 816
    # Contact shadow & sleek stand base
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([920, 895, 1380, 945], fill=(8, 4, 2, 165))
    desk_canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=16)))
    dr = ImageDraw.Draw(desk_canvas)
    dr.polygon([(1110, 810), (1190, 810), (1215, 916), (1085, 916)], fill=(38, 40, 46, 255))
    dr.rounded_rectangle([1010, 906, 1290, 924], radius=7, fill=(52, 54, 62, 255), outline=(92, 96, 106, 200), width=2)
    # Monitor bezel
    dr.rounded_rectangle([mx0 - 16, my0 - 16, mx1 + 16, my1 + 22], radius=22, fill=(18, 20, 24, 255), outline=(68, 72, 82, 255), width=3)

    # Composite live Optimum Hub UI right inside the monitor screen!
    scr_ui = _render_optimum_hub_screen(tl, w_s=1360, h_s=820).resize((mx1 - mx0, my1 - my0), Image.LANCZOS)
    desk_canvas.alpha_composite(scr_ui, (mx0, my0))

    # Subtle ambient warm lamp reflection on left bezel
    base_rgb = np.array(desk_canvas.convert('RGB'))

    # Smooth push-in camera zoom from full moody desk (24.76 - 26.48s) -> tight monitor demo (26.48 - 29.24s)!
    if t < 26.48:
        zu = ease_in_out_cubic(clamp01(tl / 1.72))
        zoom = lerp(1.00, 1.34, zu)
        tx = lerp(0.0, -210.0, zu)
        ty = lerp(0.0, 95.0, zu)
        out = zoom_crop_bg(base_rgb, zoom=zoom, tx=tx, ty=ty)
        cv_pil = Image.fromarray(out, 'RGB').convert('RGBA')
        # Positioned over the dark moody amber left desk side for 100% crisp contrast throughout entire zoom!
        draw_kinetic_word(cv_pil, "and",    255, 610, F_BOLD, 98,  C_WHITE, tl, 0.08, shadow=True, dur_in=0.22)
        draw_kinetic_word(cv_pil, "that's", 275, 725, F_BOLD, 122, C_WHITE, tl, 0.34, shadow=True, dur_in=0.22)
        draw_kinetic_word(cv_pil, "where",  285, 845, F_BOLD, 130, C_MINT,  tl, 0.62, blur_in=6.0, shadow=True, dur_in=0.24)
        dr2 = ImageDraw.Draw(cv_pil)
        dr2.text((78, 965), "Optimum mump2p — MIT RLNC Mesh\nLive across 27+ Ethereum validators.", font=ImageFont.truetype(F_REG, 18), fill=(235, 228, 220, 200))
        return np.array(cv_pil.convert('RGB'))
    else:
        t2 = t - 26.48
        u2 = clamp01(t2 / 2.76)
        zoom = lerp(1.34, 1.48, ease_out_cubic(u2))
        tx = lerp(-210.0, -265.0, ease_out_cubic(u2))
        ty = lerp(95.0, 90.0, ease_out_cubic(u2))
        out = zoom_crop_bg(base_rgb, zoom=zoom, tx=tx, ty=ty)
        cv_pil = Image.fromarray(out, 'RGB').convert('RGBA')
        # Sleek dark frosted editorial subtitle pill bar (zero collision with white UI input bar!)
        sub_y = 1008
        pill = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        p_w = 420 if t2 < 1.15 else 920
        ImageDraw.Draw(pill).rounded_rectangle([W * 0.5 - p_w * 0.5, sub_y - 34, W * 0.5 + p_w * 0.5, sub_y + 34],
                                               radius=22, fill=(14, 16, 22, 232), outline=(64, 228, 154, 115), width=2)
        cv_pil.alpha_composite(pill)
        if t2 < 1.15:
            draw_kinetic_word(cv_pil, "Plug in once,", W * 0.5, sub_y, F_BOLD, 34, C_WHITE, t2, 0.05, pop_scale=False, shadow=True, dur_in=0.18)
        else:
            draw_kinetic_word(cv_pil, "Plug in once, let MIT coding", 772, sub_y, F_BOLD, 34, C_WHITE, t2, 0.0, pop_scale=False, shadow=True, dur_in=0.05)
            draw_kinetic_word(cv_pil, "accelerate your mesh.", 1185, sub_y, F_BOLD, 34, C_MINT, t2, 1.18, blur_in=6.0, pop_scale=False, shadow=True, dur_in=0.24)
        return np.array(cv_pil.convert('RGB'))


def render_shot_18(t):
    """29.24 - 32.76s: Warm Cozy Bookshelf Studio Hero — OPTIMUM MASCOT Presenting + Shoulder-Hugging Curved Arc Text!"""
    tl = t - 29.24
    u = clamp01(tl / 3.52)
    arr = zoom_crop_bg(_G['bg_studio'], zoom=1.01 + 0.04 * u)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

    # OPTIMUM CYBER-SAMURAI WARM PRESENTER HERO (anchored flush to bottom + 60fps Audio-Driven Pixar 3D Lip-Sync!)
    open_v, _ = get_lipsync_state(t)
    bob = math.sin(tl * 2.8) * 4.5 - open_v * 4.0
    tilt = math.sin(tl * 1.9) * 1.5 + math.sin(tl * 9.5) * 0.7 * open_v
    opt_sp = get_talking_character('optimum_warm', t, intensity=1.08)
    paste_centered(canvas, opt_sp, W * 0.5, 650 + bob, scale=0.89 * (1.0 + 0.008 * open_v), angle_deg=tilt)

    # SIGNATURE OPTICALLY-KERNED SHOULDER-HUGGING ARC TYPOGRAPHY (0% helmet overlap!)
    # Left shoulder arc (29.55s): "encodes" + curved mint "SHARDS,"
    draw_kinetic_word(canvas, "encodes", 515, 315, F_BOLD, 46, C_WHITE, tl, 0.25, angle_deg=34.0, shadow=True, dur_in=0.20)
    draw_curved_arc_text(canvas, "SHARDS,", 925, 860, 565, -130.0, 7.0, F_BOLD, 122, C_MINT, tl, 0.42, dur_in=0.40)

    # Right shoulder arc (30.55s): "accelerates" + curved mint "BLOCKS,"
    draw_kinetic_word(canvas, "accelerates", 1415, 315, F_BOLD, 44, C_WHITE, tl, 1.32, angle_deg=-34.0, shadow=True, dur_in=0.20)
    draw_curved_arc_text(canvas, "BLOCKS,", 995, 860, 565, -36.0, 7.0, F_BOLD, 122, C_MINT, tl, 1.48, dur_in=0.40)

    # Lower-right nested concentric curved accent (31.55s): "scales Ethereum." cleanly inside frame!
    draw_curved_arc_text(canvas, "scales Ethereum.", 985, 850, 415, -18.0, 3.0, F_BOLD, 44, C_WHITE, tl, 2.38, dur_in=0.38)
    return np.array(canvas.convert('RGB'))


def render_shot_19_20(t):
    """32.76 - 36.48s: Backlit Modern Glass Window DUO Stand-Up & Walk-Off Reveal ('SPEED PROBLEM' -> 'Optimum.')!"""
    tl = t - 32.76
    u = clamp01(tl / 3.72)
    arr = zoom_crop_bg(_G['bg_win_duo'], zoom=1.02 + 0.14 * u, tx=-58.0 * u, ty=18.0 * u)
    canvas = Image.fromarray(arr, 'RGB').convert('RGBA')

    if t < 34.72:
        # Shot #19: Turns out Ethereum never had a SPEED PROBLEM (smooth cinema dolly + living backlit talking Duo!)
        t1 = tl
        d_sc = 1.0 + 0.032 * clamp01(t1 / 1.96)
        txt_l = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        draw_kinetic_word(txt_l, "turns out",           340, 225, F_BOLD, 66, C_WHITE, t1, 0.08, shadow=True, dur_in=0.22)
        draw_kinetic_word(txt_l, "Ethereum never had a", 650, 315, F_BOLD, 56, C_WHITE, t1, 0.42, shadow=True, dur_in=0.24)
        draw_kinetic_word(txt_l, "SPEED",               515, 545, F_IMPACT, 275, C_MINT, t1, 0.72, blur_in=6.0, pop_scale=True, dur_in=0.26)
        draw_kinetic_word(txt_l, "PROBLEM",             515, 810, F_IMPACT, 245, C_MINT, t1, 0.96, blur_in=6.0, pop_scale=True, dur_in=0.26)
        paste_centered(canvas, txt_l, W * 0.5, H * 0.5, scale=d_sc)

        # Backlit DUO (Optimum + Ronin) rising with living lip-sync & natural handheld dolly parallax (0% chest holes!)
        rise = ease_out_cubic(clamp01(t1 / 0.85))
        bob_o = math.sin(t1 * 4.5) * 9.0
        bob_r = math.sin(t1 * 4.5 + 1.1) * 9.0
        sway_o = math.sin(t1 * 3.0) * 2.4
        sway_r = -math.sin(t1 * 3.0 + 0.6) * 2.4
        opt_b = get_talking_character('optimum_backlit', t, intensity=0.95)
        ron_b = get_talking_character('ronin_backlit', t, intensity=0.90)
        paste_centered(canvas, opt_b, 1285 - t1 * 24.0, lerp(785, 675, rise) + bob_o, scale=0.65 + 0.025 * t1, angle_deg=sway_o)
        paste_centered(canvas, ron_b, 1565 - t1 * 24.0, lerp(805, 685, rise) + bob_r, scale=0.65 + 0.025 * t1, angle_deg=sway_r)
    else:
        # Shot #20 (34.72 - 36.48s): DUO walks smoothly off right revealing glowing mint 'Optimum.'!
        t2 = t - 34.72
        wu = ease_in_out_cubic(clamp01(t2 / 1.55))
        draw_kinetic_word(canvas, "It just didn't have", 495, 425, F_BOLD, 66, C_WHITE, t2, 0.06, shadow=True, dur_in=0.24)
        # Glowing mint 'Optimum.' rising behind the departing silhouettes!
        draw_kinetic_word(canvas, "Optimum.", 615, 645, F_BOLD, 245, C_MINT, t2, 0.34, blur_in=12.0, pop_scale=False, shadow=True, dur_in=0.38)
        paste_centered(canvas, get_talking_character('optimum_backlit', t, intensity=0.85), lerp(1238, 1980, wu), 675 + abs(math.sin(t2 * 9.0)) * 12, scale=0.70)
        paste_centered(canvas, get_talking_character('ronin_backlit',   t, intensity=0.85), lerp(1518, 2240, wu), 685 + abs(math.sin(t2 * 9.0 + 1.2)) * 12, scale=0.70)
    return np.array(canvas.convert('RGB'))


def render_shot_21(t):
    """36.48 - 41.32s: Sunny Blue Sky & Fluffy Clouds DUO FINALE + Subpixel Smooth Sky Tilt-Up CTA ('getoptimum.xyz')!"""
    tl = t - 36.48
    u = clamp01(tl / 4.84)

    # Subpixel smooth vertical camera TILT-UP + gentle continuous cloud drift all the way to 41.32s (0% frozen frames!)
    tilt_u = ease_in_out_cubic(clamp01((tl - 0.48) / 2.35))
    drift_u = clamp01((tl - 2.20) / 2.64)
    y_sub = max(0.0, lerp(360.0, 96.0, tilt_u) - drift_u * 88.0)
    z_sky = 1.0 + 0.075 * drift_u
    M_sky = np.array([[z_sky, 0.0, W * 0.5 * (1.0 - z_sky) - 54.0 * drift_u],
                      [0.0, z_sky, -y_sub * z_sky]], dtype=np.float32)
    sky_view = cv2.warpAffine(_G['bg_sky_tall'], M_sky, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    canvas = Image.fromarray(sky_view, 'RGB').convert('RGBA')

    # 1. HAPPY DUO (OPTIMUM + RONIN PEACE SIGN!) speaking joyfully in bright sunlight, cleanly BELOW sky headline!
    duo_y_off = tilt_u * 920.0
    if duo_y_off < 840:
        bob1 = math.sin(tl * 3.2) * 5.0
        bob2 = math.sin(tl * 3.2 + 0.8) * 5.0
        opt_h = get_talking_character('optimum_hero', t, intensity=1.0)
        ron_h = get_talking_character('ronin_happy', t, intensity=0.95)
        paste_centered(canvas, opt_h, 775, 835 + duo_y_off + bob1, scale=0.68, angle_deg=-2.0 + math.sin(tl * 2.0) * 1.5)
        paste_centered(canvas, ron_h, 1145, 835 + duo_y_off + bob2, scale=0.70, angle_deg=2.0 - math.sin(tl * 2.0) * 1.5)

    # 2. First Sky Beat (37.08 - 39.04s): "Now it's live across Mainnet." -> finishes fading COMPLETELY before Visit!
    if 0.60 <= tl <= 2.58:
        fade1 = 1.0 - ease_in_cubic(clamp01((tl - 2.08) / 0.48))
        bl_out = 10.0 * ease_in_cubic(clamp01((tl - 2.08) / 0.48))
        if fade1 > 0.02:
            l1 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            draw_kinetic_word(l1, "Now it's",    845, 195, F_BOLD, 74, C_WHITE, tl, 0.62, shadow=True, dur_in=0.22)
            draw_kinetic_word(l1, "live across", 885, 274, F_BOLD, 74, C_WHITE, tl, 0.82, shadow=True, dur_in=0.22)
            draw_curved_arc_text(l1, "Mainnet.", 960, 1145, 730, -90.0, 6.0, F_BOLD, 158, C_MINT, tl, 1.04, dur_in=0.36)
            paste_centered(canvas, l1, W * 0.5, H * 0.5, alpha=fade1, blur_px=bl_out)

    # 3. Final Hero CTA Beat (39.14 - 41.32s): Zero overlap with Mainnet., framed high in living drifting cobalt sky!
    if tl >= 2.66:
        tc = tl - 2.66
        cta_l = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        draw_kinetic_word(cta_l, "Visit",             745, 275, F_BOLD, 88,  C_WHITE, tc, 0.02, shadow=True, dur_in=0.22)
        draw_kinetic_word(cta_l, '"getoptimum.xyz"',  960, 425, F_BOLD, 152, C_MINT,  tc, 0.18, angle_deg=6.0, pop_scale=True, shadow=True, dur_in=0.28)
        draw_kinetic_word(cta_l, "to accelerate.",   1135, 565, F_BOLD, 66,  C_WHITE, tc, 0.54, shadow=True, dur_in=0.24)
        # Official white Optimum wordmark lockup with soft dark-navy drop shadow in deep cobalt sky!
        lu = ease_out_cubic(clamp01((tc - 0.78) / 0.38))
        if lu > 0.01:
            paste_centered(cta_l, _G['wordmark_shadow'], W * 0.5 + 3, 700, scale=0.48, alpha=0.52 * lu, blur_px=6.0)
            paste_centered(cta_l, _G['wordmark_white'],  W * 0.5,     695, scale=0.48, alpha=0.96 * lu)
        # Continuous subtle cinematic push-in scale on CTA lockup (1.00 -> 1.045) so every frame breathes!
        cta_sc = 1.0 + 0.045 * clamp01(tc / 2.18)
        paste_centered(canvas, cta_l, W * 0.5, H * 0.5, scale=cta_sc)

    draw_margin_credit(canvas, "", dark_text=False, side_credits=True)

    # Gentle clean fade-out only on the final 0.25s
    rgb = np.array(canvas.convert('RGB'))
    if tl > 4.58:
        fo = ease_in_cubic(clamp01((tl - 4.58) / 0.26))
        rgb = (rgb.astype(np.float32) * (1.0 - fo) + np.array([12, 16, 22], dtype=np.float32) * fo).astype(np.uint8)
    return rgb


def render_frame(fi):
    t = fi / float(FPS)
    if t < 3.16:
        return render_shot_01(t)
    elif t < 4.60:
        return render_shot_02(t)
    elif t < 5.36:
        return render_shot_03(t)
    elif t < 8.00:
        return render_shot_04(t)
    elif t < 11.52:
        return render_shot_05(t)
    elif t < 13.44:
        return render_shot_06(t)
    elif t < 16.20:
        return render_shot_07_08_09(t)
    elif t < 18.84:
        return render_shot_10_11(t)
    elif t < 21.12:
        return render_shot_12(t)
    elif t < 22.92:
        return render_shot_13(t)
    elif t < 24.76:
        return render_shot_14_15(t)
    elif t < 29.24:
        return render_shot_16_17(t)
    elif t < 32.76:
        return render_shot_18(t)
    elif t < 36.48:
        return render_shot_19_20(t)
    else:
        return render_shot_21(t)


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
            ('P01_S01_Overhead',   2.10),
            ('P02_S02_VelvetUI',   4.32),
            ('P03_S04_YellowSil',  6.15),
            ('P04_S04_PixelWipe',  6.38),
            ('P05_S04_MintSil',    7.72),
            ('P06_S05_PersianRug', 9.45),
            ('P07_S06_CyanCards', 13.10),
            ('P08_S08_Rooftop',   14.32),
            ('P09_S09_SkyFlip',   15.65),
            ('P10_S10_Calendar',  17.35),
            ('P11_S11_Macro17',   18.30),
            ('P12_S12_LoftSil',   20.65),
            ('P13_S15_ThrowNode', 24.42),
            ('P14_S17_OptHubUI',  28.65),
            ('P15_S18_OptArcTxt', 32.25),
            ('P16_S21_SkyDuoCTA', 37.90),
            ('P17_S20_DuoWalk',   35.60),
            ('P18_S21_FinalCTA',  40.40),
        ]
        thumbs = []
        for name, ts in tests:
            fi = min(N_FRAMES - 1, int(round(ts * FPS)))
            rgb = render_frame(fi)
            cv2.imwrite(os.path.join(PREV_DIR, f'{name}.png'), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
            th = cv2.resize(rgb, (480, 270), interpolation=cv2.INTER_AREA)
            cv2.rectangle(th, (0, 0), (280, 24), (12, 12, 16), -1)
            cv2.putText(th, f'{name} ({ts:.2f}s)', (6, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (248, 249, 250), 1, cv2.LINE_AA)
            thumbs.append(th)
        cols, rows = 6, 3
        sheet = np.zeros((rows * 270, cols * 480, 3), dtype=np.uint8)
        for i, th in enumerate(thumbs):
            r, c = divmod(i, cols)
            sheet[r * 270:(r + 1) * 270, c * 480:(c + 1) * 480] = th
        sp = os.path.join(PREV_DIR, 'CHECKPOINT2_HYPERFRAMES_18PREVIEWS.jpg')
        cv2.imwrite(sp, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])
        print(f"Saved {sp}")
        return

    print(f"Rendering Optimum HyperFrames Duo {N_FRAMES} frames ({DUR:.3f}s @ {FPS}fps, {W}x{H}) with {args.workers} CPU-Safe workers...")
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
    print(f"DONE! Full HD 60fps VideoOnly -> {VIDEO_ONLY} in {time.time()-t0:.1f}s")


if __name__ == '__main__':
    main()
