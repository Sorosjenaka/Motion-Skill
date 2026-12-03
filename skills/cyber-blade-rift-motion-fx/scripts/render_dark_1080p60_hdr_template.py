import os, sys, math, time, argparse, subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ==============================================================================
# OPTIMUM // DARK OBSIDIAN EDITION V2 — TRUE FULL HD 1920x1080 @ 60.0 FPS (880 FRAMES)
# Two-Pass Layered Linear HDR (Background Deep Glow BEHIND crisp 3D Hero + Refined Foreground Glint!)
# ACES Filmic Tonemapping | Glossy Mirror Floor Reflections | 60fps Subframe Motion Blur
# 100% DARK OBSIDIAN THEME | ZERO CLUTTER TEXT | 100% CPU-Safe (4 Workers + FFmpeg -threads 4)
# ==============================================================================

W, H = 1920, 1080
FPS = 60.0
TOTAL_FRAMES = 880  # 14.667s exact match to 48kHz pro master audio!

AST_DIR   = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps'
WORK_DIR  = r'C:\Users\FATHUR\.gemini\antigravity\brain\1954b40c-e418-4f27-9f32-8ff40532e768\scratch\optimum_dark_60fps'
PREV_DIR  = os.path.join(WORK_DIR, 'previews_1080p_v2')
VIDEO_ONLY = os.path.join(WORK_DIR, 'Optimum_Dark_1080p60_VideoOnly.mp4')
os.makedirs(PREV_DIR, exist_ok=True)

# LINEAR HDR COLORS (RGB float32) — 100% DEEP DARK CYBER OBSIDIAN PALETTE!
C_VOID   = np.array([0.005, 0.008, 0.018], dtype=np.float32)  # Deep velvety obsidian black
C_CYAN   = np.array([0.04,  0.92,  1.00 ], dtype=np.float32)  # Electric plasma cyan
C_LIME   = np.array([0.48,  1.00,  0.14 ], dtype=np.float32)  # Acid cyber lime
C_VIOLET = np.array([0.44,  0.20,  1.00 ], dtype=np.float32)  # Deep cyber violet
C_WHITE  = np.array([1.00,  1.00,  1.00 ], dtype=np.float32)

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
def ease_out_back(x, s=1.45):
    x = clamp01(x)
    return 1.0 + (s + 1.0) * ((x - 1.0) ** 3) + s * ((x - 1.0) ** 2)

_G = {}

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
        a = arr[:, :, 3:4]
        return np.concatenate([rgb, a], axis=2)

    _G['pose_draw']  = load_rgba_lin('pose_draw.png')
    _G['pose_slash'] = load_rgba_lin('pose_slash.png')
    _G['pose_hero']  = load_rgba_lin('pose_hero.png')
    _G['sword']      = load_rgba_lin('cyber_sword.png')
    _G['sheath']     = load_rgba_lin('cyber_sheath.png')
    _G['logo']       = load_rgba_lin('optimum_logo.png')

    _G['sword_flip']  = _G['sword'][:, ::-1, :].copy()
    _G['sheath_flip'] = _G['sheath'][:, ::-1, :].copy()

    # Build SINGLE-COLLAR SEAMLESS SHEATHED CYBER BLADE (pure ergonomic carbon grip joining the single silver ∞ scabbard collar — ZERO double ∞!)
    sw = _G['sword']
    sh = _G['sheath']
    sh_h, sh_w = sh.shape[:2]
    sw_h, sw_w = sw.shape[:2]
    sc = (sw_h * 0.96) / sh_h
    sh_res = cv2.resize(sh, (int(round(sh_w * sc)), int(round(sh_h * sc))), interpolation=cv2.INTER_AREA)
    rh, rw = sh_res.shape[:2]
    # Take strictly the carbon grip BEFORE the sword's ∞ guard (0..22.8% of sword width) so the sheath's silver ∞ collar is the SINGLE unified guard!
    hilt_end = int(sw_w * 0.228)
    hilt = sw[:, :hilt_end, :]
    overlap = 26
    cw = hilt_end + rw - overlap
    ch = max(sw_h, rh) + 16
    comb = np.zeros((ch, cw, 4), dtype=np.float32)
    y_h = (ch - sw_h) // 2
    comb[y_h:y_h+sw_h, 0:hilt_end] = hilt
    y_s = (ch - rh) // 2
    x_s = hilt_end - overlap
    dst = comb[y_s:y_s+rh, x_s:x_s+rw]
    sa = sh_res[:, :, 3:4]
    da = dst[:, :, 3:4]
    out_a = sa + da * (1.0 - sa)
    out_rgb = (sh_res[:, :, :3] * sa + dst[:, :, :3] * da * (1.0 - sa)) / np.maximum(out_a, 1e-5)
    comb[y_s:y_s+rh, x_s:x_s+rw] = np.concatenate([out_rgb, out_a], axis=2)
    _G['sheathed'] = comb
    _G['sheathed_flip'] = comb[:, ::-1, :].copy()

    # 1024x1024 Octane Cyber Eye Iris with smooth radial fade
    eye_raw = np.array(Image.open(os.path.join(AST_DIR, 'cyber_eye_iris.png')).convert('RGB'), dtype=np.float32) / 255.0
    eye_lin = np.power(eye_raw, 2.0) * 1.35
    eh, ew = eye_lin.shape[:2]
    yy, xx = np.mgrid[0:eh, 0:ew].astype(np.float32)
    rr = np.sqrt(((xx - ew * 0.5) / (ew * 0.46)) ** 2 + ((yy - eh * 0.5) / (eh * 0.46)) ** 2)
    eye_mask = np.clip(1.0 - np.maximum(0.0, (rr - 0.90) / 0.12), 0.0, 1.0)[:, :, None]
    _G['eye_iris'] = eye_lin * eye_mask

    # Crisp ultra-minimal "O P T I M U M" luxury wordmark (used ONLY under 3D logo in Act 6!)
    wm = Image.new('RGBA', (620, 76), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)
    font = None
    for fn in ['bahnschrift.ttf', 'segoeuib.ttf', 'arialbd.ttf']:
        fp = os.path.join(r'C:\Windows\Fonts', fn)
        if os.path.exists(fp):
            try:
                font = ImageFont.truetype(fp, 44)
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()
    wd.text((310, 38), "O  P  T  I  M  U  M", fill=(225, 236, 250, 255), font=font, anchor='mm')
    wm_arr = np.array(wm, dtype=np.float32) / 255.0
    wm_arr[:, :, :3] = np.power(wm_arr[:, :, :3], 2.15)
    _G['wordmark'] = wm_arr

    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    _G['gx'] = gx
    _G['gy'] = gy

    # Deep moody dark obsidian luxury studio backdrop (rich velvet darks, subtle volumetric cyan-indigo glow!)
    dx = (gx - W * 0.5) / (W * 0.52)
    dy = (gy - H * 0.44) / (H * 0.58)
    r2 = dx * dx + dy * dy
    spot = np.exp(-r2 * 1.75)[:, :, None]
    bg_studio = C_VOID[None, None, :] + np.array([0.008, 0.022, 0.044], dtype=np.float32)[None, None, :] * spot
    # Subtle glossy obsidian studio floor band below y = 845
    fl_u = np.clip((gy - 840.0) / 240.0, 0.0, 1.0)[:, :, None]
    horizon_line = np.exp(-(((gy - 848.0) / 22.0) ** 2))[:, :, None] * spot
    bg_studio = bg_studio * (1.0 - 0.40 * fl_u) + np.array([0.006, 0.018, 0.032], dtype=np.float32)[None, None, :] * horizon_line
    _G['studio_bg'] = bg_studio.astype(np.float32)

    # 512x512 seamless periodic FBM noise tile
    rng_n = np.random.default_rng(777)
    ns = 512
    fbm = np.zeros((ns, ns), dtype=np.float32)
    for freq, amp in [(4, 0.50), (8, 0.25), (16, 0.14), (32, 0.08), (64, 0.04)]:
        low = rng_n.uniform(-1.0, 1.0, (freq, freq)).astype(np.float32)
        pad_l = np.pad(low, 2, mode='wrap')
        up = cv2.resize(pad_l, (ns + int(4 * ns / freq), ns + int(4 * ns / freq)), interpolation=cv2.INTER_CUBIC)
        off = int(2 * ns / freq)
        fbm += up[off:off+ns, off:off+ns] * amp
    _G['fbm'] = fbm
    _G['grain_pool'] = [rng_n.normal(0.0, 0.0055, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(16)]

def sample_fbm_polar(r_norm, ang_rad, t, speed_r=-0.45, speed_a=0.18):
    fbm = _G['fbm']
    ns = fbm.shape[0]
    u = ((ang_rad / (2.0 * math.pi) + t * speed_a) * ns).astype(np.int32) % ns
    v = ((r_norm * 0.65 + t * speed_r) * ns).astype(np.int32) % ns
    return fbm[v, u]

def _blit_rgba(hdr, sp, x0, y0, alpha):
    ph, pw = sp.shape[:2]
    sx0 = max(0, -x0); sy0 = max(0, -y0)
    dx0 = max(0, x0);  dy0 = max(0, y0)
    dx1 = min(W, x0 + pw); dy1 = min(H, y0 + ph)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    sub = sp[sy0:sy0+(dy1-dy0), sx0:sx0+(dx1-dx0)]
    a = np.clip(sub[:, :, 3:4] * alpha, 0.0, 1.0)
    hdr[dy0:dy1, dx0:dx1] = hdr[dy0:dy1, dx0:dx1] * (1.0 - a) + sub[:, :, :3] * a

def composite_sprite(hdr, sprite, cx, cy, target_h=None, target_w=None, rot_deg=0.0, alpha=1.0,
                     anchor='center', floor_reflect_y=None, rim_tint=None, sheen_u=None):
    sh, sw = sprite.shape[:2]
    if target_w is not None and target_h is None:
        tw = max(4, int(round(target_w)))
        th = max(4, int(round(sh * (tw / float(sw)))))
    else:
        th = max(4, int(round(target_h or sh)))
        tw = max(4, int(round(sw * (th / float(sh)))))

    interp = cv2.INTER_AREA if tw < sw else cv2.INTER_CUBIC
    sp = cv2.resize(sprite, (tw, th), interpolation=interp)

    if sheen_u is not None and -0.4 <= sheen_u <= 1.4:
        yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
        diag = (xx / max(1.0, float(tw))) * 0.8 + (yy / max(1.0, float(th))) * 0.25
        band = np.exp(-(((diag - sheen_u) / 0.10) ** 2))[:, :, None]
        sp = sp.copy()
        sp[:, :, :3] += band * np.array([0.85, 1.25, 1.45], dtype=np.float32)[None, None, :] * sp[:, :, 3:4]

    if rim_tint is not None:
        sp = sp.copy()
        sp[:, :, :3] *= rim_tint[None, None, :]

    if abs(rot_deg) > 0.02:
        rad = math.radians(rot_deg)
        c, s = abs(math.cos(rad)), abs(math.sin(rad))
        nw = int(math.ceil(tw * c + th * s)) + 2
        nh = int(math.ceil(tw * s + th * c)) + 2
        M = cv2.getRotationMatrix2D((tw * 0.5, th * 0.5), rot_deg, 1.0)
        M[0, 2] += (nw - tw) * 0.5
        M[1, 2] += (nh - th) * 0.5
        sp = cv2.warpAffine(sp, M, (nw, nh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

    ph, pw = sp.shape[:2]
    x0 = int(round(cx - pw * 0.5))
    y0 = int(round(cy - ph)) if anchor == 'bottom' else int(round(cy - ph * 0.5))

    if floor_reflect_y is not None:
        ref = sp[::-1, :, :].copy()
        ref_h = max(4, int(ph * 0.46))
        ref = cv2.resize(ref, (pw, ref_h), interpolation=cv2.INTER_AREA)
        ref = cv2.GaussianBlur(ref, (0, 0), 8.5)
        grad_f = np.linspace(0.28, 0.0, ref_h, dtype=np.float32)[:, None, None]
        ref[:, :, 3:4] *= grad_f * alpha
        ref[:, :, :3] *= np.array([0.70, 0.88, 1.08], dtype=np.float32)[None, None, :]
        _blit_rgba(hdr, ref, x0, int(round(floor_reflect_y)), 1.0)

    _blit_rgba(hdr, sp, x0, y0, alpha)

def add_hdr_anamorphic_flare(glow, hx, hy, radius, col_rgb, intensity=1.1, angle_deg=0.0, cross_str=0.35):
    """Smooth window-tapered anamorphic lens flare (ZERO rectangular ROI clipping edges!)."""
    pad = int(radius * 5.2)
    x0 = max(0, int(hx - pad)); x1 = min(W, int(hx + pad))
    y0 = max(0, int(hy - pad)); y1 = min(H, int(hy + pad))
    if x1 <= x0 or y1 <= y0:
        return
    xx = _G['gx'][y0:y1, x0:x1] - float(hx)
    yy = _G['gy'][y0:y1, x0:x1] - float(hy)
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    lx = xx * ca + yy * sa
    ly = -xx * sa + yy * ca

    r = np.sqrt(lx * lx + ly * ly) + 1e-4
    # Smooth radial cosine-style falloff strictly reaching 0.0 inside pad -> IMPOSSIBLE to show box seam!
    win = np.clip(1.0 - (r / max(1.0, float(pad * 0.94))) ** 2, 0.0, 1.0) ** 2
    core = np.exp(-((r / (radius * 0.24)) ** 1.7)) * 1.85
    halo = np.exp(-((r / (radius * 0.95)) ** 1.45)) * 0.45
    streak = np.exp(-np.abs(ly) / max(1.5, radius * 0.05)) * np.exp(-((lx / (radius * 2.8)) ** 2)) * 0.95
    cross  = np.exp(-np.abs(lx) / max(1.4, radius * 0.045)) * np.exp(-((ly / (radius * 1.15)) ** 2)) * cross_str
    field = (halo + streak + cross)[:, :, None] * col_rgb[None, None, :] + core[:, :, None] * C_WHITE[None, None, :]
    glow[y0:y1, x0:x1] += field * (intensity * win[:, :, None])

def add_soft_back_aura(hdr, cx, cy, rx, ry, col_rgb, intensity=0.14):
    """Subtle dark volumetric spotlight glow strictly in background (zero flare streaks, zero washout!)."""
    dx = (_G['gx'] - cx) / max(1.0, float(rx))
    dy = (_G['gy'] - cy) / max(1.0, float(ry))
    g = np.exp(-(dx * dx + dy * dy) * 1.6)[:, :, None]
    hdr += g * col_rgb[None, None, :] * intensity

def apply_deep_optical_bloom(hdr, glow_buf, strength=1.0):
    """Balanced 3-tier optical deep glow (keeps rich saturated cyan/lime/violet without whiteout!)."""
    g_half = cv2.resize(glow_buf, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    g_qtr  = cv2.resize(g_half, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b1 = cv2.GaussianBlur(glow_buf, (0, 0), 3.8)
    b2 = cv2.resize(cv2.GaussianBlur(g_half, (0, 0), 9.5), (W, H), interpolation=cv2.INTER_LINEAR)
    b3 = cv2.resize(cv2.GaussianBlur(g_qtr,  (0, 0), 16.0), (W, H), interpolation=cv2.INTER_LINEAR)
    return hdr + (glow_buf * 0.85 + b1 * 0.46 + b2 * 0.30 + b3 * 0.20) * strength

def aces_filmic_finish(hdr, frame_idx, vignette_str=0.25):
    if vignette_str > 0.001:
        dx = (_G['gx'] - W * 0.5) / (W * 0.58)
        dy = (_G['gy'] - H * 0.5) / (H * 0.58)
        vig = np.clip(1.0 - vignette_str * (dx * dx + dy * dy), 0.54, 1.0)[:, :, None]
        hdr = hdr * vig
    x = np.maximum(hdr, 0.0)
    mapped = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)
    srgb = np.power(np.clip(mapped, 0.0, 1.0), 1.0 / 2.2)
    gr_s = _G['grain_pool'][frame_idx % len(_G['grain_pool'])]
    gr = cv2.resize(gr_s, (W, H), interpolation=cv2.INTER_NEAREST)[:, :, None]
    srgb = np.clip(srgb + gr, 0.0, 1.0)
    return np.round(srgb * 255.0).astype(np.uint8)

def apply_rgb_split_clamped(rgb, dx=10):
    dx = int(dx)
    if abs(dx) < 1:
        return rgb
    out = rgb.copy()
    if dx > 0:
        out[:, dx:, 0] = rgb[:, :-dx, 0]
        out[:, :dx, 0] = rgb[:, :1, 0]
        out[:, :-dx, 2] = rgb[:, dx:, 2]
        out[:, -dx:, 2] = rgb[:, -1:, 2]
    else:
        adx = -dx
        out[:, :-adx, 0] = rgb[:, adx:, 0]
        out[:, -adx:, 0] = rgb[:, -1:, 0]
        out[:, adx:, 2] = rgb[:, :-adx, 2]
        out[:, :adx, 2] = rgb[:, :1, 2]
    return out

def cam_shake(dt, amp=16.0, decay=16.0, seed=1):
    if dt < 0 or dt > 0.40:
        return 0.0, 0.0
    mag = amp * math.exp(-decay * dt)
    return math.sin(dt * 88.0 + seed * 3.1) * mag, math.cos(dt * 104.0 + seed * 5.3) * mag * 0.72

def shift_rgb(rgb, dx, dy):
    if abs(dx) < 0.2 and abs(dy) < 0.2:
        return rgb
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def draw_aa_arc_hdr(glow_buf, cx, cy, rad, a0_deg, a1_deg, col_rgb, thickness=3, intensity=1.1, steps=42):
    ang = np.linspace(math.radians(a0_deg), math.radians(a1_deg), steps)
    pts = np.stack([cx + np.cos(ang) * rad, cy + np.sin(ang) * rad], axis=1).astype(np.int32)
    mask = np.zeros((H, W), dtype=np.float32)
    cv2.polylines(mask, [pts], False, 1.0, thickness=max(1, int(thickness)), lineType=cv2.LINE_AA)
    glow_buf += mask[:, :, None] * (col_rgb * intensity)[None, None, :]

def draw_saber_ring_hdr(glow_buf, cx, cy, radius, t, thick=12.0, intensity=1.15, fill_dark=False, hdr_base=None):
    """Rich saturated Video Copilot Saber plasma ring (vivid Cyan/Lime/Violet fire, crisp white-hot filament core!)."""
    pad = int(radius + 110)
    x0 = max(0, int(cx - pad)); x1 = min(W, int(cx + pad))
    y0 = max(0, int(cy - pad)); y1 = min(H, int(cy + pad))
    if x1 <= x0 or y1 <= y0:
        return
    dx = _G['gx'][y0:y1, x0:x1] - float(cx)
    dy = _G['gy'][y0:y1, x0:x1] - float(cy)
    r = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)

    n1 = sample_fbm_polar(r / max(40.0, radius), ang, t, speed_r=-0.55, speed_a=0.14)
    n2 = sample_fbm_polar(r / max(20.0, radius * 0.45), ang * 2.0, t, speed_r=-0.95, speed_a=-0.22)
    r_w = r + n1 * (thick * 0.92) + n2 * (thick * 0.40)

    if fill_dark and hdr_base is not None:
        inside = np.clip((radius - r_w) / 14.0, 0.0, 1.0)[:, :, None]
        hdr_base[y0:y1, x0:x1] = hdr_base[y0:y1, x0:x1] * (1.0 - inside * 0.96) + np.array([0.002, 0.006, 0.014], dtype=np.float32)[None, None, :] * (inside * 0.96)

    dist = np.abs(r_w - radius)
    core  = np.exp(-((dist / (thick * 0.20)) ** 1.9)) * 1.85
    mid   = np.exp(-((dist / (thick * 0.85)) ** 1.45)) * 0.95
    outer = np.exp(-((dist / (thick * 2.2)) ** 1.3)) * 0.34

    lime_mix = np.clip(0.5 + 0.5 * np.sin(ang * 3.0 + t * 4.5 + n1 * 3.2), 0.0, 1.0)[:, :, None]
    col_mid = C_CYAN[None, None, :] * (1.0 - 0.58 * lime_mix) + C_LIME[None, None, :] * (0.58 * lime_mix)
    field = (
        core[:, :, None]  * C_WHITE[None, None, :] +
        mid[:, :, None]   * col_mid +
        outer[:, :, None] * (C_VIOLET[None, None, :] * 0.62 + C_CYAN[None, None, :] * 0.38)
    )
    glow_buf[y0:y1, x0:x1] += field * intensity

def draw_plasma_slash_beam(glow_buf, x0, y0, x1, y1, width=18.0, intensity=1.65):
    mask_c = np.zeros((H, W), dtype=np.float32)
    mask_m = np.zeros((H, W), dtype=np.float32)
    mask_w = np.zeros((H, W), dtype=np.float32)
    p0 = (int(round(x0)), int(round(y0)))
    p1 = (int(round(x1)), int(round(y1)))
    cv2.line(mask_w, p0, p1, 1.0, thickness=max(2, int(width * 2.1)), lineType=cv2.LINE_AA)
    cv2.line(mask_m, p0, p1, 1.0, thickness=max(2, int(width * 0.85)), lineType=cv2.LINE_AA)
    cv2.line(mask_c, p0, p1, 1.0, thickness=max(1, int(width * 0.28)), lineType=cv2.LINE_AA)
    mask_w = cv2.GaussianBlur(mask_w, (0, 0), max(2.0, width * 0.42))
    mask_m = cv2.GaussianBlur(mask_m, (0, 0), max(1.0, width * 0.12))
    glow_buf += (
        mask_w[:, :, None] * (C_CYAN * 0.80 + C_VIOLET * 0.30)[None, None, :] +
        mask_m[:, :, None] * (C_LIME * 0.55 + C_CYAN * 0.65)[None, None, :] +
        mask_c[:, :, None] * (C_WHITE * 1.75)[None, None, :]
    ) * intensity

# ==============================================================================
# ACT 1 (0.00 - 1.12s): DARK OBSIDIAN STUDIO -> SILKY POSE SNAP -> ECLIPSE SINGULARITY
# ==============================================================================
def render_act1(t, fi):
    hdr = _G['studio_bg'].copy()
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)
    cam_z = 1.0 + 0.045 * ease_in_out_cubic(t / 1.12)

    # Ambient cyber dust particles (strictly in background!)
    rng_p = np.random.default_rng(101)
    for k in range(36):
        px = (rng_p.uniform(0, W) + t * rng_p.uniform(-22, 22)) % W
        py = (rng_p.uniform(0, H) - t * rng_p.uniform(10, 38)) % H
        pr = max(1, int(rng_p.uniform(1.5, 3.2)))
        col = [C_CYAN, C_LIME, C_VIOLET][k % 3] * 0.75
        cv2.circle(bg_glow, (int(px), int(py)), pr, (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA)

    # Expanding Dark Cyber Eclipse Ring BEHIND character (t >= 0.42s)!
    if t >= 0.42:
        ep = ease_in_out_cubic((t - 0.42) / 0.70)
        rc_x, rc_y = 1110.0, 535.0
        r_ec = 75.0 + 355.0 * ease_out_cubic(ep)
        draw_saber_ring_hdr(bg_glow, rc_x, rc_y, r_ec, t, thick=7.0 + 7.0 * ep, intensity=1.15 * ep, fill_dark=True, hdr_base=hdr)
        for k in range(16):
            ang0 = (k * 22.5 + ep * 320.0) % 360.0
            rad_a = 140.0 + (k % 5) * 95.0 + 75.0 * (1.0 - ep)
            col = [C_CYAN, C_LIME, C_VIOLET, C_WHITE][k % 4]
            draw_aa_arc_hdr(bg_glow, rc_x - 65, rc_y + 10, rad_a, ang0, ang0 + 48 + 38 * ep, col, thickness=3 if k % 2 else 4, intensity=0.85 * ep)
        if t > 0.80:
            dp = ease_in_cubic((t - 0.80) / 0.32)
            hdr *= (1.0 - 0.85 * dp)

    # Bloom background ring & dust FIRST so 3D character stays 100% RAZOR-CRISP on top!
    hdr = apply_deep_optical_bloom(hdr, bg_glow)

    if t < 0.44:
        fl = math.sin(t * 3.5) * 5.0
        composite_sprite(hdr, _G['pose_hero'], 735, 868, target_h=650 * cam_z, anchor='bottom', floor_reflect_y=860)
        composite_sprite(hdr, _G['sheathed'], 1215, 515 + fl, target_w=755 * cam_z, rot_deg=-72.0, floor_reflect_y=866)
    else:
        dp = ease_out_back(clamp01((t - 0.44) / 0.22), s=1.15)
        px_c = 760.0 - 85.0 * ease_in_out_cubic((t - 0.44) / 0.68)
        composite_sprite(hdr, _G['pose_draw'], px_c, 875, target_h=640 * (0.92 + 0.08 * dp), anchor='bottom',
                         floor_reflect_y=868 if t < 0.92 else None)
        if t < 0.58:
            fu = 1.0 - (t - 0.44) / 0.14
            add_hdr_anamorphic_flare(fg_glow, px_c, 620, 90, C_CYAN, intensity=0.85 * (fu ** 2), angle_deg=-8.0, cross_str=0.2)
        if t > 0.58:
            sp_i = clamp01((t - 0.58) / 0.54)
            add_hdr_anamorphic_flare(fg_glow, px_c - 42, 706, 36 + 26 * sp_i, C_CYAN * 0.65 + C_LIME * 0.55, intensity=0.95 * sp_i, angle_deg=-9.0, cross_str=0.28)

    hdr = apply_deep_optical_bloom(hdr, fg_glow, strength=0.75)
    return aces_filmic_finish(hdr, fi)

# ==============================================================================
# ACT 2 (1.12 - 3.23s): SABER PLASMA VORTEX RING (BEHIND!) -> CRISP 60FPS MOTION-BLURRED SLASH!
# ==============================================================================
def render_act2(t, fi):
    tl = t - 1.12  # 0.00 -> 2.11s
    hdr = np.broadcast_to(C_VOID, (H, W, 3)).copy()
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)
    cx, cy = 1110.0, 535.0

    beat_p = math.exp(-((tl % 0.4644) * 9.5))
    r_main = 425.0 + 12.0 * beat_p

    # 1. Background Saber Plasma Ring (strictly behind character -> rich saturated fire, ZERO whiteout!)
    draw_saber_ring_hdr(bg_glow, cx, cy, r_main, t, thick=13.0 + 3.0 * beat_p, intensity=1.18 + 0.22 * beat_p)

    if tl < 1.66:
        u = clamp01(tl / 1.66)
        hx, hy = 638.0, 712.0

        # 36 glowing plasma vortex comet arcs behind character!
        rng_a = np.random.default_rng(2026)
        for k in range(36):
            spd = rng_a.uniform(150, 310) * (1 if k % 2 == 0 else -1)
            a0 = (rng_a.uniform(0, 360) + tl * spd) % 360.0
            rad_k = rng_a.uniform(175, 650)
            col = [C_CYAN, C_LIME, C_VIOLET, C_WHITE][k % 4]
            draw_aa_arc_hdr(bg_glow, cx - 75, cy + 15, rad_k, a0, a0 + rng_a.uniform(24, 65), col,
                            thickness=int(rng_a.choice([2, 3, 4])), intensity=0.65 + 0.35 * u)

        # Apply optical bloom strictly to background ring & vortex BEFORE placing 3D character!
        hdr = apply_deep_optical_bloom(hdr, bg_glow)

        # Crisp 3D Optimum Quick-Draw Character ON TOP (100% razor sharp, zero white haze over his face!)
        vib = 4.0 * (u ** 1.6)
        jx = math.sin(tl * 85.0) * vib
        jy = math.cos(tl * 72.0) * vib * 0.7
        composite_sprite(hdr, _G['pose_draw'], 675 + jx, 625 + jy, target_h=650 * (1.0 + 0.04 * u), rot_deg=-3.5)

        # Foreground flying plasma sparks + refined pinpoint hilt collar lens flare!
        rng_sp = np.random.default_rng(2202)
        for k in range(30):
            phase = (tl * rng_sp.uniform(0.9, 1.8) + rng_sp.uniform(0, 1)) % 1.0
            ang = rng_sp.uniform(-2.6, 0.9)
            spd_p = rng_sp.uniform(220, 680)
            px = hx + math.cos(ang) * spd_p * phase
            py = hy + math.sin(ang) * spd_p * phase + 180.0 * (phase ** 2)
            px0 = hx + math.cos(ang) * spd_p * max(0.0, phase - 0.035)
            py0 = hy + math.sin(ang) * spd_p * max(0.0, phase - 0.035) + 180.0 * (max(0.0, phase - 0.035) ** 2)
            al = math.sin(phase * math.pi) * (0.55 + 0.45 * u)
            col = C_LIME if k % 2 == 0 else C_CYAN
            cv2.line(fg_glow, (int(px0), int(py0)), (int(px), int(py)),
                     (float(col[0]*al*1.5), float(col[1]*al*1.5), float(col[2]*al*1.5)), 2, cv2.LINE_AA)

        fl_r = 38.0 + 28.0 * u + 12.0 * beat_p
        add_hdr_anamorphic_flare(fg_glow, hx + jx, hy + jy, fl_r, C_CYAN * 0.7 + C_LIME * 0.55,
                                 intensity=1.05 + 0.45 * u, angle_deg=-10.0, cross_str=0.30)

        hdr = apply_deep_optical_bloom(hdr, fg_glow, strength=0.72)
        return aces_filmic_finish(hdr, fi)

    else:
        # Phase B (2.78 -> 3.23s): EXPLOSIVE 60FPS MOTION-BLURRED DIAGONAL CYBER SLASH!!
        dt_s = tl - 1.66
        u = clamp01(dt_s / 0.45)
        ep = ease_out_expo(u)

        # Energized dark-cyan/violet core inside the Saber ring!
        dx_g = _G['gx'] - cx
        dy_g = _G['gy'] - cy
        rr = np.sqrt(dx_g * dx_g + dy_g * dy_g)
        in_ring = np.clip((416.0 - rr) / 20.0, 0.0, 1.0)[:, :, None]
        hdr += in_ring * (C_CYAN * 0.09 + C_VIOLET * 0.06)[None, None, :] * (1.15 - 0.35 * u)

        # Blazing Full-Screen HDR Diagonal Cyber Slash Beam IN BACKGROUND + Bloom FIRST!
        x0, y0 = -120.0, 880.0
        x1 = -120.0 + (W + 340.0) * ep
        y1 = 880.0 - 670.0 * ep
        draw_plasma_slash_beam(bg_glow, x0, y0, x1, y1, width=22.0 * (1.0 - 0.28 * u), intensity=1.85)
        add_hdr_anamorphic_flare(bg_glow, min(W - 80, x1), max(80, y1), 85.0 * (1.0 - 0.3 * u), C_LIME * 0.6 + C_CYAN * 0.8, intensity=1.45, angle_deg=-17.5, cross_str=0.25)

        hdr = apply_deep_optical_bloom(hdr, bg_glow)
        # Apply edge-clamped RGB split strictly to background ring & beam BEFORE compositing razor-crisp leaping hero!
        rgb_bg = apply_rgb_split_clamped(aces_filmic_finish(hdr, fi, vignette_str=0.22), dx=int(16 * math.exp(-dt_s * 6.0)))
        hdr_post = np.power(rgb_bg.astype(np.float32) / 255.0, 2.2)

        # 5-subframe motion-blurred 3D Optimum Leap (`pose_slash`) RAZOR-CRISP on top!
        for sub_i in range(5):
            sub_t = max(0.0, dt_s - sub_i * 0.0085)
            sub_ep = ease_out_expo(clamp01(sub_t / 0.45))
            sx = 340.0 + 995.0 * sub_ep
            sy = 680.0 - 155.0 * sub_ep
            w_a = 0.92 if sub_i == 0 else (0.24 / (sub_i + 0.6))
            tint = C_WHITE if sub_i == 0 else (C_CYAN * 0.78 + C_WHITE * 0.25)
            composite_sprite(hdr_post, _G['pose_slash'], sx, sy, target_h=625, rot_deg=-8.0, alpha=w_a, rim_tint=tint)

        # Sleek razor-thin bright core streak skimming cleanly across foreground
        draw_plasma_slash_beam(fg_glow, x0, y0, x1, y1, width=6.0, intensity=0.85)
        hdr_post = hdr_post + fg_glow * 0.45

        rgb = np.round(np.clip(np.power(np.clip(hdr_post, 0.0, 1.0), 1.0 / 2.2), 0.0, 1.0) * 255.0).astype(np.uint8)
        sdx, sdy = cam_shake(dt_s, amp=20.0, decay=16.0, seed=22)
        return shift_rgb(rgb, sdx, sdy)

# ==============================================================================
# ACT 3 (3.23 - 3.85s): STARK PITCH-BLACK VACUUM + RAZOR GLOWING CURVED HAIRLINE
# ==============================================================================
def render_act3(t, fi):
    tl = t - 3.23
    u = clamp01(tl / 0.62)
    hdr = np.broadcast_to(np.array([0.003, 0.005, 0.011], dtype=np.float32), (H, W, 3)).copy()
    glow = np.zeros((H, W, 3), dtype=np.float32)

    composite_sprite(hdr, _G['sheath_flip'], 225.0 - 75.0 * u, 940.0 + 30.0 * u, target_w=720, rot_deg=17.5)

    xs = np.linspace(0, W, 96)
    ys = 760.0 - 585.0 * ((xs / float(W)) ** 0.78)
    pts = np.stack([xs, ys], axis=1).astype(np.int32)
    m_out = np.zeros((H, W), dtype=np.float32)
    m_in  = np.zeros((H, W), dtype=np.float32)
    th_out = int(5 + 14 * ease_in_cubic(u))
    th_in  = max(2, int(2 + 5 * ease_in_cubic(u)))
    cv2.polylines(m_out, [pts], False, 1.0, thickness=th_out, lineType=cv2.LINE_AA)
    cv2.polylines(m_in,  [pts], False, 1.0, thickness=th_in,  lineType=cv2.LINE_AA)
    glow += m_out[:, :, None] * (C_CYAN * 1.15 + C_LIME * 0.42)[None, None, :] + m_in[:, :, None] * (C_WHITE * 2.1)[None, None, :]

    rng_m = np.random.default_rng(303)
    for k in range(28):
        idx = int((rng_m.integers(0, len(xs)) + fi // 3) % len(xs))
        px = xs[idx] + rng_m.uniform(-14, 14)
        py = ys[idx] + rng_m.uniform(-14, 14)
        col = C_CYAN if k % 2 == 0 else C_LIME
        cv2.circle(glow, (int(px), int(py)), 2, (float(col[0]*1.6), float(col[1]*1.6), float(col[2]*1.6)), -1, cv2.LINE_AA)

    hdr = apply_deep_optical_bloom(hdr, glow)
    return aces_filmic_finish(hdr, fi)

# ==============================================================================
# ACT 4 (3.85 - 9.95s): DIMENSIONAL RIFT -> OCTANE 3D CYBER EYE + OPTIMUM ∞ -> VORTEX -> CLEAVE!
# ==============================================================================
def render_act4(t, fi):
    tl = t - 3.85
    hdr = np.broadcast_to(np.array([0.004, 0.006, 0.014], dtype=np.float32), (H, W, 3)).copy()
    glow = np.zeros((H, W, 3), dtype=np.float32)

    cx, cy = W * 0.5, H * 0.5
    rift_open = ease_out_expo(clamp01(tl / 0.52))
    zoom_r = 1.0 + 0.16 * ease_in_out_cubic(clamp01((tl - 0.55) / 5.25))
    tilt = math.radians(-15.5)
    ct, st = math.cos(tilt), math.sin(tilt)

    dx = (_G['gx'] - cx) / zoom_r
    dy = (_G['gy'] - cy) / zoom_r
    lx = dx * ct + dy * st
    ly = -dx * st + dy * ct

    half_w = 1095.0
    max_h  = 278.0 * rift_open
    s_x = np.clip(lx / half_w, -1.0, 1.0)
    env = np.power(np.maximum(0.0, 1.0 - s_x * s_x), 1.32) * max_h
    ang_r = np.arctan2(ly, lx)
    fbm_b = sample_fbm_polar(np.sqrt(lx*lx + ly*ly) / 480.0, ang_r, t, speed_r=-0.65, speed_a=0.08)
    env_w = np.maximum(0.0, env + fbm_b * 15.0 * rift_open)

    signed_d = np.abs(ly) - env_w
    inside_m = np.clip((-signed_d + 3.0) / 7.0, 0.0, 1.0) * (np.abs(lx) < half_w).astype(np.float32)
    rim_dist = np.abs(signed_d) + np.maximum(0.0, np.abs(lx) - half_w)

    rng_bg = np.random.default_rng(404)
    for k in range(52):
        px = (rng_bg.uniform(0, W) + tl * rng_bg.uniform(-24, 24)) % W
        py = (rng_bg.uniform(0, H) + tl * rng_bg.uniform(-16, 16)) % H
        col = [C_CYAN, C_LIME, C_VIOLET][k % 3] * 0.95
        cv2.circle(glow, (int(px), int(py)), int(rng_bg.uniform(1, 3.2)),
                   (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA)

    inner = np.zeros((H, W, 3), dtype=np.float32)
    if tl < 0.62:
        fu = 1.0 - clamp01((tl - 0.24) / 0.38)
        inner[:] = (C_WHITE * 2.2 * (fu ** 1.4) + C_CYAN * 0.55)[None, None, :]
    else:
        rr_s = np.sqrt(((lx) / 620.0) ** 2 + ((ly) / 310.0) ** 2)
        sc_g = np.exp(-rr_s * 1.45)
        inner += np.array([0.008, 0.015, 0.042], dtype=np.float32)[None, None, :] + (C_CYAN * 0.048 + C_VIOLET * 0.068)[None, None, :] * sc_g[:, :, None]

        beat_e = math.exp(-(((tl - 0.60) % 0.4644) * 8.5))

        if tl < 3.95:
            open_amt = ease_out_cubic(clamp01((tl - 0.62) / 0.46))
            if 3.28 <= tl <= 3.54:
                bl_u = (tl - 3.28) / 0.26
                open_amt = abs(math.cos(bl_u * math.pi)) ** 1.9

            ir_sz = int(round(470.0 * zoom_r * (1.0 + 0.024 * beat_e)))
            eye_src = _G['eye_iris']
            M_e = cv2.getRotationMatrix2D((eye_src.shape[1] * 0.5, eye_src.shape[0] * 0.5), tl * 8.5, 1.0)
            eye_r = cv2.warpAffine(eye_src, M_e, (eye_src.shape[1], eye_src.shape[0]), flags=cv2.INTER_CUBIC)
            eye_r = cv2.resize(eye_r, (ir_sz, ir_sz), interpolation=cv2.INTER_AREA) * (1.02 + 0.28 * beat_e)
            ex0, ey0 = int(cx - ir_sz // 2), int(cy - ir_sz // 2)
            sx0 = max(0, -ex0); sy0 = max(0, -ey0)
            dx0 = max(0, ex0);  dy0 = max(0, ey0)
            dx1 = min(W, ex0 + ir_sz); dy1 = min(H, ey0 + ir_sz)
            inner[dy0:dy1, dx0:dx1] += eye_r[sy0:sy0+(dy1-dy0), sx0:sx0+(dx1-dx0)]

            sheen_eye = ((tl * 0.45) % 1.8) - 0.3
            composite_sprite(inner, _G['logo'], cx, cy, target_w=int(ir_sz * 0.34), alpha=0.95, sheen_u=sheen_eye)

            if open_amt < 0.995:
                lid_gap = open_amt * 290.0
                lid_mask = np.clip((np.abs(ly) - lid_gap) / 14.0, 0.0, 1.0)[:, :, None]
                inner = inner * (1.0 - lid_mask) + np.array([0.005, 0.008, 0.016], dtype=np.float32)[None, None, :] * lid_mask
        else:
            vt = tl - 3.95
            vr = int(round(495.0 * zoom_r * (1.0 + 0.045 * math.sin(vt * 18.0))))
            eye_src = _G['eye_iris']
            M_v = cv2.getRotationMatrix2D((eye_src.shape[1] * 0.5, eye_src.shape[0] * 0.5), vt * 210.0, 1.0)
            eye_v = cv2.warpAffine(eye_src, M_v, (eye_src.shape[1], eye_src.shape[0]), flags=cv2.INTER_CUBIC)
            eye_v = cv2.resize(eye_v, (vr, vr), interpolation=cv2.INTER_AREA) * (1.15 + 0.35 * clamp01(vt / 1.4))
            ex0, ey0 = int(cx - vr // 2), int(cy - vr // 2)
            sx0 = max(0, -ex0); sy0 = max(0, -ey0)
            dx0 = max(0, ex0);  dy0 = max(0, ey0)
            dx1 = min(W, ex0 + vr); dy1 = min(H, ey0 + vr)
            inner[dy0:dy1, dx0:dx1] += eye_v[sy0:sy0+(dy1-dy0), sx0:sx0+(dx1-dx0)]
            draw_saber_ring_hdr(inner, cx, cy, vr * 0.44, t * 2.2, thick=10.0, intensity=1.05)
            composite_sprite(inner, _G['logo'], cx, cy, target_w=int(vr * 0.34), rot_deg=vt * 55.0, alpha=0.90)

    hdr = hdr * (1.0 - inside_m[:, :, None]) + inner * inside_m[:, :, None]

    # Richly saturated electric cyan / lime / violet plasma rift rim (sleek white filament core, NO wide white blowout!)
    r_core = np.exp(-((rim_dist / 4.2) ** 1.85)) * 1.80
    r_mid  = np.exp(-((rim_dist / 16.5) ** 1.4)) * 0.88
    r_out  = np.exp(-((rim_dist / 44.0) ** 1.25)) * 0.34
    glow += (
        r_core[:, :, None] * C_WHITE[None, None, :] +
        r_mid[:, :, None]  * (C_CYAN * 0.72 + C_LIME * 0.48)[None, None, :] +
        r_out[:, :, None]  * (C_VIOLET * 0.62 + C_CYAN * 0.38)[None, None, :]
    ) * rift_open

    rng_l = np.random.default_rng(int(t * 20) + 44)
    for k in range(24):
        s_pos = rng_l.uniform(-0.88, 0.88)
        sign_y = 1.0 if k % 2 == 0 else -1.0
        lx0 = s_pos * half_w
        ly0 = sign_y * (max(0.0, 1.0 - s_pos * s_pos) ** 1.32) * max_h
        bx = cx + (lx0 * ct - ly0 * st) * zoom_r
        by = cy + (lx0 * st + ly0 * ct) * zoom_r
        ang_j = math.atan2(by - cy, bx - cx) + rng_l.uniform(-0.42, 0.42)
        pts_l = [(int(bx), int(by))]
        cur_x, cur_y = bx, by
        for _ in range(5):
            step_l = rng_l.uniform(22, 48)
            ang_j += rng_l.uniform(-0.58, 0.58)
            cur_x += math.cos(ang_j) * step_l
            cur_y += math.sin(ang_j) * step_l
            pts_l.append((int(cur_x), int(cur_y)))
        col = [C_CYAN, C_LIME, C_VIOLET][k % 3] * 1.45
        cv2.polylines(glow, [np.array(pts_l, dtype=np.int32)], False, (float(col[0]), float(col[1]), float(col[2])), 2, cv2.LINE_AA)

    if tl >= 5.33:
        dt_c = tl - 5.33
        su = clamp01(dt_c / 0.77)
        sp = ease_out_expo(clamp01(su / 0.32))
        sx0, sy0 = 2020.0, 210.0
        sx1 = 2020.0 - 2160.0 * sp
        sy1 = 210.0 + 660.0 * sp
        draw_plasma_slash_beam(glow, sx0, sy0, sx1, sy1, width=24.0 * (1.0 - 0.3 * su), intensity=1.95)

        if su > 0.16:
            rng_s = np.random.default_rng(918)
            ray_fade = clamp01(1.0 - (su - 0.25) / 0.75)
            for k in range(26):
                ang_s = rng_s.uniform(0, 6.283) + dt_c * rng_s.uniform(-0.35, 0.35)
                r0 = rng_s.uniform(45, 130) + dt_c * 450.0
                r1 = r0 + rng_s.uniform(350, 960)
                col = [C_WHITE, C_CYAN, C_LIME][k % 3] * (1.45 * ray_fade)
                cv2.line(glow, (int(cx + math.cos(ang_s)*r0), int(cy + math.sin(ang_s)*r0)),
                         (int(cx + math.cos(ang_s)*r1), int(cy + math.sin(ang_s)*r1)),
                         (float(col[0]), float(col[1]), float(col[2])), 3, cv2.LINE_AA)
            add_hdr_anamorphic_flare(glow, cx, cy, 115.0 * ray_fade, C_CYAN, intensity=1.55 * ray_fade, angle_deg=-15.5, cross_str=0.25)

        hdr = apply_deep_optical_bloom(hdr, glow)
        rgb_bg = apply_rgb_split_clamped(aces_filmic_finish(hdr, fi, vignette_str=0.22), dx=int(18 * math.sin(su * math.pi)))
        hdr_post = np.power(rgb_bg.astype(np.float32) / 255.0, 2.2)

        if su > 0.15:
            for sub_i in range(4):
                dt_sub = max(0.0, dt_c - 0.12 - sub_i * 0.0085)
                hu = ease_out_cubic(clamp01(dt_sub / 0.65))
                hx_p = 1540.0 - 1020.0 * hu
                hy_p = 420.0 + 245.0 * hu
                w_a = 0.92 if sub_i == 0 else (0.25 / (sub_i + 0.5))
                composite_sprite(hdr_post, _G['pose_slash'], hx_p, hy_p, target_h=580, rot_deg=8.0, alpha=w_a)

        rgb = np.round(np.clip(np.power(np.clip(hdr_post, 0.0, 1.0), 1.0 / 2.2), 0.0, 1.0) * 255.0).astype(np.uint8)
        sdx, sdy = cam_shake(dt_c, amp=20.0, decay=14.0, seed=99)
        return shift_rgb(rgb, sdx, sdy)

    hdr = apply_deep_optical_bloom(hdr, glow)
    return aces_filmic_finish(hdr, fi)

# ==============================================================================
# ACT 5 (9.95 - 12.75s): DARK HALFTONE WIPE -> 60FPS BLADE SPIN -> CRISP SHEATH CLICK -> MACRO GLIDE!
# ==============================================================================
def render_act5(t, fi):
    tl = t - 9.95
    hdr = _G['studio_bg'].copy()
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)

    # 1. DARK-MODE CYBER HALFTONE DOT WIPE (Pitch-Black -> Deep Obsidian Studio, tl < 0.65s!)
    if tl < 0.65:
        wp = ease_out_cubic(tl / 0.65)
        band_half = 60.0 + 960.0 * wp
        line_y = 860.0 - 600.0 * (_G['gx'] / float(W))
        dist = np.abs(_G['gy'] - line_y)
        void_m = (dist > band_half + 150.0).astype(np.float32)[:, :, None]
        hdr = hdr * (1.0 - void_m) + np.array([0.002, 0.003, 0.007], dtype=np.float32)[None, None, :] * void_m
        grid_s = 26
        for gy_c in range(13, H, grid_s):
            for gx_c in range(13, W, grid_s):
                ly_c = 860.0 - 600.0 * (gx_c / float(W))
                d_c = abs(gy_c - ly_c)
                if band_half < d_c <= band_half + 155.0:
                    u_d = (d_c - band_half) / 155.0
                    rad_d = max(2, int(13 * u_d))
                    if u_d < 0.38:
                        col = C_CYAN * 1.15 if (gx_c + gy_c) % 52 == 0 else C_LIME * 1.0
                        cv2.circle(bg_glow, (gx_c, gy_c), max(2, rad_d // 2), (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA)
                    else:
                        cv2.circle(hdr, (gx_c, gy_c), rad_d, (0.002, 0.003, 0.007), -1, cv2.LINE_AA)

    # 2. Refined Sleek Glowing Diagonal Track Line + Droplets STRICTLY IN BACKGROUND (ZERO washout over titanium scabbard!)
    if tl < 2.15:
        l_fade = clamp01(1.0 - max(0.0, (tl - 1.72) / 0.43))
        draw_plasma_slash_beam(bg_glow, -60, 882, W + 60, 252, width=4.5, intensity=0.68 * l_fade)
        rng_d = np.random.default_rng(510)
        for k in range(34):
            sx = rng_d.uniform(90, W - 90)
            ly = 882.0 - 630.0 * (sx / float(W))
            sy = ly + rng_d.uniform(-220, 220) + math.sin(tl * 2.5 + k) * 5.0
            sr = max(2, int(rng_d.uniform(2.0, 6.0)))
            col = [C_CYAN, C_LIME, C_VIOLET][k % 3] * (0.95 * l_fade)
            cv2.circle(bg_glow, (int(sx), int(sy)), sr, (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA)

    # Apply background bloom FIRST so cyber sword & titanium scabbard render RAZOR-CRISP on top!
    hdr = apply_deep_optical_bloom(hdr, bg_glow)

    ANG_DEG = 17.5
    ang_r = math.radians(ANG_DEG)
    ux, uy = math.cos(ang_r), -math.sin(ang_r)
    upx, upy = -math.sin(ang_r), -math.cos(ang_r)

    SH_W = 730.0
    SW_W = 920.0

    if tl < 1.85:
        sh_p = ease_out_cubic(clamp01(tl / 0.95))
        sh_x = 390.0 + 305.0 * sh_p
        sh_y = 766.0 - 96.0 * sh_p

        if tl < 1.02:
            for sub_i in range(3):
                t_sub = max(0.0, tl - sub_i * 0.008)
                sp_u = ease_in_out_cubic(clamp01(t_sub / 1.02))
                end_bx = sh_x + 760.0 * ux + 4.0 * upx
                end_by = sh_y + 760.0 * uy + 4.0 * upy
                start_bx, start_by = 1285.0, 455.0
                bx = start_bx + (end_bx - start_bx) * sp_u + 58.0 * math.sin(sp_u * math.pi)
                by = start_by + (end_by - start_by) * sp_u - 48.0 * math.sin(sp_u * math.pi)
                brot = -78.0 + (ANG_DEG + 78.0) * sp_u
                sw_cur = 780.0 + (SW_W - 780.0) * sp_u
                w_a = 0.85 if sub_i == 0 else (0.24 / (sub_i + 0.5))
                composite_sprite(hdr, _G['sword_flip'], bx, by, target_w=sw_cur, rot_deg=brot, alpha=w_a)
            composite_sprite(hdr, _G['sheath_flip'], sh_x, sh_y, target_w=SH_W, rot_deg=ANG_DEG)
        else:
            in_u = ease_in_cubic(clamp01((tl - 1.02) / 0.58))
            # Slide until carbon hilt enters right behind the single silver ∞ collar (offset +106px -> single ∞ collar clean lock!)
            off = 760.0 - 654.0 * in_u
            bx = sh_x + off * ux + 4.0 * upx
            by = sh_y + off * uy + 4.0 * upy
            composite_sprite(hdr, _G['sword_flip'], bx, by, target_w=SW_W, rot_deg=ANG_DEG)
            composite_sprite(hdr, _G['sheath_flip'], sh_x, sh_y, target_w=SH_W, rot_deg=ANG_DEG)

            # >>> 11.580s RAZOR-CRISP METALLIC CLICK SHOCKWAVE + PINPOINT STAR GLINT (ZERO box clipping, ZERO washout!) <<<
            if tl >= 1.58:
                cu = clamp01((tl - 1.58) / 0.27)
                px_c = sh_x + 312.0 * ux + 4.0 * upx
                py_c = sh_y + 312.0 * uy + 4.0 * upy
                rc1 = 22.0 + 235.0 * ease_out_expo(cu)
                rc2 = rc1 * 0.72
                ca = (1.0 - cu * 0.78) * 1.45
                draw_aa_arc_hdr(fg_glow, px_c, py_c, rc1, 0, 360, C_CYAN, thickness=4, intensity=ca, steps=72)
                draw_aa_arc_hdr(fg_glow, px_c, py_c, rc2, 0, 360, C_LIME, thickness=2, intensity=ca * 0.9, steps=72)
                add_hdr_anamorphic_flare(fg_glow, px_c, py_c, 48.0 * (1.0 - cu * 0.55), C_CYAN * 0.65 + C_LIME * 0.55,
                                         intensity=1.25 * (1.0 - cu * 0.65), angle_deg=ANG_DEG, cross_str=0.40)
    else:
        u = clamp01((tl - 1.85) / 0.95)
        zm = 1.0 + 0.28 * math.sin(clamp01(u / 0.66) * math.pi)
        rot_b = ANG_DEG + (104.5 - ANG_DEG) * ease_in_out_cubic(clamp01((u - 0.24) / 0.76))
        bx = 795.0 + (1010.0 - 795.0) * ease_in_out_cubic(u)
        by = 636.0 + (545.0 - 636.0) * ease_in_out_cubic(u)
        tw_b = (895.0 + (775.0 - 895.0) * ease_in_out_cubic(u)) * zm
        composite_sprite(hdr, _G['sheathed_flip'], bx, by, target_w=tw_b, rot_deg=rot_b)

    hdr = apply_deep_optical_bloom(hdr, fg_glow, strength=0.78)
    return aces_filmic_finish(hdr, fi)

# ==============================================================================
# ACT 6 (12.75 - 14.667s): DARK LUXURY HERO REVEAL + SINGLE-COLLAR CYBER BLADE + CRISP 3D OPTIMUM LOGO!
# ZERO CLUTTER TEXT | ZERO BLOWOUT FLARES | PURE LUXURY DARK STUDIO FINISH!
# ==============================================================================
def render_act6(t, fi):
    tl = t - 12.75
    hdr = _G['studio_bg'].copy()
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)

    # Subtle moody dark volumetric rim spotlights strictly BEHIND the subjects (ZERO washout!)
    add_soft_back_aura(hdr, 560, 560, 380, 440, C_CYAN * 0.5 + C_VIOLET * 0.6, intensity=0.12)
    add_soft_back_aura(hdr, 1485, 505, 340, 340, C_CYAN * 0.65 + C_LIME * 0.25, intensity=0.10 if tl >= 0.60 else 0.02)

    # Subtle drifting cyber embers in background
    rng_f = np.random.default_rng(606)
    for k in range(30):
        px = (rng_f.uniform(0, W) + tl * rng_f.uniform(-16, 16)) % W
        py = (rng_f.uniform(0, H) - tl * rng_f.uniform(14, 34)) % H
        col = [C_CYAN, C_LIME, C_VIOLET][k % 3] * 0.72
        cv2.circle(bg_glow, (int(px), int(py)), int(rng_f.uniform(1, 2.8)), (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA)

    sdx, sdy = 0.0, 0.0
    lx_c, ly_c = 1485.0, 495.0
    if tl >= 0.60:
        dt_l = tl - 0.60
        ring_p = ease_out_expo(clamp01(dt_l / 0.80))
        ring_a = clamp01(1.0 - dt_l / 1.05) * 1.15
        if ring_a > 0.02:
            draw_aa_arc_hdr(bg_glow, lx_c, ly_c, 95.0 + 235.0 * ring_p, 0, 360, C_CYAN, thickness=3, intensity=ring_a, steps=72)
            draw_aa_arc_hdr(bg_glow, lx_c, ly_c, 70.0 + 175.0 * ring_p, 0, 360, C_LIME, thickness=2, intensity=ring_a * 0.85, steps=72)
        sdx, sdy = cam_shake(dt_l, amp=13.0, decay=22.0, seed=13)

    # Bloom background rings & embers FIRST so ALL 3 hero subjects remain 100% RAZOR-CRISP!
    hdr = apply_deep_optical_bloom(hdr, bg_glow, strength=0.82)

    # 1. Center: Upright Single-Collar Sheathed Cyber Blade with Glossy Obsidian Floor Reflection!
    sett = ease_out_cubic(clamp01(tl / 0.36))
    fl_b = math.sin(tl * 3.0) * 4.5
    composite_sprite(hdr, _G['sheathed_flip'], 1010, 545 + fl_b, target_w=775, rot_deg=104.5 - 2.5 * (1.0 - sett), floor_reflect_y=882)

    # 2. Left-Center: 3D OPTIMUM HERO STRIKING COOL SHOULDER-REST SWAGGER POSE with Glossy Obsidian Floor Reflection!
    ent = ease_out_back(clamp01(tl / 0.38), s=1.05)
    breathe = 1.0 + 0.008 * math.sin(tl * 3.4)
    hx_c = 545.0 - 70.0 * (1.0 - ent)
    composite_sprite(hdr, _G['pose_hero'], hx_c, 882, target_h=685 * breathe, anchor='bottom', alpha=clamp01(tl / 0.14), floor_reflect_y=874)

    # 3. Right-Center (13.35s+): RAZOR-CRISP 3D METALLIC OPTIMUM LOGO (with sleek moving chrome light sweep!) + minimal "O P T I M U M"
    if tl >= 0.60:
        dt_l = tl - 0.60
        su = clamp01(dt_l / 0.22)
        sc_logo = 1.50 - 0.50 * ease_out_back(su, s=1.18)
        sheen_pos = (dt_l - 0.18) * 1.35
        composite_sprite(hdr, _G['logo'], lx_c, ly_c, target_w=385.0 * sc_logo, alpha=clamp01(su * 2.2), sheen_u=sheen_pos)
        wm_a = ease_out_cubic(clamp01((dt_l - 0.14) / 0.28))
        if wm_a > 0.01:
            composite_sprite(hdr, _G['wordmark'], lx_c, ly_c + 168.0 + 12.0 * (1.0 - wm_a), target_w=395, alpha=wm_a)

    rgb = aces_filmic_finish(hdr, fi)
    return shift_rgb(rgb, sdx, sdy)


def render_frame(fi):
    _init_assets()
    t = fi / FPS
    if t < 1.12:
        return render_act1(t, fi)
    elif t < 3.23:
        return render_act2(t, fi)
    elif t < 3.85:
        return render_act3(t, fi)
    elif t < 9.95:
        return render_act4(t, fi)
    elif t < 12.75:
        return render_act5(t, fi)
    else:
        return render_act6(t, fi)

def _worker_render_bytes(fi):
    return fi, render_frame(fi).tobytes()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview-only', action='store_true')
    ap.add_argument('--workers', type=int, default=4)
    args = ap.parse_args()

    if args.preview_only:
        _init_assets()
        tests = [
            ('D01_Act1_Studio',   0.20),
            ('D02_Act1_Eclipse',  0.78),
            ('D03_Act2_Vortex',   2.10),
            ('D04_Act2_Slash',    2.96),
            ('D05_Act3_Hairline', 3.55),
            ('D06_Act4_OctEye',   5.80),
            ('D07_Act4_Vortex',   8.50),
            ('D08_Act4_Cleave',   9.55),
            ('D09_Act5_Halftone',10.05),
            ('D10_Act5_Click',   11.65),
            ('D11_Act5_Macro',   12.35),
            ('D12_Act6_Hero',    14.05),
        ]
        thumbs = []
        for lbl, tt in tests:
            fi = min(int(round(tt * FPS)), TOTAL_FRAMES - 1)
            rgb = render_frame(fi)
            Image.fromarray(rgb, 'RGB').save(os.path.join(PREV_DIR, f'{lbl}.png'))
            th = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), (640, 360), interpolation=cv2.INTER_AREA)
            cv2.rectangle(th, (0, 0), (315, 28), (0, 0, 0), -1)
            cv2.putText(th, f'{lbl} ({tt:.2f}s)', (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (138, 255, 61), 1, cv2.LINE_AA)
            thumbs.append(th)
        cols, rows = 2, 6
        grid = np.zeros((rows * 360, cols * 640, 3), dtype=np.uint8)
        for i, th in enumerate(thumbs):
            r, c = divmod(i, cols)
            grid[r*360:(r+1)*360, c*640:(c+1)*640] = th
        out_p = os.path.join(PREV_DIR, 'CHECKPOINT2_DARK_V2_12_PREVIEWS.jpg')
        cv2.imwrite(out_p, grid, [cv2.IMWRITE_JPEG_QUALITY, 94])
        print('Saved', out_p)
        return

    t0 = time.time()
    print(f'Rendering {TOTAL_FRAMES} frames ({TOTAL_FRAMES/FPS:.3f}s @ {FPS:.0f}fps, {W}x{H} Full HD) with {args.workers} CPU-Safe workers...')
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
            res = list(ex.map(_worker_render_bytes, b_idx))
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
    print(f'DONE! Full HD 60fps VideoOnly -> {VIDEO_ONLY} in {time.time()-t0:.1f}s')

if __name__ == '__main__':
    main()
