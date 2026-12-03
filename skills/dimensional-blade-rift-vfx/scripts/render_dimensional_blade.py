"""
Optimum Cyber-Aether Blade — 1920x1080 @ 60fps (14.60s / 876 frames)
Zero-Defect Studio VFX Renderer v2 (Polished post-Checkpoint-2 Audit — CPU-Safe Multi-Core)
"""
import os, sys, math, time, argparse, subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 60.0
TOTAL_FRAMES = 876  # 14.60s exact

ASSET_DIR = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Blade'
WORK_DIR  = r'C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f\scratch\optimum_render'
os.makedirs(WORK_DIR, exist_ok=True)

# === REDESIGNED OPTIMUM CYBER-AETHER PALETTE (BGR for OpenCV) ===
PAPER_BGR      = np.array([248, 242, 237], dtype=np.float32)  # #EDF2F8 Cool Platinum Paper
VOID_BGR       = np.array([18, 8, 5], dtype=np.float32)       # #050812 Deep Obsidian Void
CYAN_BGR       = (255, 240, 0)                                # #00F0FF Electric Hyper-Cyan
CYAN_DEEP_BGR  = (235, 165, 0)                                # #00A5EB Deep Cyber Cyan
LIME_BGR       = (46, 255, 168)                               # #A8FF2E Neon Acid-Lime
LAV_BGR        = (255, 155, 185)                              # #B99BFF Cyber Pastel-Lavender
VIOLET_BGR     = (255, 85, 125)                               # #7D55FF Deep Cyber Violet
ICE_BGR        = (255, 255, 242)                              # #F2FFFF Ice-White Plasma Core
INK_BGR        = (30, 20, 14)                                 # #0E141E Obsidian Ink

def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)

def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)

def ease_out_cubic(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3

def ease_in_cubic(t):
    t = clamp(t)
    return t ** 3

def ease_out_expo(t):
    t = clamp(t)
    return 1.0 if t >= 1.0 else 1.0 - (2.0 ** (-10.0 * t))

def ease_out_back(t, s=1.55):
    t = clamp(t)
    u = t - 1.0
    return 1.0 + (s + 1.0) * (u ** 3) + s * (u ** 2)

def lerp(a, b, t):
    return a + (b - a) * t

def inv_lerp(a, b, x):
    if abs(b - a) < 1e-9:
        return 0.0
    return clamp((x - a) / (b - a))


_CACHE = {}

def load_font(name, size):
    p = os.path.join(r'C:\Windows\Fonts', name)
    if not os.path.exists(p):
        p = os.path.join(r'C:\Windows\Fonts', 'segoeuib.ttf')
    return ImageFont.truetype(p, size)

def make_paper_bg():
    rng = np.random.default_rng(42)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.5)
    ny = (yy - H * 0.5) / (H * 0.5)
    vign = 1.0 - 0.045 * (nx * nx + ny * ny)
    base = np.empty((H, W, 3), dtype=np.float32)
    base[:, :, 0] = PAPER_BGR[0] * vign
    base[:, :, 1] = PAPER_BGR[1] * vign
    base[:, :, 2] = PAPER_BGR[2] * vign
    noise = rng.normal(0.0, 1.8, (H // 2, W // 2, 1)).astype(np.float32)
    noise = cv2.resize(noise, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
    base += noise
    dots = ((np.arange(H) % 48 == 0)[:, None]) & ((np.arange(W) % 48 == 0)[None, :])
    base[dots] -= np.array([10.0, 12.0, 14.0], dtype=np.float32)
    wash = np.exp(-((nx - 0.55) ** 2 + (ny + 0.45) ** 2) * 1.4)
    base[:, :, 0] += wash * 5.0
    base[:, :, 1] += wash * 2.0
    return np.clip(base, 0, 255).astype(np.float32)

def make_void_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.5)
    ny = (yy - H * 0.5) / (H * 0.5)
    glow = np.exp(-(nx * nx + ny * ny) * 1.8)
    base = np.empty((H, W, 3), dtype=np.float32)
    base[:, :, 0] = VOID_BGR[0] + glow * 16.0
    base[:, :, 1] = VOID_BGR[1] + glow * 8.0
    base[:, :, 2] = VOID_BGR[2] + glow * 3.0
    return base

def make_halftone_field():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = math.radians(32.0)
    ca, sa = math.cos(ang), math.sin(ang)
    rx = xx * ca - yy * sa
    ry = xx * sa + yy * ca
    cell = 15.0
    fx = (rx % cell) / cell - 0.5
    fy = (ry % cell) / cell - 0.5
    dot_r = np.sqrt(fx * fx + fy * fy) / 0.7071
    rng = np.random.default_rng(777)
    n1 = cv2.resize(rng.random((27, 48), dtype=np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(rng.random((54, 96), dtype=np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    cloud = 0.65 * n1 + 0.35 * n2
    slope = -0.30
    cy_line = H * 0.50 + slope * (xx - W * 0.50)
    dist_line = np.abs(yy - cy_line) / (H * 0.62)
    return dot_r.astype(np.float32), cloud.astype(np.float32), dist_line.astype(np.float32)

def make_hud_badge(logo_rgba, dark_mode=False):
    bw, bh = 540, 175
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    l_rgb = cv2.cvtColor(logo_rgba, cv2.COLOR_BGRA2RGBA)
    l_pil = Image.fromarray(l_rgb)
    l_h = 46
    l_w = int(l_pil.width * (l_h / l_pil.height))
    l_pil = l_pil.resize((l_w, l_h), Image.Resampling.LANCZOS)

    if not dark_mode:
        dr.rounded_rectangle([8, 8, 8 + l_w + 26, 8 + l_h + 16], radius=14, fill=(14, 19, 34, 238), outline=(0, 210, 235, 225), width=2)
        im.alpha_composite(l_pil, (21, 16))
        tx_x = 8 + l_w + 42
        title_col = (14, 20, 36, 255)
        sub_col   = (70, 92, 122, 235)
        pill_bg   = (14, 20, 36, 245)
        pill_txt  = (0, 242, 255, 255)
        pill_acc  = (168, 255, 46, 255)
    else:
        dr.rounded_rectangle([8, 8, 8 + l_w + 26, 8 + l_h + 16], radius=14, fill=(10, 20, 38, 210), outline=(0, 240, 255, 230), width=2)
        im.alpha_composite(l_pil, (21, 16))
        tx_x = 8 + l_w + 42
        title_col = (242, 250, 255, 255)
        sub_col   = (165, 205, 235, 235)
        pill_bg   = (0, 230, 255, 240)
        pill_txt  = (8, 14, 26, 255)
        pill_acc  = (168, 255, 46, 255)

    f_big   = load_font('AGENCYB.TTF', 40)
    f_pill  = load_font('bahnschrift.ttf', 26)
    f_micro = load_font('OCRAEXT.TTF', 15)

    dr.text((tx_x, 12), 'OPTIMUM', font=f_big, fill=title_col)
    dr.text((tx_x + 2, 54), 'AETHER BLADE // PROTO-01', font=f_micro, fill=sub_col)

    py0, py1 = 84, 128
    dr.rounded_rectangle([8, py0, 276, py1], radius=6, fill=pill_bg)
    dr.rectangle([8, py0, 15, py1], fill=pill_acc)
    dr.text((28, py0 + 8), 'CYBER  ·  RIFT', font=f_pill, fill=pill_txt)

    for k in range(5):
        cx = 292 + k * 14
        col = (0, 225, 255, 220) if k < 3 else (168, 255, 46, 220)
        dr.ellipse([cx, py0 + 18, cx + 6, py0 + 24], fill=col)

    dr.text((10, 138), 'OVERDRIVE  //  DIMENSION SEVER', font=f_micro, fill=sub_col)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)

def make_optimum_seal_stamp(logo_rgba):
    sw, sh = 410, 410
    im = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    m = 16
    dr.rounded_rectangle([m, m, sw - m, sh - m], radius=28, fill=(10, 15, 28, 250), outline=(0, 232, 255, 255), width=9)
    dr.rounded_rectangle([m + 14, m + 14, sw - m - 14, sh - m - 14], radius=18, outline=(168, 255, 46, 225), width=3)

    for (cx, cy) in [(m+28, m+28), (sw-m-28, m+28), (m+28, sh-m-28), (sw-m-28, sh-m-28)]:
        dr.ellipse([cx-5, cy-5, cx+5, cy+5], fill=(0, 240, 255, 255))

    f_top  = load_font('OCRAEXT.TTF', 18)
    f_main = load_font('AGENCYB.TTF', 60)
    f_sub  = load_font('bahnschrift.ttf', 23)

    dr.text((sw // 2, 54), 'PROTOCOL // 01', font=f_top, fill=(168, 255, 46, 245), anchor='mm')

    l_rgb = cv2.cvtColor(logo_rgba, cv2.COLOR_BGRA2RGBA)
    l_pil = Image.fromarray(l_rgb)
    l_w = 266
    l_h = int(l_pil.height * (l_w / l_pil.width))
    l_pil = l_pil.resize((l_w, l_h), Image.Resampling.LANCZOS)

    halo = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([sw//2 - 135, 86, sw//2 + 135, 242], fill=(0, 240, 255, 64))
    im = Image.alpha_composite(im, halo)
    im.alpha_composite(l_pil, ((sw - l_w) // 2, 168 - l_h // 2))

    dr = ImageDraw.Draw(im)
    dr.text((sw // 2, 282), 'OPTIMUM', font=f_main, fill=(242, 250, 255, 255), anchor='mm')
    dr.rectangle([sw//2 - 102, 316, sw//2 + 102, 320], fill=(0, 240, 255, 245))
    dr.text((sw // 2, 344), 'AETHER BLADE', font=f_sub, fill=(185, 160, 255, 255), anchor='mm')

    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)

def make_cyber_iris_texture(size=640):
    """Hyper-detailed electric-cyan, deep sapphire & neon-lime Cyber-Aether Iris (zero magenta tint!)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = cy = size * 0.5
    dx = (xx - cx) / (size * 0.5)
    dy = (yy - cy) / (size * 0.5)
    r = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)

    # Fine multi-harmonic anime radial iris fibers
    fib = (
        0.42 * np.sin(ang * 38.0 + r * 9.0) +
        0.33 * np.sin(ang * 89.0 - r * 15.0) +
        0.25 * np.cos(ang * 157.0 + r * 24.0)
    )
    fib = np.clip(0.55 + 0.45 * fib, 0.0, 1.0)
    # Dark deep-sapphire limbal edge + electric cyan body + hot cyan-lime core ring
    radial_body = np.exp(-((r - 0.50) ** 2) / 0.14) * 1.12 + np.exp(-((r - 0.25) ** 2) / 0.03) * 0.95
    limbal = np.clip((0.97 - r) / 0.15, 0.0, 1.0)
    limbal_dark = 1.0 - 0.65 * np.exp(-((r - 0.92) ** 2) / 0.008)
    intensity = np.clip((0.26 + 0.90 * fib) * radial_body * limbal * limbal_dark, 0.0, 1.65)

    # Subtle cyber HUD reticle rings inside iris
    reticle = (
        np.exp(-((r - 0.74) ** 2) / 0.00018) * 0.60 +
        np.exp(-((r - 0.54) ** 2) / 0.00014) * (0.5 + 0.5 * np.sign(np.sin(ang * 16.0))) * 0.50
    )

    bgr = np.zeros((size, size, 3), dtype=np.float32)
    lime_zone = np.exp(-((r - 0.30) ** 2) / 0.025) * np.clip(fib, 0.0, 1.0)
    deep_blue = np.exp(-((r - 0.80) ** 2) / 0.04) * limbal

    # Pure Optimum Cyber Cyan + Neon Lime + Deep Sapphire (ZERO pink/magenta!)
    bgr[:, :, 0] = np.clip(intensity * 255.0 + deep_blue * 165.0 + reticle * 255.0, 0, 255)  # B
    bgr[:, :, 1] = np.clip(intensity * 228.0 + lime_zone * 120.0 + deep_blue * 65.0 + reticle * 240.0, 0, 255) # G
    bgr[:, :, 2] = np.clip(intensity * 18.0  + lime_zone * 130.0 + reticle * 60.0, 0, 255) # R

    hot = np.clip((intensity - 1.02) * 2.1, 0.0, 1.0)
    bgr[:, :, 0] = np.clip(bgr[:, :, 0] + hot * 210.0, 0, 255)
    bgr[:, :, 1] = np.clip(bgr[:, :, 1] + hot * 220.0, 0, 255)
    bgr[:, :, 2] = np.clip(bgr[:, :, 2] + hot * 195.0, 0, 255)

    # Top eyelid cast shadow gradient for authentic 3D eyeball depth!
    top_sh = np.clip((dy + 0.65) / 0.65, 0.38, 1.0)
    bgr *= top_sh[:, :, None]

    alpha = np.clip((0.98 - r) / 0.035, 0.0, 1.0)
    return np.dstack([bgr, alpha * 255.0]).astype(np.uint8)

def init_cache():
    if _CACHE:
        return _CACHE
    names = [
        'pose_01_iaijutsu_draw',
        'pose_02_air_slash',
        'pose_03_shoulder_swagger',
        'pose_04_hero_finish',
        'cyber_blade_unsheathed',
        'cyber_scabbard_clean',
        'optimum_logo_3d_clean',
    ]
    for n in names:
        p = os.path.join(ASSET_DIR, f'{n}.png')
        im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if im is None:
            raise FileNotFoundError(p)
        _CACHE[n] = im

    _CACHE['paper_bg']  = make_paper_bg()
    _CACHE['void_bg']   = make_void_bg()
    _CACHE['ht_dot'], _CACHE['ht_cloud'], _CACHE['ht_line'] = make_halftone_field()
    _CACHE['hud_light'] = make_hud_badge(_CACHE['optimum_logo_3d_clean'], dark_mode=False)
    _CACHE['hud_dark']  = make_hud_badge(_CACHE['optimum_logo_3d_clean'], dark_mode=True)
    _CACHE['seal']      = make_optimum_seal_stamp(_CACHE['optimum_logo_3d_clean'])
    _CACHE['iris']      = make_cyber_iris_texture(640)

    # Sub-pixel exact sheathed cyber sword assembly:
    # Measured: blade shaft y_mid=110.0, crossguard x=383; scabbard locket y_mid=85.5, left mouth x=21
    bld = _CACHE['cyber_blade_unsheathed']
    scb = _CACHE['cyber_scabbard_clean']
    cw, ch = 1440, 310
    sheathed = np.zeros((ch, cw, 4), dtype=np.uint8)
    bh, bw = bld.shape[:2]
    b_crop = bld[:, :440]  # hilt + full infinity crossguard, cleanly tucked before scabbard
    bx0, by0 = 32, 34      # blade shaft centerline sits at y = 34 + 110 = 144
    sheathed[by0:by0+bh, bx0:bx0+b_crop.shape[1]] = b_crop

    sh, sw = scb.shape[:2]
    sy0 = int(round(by0 + 110.0 - 85.5))  # scabbard locket centerline EXACTLY at y = 144!
    sx0 = bx0 + 392                       # scabbard mouth sits flush against infinity crossguard back edge!
    dst = sheathed[sy0:sy0+sh, sx0:sx0+sw].astype(np.float32)
    src = scb.astype(np.float32)
    sa = src[:, :, 3:4] / 255.0
    da = dst[:, :, 3:4] / 255.0
    out_a = sa + da * (1.0 - sa)
    out_rgb = np.where(out_a > 1e-4, (src[:, :, :3] * sa + dst[:, :, :3] * da * (1.0 - sa)) / np.maximum(out_a, 1e-4), 0.0)
    sheathed[sy0:sy0+sh, sx0:sx0+sw, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    sheathed[sy0:sy0+sh, sx0:sx0+sw, 3]  = np.clip(out_a[:, :, 0] * 255.0, 0, 255).astype(np.uint8)
    _CACHE['cyber_sword_sheathed'] = sheathed
    return _CACHE


# === COMPOSITING PRIMITIVES ===
def blit_rgba_transformed(canvas_f, rgba, cx, cy, scale=1.0, angle_deg=0.0, alpha_mul=1.0,
                          tint_bgr=None, flip_x=False, add_mode=False, clip_halfplane=None):
    if alpha_mul <= 0.004 or scale <= 0.005:
        return
    src = cv2.flip(rgba, 1) if flip_x else rgba
    sh, sw = src.shape[:2]

    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad) * scale, math.sin(rad) * scale
    M = np.array([
        [ca,  sa, cx - (ca * sw * 0.5 + sa * sh * 0.5)],
        [-sa, ca, cy - (-sa * sw * 0.5 + ca * sh * 0.5)]
    ], dtype=np.float32)

    corners = np.array([[0, 0, 1], [sw, 0, 1], [sw, sh, 1], [0, sh, 1]], dtype=np.float32)
    tc = (M @ corners.T).T
    x0 = max(0, int(math.floor(tc[:, 0].min())) - 2)
    y0 = max(0, int(math.floor(tc[:, 1].min())) - 2)
    x1 = min(W, int(math.ceil(tc[:, 0].max())) + 2)
    y1 = min(H, int(math.ceil(tc[:, 1].max())) + 2)
    if x1 <= x0 or y1 <= y0:
        return

    rw, rh = x1 - x0, y1 - y0
    M_roi = M.copy()
    M_roi[0, 2] -= x0
    M_roi[1, 2] -= y0

    interp = cv2.INTER_LINEAR if scale >= 0.85 else cv2.INTER_AREA
    warped = cv2.warpAffine(src, M_roi, (rw, rh), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = (warped[:, :, 3].astype(np.float32) / 255.0) * alpha_mul

    if clip_halfplane is not None:
        px, py, nx, ny = clip_halfplane
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        signed = (xx - px) * nx + (yy - py) * ny
        mask_c = np.clip((1.5 - signed) / 3.0, 0.0, 1.0)
        a *= mask_c

    rgb = warped[:, :, :3].astype(np.float32)
    if tint_bgr is not None:
        tcol = np.array(tint_bgr, dtype=np.float32)[None, None, :]
        rgb = rgb * 0.20 + tcol * 0.80

    a3 = a[:, :, None]
    roi = canvas_f[y0:y1, x0:x1]
    if add_mode:
        canvas_f[y0:y1, x0:x1] = np.clip(roi + rgb * a3, 0.0, 255.0)
    else:
        canvas_f[y0:y1, x0:x1] = rgb * a3 + roi * (1.0 - a3)


def apply_optical_bloom(canvas_f, glow_f, tight_gain=0.92, wide_gain=0.62):
    if glow_f.max() < 1.0:
        return canvas_f
    g_half = cv2.resize(glow_f, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    b1 = cv2.GaussianBlur(g_half, (0, 0), sigmaX=5.5, sigmaY=5.5)
    b1_up = cv2.resize(b1, (W, H), interpolation=cv2.INTER_LINEAR)

    g_qtr = cv2.resize(g_half, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b2 = cv2.GaussianBlur(g_qtr, (0, 0), sigmaX=10.5, sigmaY=10.5)
    b2_up = cv2.resize(b2, (W, H), interpolation=cv2.INTER_LINEAR)

    total_glow = glow_f * 0.85 + b1_up * tight_gain + b2_up * wide_gain
    out = canvas_f + total_glow
    excess = np.maximum(out - 245.0, 0.0)
    bleed = excess.mean(axis=2, keepdims=True) * 0.50
    return np.clip(out + bleed, 0.0, 255.0)


def draw_tapered_arc(img, pts, color, max_thick=6):
    n = len(pts)
    if n < 2:
        return
    for i in range(n - 1):
        u = (i + 0.5) / (n - 1)
        thick = max(1, int(round(max_thick * math.sin(u * math.pi))))
        cv2.line(img, (int(pts[i][0]), int(pts[i][1])), (int(pts[i + 1][0]), int(pts[i + 1][1])), color, thick, cv2.LINE_AA)


def draw_lightning_bolt(img, p0, p1, color, thick=2, seed=0, disp=26.0, segs=10):
    rng = np.random.default_rng(seed)
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / length, dx / length
    pts = []
    for i in range(segs + 1):
        u = i / segs
        off = rng.uniform(-1.0, 1.0) * disp * math.sin(u * math.pi)
        pts.append((int(x0 + dx * u + nx * off), int(y0 + dy * u + ny * off)))
    for i in range(segs):
        cv2.line(img, pts[i], pts[i + 1], color, thick, cv2.LINE_AA)


def draw_ground_shadow(canvas_f, cx, cy, rx, ry, opacity=0.22):
    x0, x1 = max(0, int(cx - rx * 1.8)), min(W, int(cx + rx * 1.8))
    y0, y1 = max(0, int(cy - ry * 1.8)), min(H, int(cy + ry * 1.8))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    r2 = ((xx - cx) / max(rx, 1.0)) ** 2 + ((yy - cy) / max(ry, 1.0)) ** 2
    sh = np.exp(-r2 * 1.65) * opacity
    canvas_f[y0:y1, x0:x1] *= (1.0 - sh[:, :, None])


def draw_star_glint(glow_f, cx, cy, radius, intensity=1.0, angle_deg=0.0):
    if intensity <= 0.02:
        return
    icx, icy = int(cx), int(cy)
    rad = math.radians(angle_deg)
    for k, lmul in [(0, 1.0), (1, 0.52)]:
        a = rad + k * math.pi * 0.5
        L = int(radius * lmul)
        p0 = (int(icx - math.cos(a) * L), int(icy - math.sin(a) * L))
        p1 = (int(icx + math.cos(a) * L), int(icy + math.sin(a) * L))
        cv2.line(glow_f, p0, p1, tuple(int(v * intensity) for v in CYAN_BGR), max(2, int(radius * 0.055)), cv2.LINE_AA)
        cv2.line(glow_f, p0, p1, tuple(int(v * intensity) for v in ICE_BGR),  max(1, int(radius * 0.024)), cv2.LINE_AA)
    cv2.circle(glow_f, (icx, icy), max(4, int(radius * 0.13)), tuple(int(v * intensity) for v in ICE_BGR), -1, cv2.LINE_AA)


# === ACT RENDERERS ===

def render_act1_and_2(f, t, cache):
    dark_t = smoothstep(inv_lerp(0.84, 1.16, t))
    rcx, rcy = W * 0.58, H * 0.50

    if dark_t <= 0.001:
        canvas = cache['paper_bg'].copy()
    elif dark_t >= 0.999:
        canvas = cache['void_bg'].copy()
    else:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dist = np.sqrt((xx - rcx) ** 2 + (yy - rcy) ** 2)
        ring_r = lerp(240.0, 440.0, smoothstep(inv_lerp(0.80, 1.18, t)))
        out_mask = np.clip((dist - ring_r * 0.85) / 140.0, 0.0, 1.0)
        blend = np.clip(dark_t * (0.45 + 0.85 * out_mask), 0.0, 1.0)[:, :, None]
        canvas = cache['paper_bg'] * (1.0 - blend) + cache['void_bg'] * blend

    bg_glow = np.zeros((H, W, 3), dtype=np.float32)  # Bloom BEHIND the 3D chibi so face/jacket NEVER wash out!
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)  # Selective crisp foreground glow (hilt flare & diagonal slash beam!)

    # --- 1A. HALFTONE RADIAL AURA BLOOM ON LIGHT PAPER (0.50s - 1.10s) ---
    if 0.50 < t < 1.12:
        ht_in = smoothstep(inv_lerp(0.50, 0.85, t)) * (1.0 - smoothstep(inv_lerp(0.95, 1.12, t)))
        if ht_in > 0.02:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            rad = np.sqrt((xx - rcx) ** 2 + (yy - rcy) ** 2)
            max_r = lerp(180.0, 560.0, ht_in)
            fall = np.clip(1.0 - rad / max_r, 0.0, 1.0)
            dots = (cache['ht_dot'] < fall * 0.72).astype(np.float32) * fall * ht_in * 0.30
            aura_col = np.array([255.0, 195.0, 110.0], dtype=np.float32)
            canvas = canvas * (1.0 - dots[:, :, None]) + aura_col[None, None, :] * dots[:, :, None]

    # --- 1B. SWIRLING CALLIGRAPHIC INK & CYAN WIND ARCS (0.34s - 1.16s) ---
    if 0.34 < t < 1.16:
        swirl_p = inv_lerp(0.34, 1.10, t)
        swirl_fade = smoothstep(inv_lerp(0.34, 0.52, t)) * (1.0 - smoothstep(inv_lerp(1.00, 1.16, t)))
        ink_layer = np.zeros((H, W, 3), dtype=np.uint8)
        n_arcs = 24
        for k in range(n_arcs):
            ang0 = k * (2.0 * math.pi / n_arcs) + swirl_p * 3.8 + (k % 3) * 0.35
            r_start = lerp(650.0, 300.0, (k % 5) / 5.0) * (1.12 - 0.34 * swirl_p)
            r_end   = max(65.0, r_start * 0.42)
            pts = []
            for s in range(14):
                u = s / 13.0
                a = ang0 + u * 1.15
                rr = lerp(r_start, r_end, u)
                pts.append((rcx + math.cos(a) * rr, rcy + math.sin(a) * rr))
            if k % 3 == 0:
                draw_tapered_arc(bg_glow, pts, tuple(int(c * swirl_fade * 0.85) for c in CYAN_BGR), max_thick=5)
            elif k % 3 == 1:
                draw_tapered_arc(bg_glow, pts, tuple(int(c * swirl_fade * 0.65) for c in LAV_BGR), max_thick=4)
            else:
                draw_tapered_arc(ink_layer, pts, (255, 255, 255), max_thick=5)
        ink_m = (ink_layer[:, :, 0].astype(np.float32) / 255.0) * swirl_fade * (1.0 - dark_t * 0.85) * 0.85
        canvas = canvas * (1.0 - ink_m[:, :, None]) + np.array(INK_BGR, dtype=np.float32)[None, None, :] * ink_m[:, :, None]

    # --- 2A. GIANT CONCENTRIC CYBER ENERGY VORTEX RING (0.86s - 3.23s) ---
    if t >= 0.86:
        ring_appear = ease_out_cubic(inv_lerp(0.86, 1.25, t))
        surge = smoothstep(inv_lerp(2.50, 3.15, t))
        ring_r = int(lerp(245.0, 395.0, ring_appear) + 16.0 * math.sin(t * 9.0) + 38.0 * surge)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dist = np.sqrt((xx - rcx) ** 2 + (yy - rcy) ** 2)
        inner_fill = np.clip(1.0 - (dist / max(ring_r, 1)) ** 2, 0.0, 1.0)
        ang_map = np.arctan2(yy - rcy, xx - rcx)
        turb = 0.62 + 0.38 * np.sin(ang_map * 6.0 - t * 4.8 + dist * 0.022)
        fill_strength = (0.34 + 0.32 * surge) * ring_appear * inner_fill * turb
        ring_tint = np.array([215.0, 145.0, 42.0], dtype=np.float32)
        canvas = np.clip(canvas + ring_tint[None, None, :] * fill_strength[:, :, None], 0, 255)

        # Subtle pulsing 3D Optimum Infinity Logo watermark inside the energy halo
        logo_halo_a = 0.18 * ring_appear * (1.0 + 0.40 * math.sin(t * 7.5))
        blit_rgba_transformed(bg_glow, cache['optimum_logo_3d_clean'], rcx, rcy,
                              scale=0.95 + 0.07 * math.sin(t * 5.0),
                              angle_deg=math.sin(t * 1.8) * 10.0,
                              alpha_mul=logo_halo_a, tint_bgr=CYAN_BGR, add_mode=True)

        ring_thick = int(lerp(18, 28, surge))
        cv2.circle(bg_glow, (int(rcx), int(rcy)), ring_r, CYAN_DEEP_BGR, ring_thick + 14, cv2.LINE_AA)
        cv2.circle(bg_glow, (int(rcx), int(rcy)), ring_r, CYAN_BGR, ring_thick, cv2.LINE_AA)
        cv2.circle(bg_glow, (int(rcx), int(rcy)), ring_r - 12, LAV_BGR, 4, cv2.LINE_AA)
        cv2.circle(bg_glow, (int(rcx), int(rcy)), ring_r + 12, LIME_BGR, 3, cv2.LINE_AA)
        cv2.circle(bg_glow, (int(rcx), int(rcy)), ring_r, ICE_BGR, max(4, ring_thick // 3), cv2.LINE_AA)

        for s_idx in range(16):
            a0 = math.degrees(t * 1.45) + s_idx * 22.5
            cv2.ellipse(bg_glow, (int(rcx), int(rcy)), (ring_r + 24, ring_r + 24), 0, a0, a0 + 10,
                        CYAN_BGR if s_idx % 2 == 0 else LIME_BGR, 3, cv2.LINE_AA)

    # --- 2B. HIGH-DENSITY SPIRAL SPARK VORTEX (95 razor-sharp sparks! 1.00s - 3.05s) ---
    ig_x, ig_y = W * 0.37, H * 0.62  # anchored right at the quick-draw hilt height, cleanly BELOW character's face!
    if 1.00 < t < 3.05:
        sp_env = smoothstep(inv_lerp(1.00, 1.25, t)) * (1.0 - smoothstep(inv_lerp(2.78, 3.05, t)))
        if sp_env > 0.02:
            n_sparks = 92
            for k in range(n_sparks):
                phase = ((t * (1.30 + (k % 9) * 0.12) + k * 0.137) % 1.0)
                base_ang = (k * 2.39996) + t * 2.3
                r0 = 24.0 + phase * 580.0
                r1 = r0 + 105.0 + (k % 5) * 32.0
                pts = []
                for j in range(9):
                    u = j / 8.0
                    rr = lerp(r0, r1, u)
                    aa = base_ang + u * 0.78 + rr * 0.0017
                    pts.append((ig_x + math.cos(aa) * rr, ig_y + math.sin(aa) * rr))
                fade = math.sin(phase * math.pi) * sp_env
                col = ICE_BGR if k % 5 == 0 else (LIME_BGR if k % 3 == 0 else CYAN_BGR)
                draw_tapered_arc(bg_glow, pts, tuple(int(c * fade) for c in col), max_thick=4 if k % 4 == 0 else 2)

    # APPLY BACKGROUND BLOOM FIRST — so the 3D Chibi composites ON TOP razor-sharp with ZERO white wash-out!
    canvas = apply_optical_bloom(canvas, bg_glow, tight_gain=0.95, wide_gain=0.68)

    # --- 1C & 2C. CRISP 3D CHIBI CHARACTER ACTION CHOREOGRAPHY (ON TOP OF VORTEX BLOOM!) ---
    if t < 0.50:
        sw_fade = 1.0 - smoothstep(inv_lerp(0.42, 0.50, t))
        sw_ang = lerp(-70.0, -34.0, ease_in_cubic(inv_lerp(0.20, 0.50, t)))
        sw_bob = math.sin(t * 5.0) * 6.0
        blit_rgba_transformed(canvas, cache['cyber_sword_sheathed'], W * 0.56, H * 0.53 + sw_bob,
                              scale=0.58, angle_deg=sw_ang, alpha_mul=sw_fade)
        h_in = ease_out_cubic(inv_lerp(0.05, 0.30, t))
        h_out = 1.0 - smoothstep(inv_lerp(0.44, 0.49, t))
        h_alpha = h_in * h_out
        if h_alpha > 0.008:
            hx = lerp(W * 0.25, W * 0.33, h_in)
            hy = H * 0.63 + math.sin(t * 4.5) * 4.0
            draw_ground_shadow(canvas, hx, hy + 245, 125, 26, opacity=0.20 * h_alpha)
            blit_rgba_transformed(canvas, cache['pose_04_hero_finish'], hx, hy, scale=0.80, alpha_mul=h_alpha)

    if 0.47 <= t < 2.22:
        p1_alpha = smoothstep(inv_lerp(0.47, 0.52, t))
        p1_snap  = ease_out_back(inv_lerp(0.47, 0.65, t), s=1.15)
        p1_out = 1.0 - smoothstep(inv_lerp(2.06, 2.22, t))
        charge_vibe = smoothstep(inv_lerp(1.10, 2.05, t))
        vib_x = math.sin(t * 75.0) * 4.0 * charge_vibe
        vib_y = math.cos(t * 62.0) * 2.5 * charge_vibe
        cx1 = lerp(W * 0.30, W * 0.34, smoothstep(inv_lerp(0.47, 1.10, t))) + vib_x
        cy1 = H * 0.58 + vib_y
        sc1 = lerp(0.84, 0.94, smoothstep(inv_lerp(0.65, 2.05, t))) * (0.90 + 0.10 * clamp(p1_snap, 0.0, 1.08))

        if dark_t < 0.7:
            draw_ground_shadow(canvas, cx1, cy1 + 252, 155, 30, opacity=0.24 * (1.0 - dark_t) * p1_alpha * p1_out)

        # Subtle cyber rim aura strictly BEHIND the chibi (dark void mode only)
        if dark_t > 0.15:
            blit_rgba_transformed(canvas, cache['pose_01_iaijutsu_draw'], cx1 + 10, cy1 - 4, scale=sc1 * 1.035,
                                  alpha_mul=0.38 * dark_t * p1_out, tint_bgr=CYAN_BGR, add_mode=True)
        # Clean non-additive cyan speed smear strictly during the 5-frame stance snap (zero white clipping on paper!)
        if 0.47 <= t <= 0.57:
            echo_a = (1.0 - inv_lerp(0.47, 0.57, t)) * 0.24 * p1_alpha
            blit_rgba_transformed(canvas, cache['pose_01_iaijutsu_draw'], cx1 - 28, cy1, scale=sc1,
                                  alpha_mul=echo_a, tint_bgr=CYAN_DEEP_BGR, add_mode=False)

        # CRISP OPAQUE 3D CHIBI FOREGROUND!
        blit_rgba_transformed(canvas, cache['pose_01_iaijutsu_draw'], cx1, cy1, scale=sc1, alpha_mul=p1_alpha * p1_out)

        # Crisp localized plasma ignition glint strictly AT HIS SWORD HILT (y = cy1 + 48, far below face!)
        if t > 1.05:
            flare_s = smoothstep(inv_lerp(1.05, 1.45, t)) * p1_out * (0.85 + 0.25 * math.sin(t * 28.0))
            draw_star_glint(fg_glow, cx1 + 25, cy1 + 52, 115.0 * flare_s, intensity=min(1.0, flare_s * 0.95), angle_deg=t * 42.0)

    if t >= 2.06:
        leap_p = ease_out_cubic(inv_lerp(2.06, 2.75, t))
        dash_p = ease_in_cubic(inv_lerp(2.76, 3.23, t))

        cx2 = lerp(W * 0.32, W * 0.49, leap_p) + lerp(0.0, W * 0.56, dash_p)
        cy2 = lerp(H * 0.59, H * 0.48, leap_p) - lerp(0.0, H * 0.22, dash_p)
        ang2 = lerp(8.0, -5.0, leap_p) - 9.0 * dash_p
        sc2  = lerp(0.86, 1.02, leap_p) * lerp(1.0, 1.14, dash_p)
        a2   = smoothstep(inv_lerp(2.06, 2.18, t)) * (1.0 - smoothstep(inv_lerp(3.15, 3.23, t)))

        # Crisp translucent cyber afterimage trails BEHIND airborne hero (zero washout over face!)
        for off_m, col_e, am in [(3.0, LIME_BGR, 0.14), (2.0, CYAN_BGR, 0.22), (1.0, LAV_BGR, 0.30)]:
            dx_e = -58.0 * off_m * (0.45 + 1.5 * dash_p)
            dy_e = 20.0 * off_m * (0.45 + 1.5 * dash_p)
            blit_rgba_transformed(canvas, cache['pose_02_air_slash'], cx2 + dx_e, cy2 + dy_e,
                                  scale=sc2 * (1.0 - 0.03 * off_m), angle_deg=ang2, alpha_mul=am * a2, tint_bgr=col_e, add_mode=True)

        # Subtle crisp neon rim highlight behind hero silhouette
        blit_rgba_transformed(canvas, cache['pose_02_air_slash'], cx2 + 9, cy2 - 5, scale=sc2 * 1.03,
                              alpha_mul=0.32 * a2, tint_bgr=CYAN_BGR, add_mode=True)
        # RAZOR-CRISP 3D CHIBI HERO IN FULL AIRBORNE ACTION!
        blit_rgba_transformed(canvas, cache['pose_02_air_slash'], cx2, cy2, scale=sc2, angle_deg=ang2, alpha_mul=a2)

        # Blazing diagonal plasma sword beam cutting cleanly along the blade trajectory (2.75s - 3.23s)!
        if t >= 2.75:
            beam_p = ease_out_expo(inv_lerp(2.75, 3.16, t))
            p_start = (lerp(-120, W * 0.34, max(0.0, (t - 2.98) / 0.25)),
                       lerp(H * 0.72, H * 0.56, max(0.0, (t - 2.98) / 0.25)))
            p_end   = (lerp(W * 0.18, W + 240, beam_p),
                       lerp(H * 0.64, H * 0.20, beam_p))
            cv2.line(fg_glow, (int(p_start[0]), int(p_start[1])), (int(p_end[0]), int(p_end[1])), CYAN_BGR, 36, cv2.LINE_AA)
            cv2.line(fg_glow, (int(p_start[0]), int(p_start[1])), (int(p_end[0]), int(p_end[1])), LIME_BGR, 18, cv2.LINE_AA)
            cv2.line(fg_glow, (int(p_start[0]), int(p_start[1])), (int(p_end[0]), int(p_end[1])), ICE_BGR,   8, cv2.LINE_AA)
            for s_off in [-46, -24, 28, 52]:
                cv2.line(fg_glow, (int(p_start[0]), int(p_start[1] + s_off)), (int(p_end[0]), int(p_end[1] + s_off)),
                         CYAN_BGR if s_off < 0 else LAV_BGR, 3, cv2.LINE_AA)

    # Selective foreground bloom (hilt spark + slash beam only!)
    canvas = apply_optical_bloom(canvas, fg_glow, tight_gain=0.85, wide_gain=0.50)

    if 2.85 < t < 3.22:
        shk = smoothstep(inv_lerp(2.85, 3.12, t)) * 11.0
        canvas = np.roll(np.roll(canvas, int(math.cos(t * 115.0) * shk), axis=0), int(math.sin(t * 140.0) * shk), axis=1)

    # TOP-LEFT HUD BADGE WITH GENEROUS SAFE MARGIN (cy=146 -> y=58..233, 100% clear!)
    hud_a = smoothstep(inv_lerp(0.02, 0.18, t)) * (1.0 - smoothstep(inv_lerp(3.05, 3.20, t)))
    if hud_a > 0.01:
        if dark_t < 0.5:
            blit_rgba_transformed(canvas, cache['hud_light'], 318, 146, scale=1.0, alpha_mul=hud_a * (1.0 - dark_t * 2.0) if dark_t > 0 else hud_a)
        if dark_t > 0.0:
            blit_rgba_transformed(canvas, cache['hud_dark'],  318, 146, scale=1.0, alpha_mul=hud_a * min(1.0, dark_t * 2.0))

    return np.clip(canvas, 0, 255).astype(np.uint8)


def render_act3_razor_hold(f, t, cache):
    canvas = np.zeros((H, W, 3), dtype=np.float32)
    canvas[:, :] = (10.0, 5.0, 3.0)
    glow = np.zeros((H, W, 3), dtype=np.float32)

    u = inv_lerp(3.23, 3.83, t)
    pts = []
    for i in range(48):
        s = i / 47.0
        x = s * W
        y = lerp(H * 0.73, H * 0.24, s) - math.sin(s * math.pi) * 46.0
        pts.append((x, y))

    pulse = 1.0 + 0.65 * ease_in_cubic(inv_lerp(3.55, 3.83, t))
    pts_i = np.array(pts, dtype=np.int32).reshape(-1, 1, 2)
    cv2.polylines(glow, [pts_i], False, CYAN_BGR, int(6 * pulse), cv2.LINE_AA)
    cv2.polylines(glow, [pts_i], False, LIME_BGR, int(3 * pulse), cv2.LINE_AA)
    cv2.polylines(glow, [pts_i], False, ICE_BGR,  max(2, int(2 * pulse)), cv2.LINE_AA)

    gx, gy = pts[int(clamp(u * 1.15) * (len(pts) - 1))]
    draw_star_glint(glow, gx, gy, 85.0 * pulse, intensity=0.95, angle_deg=-16.0)

    if t < 3.68:
        sc_u = ease_in_cubic(inv_lerp(3.23, 3.68, t))
        blit_rgba_transformed(canvas, cache['cyber_scabbard_clean'],
                              lerp(W * 0.14, -260.0, sc_u), lerp(H * 0.87, H * 1.08, sc_u),
                              scale=0.62, angle_deg=16.5, alpha_mul=1.0 - sc_u * 0.7)

    canvas = apply_optical_bloom(canvas, glow, tight_gain=1.15, wide_gain=0.80)
    return np.clip(canvas, 0, 255).astype(np.uint8)


def render_act4_dimensional_eye(f, t, cache):
    canvas = cache['void_bg'].copy()
    glow   = np.zeros((H, W, 3), dtype=np.float32)

    zoom = lerp(0.95, 1.24, smoothstep(inv_lerp(4.40, 9.10, t)))
    shk = 0.0
    if 3.83 <= t <= 4.35:
        shk = (1.0 - inv_lerp(3.83, 4.35, t)) * 16.0
    elif 9.20 <= t <= 9.85:
        shk = (1.0 - inv_lerp(9.20, 9.85, t)) * 22.0
    cx = W * 0.50 + math.sin(t * 130.0) * shk
    cy = H * 0.49 + math.cos(t * 110.0) * shk

    rift_ang = math.radians(-15.5)
    ca, sa = math.cos(rift_ang), math.sin(rift_ang)

    tear_open = ease_out_cubic(inv_lerp(3.83, 4.40, t))
    eye_half_w = 880.0 * zoom
    eye_half_h = lerp(18.0, 232.0, tear_open) * zoom

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = xx - cx
    dy = yy - cy
    lu = dx * ca + dy * sa
    lv = -dx * sa + dy * ca

    un = np.clip(np.abs(lu) / max(eye_half_w, 1.0), 0.0, 1.0)
    rim_wave = (8.5 * np.sin(lu * 0.018 + t * 7.0) + 4.5 * np.cos(lu * 0.043 - t * 11.0)) * (1.0 - un)
    v_lim = eye_half_h * ((1.0 - un * un) ** 1.38) + rim_wave
    in_rift = (np.abs(lv) < v_lim) & (np.abs(lu) < eye_half_w)
    dist_rim = np.abs(np.abs(lv) - v_lim)

    flash_fill = 1.0 - smoothstep(inv_lerp(4.22, 4.58, t))

    lid_open = smoothstep(inv_lerp(4.42, 5.08, t))
    if 7.15 <= t <= 7.50:
        blink_u = inv_lerp(7.15, 7.50, t)
        lid_open *= (1.0 - (math.sin(blink_u * math.pi) ** 1.4) * 0.96)

    if lid_open > 0.02:
        sclera = np.zeros((H, W, 3), dtype=np.float32)
        # Rich dark cyber-sapphire eyeball sclera with curved depth shading & subtle glowing cyan veins
        r_eye = np.sqrt((lu / (eye_half_w * 0.58)) ** 2 + (lv / (eye_half_h * 0.90)) ** 2)
        sc_g = np.clip(1.0 - r_eye * 0.62, 0.14, 1.0)
        # Upper eyelid cast shadow inside eye socket for authentic 3D eye depth
        top_sh = np.clip((lv / max(eye_half_h, 1.0) + 0.85) / 0.85, 0.35, 1.0)
        sclera[:, :, 0] = 88.0 * sc_g * top_sh
        sclera[:, :, 1] = 44.0 * sc_g * top_sh
        sclera[:, :, 2] = 16.0 * sc_g * top_sh

        # Bigger commanding Cyber Iris (1.35x upgraded!)
        iris_r = 212.0 * zoom
        vortex_t = smoothstep(inv_lerp(7.88, 8.35, t))

        iris_rot = t * 12.0 + vortex_t * t * 140.0
        iris_scale = (iris_r * 2.0) / 640.0
        gx_off = math.sin(t * 2.1) * 12.0 * (1.0 - vortex_t)
        gy_off = math.cos(t * 1.6) * 6.0 * (1.0 - vortex_t)
        icx_e, icy_e = cx + gx_off, cy + gy_off

        blit_rgba_transformed(sclera, cache['iris'], icx_e, icy_e, scale=iris_scale, angle_deg=iris_rot,
                              alpha_mul=1.0 - 0.58 * vortex_t)

        # Razor vertical slit pupil (4.45s - 8.15s)
        if vortex_t < 0.92:
            pa = 1.0 - vortex_t
            p_w = int(lerp(18, 11, smoothstep(inv_lerp(5.2, 7.6, t))) * zoom)
            p_h = int(162 * zoom)
            pupil_pts = np.array([
                [icx_e, icy_e - p_h],
                [icx_e + p_w, icy_e],
                [icx_e, icy_e + p_h],
                [icx_e - p_w, icy_e],
            ], dtype=np.int32)
            p_layer = sclera.copy()
            cv2.fillPoly(p_layer, [pupil_pts], (6, 4, 4))
            cv2.polylines(p_layer, [pupil_pts], True, LIME_BGR, 2, cv2.LINE_AA)
            sclera = sclera * (1.0 - pa) + p_layer * pa

        # Spinning Cyber Vortex Portal + HERO 3D OPTIMUM LOGO INSIDE EYE (7.85s - 9.95s)!
        if vortex_t > 0.02:
            v_layer = np.zeros((H, W, 3), dtype=np.float32)
            cv2.circle(sclera, (int(icx_e), int(icy_e)), int(iris_r * 0.72), (10, 6, 4), -1, cv2.LINE_AA)
            n_blades = 14
            spin = t * 5.4
            for k in range(n_blades):
                a0 = spin + k * (2.0 * math.pi / n_blades)
                pts = []
                for j in range(11):
                    u_b = j / 10.0
                    rr = lerp(iris_r * 0.28, iris_r * 0.92, u_b)
                    aa = a0 + u_b * 1.15
                    pts.append((icx_e + math.cos(aa) * rr, icy_e + math.sin(aa) * rr))
                col = ICE_BGR if k % 3 == 0 else (LIME_BGR if k % 3 == 1 else CYAN_BGR)
                draw_tapered_arc(v_layer, pts, tuple(int(c * vortex_t) for c in col), max_thick=7)
            cv2.circle(v_layer, (int(icx_e), int(icy_e)), int(iris_r * 0.84), tuple(int(c * vortex_t) for c in CYAN_BGR), 10, cv2.LINE_AA)
            cv2.circle(v_layer, (int(icx_e), int(icy_e)), int(iris_r * 0.84), tuple(int(c * vortex_t) for c in ICE_BGR), 4, cv2.LINE_AA)

            logo_sc = (iris_r * 0.92) / 537.0 * (0.86 + 0.14 * vortex_t + 0.04 * math.sin(t * 16.0))
            blit_rgba_transformed(v_layer, cache['optimum_logo_3d_clean'], icx_e, icy_e,
                                  scale=logo_sc, angle_deg=-15.5 + math.sin(t * 5.0) * 6.0,
                                  alpha_mul=vortex_t * 0.95)
            blit_rgba_transformed(glow, cache['optimum_logo_3d_clean'], icx_e, icy_e,
                                  scale=logo_sc * 1.04, angle_deg=-15.5 + math.sin(t * 5.0) * 6.0,
                                  alpha_mul=vortex_t * 0.35, tint_bgr=CYAN_BGR, add_mode=True)

            sclera = np.clip(sclera + v_layer, 0, 255)
            glow = np.clip(glow + v_layer * 0.55, 0, 255)

        # Glossy anime cornea specular highlights
        cv2.ellipse(sclera, (int(icx_e - 66 * zoom), int(icy_e - 52 * zoom)), (int(32 * zoom), int(16 * zoom)),
                    -25, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(sclera, (int(icx_e + 58 * zoom), int(icy_e + 44 * zoom)), int(10 * zoom), (255, 245, 210), -1, cv2.LINE_AA)

        v_lid = v_lim * (0.04 + 0.96 * lid_open)
        eye_vis = (np.abs(lv) < v_lid) & in_rift
        lid_col = np.array([54.0, 38.0, 26.0], dtype=np.float32)
        canvas = np.where(in_rift[:, :, None], lid_col[None, None, :], canvas)
        canvas = np.where(eye_vis[:, :, None], sclera, canvas)

        lid_rim = in_rift & (np.abs(np.abs(lv) - v_lid) < 5.5)
        canvas[lid_rim] = np.array([220.0, 185.0, 65.0], dtype=np.float32)

    if flash_fill > 0.01:
        f_col = np.array([255.0, 252.0, 235.0], dtype=np.float32)
        m_f = in_rift.astype(np.float32)[:, :, None] * flash_fill
        canvas = canvas * (1.0 - m_f) + f_col[None, None, :] * m_f
        glow = np.clip(glow + np.array([255.0, 235.0, 120.0], dtype=np.float32)[None, None, :] * m_f, 0, 255)

    # Luminous electric-cyan & ice-white rift rim + crackling lightning arcs
    rim_outer = np.exp(-((dist_rim / (22.0 * zoom)) ** 2)) * (np.abs(lu) < eye_half_w * 1.05)
    rim_core  = np.exp(-((dist_rim / (7.5 * zoom)) ** 2)) * (np.abs(lu) < eye_half_w * 1.03)
    glow[:, :, 0] += rim_outer * 255.0 + rim_core * 255.0
    glow[:, :, 1] += rim_outer * 210.0 + rim_core * 255.0
    glow[:, :, 2] += rim_outer * 28.0  + rim_core * 235.0

    bolt_step = int(f // 3)
    rng_b = np.random.default_rng(1000 + bolt_step)
    for b_i in range(20):
        u_pos = rng_b.uniform(-0.88, 0.88) * eye_half_w
        side = 1.0 if b_i % 2 == 0 else -1.0
        un_p = abs(u_pos) / eye_half_w
        v_p = side * eye_half_h * ((1.0 - un_p * un_p) ** 1.38)
        sx0 = cx + u_pos * ca - v_p * sa
        sy0 = cy + u_pos * sa + v_p * ca
        blen = rng_b.uniform(55.0, 170.0) * zoom
        bang = rift_ang + side * math.pi * 0.5 + rng_b.uniform(-0.7, 0.7)
        b_col = LIME_BGR if b_i % 4 == 0 else (LAV_BGR if b_i % 5 == 0 else CYAN_BGR)
        draw_lightning_bolt(glow, (sx0, sy0), (sx0 + math.cos(bang) * blen, sy0 + math.sin(bang) * blen),
                            b_col, thick=2, seed=bolt_step * 31 + b_i, disp=22.0, segs=7)

    # Flying crystalline shards (3.83s - 5.35s)
    if t < 5.40:
        sh_p = inv_lerp(3.83, 5.30, t)
        sh_fade = 1.0 - smoothstep(inv_lerp(4.75, 5.35, t))
        rng_s = np.random.default_rng(505)
        for s_i in range(38):
            ang_s = rng_s.uniform(0, 2 * math.pi)
            dist_s = 60.0 + ease_out_cubic(sh_p) * rng_s.uniform(220.0, 950.0)
            px = cx + math.cos(ang_s) * dist_s
            py = cy + math.sin(ang_s) * dist_s * 0.65
            sz = rng_s.uniform(12.0, 48.0) * (1.0 - 0.35 * sh_p)
            rot = ang_s + sh_p * rng_s.uniform(-3.0, 3.0)
            tri = np.array([
                [px + math.cos(rot) * sz * 1.9, py + math.sin(rot) * sz * 1.9],
                [px + math.cos(rot + 2.3) * sz * 0.5, py + math.sin(rot + 2.3) * sz * 0.5],
                [px + math.cos(rot - 2.3) * sz * 0.5, py + math.sin(rot - 2.3) * sz * 0.5],
            ], dtype=np.int32)
            cv2.fillPoly(glow, [tri], tuple(int(c * sh_fade) for c in (CYAN_BGR if s_i % 3 else LIME_BGR)), cv2.LINE_AA)
            cv2.polylines(glow, [tri], True, tuple(int(c * sh_fade) for c in ICE_BGR), 1, cv2.LINE_AA)

    rng_e = np.random.default_rng(2026)
    for e_i in range(44):
        ex = (rng_e.uniform(0, W) + t * rng_e.uniform(-25, 35)) % W
        ey = (rng_e.uniform(0, H) - t * rng_e.uniform(25, 75)) % H
        cv2.circle(glow, (int(ex), int(ey)), int(rng_e.uniform(2, 5)),
                   LIME_BGR if e_i % 3 == 0 else (LAV_BGR if e_i % 4 == 0 else CYAN_BGR), -1, cv2.LINE_AA)

    # Cleave beam + spiderweb shatter (9.16s - 10.05s)
    if t >= 9.16:
        stab_p = ease_out_expo(inv_lerp(9.18, 9.40, t))
        sx_a, sy_a = W + 100.0, H * 0.16
        sx_b, sy_b = lerp(W * 0.65, -120.0, stab_p), lerp(H * 0.32, H * 0.80, stab_p)
        beam_w = int(lerp(52, 18, smoothstep(inv_lerp(9.45, 9.95, t))))
        cv2.line(glow, (int(sx_a), int(sy_a)), (int(sx_b), int(sy_b)), CYAN_BGR, beam_w + 18, cv2.LINE_AA)
        cv2.line(glow, (int(sx_a), int(sy_a)), (int(sx_b), int(sy_b)), LIME_BGR, beam_w, cv2.LINE_AA)
        cv2.line(glow, (int(sx_a), int(sy_a)), (int(sx_b), int(sy_b)), ICE_BGR,  max(6, beam_w // 2), cv2.LINE_AA)

        if t >= 9.38:
            shat_p = ease_out_cubic(inv_lerp(9.38, 9.88, t))
            for k in range(16):
                a_s = k * (2.0 * math.pi / 16.0) + 0.12
                L_s = lerp(80.0, 920.0, shat_p)
                draw_lightning_bolt(glow, (cx, cy), (cx + math.cos(a_s) * L_s, cy + math.sin(a_s) * L_s),
                                    ICE_BGR if k % 2 == 0 else CYAN_BGR, thick=3 if k % 3 == 0 else 2,
                                    seed=900 + k + (f // 2), disp=36.0, segs=9)

    # Apply bloom FIRST, then composite crisp airborne Chibi Hero ON TOP of the cleaved eye!
    canvas = apply_optical_bloom(canvas, glow, tight_gain=1.05, wide_gain=0.75)

    if 9.22 <= t <= 9.98:
        ch_u = inv_lerp(9.22, 9.98, t)
        ch_x = lerp(W * 0.84, W * 0.18, ease_out_cubic(ch_u))
        ch_y = lerp(H * 0.30, H * 0.64, ease_out_cubic(ch_u))
        ch_a = smoothstep(inv_lerp(9.22, 9.32, t)) * (1.0 - smoothstep(inv_lerp(9.82, 9.98, t)))
        for off_k, tcol, am in [(2, CYAN_BGR, 0.24), (1, LAV_BGR, 0.34)]:
            blit_rgba_transformed(canvas, cache['pose_02_air_slash'], ch_x + off_k * 62, ch_y - off_k * 24,
                                  scale=0.88, angle_deg=-10.0, alpha_mul=am * ch_a, tint_bgr=tcol, flip_x=True, add_mode=True)
        blit_rgba_transformed(canvas, cache['pose_02_air_slash'], ch_x, ch_y,
                              scale=0.92, angle_deg=-10.0, alpha_mul=ch_a, flip_x=True)

    if t >= 9.94:
        wipe_p = smoothstep(inv_lerp(9.94, 10.65, t))
        canvas = apply_halftone_wipe_to_paper(canvas, cache, wipe_p, t)

    return np.clip(canvas, 0, 255).astype(np.uint8)


def apply_halftone_wipe_to_paper(dark_frame_f, cache, wipe_p, t):
    paper = cache['paper_bg'].copy()
    draw_paper_slash_lines(paper, alpha=1.0)
    dist_line = cache['ht_line']
    cloud = cache['ht_cloud']
    dot_r = cache['ht_dot']

    front = wipe_p * 1.48 - dist_line + (cloud - 0.5) * 0.42
    reveal = np.where(front > 0.42, 1.0, np.where(front < 0.0, 0.0, (dot_r < (front / 0.42) * 1.05).astype(np.float32)))
    reveal = cv2.GaussianBlur(reveal.astype(np.float32), (3, 3), 0.5)

    out = paper * reveal[:, :, None] + dark_frame_f * (1.0 - reveal[:, :, None])
    rng_d = np.random.default_rng(600)
    for k in range(48):
        dx = rng_d.uniform(0.05, 0.95) * W
        dy_c = H * 0.50 - 0.30 * (dx - W * 0.50)
        dy = dy_c + rng_d.uniform(-1.0, 1.0) * (120 + 480 * wipe_p)
        dr = int(rng_d.uniform(3, 12) * (1.0 - 0.45 * wipe_p))
        col = CYAN_BGR if k % 3 == 0 else (LIME_BGR if k % 5 == 0 else INK_BGR)
        cv2.circle(out, (int(dx), int(dy)), max(2, dr), col, -1, cv2.LINE_AA)
    return out


def draw_paper_slash_lines(canvas_f, alpha=1.0):
    if alpha <= 0.01:
        return
    overlay = canvas_f.copy()
    p0 = (-40, int(H * 0.78))
    p1 = (W + 40, int(H * 0.22))
    cv2.line(overlay, p0, p1, CYAN_DEEP_BGR, 10, cv2.LINE_AA)
    cv2.line(overlay, (p0[0], p0[1] - 12), (p1[0], p1[1] - 12), CYAN_BGR, 3, cv2.LINE_AA)
    cv2.line(overlay, (p0[0], p0[1] + 14), (p1[0], p1[1] + 14), LAV_BGR, 4, cv2.LINE_AA)
    cv2.line(overlay, p0, p1, ICE_BGR, 3, cv2.LINE_AA)
    canvas_f[:] = canvas_f * (1.0 - alpha) + overlay * alpha


def render_act5_resheath_and_finale(f, t, cache):
    canvas = cache['paper_bg'].copy()
    glow   = np.zeros((H, W, 3), dtype=np.float32)

    line_a = 1.0 - smoothstep(inv_lerp(11.80, 12.18, t))
    draw_paper_slash_lines(canvas, alpha=line_a)

    if t < 12.10:
        drop_a = 1.0 - smoothstep(inv_lerp(11.75, 12.10, t))
        rng_p = np.random.default_rng(707)
        for k in range(36):
            px = rng_p.uniform(0.08, 0.92) * W + (t - 10.3) * rng_p.uniform(-25, 25)
            py = rng_p.uniform(0.15, 0.85) * H + (t - 10.3) * rng_p.uniform(-18, 22)
            pr = int(rng_p.uniform(3, 8))
            col = CYAN_DEEP_BGR if k % 3 == 0 else (LIME_BGR if k % 4 == 0 else INK_BGR)
            overlay = canvas.copy()
            cv2.circle(overlay, (int(px), int(py)), pr, col, -1, cv2.LINE_AA)
            canvas = canvas * (1.0 - 0.65 * drop_a) + overlay * (0.65 * drop_a)

    # Exact diagonal resheath axis (+16.5 deg) + perpendicular UP-normal (vx, vy)
    axis_deg = 16.5
    rad_ax = math.radians(axis_deg)
    ux, uy = math.cos(rad_ax), -math.sin(rad_ax)   # points along scabbard toward hilt (upper-right)
    vx, vy = uy, -ux                               # perpendicular screen-UP unit vector!

    if t < 11.75:
        sc_in = ease_out_cubic(inv_lerp(10.30, 11.05, t))
        sc_scale = lerp(0.58, 0.64, ease_out_cubic(inv_lerp(10.30, 11.75, t)))
        sc_cx = lerp(W * 0.14, W * 0.40, sc_in) + lerp(0.0, W * 0.04, inv_lerp(11.05, 11.75, t))
        sc_cy = lerp(H * 0.86, H * 0.62, sc_in) - lerp(0.0, H * 0.015, inv_lerp(11.05, 11.75, t))

        # SUB-PIXEL EXACT MOUTH CENTER (verified visually on Checkpoint 2 v2 f675!):
        mx = sc_cx + ux * (442.0 * sc_scale) + vx * (15.0 * sc_scale)
        my = sc_cy + uy * (442.0 * sc_scale) + vy * (15.0 * sc_scale)

        b_scale = sc_scale * 0.94
        # Blade shaft centerline sits 5.0*b_scale BELOW blade image center -> shift blade UP by +5.0*b_scale along (vx,vy)
        # so blade shaft aligns 0.0px dead-center onto (mx, my)!
        b_up_corr = 5.0 * b_scale

        if t < 11.00:
            spin_u = inv_lerp(10.30, 11.00, t)
            spin_e = ease_out_cubic(spin_u)
            b_cx = lerp(W * 0.60, mx + ux * 355.0 + vx * b_up_corr, spin_e)
            b_cy = lerp(H * 0.22, my + uy * 355.0 + vy * b_up_corr, spin_e)
            b_ang = lerp(axis_deg + 270.0, axis_deg, spin_e)
            if spin_u < 0.72:
                blit_rgba_transformed(glow, cache['cyber_blade_unsheathed'], b_cx, b_cy, scale=b_scale,
                                      angle_deg=b_ang + 18.0, alpha_mul=0.34 * (1.0 - spin_u), tint_bgr=CYAN_BGR, flip_x=True, add_mode=True)
            blit_rgba_transformed(canvas, cache['cyber_blade_unsheathed'], b_cx, b_cy, scale=b_scale,
                                  angle_deg=b_ang, flip_x=True)
        else:
            # Precision linear glide straight INTO scabbard mouth:
            # Crossguard sits +249*b_scale toward hilt from blade center; when locked flush at mouth,
            # blade center is at mx - 242*b_scale along (ux,uy)!
            glide_u = ease_in_cubic(inv_lerp(11.00, 11.75, t))
            slide_offset = lerp(355.0, -238.0 * b_scale, glide_u)
            b_cx = mx + ux * slide_offset + vx * b_up_corr
            b_cy = my + uy * slide_offset + vy * b_up_corr

            blit_rgba_transformed(canvas, cache['cyber_blade_unsheathed'], b_cx, b_cy, scale=b_scale,
                                  angle_deg=axis_deg, flip_x=True, clip_halfplane=(mx, my, -ux, -uy))

        blit_rgba_transformed(canvas, cache['cyber_scabbard_clean'], sc_cx, sc_cy, scale=sc_scale, angle_deg=axis_deg, flip_x=True)

        if 11.20 <= t < 11.75:
            draw_star_glint(glow, mx, my, 58.0, intensity=0.85, angle_deg=axis_deg)

    else:
        # EXACT 11.75s (f705) RESHEATH LOCK IMPACT RING!
        if 11.75 <= t <= 12.26:
            sh_u = ease_out_cubic(inv_lerp(11.75, 12.26, t))
            sh_fade = 1.0 - sh_u
            ring_r = int(lerp(68, 340, sh_u))
            # Lock seam position on locked sword
            ix, iy = int(W * 0.59), int(H * 0.56)
            cv2.circle(canvas, (ix, iy), ring_r, CYAN_DEEP_BGR, max(3, int(11 * sh_fade)), cv2.LINE_AA)
            cv2.circle(canvas, (ix, iy), int(ring_r * 0.72), LIME_BGR, max(2, int(5 * sh_fade)), cv2.LINE_AA)
            cv2.circle(glow, (ix, iy), ring_r, tuple(int(c * sh_fade) for c in CYAN_BGR), max(2, int(8 * sh_fade)), cv2.LINE_AA)
            for k in range(14):
                a_n = k * (2.0 * math.pi / 14.0) + 0.15
                r_in = ring_r * 0.45
                r_out = ring_r * 1.22
                cv2.line(canvas, (int(ix + math.cos(a_n) * r_in), int(iy + math.sin(a_n) * r_in)),
                         (int(ix + math.cos(a_n) * r_out), int(iy + math.sin(a_n) * r_out)),
                         CYAN_DEEP_BGR if k % 2 == 0 else LIME_BGR, max(2, int(4 * sh_fade)), cv2.LINE_AA)

        if t < 12.55:
            p_push = ease_out_cubic(inv_lerp(11.75, 12.55, t))
            sw_cx = lerp(W * 0.48, W * 0.52, p_push)
            sw_cy = lerp(H * 0.59, H * 0.54, p_push)
            sw_sc = lerp(0.64, 0.95, p_push)
            sw_ang = lerp(16.5, 19.0, p_push)
            blit_rgba_transformed(canvas, cache['cyber_sword_sheathed'], sw_cx, sw_cy, scale=sw_sc, angle_deg=sw_ang, flip_x=True)
        else:
            p_whip = ease_out_cubic(inv_lerp(12.55, 13.22, t))
            sw_ang = lerp(19.0, 108.0, p_whip)
            sw_sc  = lerp(0.95, 0.53, p_whip)
            sw_cx  = lerp(W * 0.52, W * 0.50, p_whip)
            sw_cy  = lerp(H * 0.54, H * 0.52, p_whip) + math.sin((t - 13.22) * 3.5) * 4.0 * smoothstep(inv_lerp(13.20, 13.50, t))

            fin_a = smoothstep(inv_lerp(12.95, 13.45, t))
            if fin_a > 0.01:
                ov = canvas.copy()
                cv2.circle(ov, (int(W * 0.50), int(H * 0.52)), 255, (236, 224, 210), 2, cv2.LINE_AA)
                cv2.circle(ov, (int(W * 0.50), int(H * 0.52)), 272, CYAN_DEEP_BGR, 1, cv2.LINE_AA)
                canvas = canvas * (1.0 - 0.55 * fin_a) + ov * (0.55 * fin_a)
                draw_ground_shadow(canvas, W * 0.54, H * 0.86, 85, 16, opacity=0.14 * fin_a)

            blit_rgba_transformed(canvas, cache['cyber_sword_sheathed'], sw_cx, sw_cy, scale=sw_sc, angle_deg=sw_ang, flip_x=True)

        # STYLISH 3D CHIBI HERO SWAGGER POSE (`pose_03_shoulder_swagger`, 12.82s - 14.60s)
        if t >= 12.82:
            h_u = ease_out_back(inv_lerp(12.82, 13.32, t), s=1.15)
            h_a = smoothstep(inv_lerp(12.82, 13.06, t))
            hx = lerp(W * 0.14, W * 0.24, clamp(h_u, 0.0, 1.08))
            hy = H * 0.56 + math.sin((t - 12.82) * 3.2) * 3.5
            draw_ground_shadow(canvas, hx, hy + 286, 148, 28, opacity=0.23 * h_a)
            if t < 13.30:
                ea = (1.0 - inv_lerp(12.82, 13.30, t)) * 0.30
                blit_rgba_transformed(canvas, cache['pose_03_shoulder_swagger'], hx - 42, hy, scale=0.90, alpha_mul=ea, tint_bgr=CYAN_BGR, add_mode=True)
            blit_rgba_transformed(canvas, cache['pose_03_shoulder_swagger'], hx, hy, scale=0.90, alpha_mul=h_a)

        # ICONIC 3D OPTIMUM CYBER SEAL STAMP SLAM AT 13.48s (f809)
        if t >= 13.44:
            st_u = inv_lerp(13.44, 13.56, t)
            st_sc = lerp(1.95, 1.08, ease_out_back(st_u, s=1.35))
            st_a  = smoothstep(inv_lerp(13.44, 13.50, t))
            sx_st, sy_st = W * 0.76, H * 0.54

            spl_u = ease_out_cubic(inv_lerp(13.47, 13.85, t))
            rng_sp = np.random.default_rng(809)
            for k in range(52):
                ang_k = rng_sp.uniform(0, 2 * math.pi)
                dist_k = lerp(135.0, rng_sp.uniform(210.0, 345.0), spl_u)
                px = sx_st + math.cos(ang_k) * dist_k
                py = sy_st + math.sin(ang_k) * dist_k
                pr = int(rng_sp.uniform(3, 12))
                col = CYAN_DEEP_BGR if k % 3 == 0 else (LIME_BGR if k % 3 == 1 else LAV_BGR)
                cv2.circle(canvas, (int(px), int(py)), pr, col, -1, cv2.LINE_AA)

            if t < 13.94:
                rw_u = ease_out_cubic(inv_lerp(13.47, 13.94, t))
                rw_a = 1.0 - rw_u
                cv2.circle(glow, (int(sx_st), int(sy_st)), int(lerp(160, 385, rw_u)),
                           tuple(int(c * rw_a) for c in CYAN_BGR), max(2, int(10 * rw_a)), cv2.LINE_AA)

            draw_ground_shadow(canvas, sx_st + 10, sy_st + 16, 195, 195, opacity=0.14 * st_a)
            blit_rgba_transformed(canvas, cache['seal'], sx_st, sy_st, scale=st_sc, angle_deg=-2.5, alpha_mul=st_a)

            if 13.47 <= t <= 13.66:
                thud = (1.0 - inv_lerp(13.47, 13.66, t)) * 11.0
                canvas = np.roll(np.roll(canvas, int(math.sin(t * 160.0) * thud), axis=0),
                                 int(math.cos(t * 130.0) * thud * 0.6), axis=1)

    canvas = apply_optical_bloom(canvas, glow, tight_gain=0.88, wide_gain=0.52)

    if t < 10.65:
        wipe_p = smoothstep(inv_lerp(9.94, 10.65, t))
        dark_rem = cache['void_bg'].copy()
        canvas = apply_halftone_wipe_to_paper(dark_rem, cache, wipe_p, t)
        sc_in = ease_out_cubic(inv_lerp(10.30, 11.05, t))
        sc_scale = lerp(0.58, 0.64, ease_out_cubic(inv_lerp(10.30, 11.75, t)))
        sc_cx = lerp(W * 0.14, W * 0.40, sc_in)
        sc_cy = lerp(H * 0.86, H * 0.62, sc_in)
        mx = sc_cx + ux * (442.0 * sc_scale) + vx * (15.0 * sc_scale)
        my = sc_cy + uy * (442.0 * sc_scale) + vy * (15.0 * sc_scale)
        b_scale = sc_scale * 0.94
        b_up_corr = 5.0 * b_scale
        spin_u = inv_lerp(10.30, 11.00, t)
        spin_e = ease_out_cubic(spin_u)
        b_cx = lerp(W * 0.60, mx + ux * 355.0 + vx * b_up_corr, spin_e)
        b_cy = lerp(H * 0.22, my + uy * 355.0 + vy * b_up_corr, spin_e)
        b_ang = lerp(axis_deg + 270.0, axis_deg, spin_e)
        blit_rgba_transformed(canvas, cache['cyber_blade_unsheathed'], b_cx, b_cy, scale=b_scale, angle_deg=b_ang, flip_x=True)
        blit_rgba_transformed(canvas, cache['cyber_scabbard_clean'], sc_cx, sc_cy, scale=sc_scale, angle_deg=axis_deg, flip_x=True)

    return np.clip(canvas, 0, 255).astype(np.uint8)


def render_frame(f):
    cache = init_cache()
    t = f / FPS
    if t < 3.233:
        return render_act1_and_2(f, t, cache)
    elif t < 3.833:
        return render_act3_razor_hold(f, t, cache)
    elif t < 10.300:
        return render_act4_dimensional_eye(f, t, cache)
    else:
        return render_act5_resheath_and_finale(f, t, cache)


def render_chunk(args):
    chunk_id, start_f, end_f, out_mp4 = args
    init_cache()
    cmd = [
        'ffmpeg', '-y', '-loglevel', 'error',
        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
        '-i', '-',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
        '-threads', '2', out_mp4
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(start_f, end_f):
        frame = render_frame(f)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f'ffmpeg chunk {chunk_id} exited {rc}')
    dt = time.time() - t0
    print(f'[Chunk {chunk_id}] frames {start_f}-{end_f-1} ({end_f-start_f}f) done in {dt:.1f}s -> {out_mp4}', flush=True)
    return out_mp4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', action='store_true')
    ap.add_argument('--full', action='store_true')
    args = ap.parse_args()

    if args.preview:
        key_frames = [
            10, 35, 62, 96,
            148, 186, 212, 248,
            320, 437, 515, 558,
            612, 675, 706, 822
        ]
        tw, th = 480, 270
        tiles = []
        t0 = time.time()
        for f in key_frames:
            img = render_frame(f)
            rs = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)
            # Put timestamp badge at bottom-right so top-left HUD is 100% unobstructed in QC preview!
            cv2.rectangle(rs, (tw - 148, th - 26), (tw, th), (10, 14, 24), -1)
            cv2.putText(rs, f'{f/FPS:05.2f}s f{f:03d}', (tw - 140, th - 7), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (0, 240, 255), 1, cv2.LINE_AA)
            tiles.append(rs)
        rows = [np.hstack(tiles[i:i+4]) for i in range(0, 16, 4)]
        sheet = np.vstack(rows)
        out_p = os.path.join(WORK_DIR, 'checkpoint2_keyframe_preview_v2.jpg')
        cv2.imwrite(out_p, sheet, [cv2.IMWRITE_JPEG_QUALITY, 94])
        print(f'[Checkpoint 2 v2 Preview] 16 keyframes rendered in {time.time()-t0:.1f}s -> {out_p}')

    if args.full:
        t0 = time.time()
        n_workers = 4
        step = TOTAL_FRAMES // n_workers
        tasks = []
        for i in range(n_workers):
            s = i * step
            e = TOTAL_FRAMES if i == n_workers - 1 else (i + 1) * step
            tasks.append((i, s, e, os.path.join(WORK_DIR, f'chunk_{i}.mp4')))

        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            chunks = list(ex.map(render_chunk, tasks))

        concat_txt = os.path.join(WORK_DIR, 'concat_list.txt')
        with open(concat_txt, 'w', encoding='utf-8') as cf:
            for c in chunks:
                cf.write(f"file '{c.replace(os.sep, '/')}'\n")

        vid_only = os.path.join(WORK_DIR, 'Optimum_Cyber_Blade_1080p60_VideoOnly.mp4')
        subprocess.run([
            'ffmpeg', '-y', '-threads', '4', '-f', 'concat', '-safe', '0', '-i', concat_txt,
            '-c', 'copy', vid_only
        ], check=True)
        print(f'[FULL RENDER COMPLETE] 876 frames (1920x1080 @ 60fps) in {time.time()-t0:.1f}s -> {vid_only}')


if __name__ == '__main__':
    main()
