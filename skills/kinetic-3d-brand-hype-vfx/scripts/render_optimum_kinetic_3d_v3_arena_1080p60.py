import os, sys, math, time, argparse, subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ==============================================================================
# OPTIMUM // 3D KINETIC HYPE V3 — FUTURISTIC ARCHITECTURAL STAGE + CLEAN LIVING HERO
# - 1920x1080 @ 60.0 FPS (667 FRAMES, 11.111s = 20 BEATS @ 108.0 BPM)
# - 3 RICH FUTURISTIC THEMED 3D ENVIRONMENTS (ZERO empty black Matrix wireframe void!):
#     A) Dark Futuristic Cyber-Arena / Esports Stage (monolith pillars, LED columns, stadium god-rays, wet floor)
#     B) Neo-Cyber Metropolis Night Skyline & Reflective Rooftop Deck (3-layer skyscrapers, sky beacons, horizon mist)
#     C) 3D Metallic Octagonal Architectural Light-Gate Tunnel (brushed steel frames & recessed neon light bars)
# - CINEMATIC HERO PLACEMENT: CENTER-STAGE & LEFT-CENTER RULE-OF-THIRDS (ZERO awkward right-edge parking!)
# - CLEAN, UNCLUTTERED 8K OPTIMUM CHARACTER: ZERO noisy ribbons/scribbles/ghosts over character —
#   pure 60fps flexible non-rigid living motion + soft natural studio rim-light + contact shadow + floor reflection!
# - BRAND-NEW 48 kHz STEREO CINEMATIC LUXURY DARK-BASS SOUNDTRACK (D minor, Reese bass, low brass, silky drums)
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
PREV_DIR   = os.path.join(WORK_DIR, 'previews_v3_arena')
VIDEO_ONLY = os.path.join(WORK_DIR, 'Optimum_Kinetic3D_V3_Arena_1080p60_VideoOnly.mp4')
os.makedirs(PREV_DIR, exist_ok=True)

FONT_DIR   = r'C:\Windows\Fonts'
F_BLACK    = os.path.join(FONT_DIR, 'ariblk.ttf')
F_IMPACT   = os.path.join(FONT_DIR, 'impact.ttf')
F_ITALIC   = os.path.join(FONT_DIR, 'segoeuiz.ttf')
F_MONO     = os.path.join(FONT_DIR, 'consolab.ttf')
F_SCRIPT   = os.path.join(FONT_DIR, 'BRUSHSCI.TTF')
F_SANS_B   = os.path.join(FONT_DIR, 'segoeuib.ttf')

# LINEAR HDR OPTIMUM PALETTE (RGB float32)
C_WHITE  = np.array([1.00,  1.00,  1.00 ], dtype=np.float32)
C_CHROME = np.array([0.86,  0.94,  1.00 ], dtype=np.float32)
C_CYAN   = np.array([0.05,  0.90,  1.00 ], dtype=np.float32)
C_LIME   = np.array([0.52,  1.00,  0.16 ], dtype=np.float32)
C_VIOLET = np.array([0.48,  0.20,  1.00 ], dtype=np.float32)
C_ICE    = np.array([0.58,  0.96,  1.00 ], dtype=np.float32)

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
# PRE-BAKED RICH FUTURISTIC ARCHITECTURAL BACKDROPS (ZERO EMPTY MATRIX VOID!)
# ==============================================================================
def _build_env_arena_base():
    """
    ENVIRONMENT A: Dark Luxury Futuristic Cyber-Arena / Esports Main Stage!
    - Moody deep twilight-slate architecture (obsidian walls, receding monolithic pillars, overhead trusses)
    - Embedded vertical cyan/violet architectural LED light bars + realistic wet obsidian floor reflections
    - Soft volumetric diagonal overhead stadium spotlight god-rays!
    """
    hdr = np.zeros((H, W, 3), dtype=np.float32)
    glow = np.zeros((H, W, 3), dtype=np.float32)
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)

    horizon = 720.0
    # 1. Deep Atmospheric Arena Wall & Ceiling Gradient (rich midnight slate-indigo, NOT flat #000000!)
    y_up = np.clip((horizon - gy) / horizon, 0.0, 1.0)
    dx_c = (gx - W * 0.5) / (W * 0.55)
    center_bloom = np.exp(-(dx_c * dx_c) * 1.15) * np.exp(-((gy - 520.0) / 360.0) ** 2)
    wall_col = (
        np.array([0.008, 0.015, 0.032], dtype=np.float32)[None, None, :] * (1.0 - 0.55 * y_up[:, :, None]) +
        np.array([0.016, 0.044, 0.088], dtype=np.float32)[None, None, :] * center_bloom[:, :, None]
    )
    # 2. Polished Wet Dark Obsidian/Slate Stage Floor (`gy >= horizon`) with subtle concrete sheen
    y_dn = np.clip((gy - horizon) / (H - horizon), 0.0, 1.0)
    fl_spec = np.exp(-(dx_c * dx_c) * 1.6) * (1.0 - 0.55 * y_dn)
    floor_col = (
        np.array([0.005, 0.009, 0.018], dtype=np.float32)[None, None, :] +
        np.array([0.012, 0.032, 0.062], dtype=np.float32)[None, None, :] * fl_spec[:, :, None]
    )
    is_floor = (gy >= horizon).astype(np.float32)[:, :, None]
    hdr = wall_col * (1.0 - is_floor) + floor_col * is_floor

    # 3. Solid Architectural Receding Side Wall Monoliths + Embedded LED Light Pillars (Left & Right!)
    cx_vp, cy_vp = W * 0.5, horizon - 40.0
    for depth_i in range(6, 0, -1):
        u = depth_i / 6.5  # 1 = far back, ~0.15 = close foreground wing
        # Horizontal distance from center expands in perspective
        dx_wall = 290.0 + (1.0 - u) * 740.0
        p_w = max(18, int(36 + (1.0 - u) * 95))
        top_y = int(cy_vp - (210.0 + (1.0 - u) * 490.0))
        bot_y = int(horizon + (1.0 - u) * 115.0)
        shade = 0.014 + (1.0 - u) * 0.022
        pil_col = (shade * 0.85, shade * 1.15, shade * 1.85)
        bevel_col = (shade * 1.4, shade * 2.2, shade * 3.4)
        led_col = (C_CYAN if depth_i % 2 == 1 else C_VIOLET) * (0.45 + 0.55 * (1.0 - u))

        for sgn in (-1, 1):
            px = int(cx_vp + sgn * dx_wall)
            x0, x1 = px - p_w // 2, px + p_w // 2
            # Solid dark brushed-titanium monolith body
            cv2.rectangle(hdr, (x0, max(0, top_y)), (x1, min(H, bot_y)), pil_col, -1)
            # Inner metallic chamfer highlight facing center stage
            bx = x1 - 4 if sgn < 0 else x0 + 4
            cv2.line(hdr, (bx, max(0, top_y)), (bx, min(H, bot_y)), bevel_col, 3, cv2.LINE_AA)
            # Recessed Vertical Architectural LED Strip!
            lx = x1 - 12 if sgn < 0 else x0 + 12
            cv2.line(glow, (lx, max(0, top_y + 25)), (lx, min(H, bot_y - 12)),
                     (float(led_col[0]), float(led_col[1]), float(led_col[2])), max(2, int(4 * (1.0 - u * 0.5))), cv2.LINE_AA)
            # Realistic Blurred Floor Reflection of Each LED Column on Wet Obsidian Floor!
            ref_len = int((bot_y - top_y) * 0.42)
            ry0 = min(H - 1, bot_y + 4)
            ry1 = min(H - 1, bot_y + ref_len)
            if ry1 > ry0:
                rc = led_col * 0.38
                cv2.line(glow, (lx, ry0), (lx, ry1), (float(rc[0]), float(rc[1]), float(rc[2])), max(4, int(10 * (1.0 - u * 0.4))), cv2.LINE_AA)

    # 4. Architectural Back-Wall Stage Portal Frame & Subtle Overhead Ceiling Trusses
    cv2.rectangle(hdr, (560, 120), (1360, int(horizon)), (0.011, 0.022, 0.044), 6)
    cv2.line(glow, (560, 125), (1360, 125), (0.12, 0.55, 0.72), 3, cv2.LINE_AA)
    for tx in range(180, W, 220):
        cv2.line(hdr, (tx, 0), (int(W * 0.5 + (tx - W * 0.5) * 0.58), 125), (0.018, 0.028, 0.052), 4, cv2.LINE_AA)

    # 5. Diagonal Volumetric Stadium Spotlight God-Rays beaming from overhead trusses onto stage!
    for sx_top, ang_s, w_beam, col_s, inten in [
        (360.0,  0.34, 155.0, C_CYAN,   0.068),
        (780.0,  0.14, 190.0, C_ICE,    0.052),
        (1140.0, -0.14, 190.0, C_ICE,   0.052),
        (1560.0, -0.34, 155.0, C_VIOLET, 0.072),
    ]:
        dist_perp = np.abs((gx - sx_top) - gy * ang_s)
        cone_w = w_beam * (0.45 + 0.95 * (gy / float(H)))
        beam = np.exp(-((dist_perp / cone_w) ** 2)) * np.clip(1.0 - (gy / 920.0) ** 1.35, 0.0, 1.0)
        glow += beam[:, :, None] * col_s[None, None, :] * inten

    # Subtle glowing stage horizon seam separating wall from wet obsidian mirror floor
    seam = np.exp(-(((gy - horizon) / 14.0) ** 2)) * np.exp(-(dx_c * dx_c) * 0.9)
    glow += seam[:, :, None] * (C_CYAN * 0.14 + C_VIOLET * 0.08)[None, None, :]

    # Soft optical blur on background architectural glow so it feels deep & out-of-focus behind the crisp 3D hero!
    b1 = cv2.GaussianBlur(glow, (0, 0), 9.0)
    b2 = cv2.resize(cv2.GaussianBlur(cv2.resize(glow, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 14.0), (W, H), interpolation=cv2.INTER_LINEAR)
    out = hdr + glow * 0.45 + b1 * 0.42 + b2 * 0.35
    return out.astype(np.float32)


def _build_env_cyber_skyline_base():
    """
    ENVIRONMENT B: Futuristic Neo-Cyber Metropolis Night Skyline & Reflective Rooftop Deck!
    - Deep atmospheric night-indigo city sky with glowing horizon mist
    - 3 parallax layers of sleek futuristic skyscrapers with glowing cyan/lime/violet architectural window strips
    - Vertical atmospheric light beacons + wet reflective rooftop terrace floor!
    """
    hdr = np.zeros((H, W, 3), dtype=np.float32)
    glow = np.zeros((H, W, 3), dtype=np.float32)
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    horizon = 740.0

    # 1. Moody Twilight-Indigo Cyber City Sky + Glowing Cyan-Violet Horizon Mist!
    y_sky = np.clip((horizon - gy) / horizon, 0.0, 1.0)
    hor_glow = np.exp(-(((gy - horizon + 35.0) / 195.0) ** 2))
    sky = (
        np.array([0.006, 0.012, 0.030], dtype=np.float32)[None, None, :] * (0.45 + 0.55 * (1.0 - y_sky[:, :, None])) +
        np.array([0.016, 0.052, 0.095], dtype=np.float32)[None, None, :] * hor_glow[:, :, None]
    )
    # Wet Reflective Rooftop Floor
    y_fl = np.clip((gy - horizon) / (H - horizon), 0.0, 1.0)
    fl = np.array([0.005, 0.010, 0.020], dtype=np.float32)[None, None, :] + np.array([0.014, 0.036, 0.062], dtype=np.float32)[None, None, :] * (1.0 - y_fl[:, :, None]) ** 1.4
    is_fl = (gy >= horizon).astype(np.float32)[:, :, None]
    hdr = sky * (1.0 - is_fl) + fl * is_fl

    # Distant Sky Light-Beacons shooting upward behind skyscrapers
    for bx, bw, col_b, inten in [(290, 48, C_CYAN, 0.09), (690, 62, C_VIOLET, 0.08), (1240, 56, C_CYAN, 0.09), (1640, 46, C_LIME, 0.06)]:
        b_m = np.exp(-(((gx - bx) / bw) ** 2)) * np.clip(1.0 - y_sky * 1.15, 0.0, 1.0) * (1.0 - is_fl[:, :, 0])
        glow += b_m[:, :, None] * col_b[None, None, :] * inten

    # 2. 3 Layered Futuristic Megastructure Skyline Silhouettes + Lit Architectural Windows!
    rng_c = np.random.default_rng(7070)
    for layer_idx, (n_bldg, h_min, h_max, body_lum, win_gain) in enumerate([
        (26, 220, 520, 0.015, 0.28),   # Far megatowers
        (20, 150, 410, 0.010, 0.44),   # Mid cyber towers
        (14, 95,  295, 0.006, 0.62),   # Near crisp silhouettes
    ]):
        for _ in range(n_bldg):
            bw = int(rng_c.integers(58, 165))
            bh = int(rng_c.integers(h_min, h_max))
            bx = int(rng_c.integers(-30, W - 20))
            top_y = int(horizon - bh)
            bcol = (body_lum * 0.75, body_lum * 1.05, body_lum * 1.75)
            # Slanted futuristic roof spire or stepped crown
            pts_b = np.array([[bx, int(horizon)], [bx, top_y + 18], [bx + 14, top_y], [bx + bw - 10, top_y], [bx + bw, top_y + 22], [bx + bw, int(horizon)]], dtype=np.int32)
            cv2.fillPoly(hdr, [pts_b], bcol)
            # Thin cyan/violet skyscraper edge outline
            ecol = (C_CYAN if rng_c.random() < 0.65 else C_VIOLET) * (0.14 + 0.14 * layer_idx)
            cv2.line(hdr, (bx + 1, top_y + 20), (bx + 1, int(horizon)), (float(ecol[0]), float(ecol[1]), float(ecol[2])), 1)
            # Crisp lit architectural window strips & rooftop beacon!
            win_col = [C_CYAN, C_ICE, C_LIME, C_VIOLET][int(rng_c.integers(0, 4))] * win_gain
            if rng_c.random() < 0.72:
                # Rooftop horizontal neon crown band
                cv2.line(glow, (bx + 14, top_y + 12), (bx + bw - 14, top_y + 12), (float(win_col[0]), float(win_col[1]), float(win_col[2])), 2, cv2.LINE_AA)
            for wy in range(top_y + 34, int(horizon - 18), int(rng_c.integers(18, 34))):
                if rng_c.random() < 0.58:
                    wx0 = bx + int(rng_c.integers(10, max(12, bw // 3)))
                    wx1 = min(bx + bw - 10, wx0 + int(rng_c.integers(18, max(20, bw // 2))))
                    cv2.line(glow, (wx0, wy), (wx1, wy), (float(win_col[0]*0.65), float(win_col[1]*0.65), float(win_col[2]*0.65)), 2)

    # 3. Blurred City Skyline Reflection on the Wet Rooftop Deck!
    sky_ref = (hdr[:int(horizon), :] + glow[:int(horizon), :] * 0.75)[::-1, :, :]
    ref_h = H - int(horizon)
    sky_ref = cv2.resize(sky_ref[:int(ref_h * 1.4), :], (W, ref_h), interpolation=cv2.INTER_AREA)
    sky_ref = cv2.GaussianBlur(sky_ref, (0, 0), 11.0)
    grad_r = np.linspace(0.45, 0.04, ref_h, dtype=np.float32)[:, None, None]
    hdr[int(horizon):, :] += sky_ref * grad_r

    # Subtle glowing rooftop edge railing trim
    cv2.line(glow, (0, int(horizon)), (W, int(horizon)), (0.14, 0.58, 0.72), 2, cv2.LINE_AA)
    b1 = cv2.GaussianBlur(glow, (0, 0), 7.5)
    b2 = cv2.resize(cv2.GaussianBlur(cv2.resize(glow, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 12.0), (W, H), interpolation=cv2.INTER_LINEAR)
    # Gentle depth-of-field blur on far cityscape so 3D hero & typography POP with cinema separation!
    city_hdr = cv2.GaussianBlur(hdr, (0, 0), 2.4)
    return (city_hdr + glow * 0.42 + b1 * 0.40 + b2 * 0.30).astype(np.float32)


def draw_env_architectural_tunnel(hdr, glow_buf, t, speed=3.2, col_a=C_CYAN, col_b=C_VIOLET):
    """
    ENVIRONMENT C: Solid 3D Metallic Octagonal Architectural Light-Gate Corridor!
    (Replaces empty black starfield with sleek futuristic brushed-titanium archway frames rushing toward camera!)
    """
    gy, gx = _G['gy'], _G['gx']
    dx = (gx - W * 0.5) / (W * 0.55)
    dy = (gy - H * 0.5) / (H * 0.55)
    r2 = dx * dx + dy * dy
    # Deep moody illuminated corridor interior atmosphere
    hdr += (
        np.array([0.008, 0.014, 0.030], dtype=np.float32)[None, None, :] +
        (col_a * 0.042 + col_b * 0.036)[None, None, :] * np.exp(-r2 * 1.45)[:, :, None]
    )
    # 10 solid octagonal steel architectural portal frames rushing forward in true 3D perspective!
    n_gates = 10
    for i in range(n_gates):
        z_f = 1.0 + ((i - t * speed) % n_gates) * 1.15
        sc = 1.85 / z_f
        rx_g = W * 0.46 * sc
        ry_g = H * 0.46 * sc
        if rx_g < 35.0 or rx_g > W * 1.45:
            continue
        # Octagonal beveled corridor frame points
        cx_g, cy_g = W * 0.5, H * 0.5
        c_cut = 0.62
        pts = np.array([
            [cx_g - rx_g * c_cut, cy_g - ry_g],
            [cx_g + rx_g * c_cut, cy_g - ry_g],
            [cx_g + rx_g,         cy_g - ry_g * c_cut],
            [cx_g + rx_g,         cy_g + ry_g * c_cut],
            [cx_g + rx_g * c_cut, cy_g + ry_g],
            [cx_g - rx_g * c_cut, cy_g + ry_g],
            [cx_g - rx_g,         cy_g + ry_g * c_cut],
            [cx_g - rx_g,         cy_g - ry_g * c_cut],
        ], dtype=np.int32)
        depth_fade = clamp01(1.0 - z_f / 11.5) * clamp01((z_f - 0.9) / 0.6)
        # Solid metallic dark steel beam thickness
        st_th = max(3, int(22 * sc))
        m_col = (0.016 * depth_fade + 0.008, 0.026 * depth_fade + 0.012, 0.052 * depth_fade + 0.020)
        cv2.polylines(hdr, [pts], True, m_col, st_th, cv2.LINE_AA)
        # Recessed Glowing Neon Light-Tubes on top, left & right bevel edges of each gate!
        col_g = (col_a if i % 2 == 0 else col_b) * (depth_fade * 0.95)
        l_th = max(1, int(4.5 * sc))
        cv2.line(glow_buf, tuple(pts[0]), tuple(pts[1]), (float(col_g[0]), float(col_g[1]), float(col_g[2])), l_th, cv2.LINE_AA)
        cv2.line(glow_buf, tuple(pts[2]), tuple(pts[3]), (float(col_g[0]), float(col_g[1]), float(col_g[2])), l_th, cv2.LINE_AA)
        cv2.line(glow_buf, tuple(pts[6]), tuple(pts[7]), (float(col_g[0]), float(col_g[1]), float(col_g[2])), l_th, cv2.LINE_AA)
        # Subtle floor reflection light bar
        fl_c = col_g * 0.42
        cv2.line(glow_buf, tuple(pts[4]), tuple(pts[5]), (float(fl_c[0]), float(fl_c[1]), float(fl_c[2])), max(1, l_th), cv2.LINE_AA)


# ==============================================================================
# ASSET LOADING & FLEXIBLE CLEAN LIVING CHARACTER ENGINE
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
        for i in range(44):
            a0 = (i / 44.0) * 360.0
            dr.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=a0, end=a0 + (360.0 / 44.0) * 0.56, fill=235, width=7)
        r2 = radius - 18
        dr.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=125, width=2)
    else:
        chars = list(text_repeat); n = len(chars)
        for i, ch in enumerate(chars):
            if ch == ' ':
                continue
            ang_deg = (i / float(n)) * 360.0
            ang_rad = math.radians(ang_deg)
            gx, gy = cx + math.cos(ang_rad) * radius, cy + math.sin(ang_rad) * radius
            glyph_im = Image.new("L", (font_size * 2, font_size * 2), 0)
            gdr = ImageDraw.Draw(glyph_im)
            bb = gdr.textbbox((0, 0), ch, font=font)
            gw, gh = bb[2] - bb[0], bb[3] - bb[1]
            gdr.text((font_size - gw // 2 - bb[0], font_size - gh // 2 - bb[1]), ch, font=font, fill=255)
            rot_g = glyph_im.rotate(-(ang_deg + 90.0), resample=Image.BICUBIC, expand=True)
            im.paste(rot_g, (int(gx - rot_g.size[0] // 2), int(gy - rot_g.size[1] // 2)), rot_g)
        r_in, r_out = radius - int(font_size * 0.62), radius + int(font_size * 0.62)
        dr.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=115, width=2)
        dr.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], outline=95, width=2)
    return np.array(im, dtype=np.float32) / 255.0


def _prep_char_asset(fname, max_dim=740):
    im = Image.open(os.path.join(AST_DIR, fname)).convert('RGBA')
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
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

    # Subtle natural silhouette edge normal for clean photorealistic studio rim light (ZERO over-glow!)
    a_blur = cv2.GaussianBlur(a, (0, 0), 6.0)
    gx_a = cv2.Sobel(a_blur, cv2.CV_32F, 1, 0, ksize=5)
    gy_a = cv2.Sobel(a_blur, cv2.CV_32F, 0, 1, ksize=5)
    mag = np.sqrt(gx_a * gx_a + gy_a * gy_a) + 1e-5
    inner_a = cv2.erode((a > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))).astype(np.float32)
    inner_a = cv2.GaussianBlur(inner_a, (0, 0), 4.5)
    rim_band = np.clip(a - inner_a, 0.0, 1.0) * np.clip(a * 2.5, 0.0, 1.0)

    H_p, W_p = a.shape
    yy, xx = np.mgrid[0:H_p, 0:W_p].astype(np.float32)
    return {
        'rgba': np.concatenate([rgb, a[:, :, None]], axis=2).astype(np.float32),
        'rim_band': rim_band.astype(np.float32),
        'nx': (-gx_a / mag).astype(np.float32),
        'ny': (-gy_a / mag).astype(np.float32),
        'xx': xx, 'yy': yy,
        'u': (xx - pad) / max(1.0, float(nw)),
        'v': (yy - pad) / max(1.0, float(nh)),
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
        return np.concatenate([np.power(np.clip(arr[:, :, :3], 0.0, 1.0), 2.15), arr[:, :, 3:4]], axis=2)

    _G['logo']            = load_rgba_lin('optimum_logo.png')
    _G['C_launch']        = _prep_char_asset('pose_launch.png')
    _G['C_airkick']       = _prep_char_asset('pose_airkick.png')
    _G['C_over_shoulder'] = _prep_char_asset('pose_over_shoulder.png')
    _G['C_draw']          = _prep_char_asset('pose_draw.png')
    _G['C_slash']         = _prep_char_asset('pose_slash.png')
    _G['C_hero']          = _prep_char_asset('pose_hero.png')

    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    _G['gx'] = gx; _G['gy'] = gy

    # Pre-bake our 2 rich static-base architectural backdrops (instant 60fps pan/zoom parallax!)
    _G['env_arena']   = _build_env_arena_base()
    _G['env_skyline'] = _build_env_cyber_skyline_base()

    # Seamless 512x512 FBM noise tile (subtle atmospheric stage mist ONLY — never muddy!)
    rng_n = np.random.default_rng(3099)
    ns = 512
    fbm = np.zeros((ns, ns), dtype=np.float32)
    for freq, amp in [(4, 0.50), (8, 0.25), (16, 0.14), (32, 0.08)]:
        low = rng_n.uniform(-1.0, 1.0, (freq, freq)).astype(np.float32)
        up = cv2.resize(np.pad(low, 2, mode='wrap'), (ns + int(4 * ns / freq), ns + int(4 * ns / freq)), interpolation=cv2.INTER_CUBIC)
        off = int(2 * ns / freq)
        fbm += up[off:off+ns, off:off+ns] * amp
    _G['fbm'] = fbm

    T = {}
    T['wf_optimum']   = make_text_mask("OPTIMUM", F_BLACK, 285, stroke_only=True, stroke_w=4, pad=24, tracking=18)
    T['go']           = make_text_mask("GO!", F_BLACK, 300, pad=28, tracking=28)
    T['now']          = make_text_mask("now", F_BLACK, 310, pad=28)
    T['ch01']         = make_text_mask("01 — BEYOND", F_MONO, 44, pad=14, tracking=4)
    T['they_cant']    = make_text_mask("BEYOND", F_BLACK, 200, pad=24)
    T['every']        = make_text_mask("EVERY", F_BLACK, 188, pad=24)
    T['limit_it']     = make_text_mask("zero limits", F_ITALIC, 84, pad=20)
    T['limits']       = make_text_mask("LIMITS.", F_BLACK, 212, pad=24)

    T['speed']        = make_text_mask("SPEED", F_IMPACT, 245, pad=24)
    T['no_fear']      = make_text_mask("UNSTOPPABLE", F_IMPACT, 185, pad=24)
    T['ch02']         = make_text_mask("02 — POWER", F_MONO, 48, pad=14, tracking=4)
    T['power_dot']    = make_text_mask("POWER.", F_BLACK, 250, pad=26, tracking=26)

    T['next_bang']    = make_text_mask("next!", F_ITALIC, 185, pad=24)
    T['gen']          = make_text_mask("GEN", F_BLACK, 290, pad=24)
    T['ch03']         = make_text_mask("03 — NEXT-GEN", F_MONO, 46, pad=14, tracking=4)
    T['built']        = make_text_mask("BUILT", F_BLACK, 205, pad=24)
    T['different']    = make_text_mask("DIFFERENT", F_BLACK, 180, pad=24)

    T['always']       = make_text_mask("always", F_SANS_B, 115, pad=20)
    T['unreal']       = make_text_mask("unreal", F_BLACK, 300, pad=28)

    T['zero']         = make_text_mask("POWER", F_BLACK, 225, pad=24)
    T['in_the']       = make_text_mask("with no", F_ITALIC, 80, pad=16)
    T['limits_big']   = make_text_mask("LIMITS", F_BLACK, 245, pad=24)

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

    # Subtle ambient stage dust motes (NOT dense Matrix lines!)
    rng = np.random.default_rng(3108)
    _G['motes'] = {
        'x': rng.uniform(0, W, 64).astype(np.float32),
        'y': rng.uniform(0, H, 64).astype(np.float32),
        'vx': rng.uniform(-24, 24, 64).astype(np.float32),
        'vy': rng.uniform(-42, -12, 64).astype(np.float32),
        'r': rng.choice([1, 2, 2, 3], 64),
        'col': rng.integers(0, 4, 64),
    }
    _G['grain'] = [rng.normal(0.0, 0.0038, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(16)]


def sample_env_with_parallax(env_base, zoom=1.04, pan_x=0.0, pan_y=0.0):
    """Smooth 3D camera zoom & pan on our pre-baked futuristic architectural arena / cyber skyline."""
    M = np.array([
        [zoom, 0.0, W * 0.5 * (1.0 - zoom) + pan_x],
        [0.0, zoom, H * 0.5 * (1.0 - zoom) + pan_y]
    ], dtype=np.float32)
    return cv2.warpAffine(env_base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def add_subtle_stage_mist(glow_buf, t, col_a=C_CYAN, col_b=C_VIOLET, intensity=0.11):
    """Subtle atmospheric stage mist hugging the lower half of the futuristic arena."""
    qh, qw = H // 4, W // 4
    gy_q, gx_q = np.mgrid[0:qh, 0:qw].astype(np.float32) * 4.0
    fbm = _G['fbm']; ns = fbm.shape[0]
    u1 = ((gx_q / 650.0 - t * 0.08) * ns).astype(np.int32) % ns
    v1 = ((gy_q / 650.0 - t * 0.04) * ns).astype(np.int32) % ns
    cloud = np.power(np.clip(fbm[v1, u1] * 0.75 + 0.40, 0.0, 1.0), 1.9)
    env_y = np.clip((gy_q - 440.0) / 640.0, 0.0, 1.0) * np.clip((H - gy_q + 60.0) / 360.0, 0.25, 1.0)
    col = col_a[None, None, :] * 0.6 + col_b[None, None, :] * 0.4
    glow_buf += cv2.resize((cloud * env_y)[:, :, None] * col * intensity, (W, H), interpolation=cv2.INTER_LINEAR)


def draw_ambient_dust(glow_buf, t, intensity=0.75):
    mt = _G['motes']
    pal = [C_CYAN, C_LIME, C_WHITE, C_VIOLET]
    for i in range(len(mt['x'])):
        px = int((mt['x'][i] + t * mt['vx'][i]) % W)
        py = int((mt['y'][i] + t * mt['vy'][i]) % H)
        tw = 0.55 + 0.45 * math.sin(t * 4.5 + i * 1.7)
        c = pal[int(mt['col'][i])] * (intensity * tw)
        cv2.circle(glow_buf, (px, py), int(mt['r'][i]), (float(c[0]), float(c[1]), float(c[2])), -1, cv2.LINE_AA)


# ==============================================================================
# 3D PINHOLE PROJECTION + CLEAN, FLEXIBLE 60FPS LIVING CHARACTER RENDERER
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


def render_clean_living_character(hdr, glow_buf, char_pack, t, tx, ty, tz,
                                  rx=0.0, ry=0.0, rz=0.0, scale=1.0, alpha=1.0,
                                  mode='swagger', flip_x=False,
                                  rim_col=C_CYAN, rim_dir=(1.0, -0.30), rim_str=0.34,
                                  squash_y=0.0, lean_x=0.0,
                                  mirror_floor_y=None, mirror_alpha=0.32, contact_shadow=True):
    """
    ULTRA-CLEAN, FLEXIBLE 60FPS LIVING 3D OPTIMUM CHARACTER!
    - ZERO cluttered ribbons, ZERO lightning scribbles on body, ZERO muddy ghosts!
    - Smooth 60fps anatomical flex (beat head nod/tilt, breathing chest, squash-stretch, agile limbs, follow-through)
    - Soft photorealistic studio rim light (`rim_str ~ 0.32-0.42`) integrating him naturally into the futuristic stage!
    """
    if alpha <= 0.003:
        return
    rgba_base = char_pack['rgba']
    H_p, W_p = rgba_base.shape[:2]
    u, v = char_pack['u'], char_pack['v']
    bh, bw = float(char_pack['body_h']), float(char_pack['body_w'])

    # Soft, tasteful studio directional rim-light (NEVER blows out or clutters his 8K Pixar render!)
    rl_d = np.array(rim_dir, dtype=np.float32)
    rl_d /= (float(np.linalg.norm(rl_d)) + 1e-5)
    dot1 = np.clip(char_pack['nx'] * rl_d[0] + char_pack['ny'] * rl_d[1], 0.0, 1.0)
    lit_rgba = rgba_base.copy()
    lit_rgba[:, :, :3] += (char_pack['rim_band'] * (dot1 ** 1.35) * rim_str)[:, :, None] * rim_col[None, None, :]

    # Continuous 60fps Smooth Biomechanical Deformation Field
    beat_w = math.sin(2.0 * math.pi * t / BEAT)
    beat_kick = math.exp(-((t % BEAT) * 10.5))
    w_head  = np.clip((0.46 - v) / 0.24, 0.0, 1.0) ** 1.6
    w_upper = np.clip((0.88 - v) / 0.72, 0.0, 1.0) ** 1.3
    w_arms  = np.clip((np.abs(u - 0.5) - 0.15) / 0.30, 0.0, 1.0) * np.exp(-((v - 0.56) / 0.24) ** 2)
    w_legs  = np.clip((v - 0.58) / 0.32, 0.0, 1.0) ** 1.5
    w_chest = np.exp(-((v - 0.52) / 0.20) ** 2)

    dx_off = np.zeros((H_p, W_p), dtype=np.float32)
    dy_off = np.zeros((H_p, W_p), dtype=np.float32)

    if mode == 'swagger':
        nod_y = (9.0 * beat_kick + 4.0 * beat_w) * (bh / 600.0)
        head_ang = math.radians(4.8 * math.sin(2.0 * math.pi * t / (BEAT * 2.0)) + 2.2 * beat_kick)
        hx_rel, hy_rel = (u - 0.5) * bw, (v - 0.45) * bh
        dx_off += w_head * (hx_rel * (math.cos(head_ang) - 1.0) - hy_rel * math.sin(head_ang))
        dy_off += w_head * (hx_rel * math.sin(head_ang) + hy_rel * (math.cos(head_ang) - 1.0) + nod_y)
        dx_off += w_upper * (13.0 * math.sin(math.pi * t / BEAT) + lean_x)
        dy_off += w_chest * (6.0 * math.sin(2.0 * math.pi * t / BEAT - 0.4))
        dy_off += w_arms * (12.0 * math.sin(2.0 * math.pi * t / BEAT - 0.85))
    elif mode == 'sprint':
        pump = math.sin(t * 15.0)
        dx_off += w_upper * (20.0 * math.sin(t * 9.0) + lean_x)
        dy_off += w_head * (10.0 * math.cos(t * 13.0))
        dx_off += w_arms * (20.0 * math.sin(t * 14.0 - 0.6))
        dy_off += w_arms * (-16.0 * math.cos(t * 14.0 - 0.6))
        dx_off += w_legs * (-16.0 * pump)
        dy_off += w_legs * (12.0 * math.cos(t * 15.0))
    elif mode == 'airkick':
        dx_off += w_head * (9.0 * math.sin(t * 11.0)) + w_upper * lean_x
        dy_off += w_head * (8.0 * math.cos(t * 11.0))
        r_leg = np.clip((u - 0.42) / 0.45, 0.0, 1.0) * np.exp(-((v - 0.54) / 0.28) ** 2)
        dx_off += r_leg * (22.0 * math.sin(t * 12.5) + 10.0 * beat_kick)
        dy_off += r_leg * (-18.0 * math.sin(t * 12.5))
        dx_off += w_arms * (-16.0 * math.cos(t * 11.5 - 0.5))
        dy_off += w_arms * (14.0 * math.sin(t * 11.5 - 0.5))
    elif mode == 'slash':
        dx_off += w_upper * (16.0 * math.sin(t * 14.0) + lean_x)
        dy_off += w_head * (8.0 * beat_kick)
        dx_off += w_arms * (22.0 * math.sin(t * 16.5 - 0.45))
        dy_off += w_arms * (-18.0 * math.cos(t * 16.5 - 0.45))
        dx_off += w_legs * (-12.0 * math.sin(t * 13.0 - 0.8))
    elif mode == 'crouch':
        comp = 14.0 * beat_kick + 5.0 * math.sin(4.0 * math.pi * t / BEAT)
        dy_off += w_upper * comp + w_head * (7.0 * beat_kick)
        dx_off += w_upper * (9.0 * math.sin(t * 7.5) + lean_x)

    sy = 1.0 + float(squash_y) + 0.020 * beat_kick
    sx = 1.0 / math.sqrt(max(0.68, sy))
    cx_p, cy_p = char_pack['pad'] + bw * 0.5, char_pack['pad'] + bh * 0.86
    map_x = cx_p + (char_pack['xx'] - cx_p) / sx - dx_off
    map_y = cy_p + (char_pack['yy'] - cy_p) / sy - dy_off

    deformed = cv2.remap(lit_rgba, map_x.astype(np.float32), map_y.astype(np.float32),
                         interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    if flip_x:
        deformed = deformed[:, ::-1, :].copy()

    # Realistic Glossy Stage Floor Reflection + Grounded Contact Shadow
    if mirror_floor_y is not None and mirror_alpha > 0.01:
        refl = deformed[::-1, :, :].copy()
        refl[:, :, :3] *= np.array([0.74, 0.90, 1.06], dtype=np.float32)[None, None, :]
        q_r = _project_quad_3d(W_p, H_p, tx, 2.0 * mirror_floor_y - ty - 18.0, tz + 15.0, -rx, ry, -rz, scale=scale)
        pack_r = _warp_rgba_to_quad(refl, q_r)
        if pack_r is not None:
            x0, y0, x1, y1, w_r = pack_r
            w_r = cv2.GaussianBlur(w_r, (0, 0), 6.5)
            w_r[:, :, 3:4] *= np.linspace(mirror_alpha, 0.01, y1 - y0, dtype=np.float32)[:, None, None]
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=None, glow_mul=0.0)

    if contact_shadow and mirror_floor_y is not None:
        sc_p = FOCAL / max(100.0, tz)
        sh_x = int(W * 0.5 + tx * sc_p)
        sh_y = int(H * 0.5 + (mirror_floor_y - 12.0) * sc_p)
        rx_sh = max(22, int(bw * scale * sc_p * 0.38))
        ry_sh = max(8, int(rx_sh * 0.22))
        y0s, y1s = max(0, sh_y - ry_sh * 2), min(H, sh_y + ry_sh * 2)
        x0s, x1s = max(0, sh_x - rx_sh * 2), min(W, sh_x + rx_sh * 2)
        if x1s > x0s and y1s > y0s:
            dx_s = (_G['gx'][y0s:y1s, x0s:x1s] - sh_x) / float(rx_sh)
            dy_s = (_G['gy'][y0s:y1s, x0s:x1s] - sh_y) / float(ry_sh)
            hdr[y0s:y1s, x0s:x1s] *= (1.0 - np.exp(-(dx_s * dx_s + dy_s * dy_s) * 1.4)[:, :, None] * (0.72 * alpha))

    # Crisp Foreground Character Blit (glow_mul = 0.0 -> ZERO neon fog/bloom wash over his face or jacket!)
    q_main = _project_quad_3d(W_p, H_p, tx, ty, tz, rx, ry, rz, scale=scale)
    _alpha_blit_roi(hdr, _warp_rgba_to_quad(deformed, q_main), alpha_mul=alpha, glow_buf=None, glow_mul=0.0)


# ==============================================================================
# 3D EXTRUDED TYPOGRAPHY, 3D LOGO, TEXT RINGS, LASERS & CLEAN FINISHING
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
                          mirror_floor_y=None, mirror_alpha=0.34):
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
            w_r = cv2.GaussianBlur(w_r, (0, 0), 4.8)
            w_r[:, :, 3:4] *= np.linspace(mirror_alpha, 0.02, y1 - y0, dtype=np.float32)[:, None, None]
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str * 0.40)

    if extrude_depth > 1.0 and n_slices >= 2:
        R = _rot_matrix(rx, ry, rz); z_axis = R[:, 2]
        side_base = make_metallic_face_rgba(mask, side_col, side_mode=True)
        for s_i in range(n_slices, 0, -1):
            frac = s_i / float(n_slices)
            d_z = extrude_depth * frac
            sl = side_base.copy(); sl[:, :, :3] *= (0.32 + 0.58 * (1.0 - frac))
            q_s = _project_quad_3d(mw, mh, tx + z_axis[0]*d_z, ty + z_axis[1]*d_z, tz + z_axis[2]*d_z, rx, ry, rz, scale=scale)
            _alpha_blit_roi(hdr, _warp_rgba_to_quad(sl, q_s), alpha_mul=alpha * 0.96, glow_buf=glow_buf if s_i == 1 else None, glow_mul=glow_str * 0.20)

    face_rgba = make_metallic_face_rgba(mask, face_col, side_mode=False, rim_col=rim_col)
    _alpha_blit_roi(hdr, _warp_rgba_to_quad(face_rgba, _project_quad_3d(mw, mh, tx, ty, tz, rx, ry, rz, scale=scale)),
                    alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str)


def draw_3d_extruded_logo(hdr, glow_buf, sprite_rgba, tx, ty, tz, rx=0.0, ry=0.0, rz=0.0,
                          scale=1.0, extrude_depth=72.0, n_slices=12, alpha=1.0, glow_str=0.18,
                          side_tint=None, mirror_floor_y=None, mirror_alpha=0.32, sheen_u=None):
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
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=0.15)
    R = _rot_matrix(rx, ry, rz); z_axis = R[:, 2]
    for s_i in range(n_slices, 0, -1):
        frac = s_i / float(n_slices); d_z = extrude_depth * (frac - 0.5)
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
                 scale=1.0, col_rgb=C_LIME, alpha=1.0, glow_str=0.80, mirror_floor_y=None, mirror_alpha=0.28):
    mh, mw = ring_mask.shape
    rgba = np.concatenate([np.broadcast_to(col_rgb, (mh, mw, 3)).astype(np.float32), ring_mask[:, :, None]], axis=2)
    if mirror_floor_y is not None and mirror_alpha > 0.01:
        q_r = _project_quad_3d(mw, mh, tx, 2.0 * mirror_floor_y - ty, tz, -rx, ry, -rz, scale=scale)
        pack_r = _warp_rgba_to_quad(rgba[::-1, :, :], q_r)
        if pack_r is not None:
            x0, y0, x1, y1, w_r = pack_r
            w_r = cv2.GaussianBlur(w_r, (0, 0), 5.0)
            w_r[:, :, 3:4] *= np.linspace(mirror_alpha, 0.01, y1 - y0, dtype=np.float32)[:, None, None]
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str * 0.42)
    _alpha_blit_roi(hdr, _warp_rgba_to_quad(rgba, _project_quad_3d(mw, mh, tx, ty, tz, rx, ry, rz, scale=scale)),
                    alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str)


def draw_neon_laser(glow_buf, p0, p1, col_rgb, thick=5.5, intensity=1.55):
    p0i, p1i = (int(round(p0[0])), int(round(p0[1]))), (int(round(p1[0])), int(round(p1[1])))
    c_out = col_rgb * (intensity * 0.82)
    c_in  = (C_WHITE * 0.88 + col_rgb * 0.35) * (intensity * 1.20)
    cv2.line(glow_buf, p0i, p1i, (float(c_out[0]), float(c_out[1]), float(c_out[2])), max(3, int(thick * 2.1)), cv2.LINE_AA)
    cv2.line(glow_buf, p0i, p1i, (float(c_in[0]),  float(c_in[1]),  float(c_in[2])),  max(1, int(thick * 0.55)), cv2.LINE_AA)


def add_hdr_anamorphic_flare(glow, hx, hy, radius, col_rgb, intensity=1.15, angle_deg=0.0, cross_str=0.20):
    pad = int(radius * 5.0)
    x0 = max(0, int(hx - pad)); x1 = min(W, int(hx + pad))
    y0 = max(0, int(hy - pad)); y1 = min(H, int(hy + pad))
    if x1 <= x0 or y1 <= y0:
        return
    xx = _G['gx'][y0:y1, x0:x1] - float(hx)
    yy = _G['gy'][y0:y1, x0:x1] - float(hy)
    ang = math.radians(angle_deg); ca, sa = math.cos(ang), math.sin(ang)
    lx = xx * ca + yy * sa; ly = -xx * sa + yy * ca
    r = np.sqrt(lx * lx + ly * ly) + 1e-4
    win = np.clip(1.0 - (r / max(1.0, float(pad * 0.92))) ** 2, 0.0, 1.0) ** 2.2
    core = np.exp(-((r / (radius * 0.24)) ** 1.7)) * 1.75
    halo = np.exp(-((r / (radius * 0.95)) ** 1.4)) * 0.45
    streak = np.exp(-np.abs(ly) / max(1.6, radius * 0.055)) * np.exp(-((lx / (radius * 3.1)) ** 2)) * 0.98
    cross  = np.exp(-np.abs(lx) / max(1.5, radius * 0.05)) * np.exp(-((ly / (radius * 1.15)) ** 2)) * cross_str
    field = (halo + streak + cross)[:, :, None] * col_rgb[None, None, :] + core[:, :, None] * C_WHITE[None, None, :]
    glow[y0:y1, x0:x1] += field * (intensity * win[:, :, None])


def apply_radial_zoom_blur(hdr, strength=0.0, cx=W * 0.5, cy=H * 0.5):
    if strength <= 0.008:
        return hdr
    half = cv2.resize(hdr, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    hh, hw = half.shape[:2]; hcx, hcy = cx * 0.5, cy * 0.5
    acc = half.copy(); w_sum = 1.0
    for k in range(1, 7):
        sc = 1.0 + strength * (k / 6.0) * 0.22
        M = np.array([[sc, 0.0, hcx * (1.0 - sc)], [0.0, sc, hcy * (1.0 - sc)]], dtype=np.float32)
        acc += cv2.warpAffine(half, M, (hw, hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0)) * (0.82 ** k)
        w_sum += (0.82 ** k)
    blurred = cv2.resize(acc / w_sum, (W, H), interpolation=cv2.INTER_LINEAR)
    mix = clamp01(strength * 1.12)
    return hdr * (1.0 - 0.48 * mix) + blurred * (0.68 * mix)


def apply_hdr_bloom(hdr, glow_buf, strength=1.0):
    g_h = cv2.resize(glow_buf, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    g_q = cv2.resize(g_h, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b1 = cv2.GaussianBlur(glow_buf, (0, 0), 4.0)
    b2 = cv2.resize(cv2.GaussianBlur(g_h, (0, 0), 10.0), (W, H), interpolation=cv2.INTER_LINEAR)
    b3 = cv2.resize(cv2.GaussianBlur(g_q, (0, 0), 17.0), (W, H), interpolation=cv2.INTER_LINEAR)
    return hdr + (glow_buf * 0.88 + b1 * 0.48 + b2 * 0.30 + b3 * 0.20) * strength


def finish_frame(hdr, fi, rgb_split_px=0, shake_dx=0.0, shake_dy=0.0, vig_str=0.20):
    if vig_str > 0.001:
        dx = (_G['gx'] - W * 0.5) / (W * 0.62)
        dy = (_G['gy'] - H * 0.5) / (H * 0.62)
        hdr = hdr * np.clip(1.0 - vig_str * (dx * dx + dy * dy), 0.58, 1.0)[:, :, None]
    x = np.maximum(hdr, 0.0)
    mapped = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)
    srgb = np.power(np.clip(mapped, 0.0, 1.0), 1.0 / 2.2)
    gr = cv2.resize(_G['grain'][fi % len(_G['grain'])], (W, H), interpolation=cv2.INTER_NEAREST)[:, :, None]
    rgb = np.round(np.clip(srgb + gr, 0.0, 1.0) * 255.0).astype(np.uint8)
    if abs(int(rgb_split_px)) >= 1:
        dx = int(rgb_split_px); out = rgb.copy()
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


def cam_shake(dt, amp=13.0, decay=19.0, seed=1):
    if dt < 0 or dt > 0.32:
        return 0.0, 0.0
    mag = amp * math.exp(-decay * dt)
    return math.sin(dt * 88.0 + seed * 2.7) * mag, math.cos(dt * 104.0 + seed * 4.1) * mag * 0.68


# ==============================================================================
# 9-SCENE V3 FUTURISTIC STAGE + BALANCED HERO PLACEMENT + CLEAN UNCLUTTERED CHARACTER
# ==============================================================================
def render_frame(fi):
    _init_assets()
    t = fi / FPS
    T = _G['T']
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)

    beat_p = math.exp(-((t % BEAT) * 10.5))
    zoom_blur = 0.0
    rgb_split = 0
    sdx, sdy = 0.0, 0.0

    # ==========================================================================
    # SCENE 1 (0.000 - 0.650s): FUTURISTIC CYBER-ARENA — DEAD-CENTER 3D ∞ LOGO + DUAL RINGS!
    # ==========================================================================
    if t < 0.650:
        u = clamp01(t / 0.650)
        hdr = sample_env_with_parallax(_G['env_arena'], zoom=1.02 + 0.07 * u)
        add_subtle_stage_mist(bg_glow, t, C_CYAN, C_VIOLET, intensity=0.11)
        draw_ambient_dust(bg_glow, t, intensity=0.65)
        tz_cam = 1480.0 - 220.0 * ease_out_cubic(u) - 180.0 * ease_in_cubic(clamp01((t - 0.48) / 0.17))

        # Dead-center symmetry: Wireframe OPTIMUM + Dual Counter-Rotating 3D Rings + 3D Extruded Chrome ∞ Logo!
        draw_3d_extruded_mask(hdr, bg_glow, T['wf_optimum'], 0.0, -35.0, tz_cam + 320.0,
                              ry=-8.0 + 16.0 * u, scale=1.22, face_col=C_CYAN * 0.45 + C_WHITE * 0.28,
                              extrude_depth=0.0, n_slices=1, alpha=0.42, glow_str=0.32)
        draw_3d_ring(hdr, bg_glow, _G['ring_dash'], 0.0, -35.0, tz_cam + 65.0,
                     rx=8.0, ry=-12.0 + 24.0 * u, rz=t * 98.0, scale=0.95,
                     col_rgb=C_CHROME, alpha=0.90, glow_str=0.52, mirror_floor_y=360.0, mirror_alpha=0.28)
        draw_3d_ring(hdr, bg_glow, _G['ring_optimum'], 0.0, -35.0, tz_cam + 20.0,
                     rx=8.0, ry=-12.0 + 24.0 * u, rz=-t * 138.0, scale=0.91,
                     col_rgb=C_LIME, alpha=0.98, glow_str=0.88, mirror_floor_y=360.0, mirror_alpha=0.34)
        sc_logo = 0.72 * ease_out_back(clamp01(t / 0.26), s=1.2) * (1.0 + 0.05 * beat_p)
        draw_3d_extruded_logo(hdr, bg_glow, _G['logo'], 0.0, -35.0, tz_cam - 45.0,
                              rx=4.0, ry=-26.0 + 50.0 * ease_in_out_cubic(u), rz=math.sin(t * 5.0) * 2.5,
                              scale=sc_logo, extrude_depth=78.0, n_slices=12,
                              side_tint=C_CYAN * 0.55 + C_CHROME * 0.45, glow_str=0.20,
                              mirror_floor_y=360.0, mirror_alpha=0.34, sheen_u=u * 1.4 - 0.1)
        add_hdr_anamorphic_flare(bg_glow, W * 0.5, H * 0.47, 90.0, C_CYAN * 0.6 + C_LIME * 0.5, intensity=0.78 * (1.0 - 0.3 * u))
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.85)
        if t > 0.50:
            zoom_blur = ease_in_cubic((t - 0.50) / 0.15) * 0.78
            rgb_split = int(10 * zoom_blur)

    # ==========================================================================
    # SCENE 2 (0.650 - 1.550s): NEO-CYBER METROPOLIS SKYLINE — CENTER "GO!" SPRINT + LEFT-TO-RIGHT "now" VAULT!
    # ==========================================================================
    elif t < 1.550:
        tl = t - 0.650
        hdr = sample_env_with_parallax(_G['env_skyline'], zoom=1.04 + 0.08 * (tl / 0.90), pan_x=-35.0 * tl)
        add_subtle_stage_mist(bg_glow, t, C_LIME if tl >= 0.40 else C_CYAN, C_VIOLET, intensity=0.12)
        draw_ambient_dust(bg_glow, t, intensity=0.70)

        if tl < 0.400:
            # 0.65-1.05s: HERO DEAD-CENTER (`tx=0`) Sprinting Forward Out of Giant Centered "GO!"
            u = clamp01(tl / 0.400)
            tz = 1260.0 + 140.0 * (1.0 - ease_out_expo(u * 2.2))
            draw_3d_extruded_mask(hdr, bg_glow, T['go'], 0.0, -165.0, tz + 105.0,
                                  rx=4.0, ry=-12.0 + 24.0 * u, scale=1.42,
                                  face_col=C_VIOLET * 0.45 + C_CYAN * 0.85, side_col=C_VIOLET * 0.85, rim_col=C_WHITE,
                                  extrude_depth=110.0, n_slices=14, glow_str=0.82, mirror_floor_y=360.0, mirror_alpha=0.32)
            add_hdr_anamorphic_flare(bg_glow, W * 0.5, H * 0.40, 125.0 * math.exp(-tl * 4.2), C_CYAN * 0.7 + C_VIOLET * 0.5, intensity=1.35)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)

            # CLEAN LIVING HERO DEAD-CENTER (`pose_launch`) running boldly straight toward camera!
            lp = ease_out_expo(u)
            render_clean_living_character(hdr, fg_glow, _G['C_launch'], t,
                                          tx=0.0, ty=115.0 - 20.0 * lp, tz=1640.0 - 400.0 * lp,
                                          rx=-4.0, ry=-12.0 + 20.0 * u, rz=-3.0 + 6.0 * u, scale=1.00,
                                          mode='sprint', rim_col=C_CYAN, rim_dir=(0.0, -1.0), rim_str=0.36,
                                          squash_y=0.05 * math.sin(u * math.pi), lean_x=-10.0,
                                          mirror_floor_y=365.0, mirror_alpha=0.34, contact_shadow=True)
            sdx, sdy = cam_shake(tl, amp=15.0, decay=20.0, seed=2)
            rgb_split = int(7 * math.exp(-tl * 9.5))
        else:
            # 1.05-1.55s: HERO ON LEFT-CENTER (`tx=-360`, facing right!) Vaulting Cleanly Left-to-Right Toward Cyber-Lime "now"!
            dt = tl - 0.400
            u = clamp01(dt / 0.500)
            draw_neon_laser(bg_glow, (0, 735), (W, 735), C_LIME, thick=5.5, intensity=1.65)
            bounce_y = -180.0 * (1.0 - ease_out_back(clamp01(dt / 0.16), s=1.4))
            tz = 1180.0 - 380.0 * ease_in_cubic(clamp01((dt - 0.32) / 0.18))
            draw_3d_extruded_mask(hdr, bg_glow, T['now'], 245.0, 20.0 + bounce_y, tz,
                                  rx=4.0, ry=-14.0 + 20.0 * u, rz=-2.0,
                                  scale=1.18, face_col=C_LIME, side_col=C_LIME * 0.42 + C_CYAN * 0.18,
                                  rim_col=C_WHITE, extrude_depth=110.0, n_slices=14, glow_str=0.85,
                                  mirror_floor_y=235.0, mirror_alpha=0.40)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)

            # CLEAN HERO ON LEFT-CENTER (`pose_launch`) leaning right toward "now" with natural upward vault!
            vault_y = -62.0 * math.sin(u * math.pi)
            render_clean_living_character(hdr, fg_glow, _G['C_launch'], t,
                                          tx=-430.0 + 95.0 * u, ty=72.0 + vault_y, tz=1310.0 - 260.0 * ease_in_cubic(clamp01((dt - 0.30) / 0.20)),
                                          rx=4.0, ry=16.0 - 20.0 * u, rz=-5.0 + 10.0 * u, scale=1.05,
                                          mode='sprint', flip_x=False,
                                          rim_col=C_LIME, rim_dir=(1.0, 0.25), rim_str=0.38,
                                          squash_y=0.06 * math.sin(u * math.pi), lean_x=16.0,
                                          mirror_floor_y=360.0, mirror_alpha=0.34, contact_shadow=True)
            if dt > 0.28:
                zb = ease_in_cubic((dt - 0.28) / 0.22)
                zoom_blur = zb * 0.95
                rgb_split = int(12 * zb)
            sdx, sdy = cam_shake(dt, amp=16.0, decay=20.0, seed=3)

    # ==========================================================================
    # SCENE 3 (1.550 - 2.850s): FUTURISTIC CYBER-ARENA — LEFT-HERO (`pose_draw`) + RIGHT STACK "01 — BEYOND"!
    # ==========================================================================
    elif t < 2.850:
        tl = t - 1.550
        u = clamp01(tl / 1.300)
        hdr = sample_env_with_parallax(_G['env_arena'], zoom=1.03 + 0.06 * u, pan_x=35.0 * (u - 0.5))
        add_subtle_stage_mist(bg_glow, t, C_CYAN, C_VIOLET, intensity=0.12)
        draw_ambient_dust(bg_glow, t, intensity=0.65)

        cam_ry = 14.0 - 24.0 * ease_in_out_cubic(u)
        cam_rx = 5.0 - 3.0 * u
        cam_rz = 2.0 - 3.5 * u
        tz_base = 1380.0 - 160.0 * ease_out_cubic(clamp01(tl / 0.35)) - 240.0 * ease_in_cubic(clamp01((tl - 1.05) / 0.25))

        p1 = ease_out_back(clamp01(tl / 0.18), s=1.2)
        p2 = ease_out_back(clamp01((tl - 0.14) / 0.18), s=1.2)
        p3 = ease_out_back(clamp01((tl - 0.30) / 0.18), s=1.25)
        p4 = ease_out_back(clamp01((tl - 0.46) / 0.20), s=1.35)

        # RIGHT-CENTER EDITORIAL 3D TYPOGRAPHY STACK (Zero Overlap — Magazine-Clean 4-Tier Alignment!)
        draw_3d_extruded_mask(hdr, bg_glow, T['ch01'], 285.0, -355.0, tz_base + 50.0,
                              rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=1.00, face_col=C_LIME, extrude_depth=14.0, n_slices=4, glow_str=0.55)
        draw_3d_extruded_mask(hdr, bg_glow, T['they_cant'], 270.0, -225.0, tz_base + 45.0 + (1.0 - p1) * 380.0,
                              rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=0.95 * p1,
                              face_col=C_WHITE, side_col=C_CYAN * 0.38 + C_CHROME * 0.30, rim_col=C_ICE,
                              extrude_depth=86.0, n_slices=12, alpha=clamp01(tl / 0.08), glow_str=0.46)
        if tl >= 0.12:
            draw_3d_extruded_mask(hdr, bg_glow, T['every'], 255.0, -58.0, tz_base + 20.0 + (1.0 - p2) * 350.0,
                                  rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=0.90 * p2,
                                  face_col=C_CHROME, side_col=C_VIOLET * 0.38 + C_CYAN * 0.25, rim_col=C_WHITE,
                                  extrude_depth=84.0, n_slices=12, alpha=clamp01((tl - 0.12) / 0.08), glow_str=0.44)
        if tl >= 0.28:
            draw_3d_extruded_mask(hdr, bg_glow, T['limits'], 278.0, 122.0, tz_base - 35.0 + (1.0 - p4) * 320.0,
                                  rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=0.98 * p3,
                                  face_col=C_CYAN, side_col=C_VIOLET * 0.55 + C_CYAN * 0.35, rim_col=C_WHITE,
                                  extrude_depth=92.0, n_slices=12, alpha=clamp01((tl - 0.28) / 0.08), glow_str=0.84,
                                  mirror_floor_y=365.0, mirror_alpha=0.38)
            sdx, sdy = cam_shake(tl - 0.28, amp=13.0, decay=18.0, seed=4)
        if tl >= 0.44:
            draw_3d_extruded_mask(hdr, bg_glow, T['limit_it'], 285.0, 272.0, tz_base - 15.0,
                                  rx=cam_rx, ry=cam_ry, rz=cam_rz - 1.5, scale=0.92 * p4,
                                  face_col=C_LIME, side_col=C_LIME * 0.40, rim_col=C_WHITE,
                                  extrude_depth=42.0, n_slices=8, alpha=clamp01((tl - 0.44) / 0.08), glow_str=0.80)
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.84)

        # CLEAN LIVING HERO ON LEFT-CENTER (`pose_draw`) grounded firmly on the polished Cyber-Arena floor!
        h_ent = ease_out_back(clamp01(tl / 0.24), s=1.08)
        render_clean_living_character(hdr, fg_glow, _G['C_draw'], t,
                                      tx=-455.0 - 85.0 * (1.0 - h_ent) + 25.0 * u, ty=74.0, tz=tz_base - 45.0,
                                      rx=cam_rx * 0.5, ry=cam_ry * 0.5 + 10.0, rz=cam_rz * 0.4, scale=1.06,
                                      alpha=clamp01(tl / 0.08), mode='crouch',
                                      rim_col=C_CYAN, rim_dir=(1.0, 0.10), rim_str=0.38,
                                      mirror_floor_y=365.0, mirror_alpha=0.36, contact_shadow=True)
        # Subtle clean glint ONLY on his sword hilt seam (ZERO clutter on body!)
        if tl >= 0.44 and tl < 0.72:
            add_hdr_anamorphic_flare(fg_glow, 470, 628, 52.0 * math.exp(-(tl - 0.44) * 6.5), C_CYAN * 0.65 + C_LIME * 0.55, intensity=1.15)
        if tl > 1.08:
            zb = ease_in_cubic((tl - 1.08) / 0.22)
            zoom_blur = zb * 0.90
            rgb_split = int(10 * zb)

    # ==========================================================================
    # SCENE 4 (2.850 - 4.450s): 3D METALLIC OCTAGONAL LIGHT-GATE TUNNEL + CENTER/LEFT ZERO-G KICK (`pose_airkick`)!
    # ==========================================================================
    elif t < 4.450:
        tl = t - 2.850
        hdr = np.zeros((H, W, 3), dtype=np.float32)
        draw_env_architectural_tunnel(hdr, bg_glow, t, speed=4.2 if tl < 1.0 else 2.6, col_a=C_CYAN, col_b=C_VIOLET)
        add_subtle_stage_mist(bg_glow, t, C_VIOLET, C_CYAN, intensity=0.14)

        if tl < 1.000:
            # 2.85-3.85s: HERO DEAD-CENTER (`pose_airkick`) soaring crisply BETWEEN "SPEED" above and "UNSTOPPABLE" below!
            u = clamp01(tl / 1.000)
            if tl < 0.62:
                w1 = clamp01(tl / 0.62)
                draw_3d_extruded_mask(hdr, bg_glow, T['speed'], 0.0, -290.0, max(640.0, 1980.0 - 1020.0 * ease_in_cubic(w1)),
                                      rx=-6.0 + 14.0 * w1, ry=18.0 - 36.0 * w1, scale=1.22, face_col=C_WHITE,
                                      side_col=C_CYAN * 0.60, extrude_depth=84.0, n_slices=10, alpha=math.sin(w1 * math.pi) ** 0.45, glow_str=0.82)
            if tl >= 0.30:
                w2 = clamp01((tl - 0.30) / 0.70)
                draw_3d_extruded_mask(hdr, bg_glow, T['no_fear'], 0.0, 295.0, max(640.0, 2020.0 - 1040.0 * ease_in_cubic(w2)),
                                      rx=8.0 - 16.0 * w2, ry=-18.0 + 36.0 * w2, scale=1.14, face_col=C_LIME,
                                      side_col=C_CYAN * 0.55, extrude_depth=80.0, n_slices=10, alpha=math.sin(w2 * math.pi) ** 0.45, glow_str=0.88)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)

            # CLEAN RAZOR-SHARP HERO DEAD-CENTER (`pose_airkick`) soaring dynamically through the steel light-gates!
            kx = -210.0 + 420.0 * ease_in_out_cubic(u)
            ky = 12.0 - 38.0 * math.sin(u * math.pi)
            kz = 1480.0 - 140.0 * math.sin(u * math.pi)
            render_clean_living_character(hdr, fg_glow, _G['C_airkick'], t,
                                          tx=kx, ty=ky, tz=kz,
                                          rx=-5.0 + 10.0 * u, ry=-18.0 + 36.0 * u, rz=-12.0 + 24.0 * u, scale=1.02,
                                          mode='airkick', rim_col=C_CYAN, rim_dir=(0.5, -0.8), rim_str=0.38,
                                          squash_y=0.04 * math.sin(u * 2 * math.pi), lean_x=18.0,
                                          mirror_floor_y=None, contact_shadow=False)
            zoom_blur = 0.07 * math.sin(u * math.pi)
            rgb_split = int(2 * math.sin(u * math.pi))
        else:
            # 3.85-4.45s: Diagonal Laser Cut + HERO ON LEFT-CENTER (`pose_airkick`) Kicking Into "02 — POWER / SPEED" on Right!
            dt = tl - 1.000
            u = clamp01(dt / 0.600)
            lx_top = 860.0 - 80.0 * u
            draw_neon_laser(bg_glow, (lx_top, -40), (lx_top + 175.0, H + 40), C_VIOLET * 0.55 + C_CYAN * 0.75, thick=5.5, intensity=1.75)
            tz_s = 1240.0 - 240.0 * ease_in_cubic(clamp01((dt - 0.38) / 0.22))
            p_in = ease_out_back(clamp01(dt / 0.20), s=1.25)
            draw_3d_extruded_mask(hdr, bg_glow, T['ch02'], 425.0, -215.0, tz_s,
                                  ry=-14.0 + 18.0 * u, rz=-4.0, scale=1.02, face_col=C_CYAN, extrude_depth=16.0, n_slices=4, glow_str=0.60)
            draw_3d_extruded_mask(hdr, bg_glow, T['speed'], 305.0, -15.0, tz_s - 35.0,
                                  rx=4.0, ry=-16.0 + 24.0 * u, rz=-3.0, scale=1.14 * p_in,
                                  face_col=C_WHITE, side_col=C_VIOLET * 0.65, rim_col=C_CYAN,
                                  extrude_depth=92.0, n_slices=12, glow_str=0.68, mirror_floor_y=295.0, mirror_alpha=0.32)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)

            render_clean_living_character(hdr, fg_glow, _G['C_airkick'], t,
                                          tx=-400.0 + 65.0 * u, ty=0.0 + 18.0 * u, tz=1220.0 - 120.0 * u,
                                          rx=3.0, ry=14.0 - 18.0 * u, rz=-8.0 + 14.0 * u, scale=1.06,
                                          mode='airkick', rim_col=C_CYAN, rim_dir=(1.0, 0.0), rim_str=0.38,
                                          mirror_floor_y=360.0, mirror_alpha=0.30, contact_shadow=False)
            sdx, sdy = cam_shake(dt, amp=14.0, decay=18.0, seed=5)
            if dt > 0.42:
                zoom_blur = ease_in_cubic((dt - 0.42) / 0.18) * 0.85

    # ==========================================================================
    # SCENE 5 (4.450 - 5.250s): FUTURISTIC CYBER-ARENA — DEAD-CENTER BOSS HERO (`pose_over_shoulder`) + "POWER." RING!
    # ==========================================================================
    elif t < 5.250:
        tl = t - 4.450
        u = clamp01(tl / 0.800)
        hdr = sample_env_with_parallax(_G['env_arena'], zoom=1.05 + 0.07 * u)
        add_subtle_stage_mist(bg_glow, t, C_CYAN, C_VIOLET, intensity=0.13)
        draw_ambient_dust(bg_glow, t, intensity=0.65)
        tz = 1340.0 - 140.0 * ease_out_cubic(clamp01(tl / 0.25)) - 200.0 * ease_in_cubic(clamp01((tl - 0.60) / 0.20))

        # Centered Spinning Kinetic Text Ring + Giant "POWER." Crowning Cleanly Behind Boss Hero!
        draw_3d_ring(hdr, bg_glow, _G['ring_power'], 0.0, -55.0, tz + 105.0,
                     rx=8.0, ry=12.0 - 24.0 * u, rz=tl * 155.0, scale=1.14,
                     col_rgb=C_LIME * 0.65 + C_WHITE * 0.45, alpha=0.95, glow_str=0.78,
                     mirror_floor_y=365.0, mirror_alpha=0.28)
        p_in = ease_out_back(clamp01(tl / 0.22), s=1.3)
        draw_3d_extruded_mask(hdr, bg_glow, T['power_dot'], 0.0, -170.0, tz + 45.0,
                              rx=4.0, ry=12.0 - 24.0 * u, scale=1.16 * p_in,
                              face_col=C_CYAN, side_col=C_VIOLET * 0.72, rim_col=C_WHITE,
                              extrude_depth=102.0, n_slices=13, glow_str=0.88,
                              mirror_floor_y=365.0, mirror_alpha=0.32)
        add_hdr_anamorphic_flare(bg_glow, W * 0.5, H * 0.40, 115.0 * (0.60 + 0.45 * math.exp(-tl * 5.0)),
                                 C_CYAN * 0.75 + C_VIOLET * 0.35, intensity=1.25)
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.85)

        # CLEAN LIVING BOSS HERO DEAD-CENTER (`pose_over_shoulder`) turning coolly over shoulder on stage!
        render_clean_living_character(hdr, fg_glow, _G['C_over_shoulder'], t,
                                      tx=-20.0 + 40.0 * u, ty=105.0, tz=tz - 80.0,
                                      rx=3.0, ry=-18.0 + 28.0 * u, rz=0.0, scale=1.00,
                                      mode='swagger', rim_col=C_CYAN, rim_dir=(0.0, -1.0), rim_str=0.40,
                                      mirror_floor_y=365.0, mirror_alpha=0.36, contact_shadow=True)
        sdx, sdy = cam_shake(tl, amp=14.0, decay=18.0, seed=6)
        rgb_split = int(9 * math.exp(-tl * 8.0))

    # ==========================================================================
    # SCENE 6 (5.250 - 7.700s): NEO-CYBER SKYLINE — "next! GEN" -> LEFT-HERO SLASH -> LEFT OVER-SHOULDER "always unreal"!
    # ==========================================================================
    elif t < 7.700:
        tl = t - 5.250
        hdr = sample_env_with_parallax(_G['env_skyline'], zoom=1.04 + 0.08 * (tl / 2.45), pan_x=50.0 * (tl / 2.45 - 0.5))
        add_subtle_stage_mist(bg_glow, t, C_LIME if tl >= 1.40 or tl < 0.65 else C_CYAN, C_VIOLET, intensity=0.13)
        draw_ambient_dust(bg_glow, t, intensity=0.68)

        if tl < 0.650:
            # 5.25-5.90s: Clean Full-Frame "next! / GEN" Rooftop Horizon Punch (rhythmic visual breath!)
            u = clamp01(tl / 0.650)
            draw_neon_laser(bg_glow, (0, 560), (W, 560), C_LIME, thick=5.5, intensity=1.70)
            p_n = ease_out_back(clamp01(tl / 0.20), s=1.35)
            draw_3d_extruded_mask(hdr, bg_glow, T['next_bang'], 0.0, -115.0 - 55.0 * (1.0 - p_n), 1180.0,
                                  ry=-10.0 + 18.0 * u, scale=1.18 * p_n, face_col=C_LIME,
                                  side_col=C_LIME * 0.42, rim_col=C_WHITE, extrude_depth=75.0, n_slices=10, glow_str=0.90)
            if tl >= 0.26:
                pg = ease_out_expo(clamp01((tl - 0.26) / 0.22))
                draw_3d_extruded_mask(hdr, bg_glow, T['gen'], 0.0, 145.0, 1140.0 + (1.0 - pg) * 320.0,
                                      ry=-8.0 + 14.0 * u, scale=1.32, face_col=C_WHITE,
                                      side_col=C_CYAN * 0.55, rim_col=C_ICE, extrude_depth=92.0, n_slices=12,
                                      alpha=clamp01((tl - 0.26) / 0.07), glow_str=0.68, mirror_floor_y=340.0, mirror_alpha=0.32)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)
            sdx, sdy = cam_shake(tl, amp=13.0, decay=18.0, seed=7)

        elif tl < 1.400:
            # 5.90-6.65s: HERO ON LEFT-CENTER (`pose_slash`, slashing right!) + "03 — NEXT-GEN / BUILT DIFFERENT" ON RIGHT-CENTER!
            dt = tl - 0.650
            u = clamp01(dt / 0.750)
            ep_s = ease_out_expo(clamp01(dt / 0.28))
            # Crisp diagonal plasma slash beam cutting left-to-right behind hero's blade!
            draw_neon_laser(bg_glow, (-60, 845), (-60 + 2100 * ep_s, 845 - 635 * ep_s), C_CYAN * 0.7 + C_LIME * 0.5, thick=7.5 * (1.0 - 0.35 * u), intensity=1.75)

            p_b = ease_out_back(clamp01(dt / 0.22), s=1.2)
            cam_ry = 12.0 - 18.0 * u
            draw_3d_extruded_mask(hdr, bg_glow, T['ch03'], 375.0, -285.0, 1340.0,
                                  ry=cam_ry, scale=0.98, face_col=C_LIME, extrude_depth=14.0, n_slices=4, glow_str=0.62)
            draw_3d_extruded_mask(hdr, bg_glow, T['built'], 310.0, -110.0, 1320.0,
                                  rx=4.0, ry=cam_ry, scale=0.96 * p_b, face_col=C_WHITE,
                                  side_col=C_CYAN * 0.45, rim_col=C_ICE, extrude_depth=84.0, n_slices=12, glow_str=0.55)
            draw_3d_extruded_mask(hdr, bg_glow, T['different'], 305.0, 88.0, 1290.0,
                                  rx=4.0, ry=cam_ry, scale=0.82 * p_b, face_col=C_CYAN * 0.85 + C_VIOLET * 0.35,
                                  side_col=C_VIOLET * 0.72, rim_col=C_WHITE, extrude_depth=88.0, n_slices=12,
                                  glow_str=0.76, mirror_floor_y=325.0, mirror_alpha=0.36)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.85)

            # CLEAN LIVING SLASH HERO ON LEFT-CENTER (`pose_slash`, natural right-directed leap!)
            h_ep = ease_out_expo(clamp01(dt / 0.32))
            render_clean_living_character(hdr, fg_glow, _G['C_slash'], t,
                                          tx=-650.0 + 255.0 * h_ep + 35.0 * u, ty=45.0 - 55.0 * h_ep - 12.0 * u, tz=1240.0 - 90.0 * u,
                                          rx=-3.0, ry=16.0 - 22.0 * u, rz=-6.0 + 5.0 * u, scale=1.12,
                                          mode='slash', rim_col=C_CYAN * 0.7 + C_LIME * 0.5, rim_dir=(0.8, -0.4), rim_str=0.38,
                                          squash_y=0.06 * math.sin(u * math.pi), lean_x=18.0,
                                          mirror_floor_y=360.0, mirror_alpha=0.34, contact_shadow=False)
            # Single clean anamorphic glint strictly at the blade tip (ZERO messy clutter!)
            add_hdr_anamorphic_flare(fg_glow, 795, 295, 72.0 * math.exp(-dt * 4.5), C_CYAN * 0.65 + C_LIME * 0.55, intensity=1.25, angle_deg=-20.0)
            sdx, sdy = cam_shake(dt, amp=16.0, decay=18.0, seed=8)
            rgb_split = int(11 * math.exp(-dt * 7.5))
            if dt > 0.56:
                zoom_blur = ease_in_cubic((dt - 0.56) / 0.19) * 0.78

        else:
            # 6.65-7.70s: LEFT OVER-SHOULDER HERO (`pose_over_shoulder`, looking right AT headline!) + GIANT "always unreal" RIGHT-CENTER!
            dt = tl - 1.400
            u = clamp01(dt / 1.050)
            tz = 1330.0 - 150.0 * ease_out_cubic(clamp01(dt / 0.30)) - 240.0 * ease_in_cubic(clamp01((dt - 0.82) / 0.23))
            cam_ry = -12.0 + 22.0 * ease_in_out_cubic(u)

            draw_3d_ring(hdr, bg_glow, _G['ring_unreal'], 215.0, -35.0, tz + 140.0,
                         rx=6.0, ry=cam_ry, rz=-dt * 125.0, scale=1.14,
                         col_rgb=C_LIME, alpha=0.88, glow_str=0.82, mirror_floor_y=360.0, mirror_alpha=0.28)
            p_u = ease_out_back(clamp01(dt / 0.22), s=1.25)
            draw_3d_extruded_mask(hdr, bg_glow, T['always'], 185.0, -185.0, tz + 15.0,
                                  rx=5.0, ry=cam_ry, scale=1.02 * p_u, face_col=C_WHITE,
                                  side_col=C_CYAN * 0.45, extrude_depth=55.0, n_slices=9, glow_str=0.65)
            draw_3d_extruded_mask(hdr, bg_glow, T['unreal'], 215.0, 25.0, tz - 15.0,
                                  rx=5.0, ry=cam_ry, scale=1.02 * p_u * (1.0 + 0.04 * beat_p),
                                  face_col=C_LIME, side_col=C_LIME * 0.45 + C_CYAN * 0.20, rim_col=C_WHITE,
                                  extrude_depth=110.0, n_slices=14, glow_str=0.95,
                                  mirror_floor_y=280.0, mirror_alpha=0.44)
            add_hdr_anamorphic_flare(bg_glow, W * 0.62, H * 0.50, 125.0 * (0.60 + 0.40 * math.exp(-dt * 4.5)), C_LIME, intensity=1.05)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.85)

            # CLEAN HERO ON LEFT-CENTER (`pose_over_shoulder`) turning smoothly with natural right-directed gaze toward "unreal"!
            render_clean_living_character(hdr, fg_glow, _G['C_over_shoulder'], t,
                                          tx=-470.0 + 45.0 * u, ty=74.0, tz=tz - 65.0,
                                          rx=3.0, ry=18.0 - 20.0 * u, rz=0.0, scale=1.08,
                                          mode='swagger', rim_col=C_LIME, rim_dir=(1.0, 0.0), rim_str=0.40,
                                          mirror_floor_y=365.0, mirror_alpha=0.36, contact_shadow=True)
            sdx, sdy = cam_shake(dt, amp=14.0, decay=18.0, seed=9)
            if dt > 0.82:
                zb = ease_in_cubic((dt - 0.82) / 0.23)
                zoom_blur = zb * 0.95
                rgb_split = int(12 * zb)

    # ==========================================================================
    # SCENE 7 (7.700 - 8.750s): 3D ARCHITECTURAL TUNNEL — CLEAN DEAD-CENTER SYMMETRICAL MIRROR ("ZERO / in the / LIMITS")!
    # ==========================================================================
    elif t < 8.750:
        tl = t - 7.700
        hdr = np.zeros((H, W, 3), dtype=np.float32)
        draw_env_architectural_tunnel(hdr, bg_glow, t, speed=4.4 if tl < 0.26 else 2.4, col_a=C_CYAN, col_b=C_VIOLET)
        add_subtle_stage_mist(bg_glow, t, C_CYAN, C_VIOLET, intensity=0.14)

        if tl < 0.26:
            zoom_blur = 0.85 * (1.0 - tl / 0.26)
            rgb_split = int(12 * (1.0 - tl / 0.26))
            add_hdr_anamorphic_flare(bg_glow, W * 0.5, H * 0.5, 120.0, C_CYAN, intensity=1.30)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.88)
        else:
            dt = tl - 0.26
            um = clamp01(dt / 0.79)
            tz = 1320.0 - 190.0 * ease_out_cubic(clamp01(dt / 0.28)) - 220.0 * ease_in_cubic(clamp01((dt - 0.58) / 0.21))
            cam_ry = -12.0 + 24.0 * ease_in_out_cubic(um)
            p_m = ease_out_back(clamp01(dt / 0.20), s=1.2)

            draw_3d_extruded_mask(hdr, bg_glow, T['zero'][::-1, :], 0.0, -355.0, tz + 45.0,
                                  rx=-6.0, ry=cam_ry, scale=1.08 * p_m, face_col=C_CYAN * 0.45 + C_WHITE * 0.28,
                                  extrude_depth=24.0, n_slices=4, alpha=0.34, glow_str=0.35)
            draw_3d_extruded_mask(hdr, bg_glow, T['zero'], 0.0, -135.0, tz - 15.0,
                                  rx=4.0, ry=cam_ry, scale=1.12 * p_m, face_col=C_WHITE,
                                  side_col=C_CYAN * 0.45, rim_col=C_ICE, extrude_depth=84.0, n_slices=11, glow_str=0.62)
            draw_3d_extruded_mask(hdr, bg_glow, T['in_the'], 0.0, 10.0, tz - 45.0,
                                  rx=4.0, ry=cam_ry, scale=1.06 * p_m, face_col=C_LIME,
                                  side_col=C_LIME * 0.45, extrude_depth=36.0, n_slices=6, glow_str=0.82)
            draw_3d_extruded_mask(hdr, bg_glow, T['limits_big'], 0.0, 175.0, tz - 30.0,
                                  rx=4.0, ry=cam_ry, scale=1.22 * p_m, face_col=C_CHROME,
                                  side_col=C_CYAN * 0.52, rim_col=C_WHITE, extrude_depth=96.0, n_slices=12,
                                  glow_str=0.68, mirror_floor_y=340.0, mirror_alpha=0.44)
            hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.86)
            sdx, sdy = cam_shake(dt, amp=13.0, decay=18.0, seed=10)
            if dt > 0.58:
                zb = ease_in_cubic((dt - 0.58) / 0.21)
                zoom_blur = zb * 0.98
                rgb_split = int(12 * zb)

    # ==========================================================================
    # SCENE 8 (8.750 - 9.800s): FUTURISTIC CYBER-ARENA — DEAD-CENTER CLIMAX "PRECISION / OPTIMUM / pure power"!
    # ==========================================================================
    elif t < 9.800:
        tl = t - 8.750
        u = clamp01(tl / 1.050)
        hdr = sample_env_with_parallax(_G['env_arena'], zoom=1.05 + 0.09 * u)
        add_subtle_stage_mist(bg_glow, t, C_VIOLET, C_CYAN, intensity=0.14)
        draw_ambient_dust(bg_glow, t, intensity=0.72)

        tz = 1340.0 - 165.0 * ease_out_cubic(clamp01(tl / 0.26)) - 250.0 * ease_in_cubic(clamp01((tl - 0.82) / 0.23))
        cam_ry = 16.0 - 32.0 * ease_in_out_cubic(u)
        cam_rz = -3.0 + 6.0 * u

        draw_3d_ring(hdr, bg_glow, _G['ring_climax'], 0.0, -25.0, tz + 145.0,
                     rx=8.0, ry=cam_ry, rz=tl * 158.0, scale=1.24,
                     col_rgb=C_VIOLET * 0.62 + C_CYAN * 0.65, alpha=0.92, glow_str=0.88,
                     mirror_floor_y=365.0, mirror_alpha=0.30)

        p1 = ease_out_back(clamp01(tl / 0.18), s=1.2)
        p2 = ease_out_back(clamp01((tl - 0.12) / 0.20), s=1.3)
        p3 = ease_out_back(clamp01((tl - 0.26) / 0.20), s=1.25)

        draw_3d_extruded_mask(hdr, bg_glow, T['precision'], -35.0, -242.0, tz + 20.0,
                              rx=5.0, ry=cam_ry, rz=cam_rz, scale=1.04 * p1,
                              face_col=C_WHITE, side_col=C_CYAN * 0.45, rim_col=C_ICE, extrude_depth=88.0, n_slices=12, glow_str=0.56)
        if tl >= 0.10:
            draw_3d_extruded_mask(hdr, bg_glow, T['optimum_hero'], 0.0, -16.0, tz - 30.0,
                                  rx=5.0, ry=cam_ry, rz=cam_rz, scale=1.18 * p2 * (1.0 + 0.04 * beat_p),
                                  face_col=C_CYAN, side_col=C_VIOLET * 0.72, rim_col=C_WHITE,
                                  extrude_depth=110.0, n_slices=14, alpha=clamp01((tl - 0.10) / 0.06), glow_str=0.90,
                                  mirror_floor_y=355.0, mirror_alpha=0.30)
        if tl >= 0.24:
            draw_3d_extruded_mask(hdr, bg_glow, T['smooth_pwr'], -95.0, 205.0, tz - 15.0,
                                  rx=5.0, ry=cam_ry, rz=cam_rz, scale=1.10 * p3,
                                  face_col=C_LIME, side_col=C_LIME * 0.42, rim_col=C_WHITE,
                                  extrude_depth=56.0, n_slices=9, alpha=clamp01((tl - 0.24) / 0.08), glow_str=0.86,
                                  mirror_floor_y=335.0, mirror_alpha=0.40)
        add_hdr_anamorphic_flare(bg_glow, W * 0.5, H * 0.48, 125.0 * math.exp(-tl * 4.2), C_CYAN * 0.7 + C_VIOLET * 0.5, intensity=1.45)
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.85)
        sdx, sdy = cam_shake(tl, amp=15.0, decay=18.0, seed=11)
        rgb_split = int(11 * math.exp(-tl * 7.0))
        if tl > 0.84:
            zb = ease_in_cubic((tl - 0.84) / 0.21)
            zoom_blur = zb * 1.00
            rgb_split = max(rgb_split, int(13 * zb))

    # ==========================================================================
    # SCENE 9 (9.800 - 11.111s): FUTURISTIC CYBER-ARENA — CLEAN LIVING HERO LEFT + 3D ∞ LOGO & NEON WRITE-ON RIGHT!
    # ==========================================================================
    else:
        tl = t - 9.800
        u = clamp01(tl / 1.311)
        hdr = sample_env_with_parallax(_G['env_arena'], zoom=1.02 + 0.04 * u)
        add_subtle_stage_mist(bg_glow, t, C_CYAN * 0.7 + C_LIME * 0.3, C_VIOLET, intensity=0.11)
        draw_ambient_dust(bg_glow, t, intensity=0.75)

        # Clean window-tapered atmospheric glow behind the neon cursive signature (ZERO square box!)
        lx_c, ly_c = 1175.0, 625.0
        pad_a = 500
        x0 = max(0, int(lx_c - pad_a)); x1 = min(W, int(lx_c + pad_a))
        y0 = max(0, int(ly_c - pad_a)); y1 = min(H, int(ly_c + pad_a))
        dx_a = _G['gx'][y0:y1, x0:x1] - lx_c; dy_a = _G['gy'][y0:y1, x0:x1] - ly_c
        rr_a = np.sqrt(dx_a * dx_a + dy_a * dy_a) + 1e-4
        win_a = np.clip(1.0 - (rr_a / float(pad_a - 25.0)) ** 2, 0.0, 1.0) ** 2.2
        aura = np.exp(-((rr_a / 245.0) ** 1.6)) * win_a * ease_out_cubic(clamp01(tl / 0.35))
        bg_glow[y0:y1, x0:x1] += aura[:, :, None] * (C_LIME * 0.13 + C_CYAN * 0.15)[None, None, :]
        hdr = apply_hdr_bloom(hdr, bg_glow, strength=0.84)

        # 1. CLEAN LIVING OUTRO HERO ON LEFT-CENTER (`pose_hero`) — ZERO cluttered ribbons/lightning on body!
        #    Pure 60fps head-nod + breathing + gentle shoulder sway + natural arena rim light + grounded shadow & floor reflection!
        ent_h = ease_out_back(clamp01(tl / 0.36), s=1.06)
        render_clean_living_character(hdr, fg_glow, _G['C_hero'], t,
                                      tx=-475.0 - 80.0 * (1.0 - ent_h), ty=68.0, tz=1295.0 - 30.0 * u,
                                      rx=2.0, ry=10.0 * (1.0 - ent_h) + 4.5 * math.sin(tl * 2.4), rz=math.sin(tl * 3.0) * 1.5, scale=1.08,
                                      alpha=clamp01(tl / 0.14), mode='swagger',
                                      rim_col=C_LIME * 0.55 + C_CYAN * 0.65, rim_dir=(1.0, 0.0), rim_str=0.38,
                                      mirror_floor_y=365.0, mirror_alpha=0.36, contact_shadow=True)

        # 2. Right-Center: "- POWERED BY -" + Gleaming 3D Extruded Chrome ∞ Optimum Logo
        if tl >= 0.06:
            ph = ease_out_cubic(clamp01((tl - 0.06) / 0.26))
            draw_3d_extruded_mask(hdr, fg_glow, T['outro_hdr'], 215.0, -295.0, 1320.0,
                                  scale=0.95, face_col=C_CHROME, extrude_depth=10.0, n_slices=3, alpha=ph, glow_str=0.42)
        sc_l = 0.56 * (1.26 - 0.26 * ease_out_back(clamp01(tl / 0.32), s=1.20))
        draw_3d_extruded_logo(hdr, fg_glow, _G['logo'], 215.0, -135.0, 1280.0,
                              rx=3.0, ry=math.sin(tl * 2.2) * 10.0, scale=sc_l,
                              extrude_depth=54.0, n_slices=10, alpha=clamp01(tl / 0.16),
                              side_tint=C_CYAN * 0.55 + C_CHROME * 0.45, glow_str=0.14, sheen_u=tl * 1.15 - 0.12)

        # 3. Real-Time Animated Glowing Neon Cursive Write-On ("Optimum") + Curved Underline Sweep!
        w_prog = ease_in_out_cubic(clamp01((tl - 0.10) / 0.72))
        if w_prog > 0.01:
            sc_m = T['outro_script']; sh_s, sw_s = sc_m.shape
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
                fg_glow[dy0:dy1, dx0:dx1] += neon_col * (a_s * 1.32)
                ref_h = int(th_s * 0.42)
                ref_m = cv2.resize(rs_m[::-1, :], (tw_s, ref_h), interpolation=cv2.INTER_AREA)
                ref_m = cv2.GaussianBlur(ref_m, (0, 0), 6.5) * np.linspace(0.28, 0.0, ref_h, dtype=np.float32)[:, None]
                ry0, ry1 = 840, min(H, 840 + ref_h)
                if ry1 > ry0:
                    fg_glow[ry0:ry1, dx0:dx1] += neon_col * (ref_m[:ry1-ry0, dx0-ox_s:dx1-ox_s][:, :, None] * 0.90)
            if w_prog < 0.985:
                tip_x = ox_s + w_prog * tw_s * 0.92 + 25.0
                tip_y = 665.0 + math.sin(w_prog * 22.0) * 30.0
                add_hdr_anamorphic_flare(fg_glow, tip_x, tip_y, 52.0, C_LIME * 0.6 + C_CYAN * 0.6, intensity=1.65, angle_deg=-8.0, cross_str=0.40)

        ul_u = ease_out_cubic(clamp01((tl - 0.68) / 0.40))
        if ul_u > 0.01:
            xs_u = np.linspace(lx_c - 340.0, lx_c - 340.0 + 680.0 * ul_u, 48)
            ys_u = 772.0 + 18.0 * np.sin(np.linspace(0.0, ul_u, 48) * math.pi)
            pts_u = np.stack([xs_u, ys_u], axis=1).astype(np.int32)
            col_u = C_LIME * 0.65 + C_CYAN * 0.55
            cv2.polylines(fg_glow, [pts_u], False, (float(col_u[0]*1.45), float(col_u[1]*1.45), float(col_u[2]*1.45)), 7, cv2.LINE_AA)
            cv2.polylines(fg_glow, [pts_u], False, (1.8, 1.9, 1.9), 2, cv2.LINE_AA)
            add_hdr_anamorphic_flare(fg_glow, float(xs_u[-1]), float(ys_u[-1]), 38.0 * (1.0 - 0.35 * ul_u), C_CYAN * 0.6 + C_LIME * 0.6, intensity=1.35, cross_str=0.30)

        sdx, sdy = cam_shake(tl, amp=9.0, decay=18.0, seed=12)

    hdr = apply_hdr_bloom(hdr, fg_glow, strength=0.84)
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
            ('V3_01_Arena_Logo',      0.32),
            ('V3_02_City_CenterGO',   0.82),
            ('V3_03_City_LeftNow',    1.24),
            ('V3_04_Arena_LeftDraw',  2.25),
            ('V3_05_Tunnel_AirKick',  3.35),
            ('V3_06_Tunnel_Laser02',  4.08),
            ('V3_07_Arena_BossRing',  4.82),
            ('V3_08_City_LeftSlash',  6.18),
            ('V3_09_City_LeftUnreal', 7.15),
            ('V3_10_Tunnel_Mirror',   8.28),
            ('V3_11_Arena_Climax',    9.28),
            ('V3_12_Arena_CleanEnd', 10.92),
        ]
        thumbs = []
        for lbl, tt in tests:
            fi = min(int(round(tt * FPS)), TOTAL_FRAMES - 1)
            rgb = render_frame(fi)
            Image.fromarray(rgb, 'RGB').save(os.path.join(PREV_DIR, f'{lbl}.png'))
            th = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), (480, 270), interpolation=cv2.INTER_AREA)
            cv2.rectangle(th, (0, 0), (305, 24), (0, 0, 0), -1)
            cv2.putText(th, f'{lbl} ({tt:.2f}s)', (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (140, 255, 65), 1, cv2.LINE_AA)
            thumbs.append(th)
        cols, rows = 4, 3
        grid = np.zeros((rows * 270, cols * 480, 3), dtype=np.uint8)
        for i, th in enumerate(thumbs):
            r, c = divmod(i, cols)
            grid[r*270:(r+1)*270, c*480:(c+1)*480] = th
        out_p = os.path.join(PREV_DIR, 'CHECKPOINT2_V3_ARENA_12_PREVIEWS.jpg')
        cv2.imwrite(out_p, grid, [cv2.IMWRITE_JPEG_QUALITY, 94])
        print('Saved', out_p)
        return

    t0 = time.time()
    print(f'Rendering V3 {TOTAL_FRAMES} frames ({TOTAL_FRAMES/FPS:.3f}s @ {FPS:.0f}fps, {W}x{H}) with {args.workers} CPU-Safe workers...')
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
    print(f'DONE! Full HD 60fps V3 VideoOnly -> {VIDEO_ONLY} in {time.time()-t0:.1f}s')


if __name__ == '__main__':
    main()
