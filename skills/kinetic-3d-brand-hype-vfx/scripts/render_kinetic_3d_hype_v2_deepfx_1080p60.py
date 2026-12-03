import os, sys, math, time, argparse, subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ==============================================================================
# OPTIMUM // 3D KINETIC TYPOGRAPHY & LIVING FLEXIBLE HERO V2 — 1920x1080 @ 60FPS
# - 11.111s = EXACT 20 BEATS @ 108.0 BPM (667 FRAMES @ 60.0 FPS)
# - 6 DISTINCT 100%-SPOTLESS 3D ACTION POSES (launch, airkick, over_shoulder, draw, slash, hero)
# - NON-RIGID 60FPS BIOMECHANICAL MESH DEFORMATION (head nod, squash-stretch, spine lean,
#   arm/weapon follow-through lag, leg kick flex) + TRUE 3D PINHOLE PERSPECTIVE PROJECTION!
# - INTERACTIVE SCENE RIM-LIGHT WRAPPING + TRUE 2.5D DEPTH SANDWICH (BG -> TEXT -> HERO ->
#   ORBITING 3D ENERGY RIBBONS -> FG TEXT/LASERS -> 3D CRYSTAL SHARDS!)
# - DEEP 3D VFX: PERSPECTIVE CYBER-FLOOR GRID + 2D VOLUMETRIC FBM STORM FOG + BEAT-SYNCED
#   FBM PLASMA SHOCKWAVES + FRACTAL LIGHTNING + 3D CRYSTAL SHARDS + RADIAL ZOOM BLUR!
# - 100% CPU-SAFE HEADLESS (4 Workers + FFmpeg -threads 4, 0% GPU!)
# ==============================================================================

W, H = 1920, 1080
FPS = 60.0
BPM = 108.0
BEAT = 60.0 / BPM
TOTAL_FRAMES = 667
FOCAL = 1320.0

BRAIN_DIR  = r'C:\Users\FATHUR\.gemini\antigravity\brain\1954b40c-e418-4f27-9f32-8ff40532e768'
AST_DIR    = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps'
WORK_DIR   = os.path.join(BRAIN_DIR, 'scratch', 'optimum_kinetic_3d_60fps')
PREV_DIR   = os.path.join(WORK_DIR, 'previews_v2_deep_fx')
VIDEO_ONLY = os.path.join(WORK_DIR, 'Optimum_Kinetic3D_V2_1080p60_VideoOnly.mp4')
os.makedirs(PREV_DIR, exist_ok=True)

FONT_DIR   = r'C:\Windows\Fonts'
F_BLACK    = os.path.join(FONT_DIR, 'ariblk.ttf')
F_IMPACT   = os.path.join(FONT_DIR, 'impact.ttf')
F_ITALIC   = os.path.join(FONT_DIR, 'segoeuiz.ttf')
F_MONO     = os.path.join(FONT_DIR, 'consolab.ttf')
F_SCRIPT   = os.path.join(FONT_DIR, 'BRUSHSCI.TTF')
F_SANS_B   = os.path.join(FONT_DIR, 'segoeuib.ttf')

# LINEAR HDR OPTIMUM COLOR PALETTE (RGB float32)
C_VOID   = np.array([0.002, 0.003, 0.008], dtype=np.float32)
C_WHITE  = np.array([1.00,  1.00,  1.00 ], dtype=np.float32)
C_CHROME = np.array([0.86,  0.94,  1.00 ], dtype=np.float32)
C_CYAN   = np.array([0.05,  0.92,  1.00 ], dtype=np.float32)
C_LIME   = np.array([0.52,  1.00,  0.14 ], dtype=np.float32)
C_VIOLET = np.array([0.48,  0.18,  1.00 ], dtype=np.float32)
C_ICE    = np.array([0.58,  0.97,  1.00 ], dtype=np.float32)

def clamp01(x): return max(0.0, min(1.0, float(x)))
def ease_out_expo(x):
    x = clamp01(x)
    return 1.0 if x >= 1.0 else 1.0 - (2.0 ** (-10.0 * x))
def ease_out_cubic(x):
    x = clamp01(x)
    return 1.0 - (1.0 - x) ** 3
def ease_in_cubic(x):
    x = clamp01(x)
    return x ** 3
def ease_in_out_cubic(x):
    x = clamp01(x)
    return 4.0 * x * x * x if x < 0.5 else 1.0 - ((-2.0 * x + 2.0) ** 3) / 2.0
def ease_out_back(x, s=1.35):
    x = clamp01(x)
    return 1.0 + (s + 1.0) * ((x - 1.0) ** 3) + s * ((x - 1.0) ** 2)

_G = {}

# ==============================================================================
# TEXT, RING & SEAMLESS FBM INITIALIZATION
# ==============================================================================
def make_text_mask(text, font_path, font_size, stroke_only=False, stroke_w=3, pad=28, tracking=0):
    font = ImageFont.truetype(font_path, int(font_size))
    tmp = Image.new("L", (16, 16), 0)
    dr = ImageDraw.Draw(tmp)
    if tracking == 0:
        bb = dr.textbbox((0, 0), text, font=font, stroke_width=stroke_w if stroke_only else 0)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        im = Image.new("L", (tw + pad * 2, th + pad * 2), 0)
        dr = ImageDraw.Draw(im)
        if stroke_only:
            dr.text((pad - bb[0], pad - bb[1]), text, font=font, fill=0, stroke_width=stroke_w, stroke_fill=255)
        else:
            dr.text((pad - bb[0], pad - bb[1]), text, font=font, fill=255)
    else:
        widths, max_h, min_y = [], 0, 9999
        for ch in text:
            b = dr.textbbox((0, 0), ch, font=font)
            widths.append((ch, b[2] - b[0], b[0]))
            min_y = min(min_y, b[1]); max_h = max(max_h, b[3])
        total_w = sum(w for _, w, _ in widths) + tracking * max(0, len(text) - 1)
        im = Image.new("L", (total_w + pad * 2, (max_h - min_y) + pad * 2), 0)
        dr = ImageDraw.Draw(im)
        cx = pad
        for ch, cw, ox in widths:
            if stroke_only:
                dr.text((cx - ox, pad - min_y), ch, font=font, fill=0, stroke_width=stroke_w, stroke_fill=255)
            else:
                dr.text((cx - ox, pad - min_y), ch, font=font, fill=255)
            cx += cw + tracking
    return np.array(im, dtype=np.float32) / 255.0


def make_circular_text_ring(text_repeat, radius=420, font_size=46, canvas_sz=1040, dashed=False):
    im = Image.new("L", (canvas_sz, canvas_sz), 0)
    dr = ImageDraw.Draw(im)
    cx = cy = canvas_sz // 2
    font = ImageFont.truetype(F_SANS_B, font_size)
    if dashed:
        n_seg = 44
        for i in range(n_seg):
            a0 = (i / n_seg) * 360.0
            a1 = a0 + (360.0 / n_seg) * 0.56
            dr.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=a0, end=a1, fill=235, width=7)
        r2 = radius - 18
        dr.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=125, width=2)
    else:
        chars = list(text_repeat)
        n = len(chars)
        for i, ch in enumerate(chars):
            if ch == ' ':
                continue
            ang_deg = (i / float(n)) * 360.0
            ang_rad = math.radians(ang_deg)
            gx = cx + math.cos(ang_rad) * radius
            gy = cy + math.sin(ang_rad) * radius
            glyph_im = Image.new("L", (font_size * 2, font_size * 2), 0)
            gdr = ImageDraw.Draw(glyph_im)
            bb = gdr.textbbox((0, 0), ch, font=font)
            gw, gh = bb[2] - bb[0], bb[3] - bb[1]
            gdr.text((font_size - gw // 2 - bb[0], font_size - gh // 2 - bb[1]), ch, font=font, fill=255)
            rot_g = glyph_im.rotate(-(ang_deg + 90.0), resample=Image.BICUBIC, expand=True)
            rw, rh = rot_g.size
            im.paste(rot_g, (int(gx - rw // 2), int(gy - rh // 2)), rot_g)
        r_in, r_out = radius - int(font_size * 0.62), radius + int(font_size * 0.62)
        dr.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=115, width=2)
        dr.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], outline=95, width=2)
    return np.array(im, dtype=np.float32) / 255.0


def _prep_char_asset(fname, max_dim=720):
    """Load spotless 0%-halo RGBA linear sprite + pre-compute silhouette rim normal field for LIVE dynamic rim lighting!"""
    im = Image.open(os.path.join(AST_DIR, fname)).convert('RGBA')
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    # Pad generously (90px) so non-rigid flexible mesh warping (head tilt, kick swing, stretch) NEVER clips!
    pad = 86
    w0, h0 = im.size
    sc = min(1.0, max_dim / float(max(w0, h0)))
    nw, nh = int(round(w0 * sc)), int(round(h0 * sc))
    if sc < 1.0:
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    padded = Image.new('RGBA', (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
    padded.paste(im, (pad, pad))
    arr = np.array(padded, dtype=np.float32) / 255.0
    rgb = np.power(np.clip(arr[:, :, :3], 0.0, 1.0), 2.15)
    a = arr[:, :, 3]

    # Pre-compute smooth inner rim band & outward edge normal (nx, ny) for realistic interactive colored rim lighting!
    a_blur = cv2.GaussianBlur(a, (0, 0), 7.5)
    gx_a = cv2.Sobel(a_blur, cv2.CV_32F, 1, 0, ksize=5)
    gy_a = cv2.Sobel(a_blur, cv2.CV_32F, 0, 1, ksize=5)
    mag = np.sqrt(gx_a * gx_a + gy_a * gy_a) + 1e-5
    # Outward normal points from opaque -> transparent (-grad)
    nx = (-gx_a / mag)
    ny = (-gy_a / mag)
    # Rim band strictly inside character edge (~16px deep smooth falloff)
    inner_a = cv2.erode((a > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))).astype(np.float32)
    inner_a = cv2.GaussianBlur(inner_a, (0, 0), 5.5)
    rim_band = np.clip(a - inner_a, 0.0, 1.0) * np.clip(a * 2.5, 0.0, 1.0)

    H_p, W_p = a.shape
    yy, xx = np.mgrid[0:H_p, 0:W_p].astype(np.float32)
    # Normalized body coordinates (u in 0..1 across actual character bbox, v in 0..1 top-to-bottom of character!)
    u_norm = (xx - pad) / max(1.0, float(nw))
    v_norm = (yy - pad) / max(1.0, float(nh))
    return {
        'rgba': np.concatenate([rgb, a[:, :, None]], axis=2).astype(np.float32),
        'rim_band': rim_band.astype(np.float32),
        'nx': nx.astype(np.float32),
        'ny': ny.astype(np.float32),
        'xx': xx, 'yy': yy,
        'u': u_norm, 'v': v_norm,
        'pad': pad, 'body_w': nw, 'body_h': nh,
    }


def _init_assets():
    if _G:
        return

    def load_rgba_lin(fname):
        im = Image.open(os.path.join(AST_DIR, fname)).convert('RGBA')
        bb = im.getbbox()
        if bb:
            im = im.crop(bb)
        arr = np.array(im, dtype=np.float32) / 255.0
        rgb = np.power(np.clip(arr[:, :, :3], 0.0, 1.0), 2.15)
        return np.concatenate([rgb, arr[:, :, 3:4]], axis=2)

    _G['logo'] = load_rgba_lin('optimum_logo.png')

    # ALL 6 SPOTLESS 3D OPTIMUM CHARACTER ACTION POSES WITH PRECOMPUTED FLEXIBLE RIG & RIM NORMALS!
    _G['C_launch']        = _prep_char_asset('pose_launch.png')
    _G['C_airkick']       = _prep_char_asset('pose_airkick.png')
    _G['C_over_shoulder'] = _prep_char_asset('pose_over_shoulder.png')
    _G['C_draw']          = _prep_char_asset('pose_draw.png')
    _G['C_slash']         = _prep_char_asset('pose_slash.png')
    _G['C_hero']          = _prep_char_asset('pose_hero.png')

    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    _G['gx'] = gx
    _G['gy'] = gy

    fl_m = np.clip((gy - 735.0) / 345.0, 0.0, 1.0)[:, :, None]
    dx = (gx - W * 0.5) / (W * 0.55)
    spot = np.exp(-(dx * dx) * 1.45)[:, :, None]
    _G['void_bg'] = (
        C_VOID[None, None, :] +
        np.array([0.003, 0.010, 0.020], dtype=np.float32)[None, None, :] * fl_m * spot
    ).astype(np.float32)

    # 512x512 Seamless Periodic FBM Noise Tile (for Volumetric Cyber Fog & Plasma Shockwaves!)
    rng_n = np.random.default_rng(2088)
    ns = 512
    fbm = np.zeros((ns, ns), dtype=np.float32)
    for freq, amp in [(4, 0.50), (8, 0.25), (16, 0.14), (32, 0.08), (64, 0.04)]:
        low = rng_n.uniform(-1.0, 1.0, (freq, freq)).astype(np.float32)
        pad_l = np.pad(low, 2, mode='wrap')
        up = cv2.resize(pad_l, (ns + int(4 * ns / freq), ns + int(4 * ns / freq)), interpolation=cv2.INTER_CUBIC)
        off = int(2 * ns / freq)
        fbm += up[off:off+ns, off:off+ns] * amp
    _G['fbm'] = fbm

    # Pre-baked 3D Typography Masks
    T = {}
    T['wf_optimum']   = make_text_mask("OPTIMUM", F_BLACK, 285, stroke_only=True, stroke_w=4, pad=24, tracking=18)
    T['go']           = make_text_mask("GO!", F_BLACK, 290, pad=28)
    T['now']          = make_text_mask("now", F_BLACK, 320, pad=28)
    T['ch01']         = make_text_mask("01 — BEYOND", F_MONO, 44, pad=14, tracking=4)
    T['they_cant']    = make_text_mask("BEYOND", F_BLACK, 215, pad=24)
    T['every']        = make_text_mask("EVERY", F_BLACK, 200, pad=24)
    T['limit_it']     = make_text_mask("zero limits", F_ITALIC, 96, pad=20)
    T['limits']       = make_text_mask("LIMITS.", F_BLACK, 235, pad=24)

    T['speed']        = make_text_mask("SPEED", F_IMPACT, 260, pad=24)
    T['no_fear']      = make_text_mask("UNSTOPPABLE", F_IMPACT, 205, pad=24)
    T['ch02']         = make_text_mask("02 — POWER", F_MONO, 48, pad=14, tracking=4)
    T['power_dot']    = make_text_mask("POWER.", F_BLACK, 265, pad=26)

    T['next_bang']    = make_text_mask("next!", F_ITALIC, 185, pad=24)
    T['gen']          = make_text_mask("GEN", F_BLACK, 290, pad=24)
    T['ch03']         = make_text_mask("03 — NEXT-GEN", F_MONO, 46, pad=14, tracking=4)
    T['built']        = make_text_mask("BUILT", F_BLACK, 210, pad=24)
    T['different']    = make_text_mask("DIFFERENT", F_BLACK, 185, pad=24)

    T['always']       = make_text_mask("always", F_SANS_B, 118, pad=20)
    T['unreal']       = make_text_mask("unreal", F_BLACK, 320, pad=28)

    T['zero']         = make_text_mask("ZERO", F_BLACK, 230, pad=24)
    T['in_the']       = make_text_mask("in the", F_ITALIC, 78, pad=16)
    T['limits_big']   = make_text_mask("LIMITS", F_BLACK, 250, pad=24)

    T['precision']    = make_text_mask("PRECISION", F_BLACK, 190, pad=24)
    T['optimum_hero'] = make_text_mask("OPTIMUM", F_BLACK, 230, pad=24)
    T['smooth_pwr']   = make_text_mask("pure power", F_ITALIC, 108, pad=20)

    T['outro_hdr']    = make_text_mask("- POWERED BY -", F_MONO, 42, pad=16, tracking=10)
    T['outro_script'] = make_text_mask("Optimum", F_SCRIPT, 265, pad=44)
    _G['T'] = T

    _G['ring_dash']     = make_circular_text_ring("", radius=455, dashed=True)
    _G['ring_optimum']  = make_circular_text_ring("OPTIMUM • OPTIMUM • OPTIMUM • OPTIMUM • ", radius=365, font_size=46)
    _G['ring_power']    = make_circular_text_ring("BUILT DIFFERENT • PURE POWER • OPTIMUM • ", radius=405, font_size=44)
    _G['ring_unreal']   = make_circular_text_ring("UNREAL • NEXT GEN • OPTIMUM • UNREAL • ", radius=420, font_size=44)
    _G['ring_climax']   = make_circular_text_ring("PRECISION • ZERO LIMITS • OPTIMUM • ", radius=435, font_size=46)

    # 360 3D Hyperspace Star-Streak Particles
    rng = np.random.default_rng(1088)
    n_p = 360
    ang = rng.uniform(0.0, 2.0 * math.pi, n_p)
    rad = rng.uniform(135.0, 1480.0, n_p)
    _G['stars'] = {
        'x': (np.cos(ang) * rad).astype(np.float32),
        'y': (np.sin(ang) * rad * 0.72).astype(np.float32),
        'z0': rng.uniform(150.0, 2600.0, n_p).astype(np.float32),
        'spd': rng.uniform(0.85, 1.50, n_p).astype(np.float32),
        'col': rng.integers(0, 4, n_p),
        'th': rng.choice([1, 2, 2, 3], n_p),
    }

    # 28 Foreground 3D Faceted Refractive Crystal Shards for true IMAX foreground parallax!
    shards = []
    for k in range(28):
        nv = int(rng.choice([3, 4]))
        angs = np.sort(rng.uniform(0, 2 * math.pi, nv))
        rx_s = rng.uniform(16.0, 46.0)
        ry_s = rng.uniform(8.0, 24.0)
        poly = np.array([(math.cos(a) * rx_s, math.sin(a) * ry_s) for a in angs], dtype=np.float32)
        # Keep crystal shards mostly around outer frame edges/corners so they create depth without blocking hero's face!
        ang_pos = rng.uniform(0, 2 * math.pi)
        r_pos = rng.uniform(520.0, 1080.0)
        shards.append({
            'x0': math.cos(ang_pos) * r_pos,
            'y0': math.sin(ang_pos) * r_pos * 0.62,
            'z0': rng.uniform(420.0, 1950.0),
            'spd': rng.uniform(550.0, 1250.0),
            'rot0': rng.uniform(0, 360),
            'rot_spd': rng.uniform(-110, 110),
            'poly': poly,
            'col': k % 3,
        })
    _G['fg_shards'] = shards

    _G['grain'] = [rng.normal(0.0, 0.0040, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(16)]


# ==============================================================================
# DEEP 3D VFX PRIMITIVES (CYBER FLOOR GRID, 2D FBM FOG, SHOCKWAVES, 3D RIBBONS, SHARDS)
# ==============================================================================
def sample_fbm_2d(gx, gy, scale, dx=0.0, dy=0.0):
    fbm = _G['fbm']
    ns = fbm.shape[0]
    u = ((gx / float(scale) + dx) * ns).astype(np.int32) % ns
    v = ((gy / float(scale) + dy) * ns).astype(np.int32) % ns
    return fbm[v, u]


def add_volumetric_cyber_fog(glow_buf, t, col_a=C_CYAN, col_b=C_VIOLET, intensity=0.22, floor_bias=True):
    """True 2D world-space volumetric FBM cyber-energy fog (ZERO concentric stripes, pure 3D atmospheric depth!)."""
    # Compute at quarter-res for ultra-smooth soft atmospheric clouds + blazing CPU speed!
    qh, qw = H // 4, W // 4
    gy_q, gx_q = np.mgrid[0:qh, 0:qw].astype(np.float32) * 4.0
    n1 = sample_fbm_2d(gx_q, gy_q, 620.0, dx=-t * 0.14, dy=-t * 0.06)
    n2 = sample_fbm_2d(gx_q, gy_q, 270.0, dx=t * 0.18,  dy=-t * 0.12)
    cloud = np.power(np.clip(0.58 * n1 + 0.42 * n2 + 0.38, 0.0, 1.0), 1.9)
    if floor_bias:
        env_y = np.clip((gy_q - 240.0) / 840.0, 0.12, 1.0)
    else:
        env_y = np.ones_like(gy_q)
    dx_c = (gx_q - W * 0.5) / (W * 0.62)
    env_x = np.exp(-(dx_c * dx_c) * 0.75)
    mix_c = np.clip(0.5 + 0.5 * n1, 0.0, 1.0)[:, :, None]
    col = col_a[None, None, :] * mix_c + col_b[None, None, :] * (1.0 - mix_c)
    field_q = (cloud * env_y * env_x)[:, :, None] * col * intensity
    glow_buf += cv2.resize(field_q, (W, H), interpolation=cv2.INTER_LINEAR)


def draw_3d_cyber_floor_grid(glow_buf, t, col_rgb=C_CYAN, speed=2.4, intensity=0.58, horizon_y=695.0, cam_x_off=0.0):
    """True 3D Perspective Cyber-Laser Floor Grid rushing dynamically toward camera!"""
    # Horizontal Z-depth grid lines rushing forward
    n_z = 16
    z_near, z_far = 1.0, 18.0
    for i in range(n_z):
        zf = z_near + ((i - (t * speed)) % n_z) * ((z_far - z_near) / float(n_z))
        if zf < 1.05:
            continue
        sy = horizon_y + (H - horizon_y) * (1.35 / zf)
        if sy < horizon_y + 4 or sy > H + 4:
            continue
        fade = clamp01((sy - horizon_y) / (H - horizon_y)) ** 1.15 * clamp01(1.0 - (zf / z_far) * 0.85)
        c = col_rgb * (intensity * fade * 0.95)
        th = 2 if sy > 900 else 1
        cv2.line(glow_buf, (0, int(sy)), (W, int(sy)), (float(c[0]), float(c[1]), float(c[2])), th, cv2.LINE_AA)

    # Perspective radiating X lines converging cleanly to vanishing point
    vp_x = W * 0.5 + cam_x_off
    for k in range(-10, 11):
        bx = vp_x + k * 270.0
        tx = vp_x + k * 24.0
        fade = clamp01(1.0 - abs(k) / 11.5)
        c = col_rgb * (intensity * fade * 0.65)
        cv2.line(glow_buf, (int(tx), int(horizon_y + 2)), (int(bx), H), (float(c[0]), float(c[1]), float(c[2])), 1, cv2.LINE_AA)

    # Subtle glowing horizon seam line
    c_h = (col_rgb * 0.7 + C_WHITE * 0.3) * (intensity * 0.65)
    cv2.line(glow_buf, (0, int(horizon_y)), (W, int(horizon_y)), (float(c_h[0]), float(c_h[1]), float(c_h[2])), 2, cv2.LINE_AA)


def draw_fbm_shockwave_ring(glow_buf, cx, cy, radius, t, col_rgb=C_CYAN, thick=12.0, intensity=1.25):
    """Turbulent FBM plasma shockwave ring (zero boring flat circles, strict radial windowing!)."""
    if intensity <= 0.02 or radius < 10.0:
        return
    pad = int(radius + thick * 4.5 + 36)
    x0 = max(0, int(cx - pad)); x1 = min(W, int(cx + pad))
    y0 = max(0, int(cy - pad)); y1 = min(H, int(cy + pad))
    if x1 <= x0 or y1 <= y0:
        return
    dx = _G['gx'][y0:y1, x0:x1] - float(cx)
    dy = _G['gy'][y0:y1, x0:x1] - float(cy)
    r = np.sqrt(dx * dx + dy * dy) + 1e-4
    n = sample_fbm_2d(_G['gx'][y0:y1, x0:x1], _G['gy'][y0:y1, x0:x1], 160.0, dx=t * 0.35, dy=-t * 0.25)
    rw = r + n * (thick * 1.45)
    dist = np.abs(rw - radius)
    win = np.clip(1.0 - (r / max(1.0, float(pad - 14.0))) ** 2, 0.0, 1.0) ** 2.0
    core = np.exp(-((dist / max(1.5, thick * 0.25)) ** 1.8)) * 1.65
    mid  = np.exp(-((dist / max(3.0, thick * 1.15)) ** 1.4)) * 0.85
    field = (core[:, :, None] * C_WHITE[None, None, :] + mid[:, :, None] * col_rgb[None, None, :]) * (intensity * win[:, :, None])
    glow_buf[y0:y1, x0:x1] += field


def draw_3d_orbit_ribbon(glow_buf, cx, cy, rx_rad, ry_rad, t, phase_off=0.0, tilt_deg=-18.0,
                         col_rgb=C_CYAN, front_pass=True, intensity=1.45, thick=5):
    """True 3D helical cyber-energy ribbon wrapping BEHIND (front_pass=False) and IN FRONT OF (front_pass=True) the hero!"""
    ang_t = math.radians(tilt_deg)
    ct, st = math.cos(ang_t), math.sin(ang_t)
    n_pts = 72
    pts_seg = []
    # Trace helix around character center with sinusoidal vertical weave
    for i in range(n_pts):
        u = i / float(n_pts - 1)
        theta = u * 2.0 * math.pi * 1.15 + t * 5.2 + phase_off
        z_depth = math.sin(theta)  # >0 = IN FRONT of character, <=0 = BEHIND character!
        is_front = (z_depth > 0.0)
        if is_front == front_pass:
            lx = math.cos(theta) * rx_rad
            ly = math.sin(theta * 2.0 + t * 2.4) * (ry_rad * 0.42) + (u - 0.5) * (ry_rad * 1.45)
            sx = cx + lx * ct - ly * st
            sy = cy + lx * st + ly * ct
            pts_seg.append((int(sx), int(sy)))
        else:
            if len(pts_seg) >= 2:
                arr = np.array(pts_seg, dtype=np.int32)
                c_out = col_rgb * (intensity * 0.92)
                c_in  = (C_WHITE * 0.85 + col_rgb * 0.35) * (intensity * 1.18)
                cv2.polylines(glow_buf, [arr], False, (float(c_out[0]), float(c_out[1]), float(c_out[2])), thick + 3, cv2.LINE_AA)
                cv2.polylines(glow_buf, [arr], False, (float(c_in[0]),  float(c_in[1]),  float(c_in[2])),  max(1, thick - 2), cv2.LINE_AA)
            pts_seg = []
    if len(pts_seg) >= 2:
        arr = np.array(pts_seg, dtype=np.int32)
        c_out = col_rgb * (intensity * 0.92)
        c_in  = (C_WHITE * 0.85 + col_rgb * 0.35) * (intensity * 1.18)
        cv2.polylines(glow_buf, [arr], False, (float(c_out[0]), float(c_out[1]), float(c_out[2])), thick + 3, cv2.LINE_AA)
        cv2.polylines(glow_buf, [arr], False, (float(c_in[0]),  float(c_in[1]),  float(c_in[2])),  max(1, thick - 2), cv2.LINE_AA)


def draw_foreground_3d_shards(hdr, glow_buf, t, speed_mul=1.0, intensity=1.0):
    """28 solid refractive 3D faceted crystal prisms flying past camera edges for rich IMAX foreground depth!"""
    pal = [C_CYAN, C_LIME, C_VIOLET]
    for sh in _G['fg_shards']:
        z = 240.0 + ((sh['z0'] - t * sh['spd'] * speed_mul) % 1750.0)
        sc = FOCAL / z
        sx = W * 0.5 + sh['x0'] * sc
        sy = H * 0.5 + sh['y0'] * sc
        if sx < -120 or sx > W + 120 or sy < -120 or sy > H + 120:
            continue
        ang = math.radians(sh['rot0'] + t * sh['rot_spd'])
        ca, sa = math.cos(ang), math.sin(ang)
        R = np.array([[ca, -sa], [sa, ca]], dtype=np.float32)
        pts = (sh['poly'] * (sc * 0.85)) @ R.T
        pts[:, 0] += sx; pts[:, 1] += sy
        ipts = pts.astype(np.int32)
        fade = clamp01(1.0 - (z - 240.0) / 1650.0) * clamp01((z - 240.0) / 160.0) * intensity
        if fade <= 0.04:
            continue
        col = pal[sh['col']]
        c_body = (np.array([0.02, 0.06, 0.14], dtype=np.float32) + col * 0.25) * fade
        c_edge = (C_WHITE * 0.65 + col * 0.65) * (fade * 1.15)
        cv2.fillPoly(hdr, [ipts], (float(c_body[0]), float(c_body[1]), float(c_body[2])), lineType=cv2.LINE_AA)
        cv2.polylines(glow_buf, [ipts], True, (float(c_edge[0]), float(c_edge[1]), float(c_edge[2])), 1, cv2.LINE_AA)


# ==============================================================================
# TRUE 3D PINHOLE CAMERA & NON-RIGID 60FPS FLEXIBLE CHARACTER ANIMATION ENGINE!!
# ==============================================================================
def _rot_matrix(rx_deg, ry_deg, rz_deg):
    rx, ry, rz = math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg)
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=np.float32)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float32)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=np.float32)
    return Rz @ Ry @ Rx


def _project_quad_3d(sw, sh, tx, ty, tz, rx=0.0, ry=0.0, rz=0.0, scale=1.0):
    hw, hh = sw * 0.5 * scale, sh * 0.5 * scale
    local = np.array([[-hw, -hh, 0.0], [hw, -hh, 0.0], [hw, hh, 0.0], [-hw, hh, 0.0]], dtype=np.float32)
    R = _rot_matrix(rx, ry, rz)
    pts3 = (local @ R.T) + np.array([tx, ty, tz], dtype=np.float32)
    if np.any(pts3[:, 2] < 80.0):
        return None
    u = W * 0.5 + FOCAL * (pts3[:, 0] / pts3[:, 2])
    v = H * 0.5 + FOCAL * (pts3[:, 1] / pts3[:, 2])
    return np.stack([u, v], axis=1).astype(np.float32)


def _warp_rgba_to_quad(rgba_lin, dst_quad):
    if dst_quad is None:
        return None
    sh, sw = rgba_lin.shape[:2]
    x0 = max(0, int(math.floor(dst_quad[:, 0].min())) - 2)
    x1 = min(W, int(math.ceil(dst_quad[:, 0].max())) + 3)
    y0 = max(0, int(math.floor(dst_quad[:, 1].min())) - 2)
    y1 = min(H, int(math.ceil(dst_quad[:, 1].max())) + 3)
    if x1 <= x0 or y1 <= y0 or (x1 - x0) > W * 2.2 or (y1 - y0) > H * 2.2:
        return None
    src_quad = np.array([[0, 0], [sw - 1, 0], [sw - 1, sh - 1], [0, sh - 1]], dtype=np.float32)
    local_dst = dst_quad.copy()
    local_dst[:, 0] -= x0; local_dst[:, 1] -= y0
    M = cv2.getPerspectiveTransform(src_quad, local_dst)
    warped = cv2.warpPerspective(rgba_lin, M, (x1 - x0, y1 - y0),
                                 flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return x0, y0, x1, y1, warped


def _alpha_blit_roi(hdr, roi_pack, alpha_mul=1.0, glow_buf=None, glow_mul=0.0):
    if roi_pack is None or alpha_mul <= 0.001:
        return
    x0, y0, x1, y1, w_rgba = roi_pack
    a = np.clip(w_rgba[:, :, 3:4] * alpha_mul, 0.0, 1.0)
    rgb = w_rgba[:, :, :3]
    hdr[y0:y1, x0:x1] = hdr[y0:y1, x0:x1] * (1.0 - a) + rgb * a
    if glow_buf is not None and glow_mul > 0.001:
        glow_buf[y0:y1, x0:x1] += rgb * (a * glow_mul)


def render_living_character_3d(hdr, glow_buf, char_pack, t, tx, ty, tz,
                               rx=0.0, ry=0.0, rz=0.0, scale=1.0, alpha=1.0,
                               mode='swagger', flip_x=False,
                               rim_col=C_CYAN, rim_dir=(1.0, -0.35), rim_str=0.85,
                               rim_col2=C_VIOLET, rim_str2=0.42,
                               squash_y=0.0, lean_x=0.0,
                               mirror_floor_y=None, mirror_alpha=0.34,
                               contact_shadow=False, ghost_trails=0):
    """
    TRUE 60FPS NON-RIGID SKELETAL MESH-DEFORMED 3D CHARACTER RENDERER!
    Eliminates 100% of the 'pasted sticker' look via:
      1) Smooth anatomical C-inf bone mesh deformation (head nod/tilt on beat, breathing chest,
         volume-preserving squash & stretch, dynamic spine S-lean, delayed arm/weapon follow-through,
         and leg kick/stride flex!)
      2) Live directional colored rim-light wrapping onto the character's exact silhouette normals!
      3) True 3D pinhole perspective projection matching the scene's 3D camera!
      4) Grounded dark contact shadow + glossy mirror floor reflection + optional electric speed ghosts!
    """
    if alpha <= 0.003:
        return
    rgba_base = char_pack['rgba']
    H_p, W_p = rgba_base.shape[:2]
    u, v = char_pack['u'], char_pack['v']
    bh, bw = float(char_pack['body_h']), float(char_pack['body_w'])

    # 1. LIVE INTERACTIVE SCENE RIM-LIGHT WRAPPING (physically lights character from surrounding neon VFX!)
    rl_d = np.array(rim_dir, dtype=np.float32)
    rl_d /= (float(np.linalg.norm(rl_d)) + 1e-5)
    # Primary directional neon rim + opposite secondary cyber rim
    dot1 = np.clip(char_pack['nx'] * rl_d[0] + char_pack['ny'] * rl_d[1], 0.0, 1.0)
    dot2 = np.clip(-char_pack['nx'] * rl_d[0] + char_pack['ny'] * (-0.25), 0.0, 1.0)
    lit_rgba = rgba_base.copy()
    rb = char_pack['rim_band']
    # Add crisp glowing edge bounce light right onto the character's white head, goggles, jacket & sneakers!
    rim_add = (
        (rb * (dot1 ** 1.15) * rim_str)[:, :, None] * rim_col[None, None, :] +
        (rb * (dot2 ** 1.25) * rim_str2)[:, :, None] * rim_col2[None, None, :]
    )
    lit_rgba[:, :, :3] = lit_rgba[:, :, :3] * (1.0 + 0.14 * (rb[:, :, None])) + rim_add

    # 2. CONTINUOUS 60FPS ANATOMICAL FLEXIBLE MESH DEFORMATION FIELD (map_x, map_y)!
    beat_w = math.sin(2.0 * math.pi * t / BEAT)
    beat_h = math.sin(4.0 * math.pi * t / BEAT)
    beat_kick = math.exp(-((t % BEAT) * 10.0))

    # Smooth anatomical zone influence weights (zero seams, silky rubber-pixar flexibility!)
    w_head  = np.clip((0.46 - v) / 0.24, 0.0, 1.0) ** 1.6          # Head + goggles (v < 0.46)
    w_upper = np.clip((0.88 - v) / 0.72, 0.0, 1.0) ** 1.3          # Everything above anchored feet
    w_arms  = np.clip((np.abs(u - 0.5) - 0.15) / 0.30, 0.0, 1.0) * np.exp(-((v - 0.56) / 0.24) ** 2)
    w_legs  = np.clip((v - 0.58) / 0.32, 0.0, 1.0) ** 1.5          # Lower legs / sneakers
    w_chest = np.exp(-((v - 0.52) / 0.20) ** 2)

    dx_off = np.zeros((H_p, W_p), dtype=np.float32)
    dy_off = np.zeros((H_p, W_p), dtype=np.float32)

    if mode == 'swagger':
        # Confident hip-hop head nod & tilt on 108 BPM beat + breathing chest + shoulder sword follow-through!
        nod_y = (10.0 * beat_kick + 4.5 * beat_w) * (bh / 600.0)
        head_ang = math.radians(5.2 * math.sin(2.0 * math.pi * t / (BEAT * 2.0)) + 2.5 * beat_kick)
        # Rotate head region smoothly around neck pivot (u=0.5, v=0.45)
        hx_rel = (u - 0.5) * bw
        hy_rel = (v - 0.45) * bh
        dx_off += w_head * (hx_rel * (math.cos(head_ang) - 1.0) - hy_rel * math.sin(head_ang))
        dy_off += w_head * (hx_rel * math.sin(head_ang) + hy_rel * (math.cos(head_ang) - 1.0) + nod_y)
        # Swagger side-to-side upper torso groove + delayed arm/sword bounce!
        dx_off += w_upper * (14.0 * math.sin(math.pi * t / BEAT) + lean_x)
        dy_off += w_chest * (6.5 * math.sin(2.0 * math.pi * t / BEAT - 0.4))
        dy_off += w_arms * (14.0 * math.sin(2.0 * math.pi * t / BEAT - 0.85))
    elif mode == 'sprint':
        # Explosive forward parkour momentum: elastic stride pump, reaching hand wave & wind-shear torso lean!
        pump = math.sin(t * 16.0)
        dx_off += w_upper * (22.0 * math.sin(t * 9.5) + lean_x)
        dy_off += w_head * (11.0 * math.cos(t * 14.0))
        dx_off += w_arms * (22.0 * math.sin(t * 15.0 - 0.65))
        dy_off += w_arms * (-18.0 * math.cos(t * 15.0 - 0.65))
        dx_off += w_legs * (-18.0 * pump)
        dy_off += w_legs * (14.0 * math.cos(t * 16.0))
    elif mode == 'airkick':
        # Weightless Matrix zero-G acrobatic flex: dynamic kick extension + opposite arm counter-sweep + jacket wave!
        sw = math.sin(t * 11.5)
        cw = math.cos(t * 11.5)
        dx_off += w_head * (10.0 * sw) + w_upper * lean_x
        dy_off += w_head * (9.0 * cw)
        # Right kicking leg extends dynamically outward & upward with spring recoil!
        right_leg = np.clip((u - 0.42) / 0.45, 0.0, 1.0) * np.exp(-((v - 0.54) / 0.28) ** 2)
        dx_off += right_leg * (24.0 * math.sin(t * 13.0) + 12.0 * beat_kick)
        dy_off += right_leg * (-20.0 * math.sin(t * 13.0))
        # Left arm trails smoothly in zero-G slipstream
        dx_off += w_arms * (-18.0 * math.cos(t * 12.0 - 0.5))
        dy_off += w_arms * (16.0 * math.sin(t * 12.0 - 0.5))
    elif mode == 'slash':
        # Elastic anime sword-cleave follow-through: torso torque + blade arm snap + billowing pants!
        whip = math.sin(t * 15.0)
        dx_off += w_upper * (18.0 * whip + lean_x)
        dy_off += w_head * (9.0 * beat_kick)
        dx_off += w_arms * (24.0 * math.sin(t * 18.0 - 0.45))
        dy_off += w_arms * (-20.0 * math.cos(t * 18.0 - 0.45))
        dx_off += w_legs * (-14.0 * math.sin(t * 14.0 - 0.8))
    elif mode == 'crouch':
        # Tense quick-draw samurai pulse: knee-bounce compression on beat + vibrating hilt hand + focused head bob!
        comp = 16.0 * beat_kick + 6.0 * beat_h
        dy_off += w_upper * comp
        dx_off += w_upper * (10.0 * math.sin(t * 8.0) + lean_x)
        dx_off += w_arms * (8.0 * math.sin(t * 42.0))  # subtle electric charge tremor on sword hilt!
        dy_off += w_head * (8.0 * beat_kick)

    # Volume-preserving Elastic Squash & Stretch (applied smoothly around feet/center!)
    sy = 1.0 + float(squash_y) + 0.025 * beat_kick
    sx = 1.0 / math.sqrt(max(0.65, sy))
    cx_p, cy_p = char_pack['pad'] + bw * 0.5, char_pack['pad'] + bh * 0.86
    map_x = cx_p + (char_pack['xx'] - cx_p) / sx - dx_off
    map_y = cy_p + (char_pack['yy'] - cy_p) / sy - dy_off

    deformed = cv2.remap(lit_rgba, map_x.astype(np.float32), map_y.astype(np.float32),
                         interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    if flip_x:
        deformed = deformed[:, ::-1, :].copy()

    # 3. Optional Crisp Electric Speed Afterimage Trails (rendered STRICTLY behind hero in hdr ONLY -> ZERO cyan wash over hero's black jacket!)
    if ghost_trails > 0:
        for gi in range(ghost_trails, 0, -1):
            gt = deformed.copy()
            g_col = rim_col if gi % 2 == 1 else C_VIOLET
            gt[:, :, :3] = gt[:, :, :3] * 0.30 + g_col[None, None, :] * 0.68
            q_g = _project_quad_3d(W_p, H_p, tx - lean_x * gi * 1.8 - gi * 22.0, ty + gi * 12.0, tz + gi * 115.0,
                                   rx, ry - gi * 4.5, rz - gi * 2.5, scale=scale)
            _alpha_blit_roi(hdr, _warp_rgba_to_quad(gt, q_g), alpha_mul=alpha * (0.24 / gi), glow_buf=None, glow_mul=0.0)

    # 4. Grounded Glossy Obsidian Mirror Floor Reflection + Soft Dark Contact Shadow!
    if mirror_floor_y is not None and mirror_alpha > 0.01:
        refl = deformed[::-1, :, :].copy()
        refl[:, :, :3] *= np.array([0.72, 0.92, 1.08], dtype=np.float32)[None, None, :]
        q_r = _project_quad_3d(W_p, H_p, tx, 2.0 * mirror_floor_y - ty - 18.0, tz + 20.0, -rx, ry, -rz, scale=scale)
        pack_r = _warp_rgba_to_quad(refl, q_r)
        if pack_r is not None:
            x0, y0, x1, y1, w_r = pack_r
            w_r = cv2.GaussianBlur(w_r, (0, 0), 6.5)
            fade = np.linspace(mirror_alpha, 0.01, y1 - y0, dtype=np.float32)[:, None, None]
            w_r[:, :, 3:4] *= fade
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=0.14)

    if contact_shadow and mirror_floor_y is not None:
        # Project foot-center onto screen to ground character firmly with soft dark contact shadow!
        sc_p = FOCAL / max(100.0, tz)
        sh_x = int(W * 0.5 + tx * sc_p)
        sh_y = int(H * 0.5 + (mirror_floor_y - 12.0) * sc_p)
        rx_sh = max(20, int(bw * scale * sc_p * 0.36))
        ry_sh = max(8, int(rx_sh * 0.22))
        y0s, y1s = max(0, sh_y - ry_sh * 2), min(H, sh_y + ry_sh * 2)
        x0s, x1s = max(0, sh_x - rx_sh * 2), min(W, sh_x + rx_sh * 2)
        if x1s > x0s and y1s > y0s:
            dx_s = (_G['gx'][y0s:y1s, x0s:x1s] - sh_x) / float(rx_sh)
            dy_s = (_G['gy'][y0s:y1s, x0s:x1s] - sh_y) / float(ry_sh)
            sh_m = np.exp(-(dx_s * dx_s + dy_s * dy_s) * 1.4)[:, :, None] * (0.68 * alpha)
            hdr[y0s:y1s, x0s:x1s] *= (1.0 - sh_m)

    # 5. Project Living Flexible Character cleanly in TRUE 3D Space!
    q_main = _project_quad_3d(W_p, H_p, tx, ty, tz, rx, ry, rz, scale=scale)
    pack_m = _warp_rgba_to_quad(deformed, q_main)
    _alpha_blit_roi(hdr, pack_m, alpha_mul=alpha, glow_buf=glow_buf, glow_mul=0.06)


# ==============================================================================
# 3D EXTRUDED TYPOGRAPHY, 3D LOGO, TEXT RINGS, WARP TUNNEL & LIGHTNING
# ==============================================================================
def make_metallic_face_rgba(mask, face_col, side_mode=False, rim_col=None):
    mh, mw = mask.shape
    yy = np.linspace(0.0, 1.0, mh, dtype=np.float32)[:, None]
    if side_mode:
        grad = 0.45 + 0.55 * np.exp(-((yy - 0.34) / 0.30) ** 2)
        rgb = np.broadcast_to(face_col[None, None, :] * grad[:, :, None], (mh, mw, 3))
    else:
        spec = 0.84 + 0.28 * np.exp(-((yy - 0.24) / 0.28) ** 2) - 0.14 * yy
        rgb = np.broadcast_to(face_col[None, None, :] * spec[:, :, None], (mh, mw, 3)).copy()
        if rim_col is not None:
            m_u8 = (mask > 0.5).astype(np.uint8) * 255
            er = cv2.erode(m_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
            rim = np.clip((m_u8.astype(np.float32) - er.astype(np.float32)) / 255.0, 0.0, 1.0)[:, :, None]
            rgb = rgb * (1.0 - 0.45 * rim) + rim_col[None, None, :] * (0.95 * rim)
    return np.concatenate([rgb.astype(np.float32), mask[:, :, None].astype(np.float32)], axis=2)


def draw_3d_extruded_mask(hdr, glow_buf, mask, tx, ty, tz, rx=0.0, ry=0.0, rz=0.0,
                          scale=1.0, face_col=C_WHITE, side_col=None, rim_col=None,
                          extrude_depth=85.0, n_slices=12, alpha=1.0, glow_str=0.45,
                          mirror_floor_y=None, mirror_alpha=0.36):
    if alpha <= 0.002:
        return
    if side_col is None:
        side_col = face_col * 0.42 + C_CYAN * 0.14
    mh, mw = mask.shape
    if mirror_floor_y is not None and mirror_alpha > 0.01:
        refl_rgba = make_metallic_face_rgba(mask[::-1, :], face_col * 0.85, side_mode=True)
        q_r = _project_quad_3d(mw, mh, tx, 2.0 * mirror_floor_y - ty + 18.0, tz + extrude_depth * 0.35, -rx, ry, -rz, scale=scale)
        pack_r = _warp_rgba_to_quad(refl_rgba, q_r)
        if pack_r is not None:
            x0, y0, x1, y1, w_r = pack_r
            w_r = cv2.GaussianBlur(w_r, (0, 0), 4.5)
            w_r[:, :, 3:4] *= np.linspace(mirror_alpha, 0.02, y1 - y0, dtype=np.float32)[:, None, None]
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str * 0.45)

    if extrude_depth > 1.0 and n_slices >= 2:
        R = _rot_matrix(rx, ry, rz)
        z_axis = R[:, 2]
        side_base = make_metallic_face_rgba(mask, side_col, side_mode=True)
        for s_i in range(n_slices, 0, -1):
            frac = s_i / float(n_slices)
            d_z = extrude_depth * frac
            sl_rgba = side_base.copy()
            sl_rgba[:, :, :3] *= (0.32 + 0.58 * (1.0 - frac))
            q_s = _project_quad_3d(mw, mh, tx + z_axis[0]*d_z, ty + z_axis[1]*d_z, tz + z_axis[2]*d_z, rx, ry, rz, scale=scale)
            _alpha_blit_roi(hdr, _warp_rgba_to_quad(sl_rgba, q_s), alpha_mul=alpha * 0.96, glow_buf=glow_buf if s_i == 1 else None, glow_mul=glow_str * 0.22)

    face_rgba = make_metallic_face_rgba(mask, face_col, side_mode=False, rim_col=rim_col)
    _alpha_blit_roi(hdr, _warp_rgba_to_quad(face_rgba, _project_quad_3d(mw, mh, tx, ty, tz, rx, ry, rz, scale=scale)),
                    alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str)


def draw_3d_extruded_logo(hdr, glow_buf, sprite_rgba, tx, ty, tz, rx=0.0, ry=0.0, rz=0.0,
                          scale=1.0, extrude_depth=72.0, n_slices=12, alpha=1.0, glow_str=0.22,
                          side_tint=None, mirror_floor_y=None, mirror_alpha=0.34, sheen_u=None):
    if alpha <= 0.002:
        return
    sh, sw = sprite_rgba.shape[:2]
    if side_tint is None:
        side_tint = np.array([0.45, 0.72, 0.85], dtype=np.float32)
    if mirror_floor_y is not None and mirror_alpha > 0.01:
        refl = sprite_rgba[::-1, :, :].copy()
        refl[:, :, :3] *= np.array([0.75, 0.92, 1.05], dtype=np.float32)[None, None, :]
        q_r = _project_quad_3d(sw, sh, tx, 2.0 * mirror_floor_y - ty + 14.0, tz, -rx, ry, -rz, scale=scale)
        pack_r = _warp_rgba_to_quad(refl, q_r)
        if pack_r is not None:
            x0, y0, x1, y1, w_r = pack_r
            w_r = cv2.GaussianBlur(w_r, (0, 0), 5.0)
            w_r[:, :, 3:4] *= np.linspace(mirror_alpha, 0.02, y1 - y0, dtype=np.float32)[:, None, None]
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=0.18)

    R = _rot_matrix(rx, ry, rz)
    z_axis = R[:, 2]
    for s_i in range(n_slices, 0, -1):
        frac = s_i / float(n_slices)
        d_z = extrude_depth * (frac - 0.5)
        sl = sprite_rgba.copy()
        sl[:, :, :3] = sl[:, :, :3] * side_tint[None, None, :] * (0.36 + 0.54 * (1.0 - abs(frac - 0.5) * 1.8))
        q_s = _project_quad_3d(sw, sh, tx + z_axis[0]*d_z, ty + z_axis[1]*d_z, tz + z_axis[2]*d_z, rx, ry, rz, scale=scale)
        _alpha_blit_roi(hdr, _warp_rgba_to_quad(sl, q_s), alpha_mul=alpha * 0.98)

    front = sprite_rgba.copy()
    if sheen_u is not None and -0.4 <= sheen_u <= 1.4:
        yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
        diag = (xx / max(1.0, float(sw))) * 0.8 + (yy / max(1.0, float(sh))) * 0.25
        band = np.exp(-(((diag - sheen_u) / 0.11) ** 2))[:, :, None]
        front[:, :, :3] += band * np.array([0.85, 1.35, 1.55], dtype=np.float32)[None, None, :] * front[:, :, 3:4]
    d_f = -extrude_depth * 0.5
    q_f = _project_quad_3d(sw, sh, tx + z_axis[0]*d_f, ty + z_axis[1]*d_f, tz + z_axis[2]*d_f, rx, ry, rz, scale=scale)
    _alpha_blit_roi(hdr, _warp_rgba_to_quad(front, q_f), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str)


def draw_3d_ring(hdr, glow_buf, ring_mask, tx, ty, tz, rx=0.0, ry=0.0, rz=0.0,
                 scale=1.0, col_rgb=C_LIME, alpha=1.0, glow_str=0.85, mirror_floor_y=None, mirror_alpha=0.32):
    mh, mw = ring_mask.shape
    rgba = np.concatenate([np.broadcast_to(col_rgb, (mh, mw, 3)).astype(np.float32), ring_mask[:, :, None]], axis=2)
    if mirror_floor_y is not None and mirror_alpha > 0.01:
        q_r = _project_quad_3d(mw, mh, tx, 2.0 * mirror_floor_y - ty, tz, -rx, ry, -rz, scale=scale)
        pack_r = _warp_rgba_to_quad(rgba[::-1, :, :], q_r)
        if pack_r is not None:
            x0, y0, x1, y1, w_r = pack_r
            w_r = cv2.GaussianBlur(w_r, (0, 0), 5.0)
            w_r[:, :, 3:4] *= np.linspace(mirror_alpha, 0.01, y1 - y0, dtype=np.float32)[:, None, None]
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str * 0.45)
    _alpha_blit_roi(hdr, _warp_rgba_to_quad(rgba, _project_quad_3d(mw, mh, tx, ty, tz, rx, ry, rz, scale=scale)),
                    alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str)


def draw_hyperspace_tunnel(glow_buf, t, speed=1800.0, streak_len=145.0, intensity=1.15, cam_roll=0.0):
    st = _G['stars']
    z_now = 150.0 + ((st['z0'] - t * speed * st['spd']) % 2450.0)
    z_prev = z_now + streak_len * st['spd']
    cr, sr = math.cos(math.radians(cam_roll)), math.sin(math.radians(cam_roll))
    xs = st['x'] * cr - st['y'] * sr
    ys = st['x'] * sr + st['y'] * cr
    u0 = W * 0.5 + FOCAL * (xs / z_prev); v0 = H * 0.5 + FOCAL * (ys / z_prev)
    u1 = W * 0.5 + FOCAL * (xs / z_now);  v1 = H * 0.5 + FOCAL * (ys / z_now)
    pal = [C_WHITE, C_CYAN, C_LIME, C_VIOLET]
    for i in range(len(z_now)):
        if z_now[i] > 2350.0 or z_prev[i] > 2600.0:
            continue
        x0, y0, x1, y1 = int(u0[i]), int(v0[i]), int(u1[i]), int(v1[i])
        if (x0 < -150 and x1 < -150) or (x0 > W + 150 and x1 > W + 150) or (y0 < -150 and y1 < -150) or (y0 > H + 150 and y1 > H + 150):
            continue
        df = clamp01(1.0 - (z_now[i] - 150.0) / 2150.0) ** 1.3
        col = pal[int(st['col'][i])] * (intensity * df * 1.25)
        cv2.line(glow_buf, (x0, y0), (x1, y1), (float(col[0]), float(col[1]), float(col[2])), int(st['th'][i]), cv2.LINE_AA)


def draw_neon_laser(glow_buf, p0, p1, col_rgb, thick=6.0, intensity=1.65):
    p0i, p1i = (int(round(p0[0])), int(round(p0[1]))), (int(round(p1[0])), int(round(p1[1])))
    c_out = col_rgb * (intensity * 0.85)
    c_in  = (C_WHITE * 0.88 + col_rgb * 0.35) * (intensity * 1.25)
    cv2.line(glow_buf, p0i, p1i, (float(c_out[0]), float(c_out[1]), float(c_out[2])), max(3, int(thick * 2.2)), cv2.LINE_AA)
    cv2.line(glow_buf, p0i, p1i, (float(c_in[0]),  float(c_in[1]),  float(c_in[2])),  max(1, int(thick * 0.55)), cv2.LINE_AA)


def add_hdr_anamorphic_flare(glow, hx, hy, radius, col_rgb, intensity=1.25, angle_deg=0.0, cross_str=0.22):
    pad = int(radius * 5.0)
    x0 = max(0, int(hx - pad)); x1 = min(W, int(hx + pad))
    y0 = max(0, int(hy - pad)); y1 = min(H, int(hy + pad))
    if x1 <= x0 or y1 <= y0:
        return
    xx = _G['gx'][y0:y1, x0:x1] - float(hx)
    yy = _G['gy'][y0:y1, x0:x1] - float(hy)
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    lx = xx * ca + yy * sa; ly = -xx * sa + yy * ca
    r = np.sqrt(lx * lx + ly * ly) + 1e-4
    win = np.clip(1.0 - (r / max(1.0, float(pad * 0.92))) ** 2, 0.0, 1.0) ** 2.2
    core = np.exp(-((r / (radius * 0.24)) ** 1.7)) * 1.85
    halo = np.exp(-((r / (radius * 0.95)) ** 1.4)) * 0.50
    streak = np.exp(-np.abs(ly) / max(1.6, radius * 0.055)) * np.exp(-((lx / (radius * 3.1)) ** 2)) * 1.05
    cross  = np.exp(-np.abs(lx) / max(1.5, radius * 0.05)) * np.exp(-((ly / (radius * 1.15)) ** 2)) * cross_str
    field = (halo + streak + cross)[:, :, None] * col_rgb[None, None, :] + core[:, :, None] * C_WHITE[None, None, :]
    glow[y0:y1, x0:x1] += field * (intensity * win[:, :, None])


def draw_fractal_lightning(glow_buf, p0, p1, rng_l, col_rgb, intensity=1.55, disp=24.0, depth=4, thickness=2, branch_prob=0.35):
    pts = [np.array(p0, dtype=np.float32), np.array(p1, dtype=np.float32)]
    cur_d = float(disp)
    branches = []
    for lvl in range(depth):
        new_pts = [pts[0]]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            mid = (a + b) * 0.5
            seg = b - a
            ln = float(np.linalg.norm(seg)) + 1e-4
            nx, ny = -seg[1] / ln, seg[0] / ln
            mid = mid + np.array([nx, ny], dtype=np.float32) * rng_l.uniform(-cur_d, cur_d)
            new_pts.append(mid); new_pts.append(b)
            if lvl in (1, 2) and rng_l.random() < branch_prob:
                ang_b = math.atan2(seg[1], seg[0]) + rng_l.uniform(-0.85, 0.85)
                b_end = mid + np.array([math.cos(ang_b), math.sin(ang_b)], dtype=np.float32) * (ln * rng_l.uniform(0.5, 1.1))
                branches.append((mid, b_end, cur_d * 0.5))
        pts = new_pts
        cur_d *= 0.54
    ipts = np.round(np.array(pts)).astype(np.int32)
    c_a = col_rgb * (intensity * 0.90)
    c_c = (C_WHITE * 0.85 + col_rgb * 0.35) * (intensity * 1.15)
    cv2.polylines(glow_buf, [ipts], False, (float(c_a[0]), float(c_a[1]), float(c_a[2])), max(2, thickness + 2), cv2.LINE_AA)
    cv2.polylines(glow_buf, [ipts], False, (float(c_c[0]), float(c_c[1]), float(c_c[2])), max(1, thickness), cv2.LINE_AA)
    for (ba, bb, bd) in branches:
        draw_fractal_lightning(glow_buf, ba, bb, rng_l, col_rgb, intensity=intensity * 0.62, disp=bd, depth=max(2, depth - 2), thickness=1, branch_prob=0.0)


def apply_radial_zoom_blur(hdr, strength=0.0, cx=W * 0.5, cy=H * 0.5):
    if strength <= 0.008:
        return hdr
    half = cv2.resize(hdr, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    hh, hw = half.shape[:2]
    hcx, hcy = cx * 0.5, cy * 0.5
    acc = half.copy()
    w_sum = 1.0
    for k in range(1, 7):
        sc = 1.0 + strength * (k / 6.0) * 0.24
        M = np.array([[sc, 0.0, hcx * (1.0 - sc)], [0.0, sc, hcy * (1.0 - sc)]], dtype=np.float32)
        warped = cv2.warpAffine(half, M, (hw, hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        wt = 0.82 ** k
        acc += warped * wt; w_sum += wt
    blurred = cv2.resize(acc / w_sum, (W, H), interpolation=cv2.INTER_LINEAR)
    mix = clamp01(strength * 1.15)
    return hdr * (1.0 - 0.52 * mix) + blurred * (0.72 * mix)


def apply_hdr_bloom(hdr, glow_buf, strength=1.0):
    g_h = cv2.resize(glow_buf, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    g_q = cv2.resize(g_h, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b1 = cv2.GaussianBlur(glow_buf, (0, 0), 4.2)
    b2 = cv2.resize(cv2.GaussianBlur(g_h, (0, 0), 10.5), (W, H), interpolation=cv2.INTER_LINEAR)
    b3 = cv2.resize(cv2.GaussianBlur(g_q, (0, 0), 18.0), (W, H), interpolation=cv2.INTER_LINEAR)
    return hdr + (glow_buf * 0.90 + b1 * 0.52 + b2 * 0.34 + b3 * 0.22) * strength


def finish_frame(hdr, fi, rgb_split_px=0, shake_dx=0.0, shake_dy=0.0, vig_str=0.22):
    if vig_str > 0.001:
        dx = (_G['gx'] - W * 0.5) / (W * 0.60)
        dy = (_G['gy'] - H * 0.5) / (H * 0.60)
        hdr = hdr * np.clip(1.0 - vig_str * (dx * dx + dy * dy), 0.55, 1.0)[:, :, None]
    x = np.maximum(hdr, 0.0)
    mapped = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)
    srgb = np.power(np.clip(mapped, 0.0, 1.0), 1.0 / 2.2)
    gr = cv2.resize(_G['grain'][fi % len(_G['grain'])], (W, H), interpolation=cv2.INTER_NEAREST)[:, :, None]
    rgb = np.round(np.clip(srgb + gr, 0.0, 1.0) * 255.0).astype(np.uint8)
    if abs(int(rgb_split_px)) >= 1:
        dx = int(rgb_split_px)
        out = rgb.copy()
        if dx > 0:
            out[:, dx:, 0] = rgb[:, :-dx, 0]; out[:, :dx, 0] = rgb[:, :1, 0]
            out[:, :-dx, 2] = rgb[:, dx:, 2]; out[:, -dx:, 2] = rgb[:, -1:, 2]
        else:
            adx = -dx
            out[:, :-adx, 0] = rgb[:, adx:, 0]; out[:, -adx:, 0] = rgb[:, -1:, 0]
            out[:, adx:, 2] = rgb[:, :-adx, 2]; out[:, :adx, 2] = rgb[:, :1, 2]
        rgb = out
    if abs(shake_dx) > 0.25 or abs(shake_dy) > 0.25:
        M = np.float32([[1, 0, shake_dx], [0, 1, shake_dy]])
        rgb = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return rgb


def cam_shake(dt, amp=16.0, decay=18.0, seed=1):
    if dt < 0 or dt > 0.35:
        return 0.0, 0.0
    mag = amp * math.exp(-decay * dt)
    return math.sin(dt * 92.0 + seed * 2.7) * mag, math.cos(dt * 110.0 + seed * 4.1) * mag * 0.7


# ==============================================================================
# 9-SCENE V2 DEEP-VFX + 6-POSE LIVING FLEXIBLE OPTIMUM TIMELINE (11.111s @ 60FPS)
# ==============================================================================
def render_frame(fi):
    _init_assets()
    t = fi / FPS
    T = _G['T']
    hdr = _G['void_bg'].copy()
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)

    beat_p = math.exp(-((t % BEAT) * 10.5))
    zoom_blur = 0.0
    rgb_split = 0
    sdx, sdy = 0.0, 0.0

    # ==========================================================================
    # SCENE 1 (0.000 - 0.650s): 3D ∞ LOGO + DUAL RINGS + OVER-SHOULDER AWAKENING!
    # ==========================================================================
    if t < 0.650:
        u = clamp01(t / 0.650)
        tz_cam = 1480.0 - 220.0 * ease_out_cubic(u) - 180.0 * ease_in_cubic(clamp01((t - 0.48) / 0.17))

        # Deep 3D Layer 1: Volumetric FBM Fog + Receding Cyber-Floor Grid + Warp Streaks
        add_volumetric_cyber_fog(bg_glow, t, C_CYAN, C_VIOLET, intensity=0.22)
        draw_3d_cyber_floor_grid(bg_glow, t, C_CYAN, speed=2.6, intensity=0.55, horizon_y=705.0, cam_x_off=-120.0 * u)
        draw_hyperspace_tunnel(bg_glow, t, speed=1100.0, streak_len=105.0, intensity=0.60 + 0.55 * u)
        draw_fbm_shockwave_ring(bg_glow, W * 0.58, H * 0.48, 120.0 + 460.0 * ease_out_expo(u), t, C_LIME, thick=14.0, intensity=1.15 * (1.0 - 0.65 * u))

        # Deep 3D Layer 2: Wireframe OPTIMUM + Dual Counter-Rotating 3D Text Rings + 3D ∞ Logo (right-center balanced!)
        draw_3d_extruded_mask(hdr, bg_glow, T['wf_optimum'], 60.0, -25.0, tz_cam + 340.0,
                              ry=-8.0 + 16.0 * u, scale=1.22, face_col=C_CYAN * 0.45 + C_WHITE * 0.28,
                              extrude_depth=0.0, n_slices=1, alpha=0.42, glow_str=0.35)
        draw_3d_ring(hdr, bg_glow, _G['ring_dash'], 135.0, -35.0, tz_cam + 70.0,
                     rx=8.0, ry=-14.0 + 24.0 * u, rz=t * 105.0, scale=0.92,
                     col_rgb=C_CHROME, alpha=0.90, glow_str=0.55, mirror_floor_y=360.0, mirror_alpha=0.28)
        draw_3d_ring(hdr, bg_glow, _G['ring_optimum'], 135.0, -35.0, tz_cam + 25.0,
                     rx=8.0, ry=-14.0 + 24.0 * u, rz=-t * 145.0, scale=0.88,
                     col_rgb=C_LIME, alpha=0.98, glow_str=0.92, mirror_floor_y=360.0, mirror_alpha=0.34)
        ry_logo = -26.0 + 50.0 * ease_in_out_cubic(u)
        sc_logo = 0.68 * ease_out_back(clamp01(t / 0.26), s=1.2) * (1.0 + 0.05 * beat_p)
        draw_3d_extruded_logo(hdr, bg_glow, _G['logo'], 135.0, -35.0, tz_cam - 45.0,
                              rx=4.0, ry=ry_logo, rz=math.sin(t * 5.0) * 3.0,
                              scale=sc_logo, extrude_depth=78.0, n_slices=12,
                              side_tint=C_CYAN * 0.55 + C_CHROME * 0.45, glow_str=0.25,
                              mirror_floor_y=360.0, mirror_alpha=0.34, sheen_u=u * 1.4 - 0.1)

        # Back Orbiting Energy Ribbon wrapping BEHIND Pose 1!
        draw_3d_orbit_ribbon(bg_glow, 470, 560, 220, 190, t, phase_off=0.4, tilt_deg=-18.0, col_rgb=C_CYAN, front_pass=False, intensity=1.35)
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.88)

        # Midground Pose 1 (`pose_over_shoulder`): Living 3/4 Back-Turn Swagger Hero turning smoothly in 3D space!
        ent = ease_out_cubic(clamp01(t / 0.30))
        render_living_character_3d(hdr, fg_glow, _G['C_over_shoulder'], t,
                                   tx=-485.0 + 55.0 * ent, ty=48.0, tz=1260.0 - 110.0 * u,
                                   rx=3.0, ry=24.0 - 20.0 * u, rz=-2.0 + 3.0 * u, scale=1.08,
                                   alpha=clamp01(t / 0.10), mode='swagger',
                                   rim_col=C_LIME * 0.65 + C_CYAN * 0.55, rim_dir=(1.0, -0.25), rim_str=0.95,
                                   rim_col2=C_VIOLET, rim_str2=0.52,
                                   mirror_floor_y=360.0, mirror_alpha=0.35, contact_shadow=True)

        # Foreground Ribbon crossing IN FRONT of Hero + Crackling Sword Electricity + Foreground 3D Crystal Shards!
        draw_3d_orbit_ribbon(fg_glow, 470, 560, 220, 190, t, phase_off=0.4, tilt_deg=-18.0, col_rgb=C_LIME, front_pass=True, intensity=1.40)
        rng_s1 = np.random.default_rng(int(t * 24) * 17 + 101)
        draw_fractal_lightning(fg_glow, (555, 725), (710, 792), rng_s1, C_CYAN, intensity=1.40, disp=16.0, depth=3, thickness=1, branch_prob=0.35)
        draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=1.1, intensity=0.85)
        add_hdr_anamorphic_flare(fg_glow, W * 0.56, H * 0.47, 90.0, C_CYAN * 0.6 + C_LIME * 0.5, intensity=0.80 * (1.0 - 0.3 * u))
        if t > 0.50:
            zoom_blur = ease_in_cubic((t - 0.50) / 0.15) * 0.85
            rgb_split = int(12 * zoom_blur)

    # ==========================================================================
    # SCENE 2 (0.650 - 1.550s): "GO!" & "now" EXPLOSIVE PARKOUR LAUNCH (`pose_launch`)!
    # ==========================================================================
    elif t < 1.550:
        tl = t - 0.650
        add_volumetric_cyber_fog(bg_glow, t, C_LIME if tl >= 0.40 else C_VIOLET, C_CYAN, intensity=0.26)
        draw_3d_cyber_floor_grid(bg_glow, t, C_LIME if tl >= 0.40 else C_VIOLET, speed=5.2, intensity=0.62, horizon_y=690.0)
        if tl < 0.400:
            # 0.65-1.05s: "GO!" 3D Block Slam + Pose 2 (`pose_launch`) Rocketing Forward With Speed Ghosts!
            u = clamp01(tl / 0.400)
            draw_hyperspace_tunnel(bg_glow, t, speed=2600.0, streak_len=210.0, intensity=1.25)
            draw_fbm_shockwave_ring(bg_glow, W * 0.5, H * 0.5, 90.0 + 620.0 * ease_out_expo(u), t, C_VIOLET * 0.6 + C_CYAN * 0.6, thick=16.0, intensity=1.45 * (1.0 - 0.55 * u))
            tz = 1120.0 + 180.0 * (1.0 - ease_out_expo(u * 2.2))
            draw_3d_extruded_mask(hdr, bg_glow, T['go'], -210.0, -35.0, tz,
                                  rx=6.0, ry=-18.0 + 24.0 * u, rz=-4.0 + 6.0 * u,
                                  scale=1.22, face_col=C_VIOLET * 0.45 + C_CYAN * 0.85,
                                  side_col=C_VIOLET * 0.85, rim_col=C_WHITE,
                                  extrude_depth=110.0, n_slices=14, glow_str=0.82,
                                  mirror_floor_y=320.0, mirror_alpha=0.38)
            draw_3d_orbit_ribbon(bg_glow, 1340, 540, 260, 210, t, phase_off=1.2, tilt_deg=16.0, col_rgb=C_CYAN, front_pass=False, intensity=1.45)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.88)

            # Living Flexible Parkour Launch Hero (`pose_launch`) thrusting right toward camera!
            lp = ease_out_expo(u)
            render_living_character_3d(hdr, fg_glow, _G['C_launch'], t,
                                       tx=470.0 - 110.0 * lp, ty=35.0 - 45.0 * lp, tz=1680.0 - 520.0 * lp,
                                       rx=-5.0, ry=-24.0 + 18.0 * u, rz=-6.0 + 8.0 * u, scale=1.18,
                                       mode='sprint', rim_col=C_CYAN, rim_dir=(-1.0, -0.2), rim_str=1.05,
                                       rim_col2=C_VIOLET, rim_str2=0.65, squash_y=0.06 * math.sin(u * math.pi), lean_x=-18.0,
                                       mirror_floor_y=340.0, mirror_alpha=0.32, ghost_trails=3)
            draw_3d_orbit_ribbon(fg_glow, 1340, 540, 260, 210, t, phase_off=1.2, tilt_deg=16.0, col_rgb=C_LIME, front_pass=True, intensity=1.50)
            rng_l2 = np.random.default_rng(int(t * 24) * 23 + 202)
            draw_fractal_lightning(fg_glow, (1080, 480), (1440, 620), rng_l2, C_CYAN, intensity=1.45, disp=34.0, depth=4, thickness=2, branch_prob=0.40)
            draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=2.2, intensity=1.05)
            add_hdr_anamorphic_flare(fg_glow, W * 0.5, H * 0.46, 130.0 * math.exp(-tl * 4.0), C_VIOLET * 0.6 + C_CYAN * 0.6, intensity=1.55)
            sdx, sdy = cam_shake(tl, amp=19.0, decay=20.0, seed=2)
            rgb_split = int(15 * math.exp(-tl * 8.5))
        else:
            # 1.05-1.55s: Cyber-Lime "now" Laser Bounce + Pose 2 (`pose_launch`) Vaulting Dynamically Off Laser!
            dt = tl - 0.400
            u = clamp01(dt / 0.500)
            draw_hyperspace_tunnel(bg_glow, t, speed=2800.0, streak_len=230.0, intensity=1.05 + 0.8 * ease_in_cubic(u))
            draw_neon_laser(bg_glow, (0, 680), (W, 680), C_LIME, thick=7.0, intensity=1.85)
            draw_fbm_shockwave_ring(bg_glow, W * 0.45, 680.0, 60.0 + 520.0 * ease_out_expo(u), t, C_LIME, thick=14.0, intensity=1.35 * (1.0 - 0.5 * u))
            bounce_y = -210.0 * (1.0 - ease_out_back(clamp01(dt / 0.16), s=1.4))
            tz = 1140.0 - 440.0 * ease_in_cubic(clamp01((dt - 0.30) / 0.20))
            draw_3d_extruded_mask(hdr, bg_glow, T['now'], -195.0, 15.0 + bounce_y, tz,
                                  rx=4.0, ry=14.0 - 22.0 * u, rz=-2.5,
                                  scale=1.22, face_col=C_LIME, side_col=C_LIME * 0.42 + C_CYAN * 0.18,
                                  rim_col=C_WHITE, extrude_depth=115.0, n_slices=14, glow_str=0.88,
                                  mirror_floor_y=215.0, mirror_alpha=0.42)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.88)

            # Hero vaults upward & forward off the neon-lime laser horizon with elastic stretch (100% inside frame!)
            vault_y = -68.0 * math.sin(u * math.pi)
            render_living_character_3d(hdr, fg_glow, _G['C_launch'], t,
                                       tx=465.0 - 75.0 * u, ty=68.0 + vault_y, tz=1340.0 - 320.0 * ease_in_cubic(clamp01((dt - 0.28) / 0.22)),
                                       rx=5.0, ry=-12.0 + 26.0 * u, rz=8.0 - 16.0 * u, scale=1.06,
                                       mode='sprint', flip_x=True,
                                       rim_col=C_LIME, rim_dir=(0.0, 1.0), rim_str=0.95, rim_col2=C_CYAN, rim_str2=0.45,
                                       squash_y=0.07 * math.sin(u * math.pi), lean_x=18.0,
                                       mirror_floor_y=320.0, mirror_alpha=0.35, ghost_trails=2)
            draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=2.5, intensity=1.10)
            if dt > 0.26:
                zb = ease_in_cubic((dt - 0.26) / 0.24)
                zoom_blur = zb * 1.15
                rgb_split = int(16 * zb)
            sdx, sdy = cam_shake(dt, amp=20.0, decay=20.0, seed=3)

    # ==========================================================================
    # SCENE 3 (1.550 - 2.850s): TRUE 2.5D DEPTH SANDWICH — "01 — BEYOND" + LIVING QUICK-DRAW (`pose_draw`)!
    #   LAYER ORDER: Cyber-Grid & Fog -> BEYOND & EVERY (BEHIND) -> LIVING POSE_DRAW -> LIMITS. & LASERS (IN FRONT!)
    # ==========================================================================
    elif t < 2.850:
        tl = t - 1.550
        u = clamp01(tl / 1.300)
        add_volumetric_cyber_fog(bg_glow, t, C_CYAN, C_VIOLET, intensity=0.25)
        draw_3d_cyber_floor_grid(bg_glow, t, C_CYAN, speed=3.0, intensity=0.58, horizon_y=705.0, cam_x_off=180.0 * (u - 0.5))
        draw_hyperspace_tunnel(bg_glow, t, speed=1250.0, streak_len=105.0, intensity=0.55)

        cam_ry = -18.0 + 30.0 * ease_in_out_cubic(u)
        cam_rx = 6.0 - 3.5 * u
        cam_rz = -3.0 + 4.5 * u
        tz_base = 1380.0 - 180.0 * ease_out_cubic(clamp01(tl / 0.35)) - 260.0 * ease_in_cubic(clamp01((tl - 1.05) / 0.25))

        p1 = ease_out_back(clamp01(tl / 0.18), s=1.2)
        p2 = ease_out_back(clamp01((tl - 0.14) / 0.18), s=1.2)
        p3 = ease_out_back(clamp01((tl - 0.30) / 0.18), s=1.25)
        p4 = ease_out_back(clamp01((tl - 0.46) / 0.20), s=1.35)

        # BACK TYPOGRAPHY LAYER (BEHIND THE CHARACTER -> TRUE 3D DEPTH, ZERO COLLISION WITH HERO'S HEAD!)
        draw_3d_extruded_mask(hdr, bg_glow, T['ch01'], -455.0, -355.0, tz_base + 80.0,
                              rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=1.00, face_col=C_LIME, extrude_depth=16.0, n_slices=4, glow_str=0.55)
        draw_3d_extruded_mask(hdr, bg_glow, T['they_cant'], -285.0, -210.0, tz_base + 95.0 + (1.0 - p1) * 420.0,
                              rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=0.96 * p1,
                              face_col=C_WHITE, side_col=C_CYAN * 0.38 + C_CHROME * 0.30, rim_col=C_ICE,
                              extrude_depth=88.0, n_slices=12, alpha=clamp01(tl / 0.08), glow_str=0.48)
        if tl >= 0.12:
            draw_3d_extruded_mask(hdr, bg_glow, T['every'], -385.0, -25.0, tz_base + 55.0 + (1.0 - p2) * 380.0,
                                  rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=0.92 * p2,
                                  face_col=C_CHROME, side_col=C_VIOLET * 0.38 + C_CYAN * 0.25, rim_col=C_WHITE,
                                  extrude_depth=84.0, n_slices=12, alpha=clamp01((tl - 0.12) / 0.08), glow_str=0.45)
        if tl >= 0.28:
            draw_3d_extruded_mask(hdr, bg_glow, T['limit_it'], -345.0, 118.0, tz_base + 10.0,
                                  rx=cam_rx, ry=cam_ry, rz=cam_rz - 3.0, scale=0.94 * p3,
                                  face_col=C_LIME, side_col=C_LIME * 0.40, rim_col=C_WHITE,
                                  extrude_depth=44.0, n_slices=8, alpha=clamp01((tl - 0.28) / 0.08), glow_str=0.82)

        # Back Orbiting Energy Ribbon + Shockwave behind crouching Quick-Draw Hero!
        draw_3d_orbit_ribbon(bg_glow, 1425, 575, 250, 195, t, phase_off=0.0, tilt_deg=-12.0, col_rgb=C_CYAN, front_pass=False, intensity=1.40)
        if tl >= 0.44:
            draw_fbm_shockwave_ring(bg_glow, 1425, 590, 95.0 + 480.0 * ease_out_expo(clamp01((tl - 0.44) / 0.55)), t, C_CYAN, thick=14.0, intensity=1.35 * clamp01(1.0 - (tl - 0.44) / 0.7))
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)

        # MIDGROUND POSE 3 (`pose_draw`): Living Crouched Samurai Quick-Draw Hero (breathing, beat bounce, sword charge!)
        h_ent = ease_out_back(clamp01(tl / 0.24), s=1.1)
        render_living_character_3d(hdr, fg_glow, _G['C_draw'], t,
                                   tx=465.0 + 90.0 * (1.0 - h_ent) - 30.0 * u, ty=72.0, tz=tz_base - 30.0,
                                   rx=cam_rx * 0.6, ry=cam_ry * 0.75 - 8.0, rz=cam_rz * 0.5, scale=1.06,
                                   alpha=clamp01(tl / 0.08), mode='crouch',
                                   rim_col=C_CYAN, rim_dir=(-1.0, 0.25), rim_str=0.95,
                                   rim_col2=C_LIME, rim_str2=0.52,
                                   mirror_floor_y=365.0, mirror_alpha=0.38, contact_shadow=True)

        # Live crackling electricity right along the half-drawn sword hilt!
        rng_d = np.random.default_rng(int(t * 24) * 29 + 303)
        draw_fractal_lightning(fg_glow, (1265, 625), (1585, 675), rng_d, C_CYAN, intensity=1.45, disp=22.0, depth=4, thickness=2, branch_prob=0.40)
        draw_fractal_lightning(fg_glow, (1290, 632), (1540, 668), rng_d, C_LIME, intensity=1.30, disp=18.0, depth=3, thickness=1, branch_prob=0.30)
        draw_3d_orbit_ribbon(fg_glow, 1425, 575, 250, 195, t, phase_off=0.0, tilt_deg=-12.0, col_rgb=C_LIME, front_pass=True, intensity=1.35)

        # FOREGROUND LAYER (CROSSES IN FRONT OF HERO'S LOWER STANCE -> TRUE 2.5D DEPTH SANDWICH!)
        draw_neon_laser(fg_glow, (0, 770), (W, 855), C_CYAN * 0.8 + C_VIOLET * 0.4, thick=4.0, intensity=1.35)
        draw_neon_laser(fg_glow, (0, 812), (W, 905), C_CYAN, thick=2.4, intensity=1.00)
        if tl >= 0.44:
            draw_3d_extruded_mask(hdr, fg_glow, T['limits'], -155.0, 230.0, tz_base - 115.0 + (1.0 - p4) * 340.0,
                                  rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=1.02 * p4,
                                  face_col=C_CYAN, side_col=C_VIOLET * 0.55 + C_CYAN * 0.35, rim_col=C_WHITE,
                                  extrude_depth=92.0, n_slices=12, alpha=clamp01((tl - 0.44) / 0.08), glow_str=0.88,
                                  mirror_floor_y=365.0, mirror_alpha=0.42)
            sdx, sdy = cam_shake(tl - 0.44, amp=16.0, decay=18.0, seed=4)
            if tl < 0.62:
                add_hdr_anamorphic_flare(fg_glow, 1345, 645, 115.0 * math.exp(-(tl - 0.44) * 8.0), C_CYAN * 0.7 + C_LIME * 0.5, intensity=1.55)

        draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=1.3, intensity=0.95)
        if tl > 1.08:
            zb = ease_in_cubic((tl - 1.08) / 0.22)
            zoom_blur = zb * 1.05
            rgb_split = int(14 * zb)

    # ==========================================================================
    # SCENE 4 (2.850 - 4.450s): HYPERSPACE WARP + ZERO-G FLYING CYBER-KICK (`pose_airkick`)!
    # ==========================================================================
    elif t < 4.450:
        tl = t - 2.850
        add_volumetric_cyber_fog(bg_glow, t, C_VIOLET, C_CYAN, intensity=0.28, floor_bias=False)
        if tl < 1.000:
            u = clamp01(tl / 1.000)
            draw_hyperspace_tunnel(bg_glow, t, speed=3800.0, streak_len=290.0, intensity=1.60, cam_roll=tl * 28.0)
            # Tumbling 3D words racing in deep background
            if tl < 0.58:
                w1 = clamp01(tl / 0.58)
                tz1 = 2300.0 - 1700.0 * ease_in_cubic(w1)
                draw_3d_extruded_mask(hdr, bg_glow, T['speed'], -280.0 + 220.0 * w1, -120.0, max(420.0, tz1),
                                      rx=-12.0 + 26.0 * w1, ry=32.0 - 60.0 * w1, rz=-15.0 + 30.0 * w1,
                                      scale=1.35, face_col=C_WHITE, side_col=C_CYAN * 0.65,
                                      extrude_depth=90.0, n_slices=10, alpha=math.sin(w1 * math.pi) ** 0.45, glow_str=0.92)
            if tl >= 0.34:
                w2 = clamp01((tl - 0.34) / 0.66)
                tz2 = 2350.0 - 1750.0 * ease_in_cubic(w2)
                draw_3d_extruded_mask(hdr, bg_glow, T['no_fear'], 180.0 - 240.0 * w2, 165.0, max(420.0, tz2),
                                      rx=14.0 - 24.0 * w2, ry=-28.0 + 56.0 * w2, rz=12.0 - 24.0 * w2,
                                      scale=1.22, face_col=C_LIME, side_col=C_CYAN * 0.55,
                                      extrude_depth=88.0, n_slices=10, alpha=math.sin(w2 * math.pi) ** 0.45, glow_str=1.00)
            draw_3d_orbit_ribbon(bg_glow, 960 + 220 * (u - 0.5), 520, 320, 220, t * 1.4, phase_off=2.1, tilt_deg=-25.0, col_rgb=C_VIOLET, front_pass=False, intensity=1.50)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.88)

            # POSE 4 (`pose_airkick`): ZERO-GRAVITY ACROBATIC FLYING CYBER-KICK SOARING CRISP & 100% INSIDE FRAME!!
            kx = -340.0 + 720.0 * ease_in_out_cubic(u)
            ky = 65.0 - 75.0 * math.sin(u * math.pi)
            kz = 1480.0 - 160.0 * math.sin(u * math.pi)
            render_living_character_3d(hdr, fg_glow, _G['C_airkick'], t,
                                       tx=kx, ty=ky, tz=kz,
                                       rx=-6.0 + 12.0 * u, ry=-24.0 + 44.0 * u, rz=-14.0 + 28.0 * u, scale=1.06,
                                       mode='airkick', rim_col=C_CYAN, rim_dir=(0.8, -0.5), rim_str=0.95,
                                       rim_col2=C_LIME, rim_str2=0.58, squash_y=0.04 * math.sin(u * 2 * math.pi), lean_x=20.0,
                                       ghost_trails=3)
            draw_3d_orbit_ribbon(fg_glow, 960 + 220 * (u - 0.5), 540, 310, 210, t * 1.4, phase_off=2.1, tilt_deg=-25.0, col_rgb=C_CYAN, front_pass=True, intensity=1.45)
            rng_k = np.random.default_rng(int(t * 24) * 37 + 404)
            draw_fractal_lightning(fg_glow, (W*0.5 + kx*0.75, H*0.5 + ky*0.75), (W*0.5 + kx*0.75 + 240, H*0.5 + ky*0.75 - 105),
                                   rng_k, C_LIME, intensity=1.45, disp=32.0, depth=4, thickness=2, branch_prob=0.40)
            draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=3.2, intensity=1.15)
            zoom_blur = 0.24 + 0.16 * math.sin(u * math.pi)
            rgb_split = int(8 * math.sin(u * math.pi))
        else:
            # 3.85-4.45s: Diagonal Laser Slice "02 — POWER" + Zero-G Hero Flying Cleanly Left of Laser!
            dt = tl - 1.000
            u = clamp01(dt / 0.600)
            draw_3d_cyber_floor_grid(bg_glow, t, C_VIOLET, speed=4.5, intensity=0.52, horizon_y=710.0)
            draw_hyperspace_tunnel(bg_glow, t, speed=2300.0, streak_len=185.0, intensity=0.90)
            lx_top = 860.0 - 90.0 * u
            draw_neon_laser(bg_glow, (lx_top, -40), (lx_top + 185.0, H + 40), C_VIOLET * 0.55 + C_CYAN * 0.75, thick=6.5, intensity=1.95)
            tz_s = 1220.0 - 260.0 * ease_in_cubic(clamp01((dt - 0.38) / 0.22))
            p_in = ease_out_back(clamp01(dt / 0.20), s=1.25)
            draw_3d_extruded_mask(hdr, bg_glow, T['ch02'], 440.0, -215.0, tz_s,
                                  ry=-16.0 + 18.0 * u, rz=-5.0, scale=1.05, face_col=C_CYAN, extrude_depth=18.0, n_slices=4, glow_str=0.65)
            draw_3d_extruded_mask(hdr, bg_glow, T['speed'], 295.0, -20.0, tz_s - 35.0,
                                  rx=5.0, ry=-20.0 + 28.0 * u, rz=-4.0, scale=1.18 * p_in,
                                  face_col=C_WHITE, side_col=C_VIOLET * 0.65, rim_col=C_CYAN,
                                  extrude_depth=96.0, n_slices=12, glow_str=0.72, mirror_floor_y=280.0, mirror_alpha=0.35)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.88)

            # Hero executes agile airborne cyber-kick cleanly on left of diagonal laser!
            render_living_character_3d(hdr, fg_glow, _G['C_airkick'], t,
                                       tx=-410.0 + 65.0 * u, ty=-25.0 + 25.0 * u, tz=1180.0 - 150.0 * u,
                                       rx=4.0, ry=16.0 - 22.0 * u, rz=-10.0 + 16.0 * u, scale=1.12,
                                       mode='airkick', rim_col=C_VIOLET * 0.5 + C_CYAN * 0.7, rim_dir=(1.0, 0.0), rim_str=1.10,
                                       rim_col2=C_LIME, rim_str2=0.60, mirror_floor_y=340.0, mirror_alpha=0.32, ghost_trails=2)
            draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=2.0, intensity=1.00)
            sdx, sdy = cam_shake(dt, amp=16.0, decay=18.0, seed=5)
            if dt > 0.42:
                zoom_blur = ease_in_cubic((dt - 0.42) / 0.18) * 0.95

    # ==========================================================================
    # SCENE 5 (4.450 - 5.250s): "POWER." RING LOCK + OVER-SHOULDER LIGHTNING CHARGE!
    # ==========================================================================
    elif t < 5.250:
        tl = t - 4.450
        u = clamp01(tl / 0.800)
        add_volumetric_cyber_fog(bg_glow, t, C_CYAN, C_VIOLET, intensity=0.28)
        draw_3d_cyber_floor_grid(bg_glow, t, C_CYAN, speed=3.5, intensity=0.58, horizon_y=705.0)
        draw_hyperspace_tunnel(bg_glow, t, speed=1500.0, streak_len=125.0, intensity=0.72)
        draw_fbm_shockwave_ring(bg_glow, W * 0.5, H * 0.48, 120.0 + 580.0 * ease_out_expo(u), t, C_CYAN, thick=16.0, intensity=1.45 * (1.0 - 0.55 * u))

        tz = 1320.0 - 150.0 * ease_out_cubic(clamp01(tl / 0.25)) - 220.0 * ease_in_cubic(clamp01((tl - 0.60) / 0.20))
        draw_3d_ring(hdr, bg_glow, _G['ring_power'], 0.0, -25.0, tz + 95.0,
                     rx=10.0, ry=14.0 - 28.0 * u, rz=tl * 175.0, scale=1.08,
                     col_rgb=C_LIME * 0.65 + C_WHITE * 0.45, alpha=0.95, glow_str=0.82,
                     mirror_floor_y=365.0, mirror_alpha=0.32)
        p_in = ease_out_back(clamp01(tl / 0.22), s=1.3)
        draw_3d_extruded_mask(hdr, bg_glow, T['power_dot'], -120.0, -15.0, tz + 20.0,
                              rx=5.0, ry=14.0 - 28.0 * u, rz=-2.5 + 5.0 * u, scale=1.12 * p_in,
                              face_col=C_CYAN, side_col=C_VIOLET * 0.72, rim_col=C_WHITE,
                              extrude_depth=105.0, n_slices=13, glow_str=0.92,
                              mirror_floor_y=365.0, mirror_alpha=0.40)
        draw_3d_orbit_ribbon(bg_glow, 1400, 560, 230, 195, t, phase_off=1.8, tilt_deg=15.0, col_rgb=C_VIOLET, front_pass=False, intensity=1.40)
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)

        # Living Over-Shoulder Boss Pose (`pose_over_shoulder`, flipped!) charging high-voltage lightning into the ring!
        render_living_character_3d(hdr, fg_glow, _G['C_over_shoulder'], t,
                                   tx=455.0 - 45.0 * u, ty=62.0, tz=tz - 85.0,
                                   rx=4.0, ry=-18.0 + 24.0 * u, rz=2.0, scale=1.06,
                                   mode='swagger', flip_x=True,
                                   rim_col=C_CYAN, rim_dir=(-1.0, -0.2), rim_str=1.10, rim_col2=C_LIME, rim_str2=0.58,
                                   mirror_floor_y=365.0, mirror_alpha=0.38, contact_shadow=True)
        draw_3d_orbit_ribbon(fg_glow, 1400, 560, 230, 195, t, phase_off=1.8, tilt_deg=15.0, col_rgb=C_CYAN, front_pass=True, intensity=1.45)
        rng_p5 = np.random.default_rng(int(t * 24) * 41 + 505)
        draw_fractal_lightning(fg_glow, (1245, 725), (935, 535), rng_p5, C_CYAN, intensity=1.55, disp=36.0, depth=4, thickness=2, branch_prob=0.45)
        draw_fractal_lightning(fg_glow, (1235, 735), (1040, 610), rng_p5, C_LIME, intensity=1.40, disp=24.0, depth=3, thickness=1, branch_prob=0.35)
        draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=1.6, intensity=1.00)
        add_hdr_anamorphic_flare(fg_glow, W * 0.45, H * 0.48, 120.0 * (0.65 + 0.5 * math.exp(-tl * 5.0)),
                                 C_CYAN * 0.8 + C_VIOLET * 0.4, intensity=1.45)
        sdx, sdy = cam_shake(tl, amp=17.0, decay=18.0, seed=6)
        rgb_split = int(12 * math.exp(-tl * 8.0))

    # ==========================================================================
    # SCENE 6 (5.250 - 7.700s): LASER BOUNCE -> "03 — NEXT-GEN" SLASH -> GIANT "unreal" LAUNCH!
    # ==========================================================================
    elif t < 7.700:
        tl = t - 5.250
        if tl < 0.650:
            # 5.25-5.90s: Glowing Cyber-Lime "next! / GEN" Laser Bounce + Volumetric Lime Storm + Cyber Grid!
            u = clamp01(tl / 0.650)
            add_volumetric_cyber_fog(bg_glow, t, C_LIME, C_CYAN, intensity=0.25)
            draw_3d_cyber_floor_grid(bg_glow, t, C_LIME, speed=4.2, intensity=0.58, horizon_y=695.0)
            draw_hyperspace_tunnel(bg_glow, t, speed=1650.0, streak_len=135.0, intensity=0.65)
            draw_neon_laser(bg_glow, (0, 560), (W, 560), C_LIME, thick=6.5, intensity=1.85)
            draw_fbm_shockwave_ring(bg_glow, W * 0.5, 560.0, 70.0 + 480.0 * ease_out_expo(u), t, C_LIME, thick=14.0, intensity=1.25 * (1.0 - 0.5 * u))
            p_n = ease_out_back(clamp01(tl / 0.20), s=1.35)
            draw_3d_extruded_mask(hdr, bg_glow, T['next_bang'], 0.0, -115.0 - 60.0 * (1.0 - p_n), 1160.0,
                                  ry=-10.0 + 18.0 * u, scale=1.18 * p_n, face_col=C_LIME,
                                  side_col=C_LIME * 0.42, rim_col=C_WHITE, extrude_depth=75.0, n_slices=10, glow_str=0.95)
            if tl >= 0.26:
                pg = ease_out_expo(clamp01((tl - 0.26) / 0.22))
                draw_3d_extruded_mask(hdr, bg_glow, T['gen'], 0.0, 145.0, 1120.0 + (1.0 - pg) * 350.0,
                                      ry=-8.0 + 14.0 * u, scale=1.35, face_col=C_WHITE,
                                      side_col=C_CYAN * 0.55, rim_col=C_ICE, extrude_depth=95.0, n_slices=12,
                                      alpha=clamp01((tl - 0.26) / 0.07), glow_str=0.72, mirror_floor_y=335.0, mirror_alpha=0.34)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.88)
            draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=1.8, intensity=0.95)
            sdx, sdy = cam_shake(tl, amp=15.0, decay=18.0, seed=7)

        elif tl < 1.400:
            # 5.90-6.65s: >>> POSE 5 (`pose_slash`): ELASTIC 3D DIAGONAL BLADE CLEAVE + RIBBONS + SHARDS! <<<
            dt = tl - 0.650
            u = clamp01(dt / 0.750)
            add_volumetric_cyber_fog(bg_glow, t, C_CYAN, C_LIME, intensity=0.28)
            draw_3d_cyber_floor_grid(bg_glow, t, C_CYAN, speed=5.5, intensity=0.60, horizon_y=705.0)
            draw_hyperspace_tunnel(bg_glow, t, speed=3000.0, streak_len=245.0, intensity=1.25)
            ep_s = ease_out_expo(clamp01(dt / 0.28))
            draw_neon_laser(bg_glow, (-80, 860), (-80 + 2150 * ep_s, 860 - 650 * ep_s), C_CYAN * 0.7 + C_LIME * 0.5, thick=9.5 * (1.0 - 0.35 * u), intensity=2.0)
            draw_fbm_shockwave_ring(bg_glow, 1420, 500, 85.0 + 620.0 * ease_out_expo(u), t, C_CYAN * 0.6 + C_LIME * 0.6, thick=18.0, intensity=1.55 * (1.0 - 0.55 * u))

            p_b = ease_out_back(clamp01(dt / 0.22), s=1.2)
            cam_ry = -12.0 + 18.0 * u
            draw_3d_extruded_mask(hdr, bg_glow, T['ch03'], -395.0, -285.0, 1340.0,
                                  ry=cam_ry, scale=0.98, face_col=C_LIME, extrude_depth=14.0, n_slices=4, glow_str=0.65)
            draw_3d_extruded_mask(hdr, bg_glow, T['built'], -365.0, -110.0, 1320.0,
                                  rx=4.0, ry=cam_ry, scale=0.96 * p_b, face_col=C_WHITE,
                                  side_col=C_CYAN * 0.45, rim_col=C_ICE, extrude_depth=84.0, n_slices=12, glow_str=0.58)
            draw_3d_extruded_mask(hdr, bg_glow, T['different'], -295.0, 88.0, 1290.0,
                                  rx=4.0, ry=cam_ry, scale=0.82 * p_b, face_col=C_CYAN * 0.85 + C_VIOLET * 0.35,
                                  side_col=C_VIOLET * 0.72, rim_col=C_WHITE, extrude_depth=88.0, n_slices=12,
                                  glow_str=0.80, mirror_floor_y=320.0, mirror_alpha=0.38)
            draw_3d_orbit_ribbon(bg_glow, 1435, 515, 275, 225, t * 1.3, phase_off=0.7, tilt_deg=-22.0, col_rgb=C_CYAN, front_pass=False, intensity=1.55)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)

            # Living Flexible Mid-Air Blade Slash (`pose_slash`) soaring cleanly on Right 40%!
            h_ep = ease_out_expo(clamp01(dt / 0.32))
            hx_3d = 665.0 - 210.0 * h_ep - 35.0 * u
            hy_3d = 75.0 - 95.0 * h_ep - 18.0 * u
            render_living_character_3d(hdr, fg_glow, _G['C_slash'], t,
                                       tx=hx_3d, ty=hy_3d, tz=1220.0 - 110.0 * u,
                                       rx=-4.0, ry=-20.0 + 26.0 * u, rz=-8.0 + 6.0 * u, scale=1.18,
                                       mode='slash', rim_col=C_LIME * 0.55 + C_CYAN * 0.75, rim_dir=(-0.7, -0.6), rim_str=1.15,
                                       rim_col2=C_VIOLET, rim_str2=0.55, squash_y=0.07 * math.sin(u * math.pi), lean_x=-20.0,
                                       mirror_floor_y=345.0, mirror_alpha=0.34, ghost_trails=3)

            draw_3d_orbit_ribbon(fg_glow, 1435, 515, 275, 225, t * 1.3, phase_off=0.7, tilt_deg=-22.0, col_rgb=C_LIME, front_pass=True, intensity=1.60)
            rng_h = np.random.default_rng(int(t * 24) * 31 + 590)
            for k in range(3):
                draw_fractal_lightning(fg_glow, (1430, 465), (1715, 275), rng_h,
                                       C_CYAN if k % 2 == 0 else C_LIME, intensity=1.55, disp=24.0, depth=4, thickness=2 if k == 0 else 1, branch_prob=0.40)
            draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=2.8, intensity=1.20)
            add_hdr_anamorphic_flare(fg_glow, 1470, 445, 125.0 * math.exp(-dt * 4.5), C_CYAN * 0.7 + C_LIME * 0.5, intensity=1.55, angle_deg=-18.0)
            sdx, sdy = cam_shake(dt, amp=20.0, decay=18.0, seed=8)
            rgb_split = int(15 * math.exp(-dt * 7.5))
            if dt > 0.56:
                zoom_blur = ease_in_cubic((dt - 0.56) / 0.19) * 0.85

        else:
            # 6.65-7.70s: GIANT BLAZING CYBER-LIME "always unreal" + LIVING PARKOUR LEAP (`pose_launch`)!
            dt = tl - 1.400
            u = clamp01(dt / 1.050)
            add_volumetric_cyber_fog(bg_glow, t, C_LIME, C_CYAN, intensity=0.28)
            draw_3d_cyber_floor_grid(bg_glow, t, C_LIME, speed=3.6, intensity=0.58, horizon_y=705.0)
            draw_hyperspace_tunnel(bg_glow, t, speed=1300.0, streak_len=115.0, intensity=0.58)
            tz = 1320.0 - 160.0 * ease_out_cubic(clamp01(dt / 0.30)) - 260.0 * ease_in_cubic(clamp01((dt - 0.82) / 0.23))
            cam_ry = 14.0 - 26.0 * ease_in_out_cubic(u)

            draw_3d_ring(hdr, bg_glow, _G['ring_unreal'], -60.0, -35.0, tz + 150.0,
                         rx=6.0, ry=cam_ry, rz=-dt * 130.0, scale=1.18,
                         col_rgb=C_LIME, alpha=0.88, glow_str=0.88, mirror_floor_y=360.0, mirror_alpha=0.28)
            p_u = ease_out_back(clamp01(dt / 0.22), s=1.25)
            draw_3d_extruded_mask(hdr, bg_glow, T['always'], -255.0, -185.0, tz + 15.0,
                                  rx=5.0, ry=cam_ry, scale=1.02 * p_u, face_col=C_WHITE,
                                  side_col=C_CYAN * 0.45, extrude_depth=55.0, n_slices=9, glow_str=0.68)
            draw_3d_extruded_mask(hdr, bg_glow, T['unreal'], -235.0, 25.0, tz - 15.0,
                                  rx=5.0, ry=cam_ry, scale=1.02 * p_u * (1.0 + 0.04 * beat_p),
                                  face_col=C_LIME, side_col=C_LIME * 0.45 + C_CYAN * 0.20, rim_col=C_WHITE,
                                  extrude_depth=115.0, n_slices=14, glow_str=1.02,
                                  mirror_floor_y=275.0, mirror_alpha=0.46)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.88)

            # Dynamic Parkour Hero (`pose_launch`) leaping cleanly on right without overlapping "unreal"!
            render_living_character_3d(hdr, fg_glow, _G['C_launch'], t,
                                       tx=565.0 - 65.0 * u, ty=48.0 - 40.0 * math.sin(u * math.pi), tz=tz - 85.0,
                                       rx=4.0, ry=-20.0 + 26.0 * u, rz=-5.0 + 8.0 * u, scale=1.00,
                                       mode='sprint', rim_col=C_LIME, rim_dir=(-1.0, 0.0), rim_str=1.05,
                                       rim_col2=C_CYAN, rim_str2=0.48, squash_y=0.05 * math.sin(u * math.pi),
                                       mirror_floor_y=340.0, mirror_alpha=0.35, ghost_trails=2)
            draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=1.8, intensity=1.00)
            add_hdr_anamorphic_flare(fg_glow, W * 0.42, H * 0.50, 140.0 * (0.65 + 0.45 * math.exp(-dt * 4.5)), C_LIME, intensity=1.20)
            sdx, sdy = cam_shake(dt, amp=16.0, decay=18.0, seed=9)
            if dt > 0.82:
                zb = ease_in_cubic((dt - 0.82) / 0.23)
                zoom_blur = zb * 1.10
                rgb_split = int(14 * zb)

    # ==========================================================================
    # SCENE 7 (7.700 - 8.750s): SYMMETRICAL 3D MIRROR ("ZERO / in the / LIMITS") + ZERO-G GLIDE!
    # ==========================================================================
    elif t < 8.750:
        tl = t - 7.700
        add_volumetric_cyber_fog(bg_glow, t, C_CYAN, C_VIOLET, intensity=0.26)
        draw_3d_cyber_floor_grid(bg_glow, t, C_CYAN, speed=4.8, intensity=0.55, horizon_y=705.0)
        draw_hyperspace_tunnel(bg_glow, t, speed=3200.0 if tl < 0.26 else 1450.0, streak_len=245.0 if tl < 0.26 else 125.0, intensity=1.30 if tl < 0.26 else 0.62)

        if tl < 0.26:
            zoom_blur = 0.95 * (1.0 - tl / 0.26)
            rgb_split = int(16 * (1.0 - tl / 0.26))
            add_hdr_anamorphic_flare(bg_glow, W * 0.5, H * 0.5, 130.0, C_CYAN, intensity=1.40)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.90)
        else:
            dt = tl - 0.26
            um = clamp01(dt / 0.79)
            tz = 1350.0 - 200.0 * ease_out_cubic(clamp01(dt / 0.28)) - 220.0 * ease_in_cubic(clamp01((dt - 0.58) / 0.21))
            cam_ry = -12.0 + 24.0 * ease_in_out_cubic(um)
            p_m = ease_out_back(clamp01(dt / 0.20), s=1.2)

            draw_3d_extruded_mask(hdr, bg_glow, T['zero'][::-1, :], -85.0, -355.0, tz + 55.0,
                                  rx=-6.0, ry=cam_ry, scale=1.06 * p_m, face_col=C_CYAN * 0.45 + C_WHITE * 0.28,
                                  extrude_depth=24.0, n_slices=4, alpha=0.34, glow_str=0.36)
            draw_3d_extruded_mask(hdr, bg_glow, T['zero'], -85.0, -135.0, tz - 5.0,
                                  rx=4.0, ry=cam_ry, scale=1.10 * p_m, face_col=C_WHITE,
                                  side_col=C_CYAN * 0.45, rim_col=C_ICE, extrude_depth=84.0, n_slices=11, glow_str=0.65)
            draw_3d_extruded_mask(hdr, bg_glow, T['in_the'], -85.0, 10.0, tz - 35.0,
                                  rx=4.0, ry=cam_ry, scale=1.04 * p_m, face_col=C_LIME,
                                  side_col=C_LIME * 0.45, extrude_depth=36.0, n_slices=6, glow_str=0.85)
            draw_3d_extruded_mask(hdr, bg_glow, T['limits_big'], -85.0, 175.0, tz - 20.0,
                                  rx=4.0, ry=cam_ry, scale=1.18 * p_m, face_col=C_CHROME,
                                  side_col=C_CYAN * 0.52, rim_col=C_WHITE, extrude_depth=96.0, n_slices=12,
                                  glow_str=0.70, mirror_floor_y=340.0, mirror_alpha=0.45)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.88)

            # Weightless Zero-G Air-Kick Hero gliding dynamically along right side with mirror reflection!
            render_living_character_3d(hdr, fg_glow, _G['C_airkick'], t,
                                       tx=505.0 - 75.0 * um, ty=-20.0 + 35.0 * math.sin(um * math.pi), tz=tz - 105.0,
                                       rx=-4.0, ry=-18.0 + 30.0 * um, rz=8.0 - 18.0 * um, scale=1.02,
                                       mode='airkick', flip_x=True,
                                       rim_col=C_CYAN, rim_dir=(-1.0, 0.0), rim_str=1.12, rim_col2=C_LIME, rim_str2=0.58,
                                       mirror_floor_y=340.0, mirror_alpha=0.35, ghost_trails=2)
            draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=2.0, intensity=1.00)
            sdx, sdy = cam_shake(dt, amp=15.0, decay=18.0, seed=10)
            if dt > 0.58:
                zb = ease_in_cubic((dt - 0.58) / 0.21)
                zoom_blur = zb * 1.15
                rgb_split = int(16 * zb)

    # ==========================================================================
    # SCENE 8 (8.750 - 9.800s): CLIMAX "PRECISION / OPTIMUM / pure power" + SURGING SLASH HERO!
    # ==========================================================================
    elif t < 9.800:
        tl = t - 8.750
        u = clamp01(tl / 1.050)
        add_volumetric_cyber_fog(bg_glow, t, C_VIOLET, C_CYAN, intensity=0.30)
        draw_3d_cyber_floor_grid(bg_glow, t, C_VIOLET * 0.5 + C_CYAN * 0.6, speed=5.2, intensity=0.62, horizon_y=705.0)
        draw_hyperspace_tunnel(bg_glow, t, speed=2500.0, streak_len=190.0, intensity=0.95)
        draw_fbm_shockwave_ring(bg_glow, W * 0.5, H * 0.5, 110.0 + 680.0 * ease_out_expo(u), t, C_CYAN * 0.6 + C_VIOLET * 0.6, thick=18.0, intensity=1.55 * (1.0 - 0.45 * u))

        tz = 1350.0 - 170.0 * ease_out_cubic(clamp01(tl / 0.26)) - 260.0 * ease_in_cubic(clamp01((tl - 0.82) / 0.23))
        cam_ry = 16.0 - 32.0 * ease_in_out_cubic(u)
        cam_rz = -3.0 + 6.0 * u

        draw_3d_ring(hdr, bg_glow, _G['ring_climax'], 0.0, -25.0, tz + 150.0,
                     rx=8.0, ry=cam_ry, rz=tl * 165.0, scale=1.24,
                     col_rgb=C_VIOLET * 0.62 + C_CYAN * 0.65, alpha=0.92, glow_str=0.92,
                     mirror_floor_y=365.0, mirror_alpha=0.30)

        p1 = ease_out_back(clamp01(tl / 0.18), s=1.2)
        p2 = ease_out_back(clamp01((tl - 0.12) / 0.20), s=1.3)
        p3 = ease_out_back(clamp01((tl - 0.26) / 0.20), s=1.25)

        draw_3d_extruded_mask(hdr, bg_glow, T['precision'], -45.0, -245.0, tz + 25.0,
                              rx=5.0, ry=cam_ry, rz=cam_rz, scale=1.04 * p1,
                              face_col=C_WHITE, side_col=C_CYAN * 0.45, rim_col=C_ICE, extrude_depth=88.0, n_slices=12, glow_str=0.58)
        if tl >= 0.10:
            draw_3d_extruded_mask(hdr, bg_glow, T['optimum_hero'], 0.0, -16.0, tz - 25.0,
                                  rx=5.0, ry=cam_ry, rz=cam_rz, scale=1.18 * p2 * (1.0 + 0.04 * beat_p),
                                  face_col=C_CYAN, side_col=C_VIOLET * 0.72, rim_col=C_WHITE,
                                  extrude_depth=110.0, n_slices=14, alpha=clamp01((tl - 0.10) / 0.06), glow_str=0.94,
                                  mirror_floor_y=355.0, mirror_alpha=0.30)
        if tl >= 0.24:
            draw_3d_extruded_mask(hdr, bg_glow, T['smooth_pwr'], -110.0, 205.0, tz - 15.0,
                                  rx=5.0, ry=cam_ry, rz=cam_rz, scale=1.10 * p3,
                                  face_col=C_LIME, side_col=C_LIME * 0.42, rim_col=C_WHITE,
                                  extrude_depth=56.0, n_slices=9, alpha=clamp01((tl - 0.24) / 0.08), glow_str=0.90,
                                  mirror_floor_y=335.0, mirror_alpha=0.42)
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)

        # Dual High-Voltage Fractal Lightning Bolts crackling across Climax OPTIMUM!
        rng_c8 = np.random.default_rng(int(t * 24) * 53 + 808)
        draw_fractal_lightning(fg_glow, (180, 520), (620, 440), rng_c8, C_CYAN, intensity=1.45, disp=34.0, depth=4, thickness=2, branch_prob=0.40)
        draw_fractal_lightning(fg_glow, (1310, 580), (1760, 470), rng_c8, C_LIME, intensity=1.45, disp=34.0, depth=4, thickness=2, branch_prob=0.40)
        draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=2.6, intensity=1.18)
        add_hdr_anamorphic_flare(fg_glow, W * 0.5, H * 0.48, 130.0 * math.exp(-tl * 4.2), C_CYAN * 0.7 + C_VIOLET * 0.5, intensity=1.55)
        sdx, sdy = cam_shake(tl, amp=18.0, decay=18.0, seed=11)
        rgb_split = int(14 * math.exp(-tl * 7.0))
        if tl > 0.84:
            zb = ease_in_cubic((tl - 0.84) / 0.21)
            zoom_blur = zb * 1.15
            rgb_split = max(rgb_split, int(16 * zb))

    # ==========================================================================
    # SCENE 9 (9.800 - 11.111s): LIVING FLEXIBLE HERO OUTRO (`pose_hero`) + 3D ∞ LOGO + NEON WRITE-ON!
    # ==========================================================================
    else:
        tl = t - 9.800
        u = clamp01(tl / 1.311)

        # Deep atmospheric volumetric glow wisps + subtle obsidian studio floor grid + floating sparkles!
        add_volumetric_cyber_fog(bg_glow, t, C_CYAN * 0.7 + C_LIME * 0.4, C_VIOLET, intensity=0.18)
        draw_3d_cyber_floor_grid(bg_glow, t, C_CYAN * 0.65 + C_LIME * 0.35, speed=1.1, intensity=0.28, horizon_y=760.0)

        rng_p = np.random.default_rng(980)
        for k in range(56):
            px = (rng_p.uniform(0, W) + tl * rng_p.uniform(-22, 22)) % W
            py = (rng_p.uniform(0, H) - tl * rng_p.uniform(18, 52)) % H
            pr = max(1, int(rng_p.uniform(1.5, 3.8)))
            col = [C_CYAN, C_LIME, C_WHITE, C_VIOLET][k % 4] * (0.75 + 0.35 * math.sin(tl * 6.0 + k))
            cv2.circle(bg_glow, (int(px), int(py)), pr, (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA)

        # Fast opening plasma shockwave behind logo that dissipates cleanly!
        if tl < 0.62:
            sw_u = clamp01(tl / 0.62)
            draw_fbm_shockwave_ring(bg_glow, 1155.0, 445.0, 90.0 + 480.0 * ease_out_expo(sw_u), t, C_CYAN * 0.6 + C_LIME * 0.5, thick=12.0, intensity=1.30 * (1.0 - sw_u) ** 1.4)

        # Refined atmospheric cyan-lime radial aura centered on the neon cursive signature (window-tapered -> ZERO box edge!)
        lx_c, ly_c = 1155.0, 625.0
        pad_a = 520
        x0 = max(0, int(lx_c - pad_a)); x1 = min(W, int(lx_c + pad_a))
        y0 = max(0, int(ly_c - pad_a)); y1 = min(H, int(ly_c + pad_a))
        dx_a = _G['gx'][y0:y1, x0:x1] - lx_c
        dy_a = _G['gy'][y0:y1, x0:x1] - ly_c
        rr_a = np.sqrt(dx_a * dx_a + dy_a * dy_a) + 1e-4
        win_a = np.clip(1.0 - (rr_a / float(pad_a - 25.0)) ** 2, 0.0, 1.0) ** 2.2
        aura = np.exp(-((rr_a / 260.0) ** 1.6)) * win_a * ease_out_cubic(clamp01(tl / 0.35))
        bg_glow[y0:y1, x0:x1] += aura[:, :, None] * (C_LIME * 0.14 + C_CYAN * 0.16)[None, None, :]

        # Back Orbiting Energy Ribbon gently spiraling BEHIND Living Outro Hero!
        draw_3d_orbit_ribbon(bg_glow, 455, 585, 225, 190, t * 0.75, phase_off=0.2, tilt_deg=-15.0, col_rgb=C_CYAN, front_pass=False, intensity=0.95, thick=4)
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)

        # 1. POSE 6 (`pose_hero`): LIVING FLEXIBLE BREATHING OUTRO HERO (head nod on beat, chest breath, shoulder-blade follow-through,
        #    live green-cyan rim light coming directly from the glowing Optimum neon sign on his right, grounded contact shadow + mirror floor!)
        ent_h = ease_out_back(clamp01(tl / 0.36), s=1.08)
        render_living_character_3d(hdr, fg_glow, _G['C_hero'], t,
                                   tx=-510.0 - 95.0 * (1.0 - ent_h), ty=55.0, tz=1285.0 - 40.0 * u,
                                   rx=2.0, ry=12.0 * (1.0 - ent_h) + 5.0 * math.sin(tl * 2.4), rz=math.sin(tl * 3.0) * 1.8, scale=1.10,
                                   alpha=clamp01(tl / 0.14), mode='swagger',
                                   rim_col=C_LIME * 0.65 + C_CYAN * 0.55, rim_dir=(1.0, 0.05), rim_str=1.05,
                                   rim_col2=C_VIOLET, rim_str2=0.45,
                                   mirror_floor_y=360.0, mirror_alpha=0.36, contact_shadow=True)

        # Subtle foreground ribbon crossing hero's lower torso + crackling shoulder-blade lightning!
        draw_3d_orbit_ribbon(fg_glow, 455, 585, 225, 190, t * 0.75, phase_off=0.2, tilt_deg=-15.0, col_rgb=C_LIME, front_pass=True, intensity=1.00, thick=3)
        if tl > 0.20:
            rng_he = np.random.default_rng(int(t * 24) * 19 + 991)
            draw_fractal_lightning(fg_glow, (515, 488), (695, 434), rng_he, C_CYAN, intensity=1.15, disp=16.0, depth=3, thickness=1, branch_prob=0.28)
            draw_fractal_lightning(fg_glow, (525, 495), (690, 440), rng_he, C_LIME, intensity=1.05, disp=14.0, depth=3, thickness=1, branch_prob=0.22)

        # 2. Right-Center Top: "- POWERED BY -" + Gleaming 3D Extruded Chrome OPTIMUM ∞ Logo + Hugging Micro-Lightning!
        if tl >= 0.06:
            ph = ease_out_cubic(clamp01((tl - 0.06) / 0.26))
            draw_3d_extruded_mask(hdr, fg_glow, T['outro_hdr'], 195.0, -295.0, 1320.0,
                                  scale=0.95, face_col=C_CHROME, extrude_depth=10.0, n_slices=3, alpha=ph, glow_str=0.45)

        sc_l = 0.56 * (1.28 - 0.28 * ease_out_back(clamp01(tl / 0.32), s=1.22))
        draw_3d_extruded_logo(hdr, fg_glow, _G['logo'], 195.0, -135.0, 1280.0,
                              rx=3.0, ry=math.sin(tl * 2.2) * 12.0, scale=sc_l,
                              extrude_depth=54.0, n_slices=10, alpha=clamp01(tl / 0.16),
                              side_tint=C_CYAN * 0.55 + C_CHROME * 0.45, glow_str=0.16, sheen_u=tl * 1.15 - 0.12)
        if tl > 0.18:
            rng_ll = np.random.default_rng(int(t * 20) * 13 + 999)
            draw_fractal_lightning(fg_glow, (980, 415), (905, 375), rng_ll, C_CYAN, intensity=0.95, disp=16.0, depth=3, thickness=1, branch_prob=0.3)
            draw_fractal_lightning(fg_glow, (1330, 415), (1410, 380), rng_ll, C_LIME, intensity=0.95, disp=16.0, depth=3, thickness=1, branch_prob=0.3)

        # 3. Right-Center Main: REAL-TIME ANIMATED GLOWING NEON CURSIVE WRITE-ON ("Optimum") + CURVED UNDERLINE SWEEP!
        w_prog = ease_in_out_cubic(clamp01((tl - 0.10) / 0.72))
        if w_prog > 0.01:
            sc_m = T['outro_script']
            sh_s, sw_s = sc_m.shape
            yy_s, xx_s = np.mgrid[0:sh_s, 0:sw_s].astype(np.float32)
            sweep_x = w_prog * (sw_s + 75.0) - 20.0 - (yy_s / float(sh_s)) * 55.0
            masked = sc_m * np.clip((sweep_x - xx_s) / 26.0, 0.0, 1.0)
            tw_s, th_s = int(sw_s * 0.94), int(sh_s * 0.94)
            rs_m = cv2.resize(masked, (tw_s, th_s), interpolation=cv2.INTER_AREA)
            ox_s, oy_s = int(lx_c - tw_s * 0.5), int(665 - th_s * 0.5)
            dx0, dy0 = max(0, ox_s), max(0, oy_s)
            dx1, dy1 = min(W, ox_s + tw_s), min(H, oy_s + th_s)
            if dx1 > dx0 and dy1 > dy0:
                sub_m = rs_m[dy0-oy_s:dy1-oy_s, dx0-ox_s:dx1-ox_s]
                gx_n = np.linspace(0.0, 1.0, dx1 - dx0, dtype=np.float32)[None, :, None]
                neon_col = C_LIME[None, None, :] * (1.0 - 0.48 * gx_n) + C_CYAN[None, None, :] * (0.48 * gx_n)
                core_col = C_WHITE[None, None, :] * 0.55 + neon_col * 0.65
                a_s = sub_m[:, :, None]
                hdr[dy0:dy1, dx0:dx1] = hdr[dy0:dy1, dx0:dx1] * (1.0 - a_s * 0.92) + core_col * (a_s * 1.15)
                fg_glow[dy0:dy1, dx0:dx1] += neon_col * (a_s * 1.38)
                ref_h = int(th_s * 0.42)
                ref_m = cv2.resize(rs_m[::-1, :], (tw_s, ref_h), interpolation=cv2.INTER_AREA)
                ref_m = cv2.GaussianBlur(ref_m, (0, 0), 6.5) * np.linspace(0.30, 0.0, ref_h, dtype=np.float32)[:, None]
                ry0, ry1 = 840, min(H, 840 + ref_h)
                if ry1 > ry0:
                    fg_glow[ry0:ry1, dx0:dx1] += neon_col * (ref_m[:ry1-ry0, dx0-ox_s:dx1-ox_s][:, :, None] * 0.95)
            if w_prog < 0.985:
                tip_x = ox_s + w_prog * tw_s * 0.92 + 25.0
                tip_y = 665.0 + math.sin(w_prog * 22.0) * 32.0
                add_hdr_anamorphic_flare(fg_glow, tip_x, tip_y, 58.0, C_LIME * 0.6 + C_CYAN * 0.6, intensity=1.85, angle_deg=-8.0, cross_str=0.45)

        ul_u = ease_out_cubic(clamp01((tl - 0.68) / 0.40))
        if ul_u > 0.01:
            xs_u = np.linspace(lx_c - 340.0, lx_c - 340.0 + 680.0 * ul_u, 48)
            ys_u = 772.0 + 18.0 * np.sin(np.linspace(0.0, ul_u, 48) * math.pi)
            pts_u = np.stack([xs_u, ys_u], axis=1).astype(np.int32)
            col_u = C_LIME * 0.65 + C_CYAN * 0.55
            cv2.polylines(fg_glow, [pts_u], False, (float(col_u[0]*1.5), float(col_u[1]*1.5), float(col_u[2]*1.5)), 7, cv2.LINE_AA)
            cv2.polylines(fg_glow, [pts_u], False, (1.8, 1.9, 1.9), 2, cv2.LINE_AA)
            add_hdr_anamorphic_flare(fg_glow, float(xs_u[-1]), float(ys_u[-1]), 42.0 * (1.0 - 0.35 * ul_u), C_CYAN * 0.6 + C_LIME * 0.6, intensity=1.45, cross_str=0.35)

        draw_foreground_3d_shards(hdr, fg_glow, t, speed_mul=0.55, intensity=0.72)
        sdx, sdy = cam_shake(tl, amp=11.0, decay=18.0, seed=12)

    hdr = apply_hdr_bloom(hdr, fg_glow, strength=0.88)
    if zoom_blur > 0.01:
        hdr = apply_radial_zoom_blur(hdr, strength=zoom_blur)
    return finish_frame(hdr, fi, rgb_split_px=rgb_split, shake_dx=sdx, shake_dy=sdy)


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
            ('V2_01_Logo_OverShldr',  0.32),
            ('V2_02_GO_Launch',       0.80),
            ('V2_03_NOW_Vault',       1.24),
            ('V2_04_Ch01_Sandwich',   2.25),
            ('V2_05_Warp_AirKick',    3.35),
            ('V2_06_Ch02_LaserKick',  4.08),
            ('V2_07_Ring_Charge',     4.82),
            ('V2_08_Hero_Slash',      6.18),
            ('V2_09_Giant_Unreal',    7.15),
            ('V2_10_Mirror_ZeroG',    8.28),
            ('V2_11_Climax_Optimum',  9.28),
            ('V2_12_Outro_Living',   10.92),
        ]
        thumbs = []
        for lbl, tt in tests:
            fi = min(int(round(tt * FPS)), TOTAL_FRAMES - 1)
            rgb = render_frame(fi)
            Image.fromarray(rgb, 'RGB').save(os.path.join(PREV_DIR, f'{lbl}.png'))
            th = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), (480, 270), interpolation=cv2.INTER_AREA)
            cv2.rectangle(th, (0, 0), (295, 24), (0, 0, 0), -1)
            cv2.putText(th, f'{lbl} ({tt:.2f}s)', (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (140, 255, 65), 1, cv2.LINE_AA)
            thumbs.append(th)
        cols, rows = 4, 3
        grid = np.zeros((rows * 270, cols * 480, 3), dtype=np.uint8)
        for i, th in enumerate(thumbs):
            r, c = divmod(i, cols)
            grid[r*270:(r+1)*270, c*480:(c+1)*480] = th
        out_p = os.path.join(PREV_DIR, 'CHECKPOINT2_V2_DEEP_FX_12_PREVIEWS.jpg')
        cv2.imwrite(out_p, grid, [cv2.IMWRITE_JPEG_QUALITY, 94])
        print('Saved', out_p)
        return

    t0 = time.time()
    print(f'Rendering V2 {TOTAL_FRAMES} frames ({TOTAL_FRAMES/FPS:.3f}s @ {FPS:.0f}fps, {W}x{H}) with {args.workers} CPU-Safe workers...')
    proc = subprocess.Popen([
        'ffmpeg', '-y', '-threads', '4',
        '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p',
        VIDEO_ONLY
    ], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    batch_sz = 32
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for b0 in range(0, TOTAL_FRAMES, batch_sz):
            b_idx = list(range(b0, min(TOTAL_FRAMES, b0 + batch_sz)))
            res = list(ex.map(_worker_render, b_idx))
            res.sort(key=lambda x: x[0])
            for _, raw in res:
                proc.stdin.write(raw)
            done = b_idx[-1] + 1
            if done % 96 == 0 or done == TOTAL_FRAMES:
                el = time.time() - t0
                print(f'  Rendered {done:3d}/{TOTAL_FRAMES} frames ({done/FPS:5.2f}s) | {done/max(el,0.1):.1f} fps | elapsed {el:.1f}s', flush=True)

    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0, 'FFmpeg encode failed!'
    print(f'DONE! Full HD 60fps V2 VideoOnly -> {VIDEO_ONLY} in {time.time()-t0:.1f}s')


if __name__ == '__main__':
    main()
