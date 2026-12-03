import os, sys, math, time, argparse, subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ==============================================================================
# OPTIMUM // 3D KINETIC TYPOGRAPHY & HYBRID HERO HYPE EDIT — 1920x1080 @ 60.0 FPS
# - 11.111s = EXACT 20 BEATS @ 108.0 BPM (667 FRAMES @ 60 FPS)
# - TRUE 3D EXTRUDED TYPOGRAPHY & 3D EXTRUDED OPTIMUM ∞ LOGO (14-SLICE DEPTH + BEVEL)
# - DUAL COUNTER-ROTATING 3D CIRCULAR KINETIC TEXT RINGS + GLOSSY MIRROR FLOOR
# - HYPERSPACE 3D WARP-SPEED PARTICLE TUNNELS + RADIAL ZOOM MOTION BLUR + LASER LINES
# - HYBRID 3D OPTIMUM CHARACTER DROPS (03 - NEXT-GEN SLASH & OUTRO HERO, 0% BLACK HALO)
# - REAL-TIME ANIMATED GLOWING NEON CURSIVE WRITE-ON OUTRO ("Optimum") + 3D ∞ LOGO
# - OPTIMUM PALETTE: #000000 VOID + ELECTRIC CYAN + CYBER LIME + ABYSSAL VIOLET + CHROME
# - 100% CPU-SAFE HEADLESS (4 Workers + FFmpeg -threads 4, 0% GPU!)
# ==============================================================================

W, H = 1920, 1080
FPS = 60.0
BPM = 108.0
BEAT = 60.0 / BPM            # 0.555556s
TOTAL_FRAMES = 667           # 11.1167s exact match to 11.1111s 48kHz audio!
FOCAL = 1320.0

BRAIN_DIR  = r'C:\Users\FATHUR\.gemini\antigravity\brain\1954b40c-e418-4f27-9f32-8ff40532e768'
AST_DIR    = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps'
WORK_DIR   = os.path.join(BRAIN_DIR, 'scratch', 'optimum_kinetic_3d_60fps')
PREV_DIR   = os.path.join(WORK_DIR, 'previews_v1_1080p')
VIDEO_ONLY = os.path.join(WORK_DIR, 'Optimum_Kinetic3D_1080p60_VideoOnly.mp4')
os.makedirs(PREV_DIR, exist_ok=True)

FONT_DIR   = r'C:\Windows\Fonts'
F_BLACK    = os.path.join(FONT_DIR, 'ariblk.ttf')
F_IMPACT   = os.path.join(FONT_DIR, 'impact.ttf')
F_ITALIC   = os.path.join(FONT_DIR, 'segoeuiz.ttf')
F_MONO     = os.path.join(FONT_DIR, 'consolab.ttf')
F_SCRIPT   = os.path.join(FONT_DIR, 'BRUSHSCI.TTF')
F_SANS_B   = os.path.join(FONT_DIR, 'segoeuib.ttf')

# LINEAR HDR OPTIMUM COLOR PALETTE (RGB float32)
C_VOID   = np.array([0.002, 0.003, 0.007], dtype=np.float32)
C_WHITE  = np.array([1.00,  1.00,  1.00 ], dtype=np.float32)
C_CHROME = np.array([0.86,  0.94,  1.00 ], dtype=np.float32)
C_CYAN   = np.array([0.05,  0.92,  1.00 ], dtype=np.float32)  # Electric Cyan #38F2FF
C_LIME   = np.array([0.52,  1.00,  0.14 ], dtype=np.float32)  # Cyber Lime    #8AFF3D
C_VIOLET = np.array([0.46,  0.18,  1.00 ], dtype=np.float32)  # Abyssal Violet #7A3BFF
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
# TEXT & RING TEXTURE GENERATORS (2x SUPERSAMPLED, CACHED ONCE PER WORKER)
# ==============================================================================
def make_text_mask(text, font_path, font_size, stroke_only=False, stroke_w=3, pad=28, tracking=0):
    """Render ultra-crisp supersampled alpha mask (float32 0..1) of typography."""
    font = ImageFont.truetype(font_path, int(font_size))
    # Measure with tracking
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
        widths = []
        max_h = 0
        min_y = 9999
        for ch in text:
            b = dr.textbbox((0, 0), ch, font=font)
            widths.append((ch, b[2] - b[0], b[0]))
            min_y = min(min_y, b[1])
            max_h = max(max_h, b[3])
        total_w = sum(w for _, w, _ in widths) + tracking * max(0, len(text) - 1)
        th = max_h - min_y
        im = Image.new("L", (total_w + pad * 2, th + pad * 2), 0)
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
    """Build ultra-sharp circular kinetic text ring alpha mask (1040x1040 float32 0..1)."""
    im = Image.new("L", (canvas_sz, canvas_sz), 0)
    dr = ImageDraw.Draw(im)
    cx = cy = canvas_sz // 2
    font = ImageFont.truetype(F_SANS_B, font_size)

    if dashed:
        # Outer technical dashed ring + micro ticks (like shot_001 outer white dashed ring!)
        n_seg = 44
        for i in range(n_seg):
            a0 = (i / n_seg) * 360.0
            a1 = a0 + (360.0 / n_seg) * 0.56
            bbox = [cx - radius, cy - radius, cx + radius, cy + radius]
            dr.arc(bbox, start=a0, end=a1, fill=235, width=7)
        # Inner subtle hairline ring
        r2 = radius - 18
        dr.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=125, width=2)
    else:
        # Place each glyph tangent along the 3D circle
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
            # Rotate glyph tangent to circle
            rot_g = glyph_im.rotate(-(ang_deg + 90.0), resample=Image.BICUBIC, expand=True)
            rw, rh = rot_g.size
            im.paste(rot_g, (int(gx - rw // 2), int(gy - rh // 2)), rot_g)
        # Thin accent ring tracks inside & outside glyphs
        r_in = radius - int(font_size * 0.62)
        r_out = radius + int(font_size * 0.62)
        dr.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=110, width=2)
        dr.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], outline=90, width=2)

    return np.array(im, dtype=np.float32) / 255.0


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

    _G['logo']      = load_rgba_lin('optimum_logo.png')
    _G['pose_hero'] = load_rgba_lin('pose_hero.png')
    _G['pose_slash']= load_rgba_lin('pose_slash.png')
    _G['pose_draw'] = load_rgba_lin('pose_draw.png')
    _G['sheathed']  = load_rgba_lin('cyber_sheathed_flush.png')

    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    _G['gx'] = gx
    _G['gy'] = gy

    # Subtle obsidian studio mirror floor gradient base (pure dark void top, subtle reflective floor sheen bottom)
    fl_m = np.clip((gy - 720.0) / 360.0, 0.0, 1.0)[:, :, None]
    dx = (gx - W * 0.5) / (W * 0.55)
    spot = np.exp(-(dx * dx) * 1.4)[:, :, None]
    _G['void_bg'] = (
        C_VOID[None, None, :] +
        np.array([0.002, 0.008, 0.015], dtype=np.float32)[None, None, :] * fl_m * spot
    ).astype(np.float32)

    # Pre-baked 3D Typography Masks (ultra-crisp!)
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

    # Pre-baked 3D Concentric Circular Kinetic Text Rings!
    _G['ring_dash']     = make_circular_text_ring("", radius=455, dashed=True)
    _G['ring_optimum']  = make_circular_text_ring("OPTIMUM • OPTIMUM • OPTIMUM • OPTIMUM • ", radius=365, font_size=46)
    _G['ring_power']    = make_circular_text_ring("BUILT DIFFERENT • PURE POWER • OPTIMUM • ", radius=405, font_size=44)
    _G['ring_unreal']   = make_circular_text_ring("UNREAL • NEXT GEN • OPTIMUM • UNREAL • ", radius=420, font_size=44)
    _G['ring_climax']   = make_circular_text_ring("PRECISION • ZERO LIMITS • OPTIMUM • ", radius=435, font_size=46)

    # 340 deterministic 3D Hyperspace Star-Streak Particles
    rng = np.random.default_rng(1088)
    n_p = 340
    ang = rng.uniform(0.0, 2.0 * math.pi, n_p)
    rad = rng.uniform(140.0, 1450.0, n_p)
    _G['stars'] = {
        'x': (np.cos(ang) * rad).astype(np.float32),
        'y': (np.sin(ang) * rad * 0.72).astype(np.float32),
        'z0': rng.uniform(150.0, 2600.0, n_p).astype(np.float32),
        'spd': rng.uniform(0.85, 1.45, n_p).astype(np.float32),
        'col': rng.integers(0, 4, n_p),
        'th': rng.choice([1, 2, 2, 3], n_p),
    }

    # Subtle 16-frame procedural film grain pool
    _G['grain'] = [rng.normal(0.0, 0.0042, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(16)]


# ==============================================================================
# TRUE 3D PINHOLE CAMERA, 3D EXTRUDED TYPOGRAPHY & MIRROR FLOOR ENGINE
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
    """Project 4 corners of a centered plane (sw*scale x sh*scale) in 3D space onto 1920x1080 screen."""
    hw, hh = sw * 0.5 * scale, sh * 0.5 * scale
    local = np.array([
        [-hw, -hh, 0.0],
        [ hw, -hh, 0.0],
        [ hw,  hh, 0.0],
        [-hw,  hh, 0.0],
    ], dtype=np.float32)
    R = _rot_matrix(rx, ry, rz)
    pts3 = (local @ R.T) + np.array([tx, ty, tz], dtype=np.float32)
    if np.any(pts3[:, 2] < 80.0):
        return None
    u = W * 0.5 + FOCAL * (pts3[:, 0] / pts3[:, 2])
    v = H * 0.5 + FOCAL * (pts3[:, 1] / pts3[:, 2])
    return np.stack([u, v], axis=1).astype(np.float32)


def _warp_rgba_to_quad(rgba_lin, dst_quad):
    """Perspective-warp float32 RGBA sprite into tight screen ROI (fast & memory-clean!)."""
    if dst_quad is None:
        return None
    sh, sw = rgba_lin.shape[:2]
    x0 = max(0, int(math.floor(dst_quad[:, 0].min())) - 2)
    x1 = min(W, int(math.ceil(dst_quad[:, 0].max())) + 3)
    y0 = max(0, int(math.floor(dst_quad[:, 1].min())) - 2)
    y1 = min(H, int(math.ceil(dst_quad[:, 1].max())) + 3)
    if x1 <= x0 or y1 <= y0 or (x1 - x0) > W * 2 or (y1 - y0) > H * 2:
        return None
    src_quad = np.array([[0, 0], [sw - 1, 0], [sw - 1, sh - 1], [0, sh - 1]], dtype=np.float32)
    local_dst = dst_quad.copy()
    local_dst[:, 0] -= x0
    local_dst[:, 1] -= y0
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


def make_metallic_face_rgba(mask, face_col, side_mode=False, rim_col=None):
    """Shade a 2D glyph mask into rich metallic 3D face (vertical specular sheen + glowing bevel edge)."""
    mh, mw = mask.shape
    yy = np.linspace(0.0, 1.0, mh, dtype=np.float32)[:, None]
    if side_mode:
        # Extruded 3D metallic block side wall with dark-to-bright studio specular band
        grad = 0.45 + 0.55 * np.exp(-((yy - 0.34) / 0.30) ** 2)
        rgb = face_col[None, None, :] * grad[:, :, None]
    else:
        # Glossy specular studio top-lit bevel face!
        spec = 0.84 + 0.28 * np.exp(-((yy - 0.24) / 0.28) ** 2) - 0.14 * yy
        rgb = np.broadcast_to(face_col[None, None, :] * spec[:, :, None], (mh, mw, 3)).copy()
        if rim_col is not None:
            # Thin bright rim bevel inside glyph edge
            m_u8 = (mask > 0.5).astype(np.uint8) * 255
            er = cv2.erode(m_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
            rim = np.clip((m_u8.astype(np.float32) - er.astype(np.float32)) / 255.0, 0.0, 1.0)[:, :, None]
            rgb = rgb * (1.0 - 0.45 * rim) + rim_col[None, None, :] * (0.95 * rim)
    if side_mode:
        rgb = np.broadcast_to(rgb, (mh, mw, 3))
    return np.concatenate([rgb.astype(np.float32), mask[:, :, None].astype(np.float32)], axis=2)


def draw_3d_extruded_mask(hdr, glow_buf, mask, tx, ty, tz, rx=0.0, ry=0.0, rz=0.0,
                          scale=1.0, face_col=C_WHITE, side_col=None, rim_col=None,
                          extrude_depth=85.0, n_slices=12, alpha=1.0, glow_str=0.45,
                          mirror_floor_y=None, mirror_alpha=0.36):
    """TRUE 3D EXTRUDED KINETIC TYPOGRAPHY: draws N back-to-front Z-depth slices + specular front + glossy mirror floor!"""
    if alpha <= 0.002:
        return
    if side_col is None:
        side_col = face_col * 0.42 + C_CYAN * 0.14
    mh, mw = mask.shape

    # 1. Optional Glossy Obsidian Mirror Floor Reflection FIRST (underneath main 3D block!)
    if mirror_floor_y is not None and mirror_alpha > 0.01:
        # Mirror Y across floor plane + slightly flipped pitch
        refl_mask = mask[::-1, :]
        refl_rgba = make_metallic_face_rgba(refl_mask, face_col * 0.85, side_mode=True)
        # Position inverted reflection smoothly beneath floor_y
        refl_ty = 2.0 * mirror_floor_y - ty + 18.0
        q_r = _project_quad_3d(mw, mh, tx, refl_ty, tz + extrude_depth * 0.35, -rx, ry, -rz, scale=scale)
        pack_r = _warp_rgba_to_quad(refl_rgba, q_r)
        if pack_r is not None:
            x0, y0, x1, y1, w_r = pack_r
            w_r = cv2.GaussianBlur(w_r, (0, 0), 4.5)
            # Exponential vertical fade away from mirror seam
            rh = y1 - y0
            fade = np.linspace(mirror_alpha, 0.02, rh, dtype=np.float32)[:, None, None]
            w_r[:, :, 3:4] *= fade
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str * 0.45)

    # 2. Back-to-Front 3D Extruded Side Walls (along rotated local +Z normal!)
    if extrude_depth > 1.0 and n_slices >= 2:
        R = _rot_matrix(rx, ry, rz)
        z_axis = R[:, 2]  # local +Z vector in world space
        side_base = make_metallic_face_rgba(mask, side_col, side_mode=True)
        for s_i in range(n_slices, 0, -1):
            frac = s_i / float(n_slices)
            d_z = extrude_depth * frac
            # Shade deeper back slices darker for unmistakable 3D volume!
            sh_mul = 0.32 + 0.58 * (1.0 - frac)
            sl_rgba = side_base.copy()
            sl_rgba[:, :, :3] *= sh_mul
            q_s = _project_quad_3d(mw, mh, tx + z_axis[0]*d_z, ty + z_axis[1]*d_z, tz + z_axis[2]*d_z, rx, ry, rz, scale=scale)
            pack_s = _warp_rgba_to_quad(sl_rgba, q_s)
            _alpha_blit_roi(hdr, pack_s, alpha_mul=alpha * 0.96, glow_buf=glow_buf if s_i == 1 else None, glow_mul=glow_str * 0.25)

    # 3. Specular Front Face + Glowing HDR Bloom!
    face_rgba = make_metallic_face_rgba(mask, face_col, side_mode=False, rim_col=rim_col)
    q_f = _project_quad_3d(mw, mh, tx, ty, tz, rx, ry, rz, scale=scale)
    pack_f = _warp_rgba_to_quad(face_rgba, q_f)
    _alpha_blit_roi(hdr, pack_f, alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str)


def draw_3d_extruded_logo(hdr, glow_buf, sprite_rgba, tx, ty, tz, rx=0.0, ry=0.0, rz=0.0,
                          scale=1.0, extrude_depth=72.0, n_slices=12, alpha=1.0, glow_str=0.35,
                          side_tint=None, mirror_floor_y=None, mirror_alpha=0.34, sheen_u=None):
    """TRUE 3D EXTRUDED METALLIC OPTIMUM ∞ LOGO with real chrome thickness, sheen & mirror floor!"""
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
            fade = np.linspace(mirror_alpha, 0.02, y1 - y0, dtype=np.float32)[:, None, None]
            w_r[:, :, 3:4] *= fade
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=0.18)

    R = _rot_matrix(rx, ry, rz)
    z_axis = R[:, 2]
    # Extrude symmetrically around center so spinning Y-rotation reveals thick solid chrome rim!
    for s_i in range(n_slices, 0, -1):
        frac = s_i / float(n_slices)
        d_z = extrude_depth * (frac - 0.5)
        sh_mul = 0.36 + 0.54 * (1.0 - abs(frac - 0.5) * 1.8)
        sl = sprite_rgba.copy()
        sl[:, :, :3] = sl[:, :, :3] * side_tint[None, None, :] * sh_mul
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
    """Project a crisp pre-baked circular kinetic text ring in 3D space with HDR glow & mirror floor reflection!"""
    mh, mw = ring_mask.shape
    rgba = np.concatenate([
        np.broadcast_to(col_rgb, (mh, mw, 3)).astype(np.float32),
        ring_mask[:, :, None]
    ], axis=2)
    if mirror_floor_y is not None and mirror_alpha > 0.01:
        q_r = _project_quad_3d(mw, mh, tx, 2.0 * mirror_floor_y - ty, tz, -rx, ry, -rz, scale=scale)
        pack_r = _warp_rgba_to_quad(rgba[::-1, :, :], q_r)
        if pack_r is not None:
            x0, y0, x1, y1, w_r = pack_r
            w_r = cv2.GaussianBlur(w_r, (0, 0), 5.0)
            fade = np.linspace(mirror_alpha, 0.01, y1 - y0, dtype=np.float32)[:, None, None]
            w_r[:, :, 3:4] *= fade
            _alpha_blit_roi(hdr, (x0, y0, x1, y1, w_r), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str * 0.45)
    q = _project_quad_3d(mw, mh, tx, ty, tz, rx, ry, rz, scale=scale)
    _alpha_blit_roi(hdr, _warp_rgba_to_quad(rgba, q), alpha_mul=alpha, glow_buf=glow_buf, glow_mul=glow_str)


# ==============================================================================
# HYPERSPACE WARP TUNNEL, LASERS, FLARES, FRACTAL ELECTRICITY & POST-PROCESSING
# ==============================================================================
def draw_hyperspace_tunnel(glow_buf, t, speed=1800.0, streak_len=145.0, intensity=1.15, cam_roll=0.0, palette_mode='optimum'):
    """340 true 3D hyperspace star-streaks flying straight past the 1920x1080 camera!"""
    st = _G['stars']
    z_span = 2450.0
    z_now = 150.0 + ((st['z0'] - t * speed * st['spd']) % z_span)
    z_prev = z_now + streak_len * st['spd']

    cr, sr = math.cos(math.radians(cam_roll)), math.sin(math.radians(cam_roll))
    xs = st['x'] * cr - st['y'] * sr
    ys = st['x'] * sr + st['y'] * cr

    u0 = W * 0.5 + FOCAL * (xs / z_prev)
    v0 = H * 0.5 + FOCAL * (ys / z_prev)
    u1 = W * 0.5 + FOCAL * (xs / z_now)
    v1 = H * 0.5 + FOCAL * (ys / z_now)

    pal = [C_WHITE, C_CYAN, C_LIME, C_VIOLET] if palette_mode == 'optimum' else [C_WHITE, C_CYAN, C_ICE, C_VIOLET]
    for i in range(len(z_now)):
        if z_now[i] > 2350.0 or z_prev[i] > 2600.0:
            continue
        x0, y0, x1, y1 = int(u0[i]), int(v0[i]), int(u1[i]), int(v1[i])
        if (x0 < -150 and x1 < -150) or (x0 > W + 150 and x1 > W + 150) or (y0 < -150 and y1 < -150) or (y0 > H + 150 and y1 > H + 150):
            continue
        depth_fade = clamp01(1.0 - (z_now[i] - 150.0) / 2150.0) ** 1.3
        col = pal[int(st['col'][i])] * (intensity * depth_fade * 1.25)
        cv2.line(glow_buf, (x0, y0), (x1, y1), (float(col[0]), float(col[1]), float(col[2])), int(st['th'][i]), cv2.LINE_AA)


def draw_neon_laser(glow_buf, p0, p1, col_rgb, thick=6.0, intensity=1.65):
    """Blazing horizontal or diagonal neon laser horizon / divider line with white-hot core."""
    p0i = (int(round(p0[0])), int(round(p0[1])))
    p1i = (int(round(p1[0])), int(round(p1[1])))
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
    lx = xx * ca + yy * sa
    ly = -xx * sa + yy * ca
    r = np.sqrt(lx * lx + ly * ly) + 1e-4
    # Strict radial window reaching 0.0 inside ROI -> ZERO rectangular box artifacts!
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


def composite_sprite_2d(hdr, sprite, cx, cy, target_h=None, target_w=None, rot_deg=0.0, alpha=1.0,
                        anchor='center', floor_reflect_y=None, rim_tint=None):
    if alpha <= 0.002:
        return
    sh, sw = sprite.shape[:2]
    if target_w is not None and target_h is None:
        tw = max(4, int(round(target_w)))
        th = max(4, int(round(sh * (tw / float(sw)))))
    else:
        th = max(4, int(round(target_h or sh)))
        tw = max(4, int(round(sw * (th / float(sh)))))
    sp = cv2.resize(sprite, (tw, th), interpolation=cv2.INTER_AREA if tw < sw else cv2.INTER_CUBIC)
    if rim_tint is not None:
        sp = sp.copy()
        sp[:, :, :3] *= rim_tint[None, None, :]
    if abs(rot_deg) > 0.05:
        rad = math.radians(rot_deg)
        c, s = abs(math.cos(rad)), abs(math.sin(rad))
        nw = int(math.ceil(tw * c + th * s)) + 2
        nh = int(math.ceil(tw * s + th * c)) + 2
        M = cv2.getRotationMatrix2D((tw * 0.5, th * 0.5), rot_deg, 1.0)
        M[0, 2] += (nw - tw) * 0.5; M[1, 2] += (nh - th) * 0.5
        sp = cv2.warpAffine(sp, M, (nw, nh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    ph, pw = sp.shape[:2]
    x0 = int(round(cx - pw * 0.5))
    y0 = int(round(cy - ph)) if anchor == 'bottom' else int(round(cy - ph * 0.5))

    def _blit(img, bx, by, al):
        ih, iw = img.shape[:2]
        sx0, sy0 = max(0, -bx), max(0, -by)
        dx0, dy0 = max(0, bx), max(0, by)
        dx1, dy1 = min(W, bx + iw), min(H, by + ih)
        if dx1 <= dx0 or dy1 <= dy0:
            return
        sub = img[sy0:sy0+(dy1-dy0), sx0:sx0+(dx1-dx0)]
        a = np.clip(sub[:, :, 3:4] * al, 0.0, 1.0)
        hdr[dy0:dy1, dx0:dx1] = hdr[dy0:dy1, dx0:dx1] * (1.0 - a) + sub[:, :, :3] * a

    if floor_reflect_y is not None:
        ref = sp[::-1, :, :].copy()
        ref_h = max(4, int(ph * 0.44))
        ref = cv2.resize(ref, (pw, ref_h), interpolation=cv2.INTER_AREA)
        ref = cv2.GaussianBlur(ref, (0, 0), 7.5)
        ref[:, :, 3:4] *= np.linspace(0.30, 0.0, ref_h, dtype=np.float32)[:, None, None] * alpha
        ref[:, :, :3] *= np.array([0.70, 0.92, 1.08], dtype=np.float32)[None, None, :]
        _blit(ref, x0, int(round(floor_reflect_y)), 1.0)
    _blit(sp, x0, y0, alpha)


def apply_radial_zoom_blur(hdr, strength=0.0, cx=W * 0.5, cy=H * 0.5):
    """Explosive radial zoom motion blur (identical to After Effects CC Radial Fast Blur!)."""
    if strength <= 0.008:
        return hdr
    half = cv2.resize(hdr, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    hh, hw = half.shape[:2]
    hcx, hcy = cx * 0.5, cy * 0.5
    acc = half.copy()
    w_sum = 1.0
    for k in range(1, 7):
        sc = 1.0 + strength * (k / 6.0) * 0.24
        M = np.array([
            [sc, 0.0, hcx * (1.0 - sc)],
            [0.0, sc, hcy * (1.0 - sc)]
        ], dtype=np.float32)
        warped = cv2.warpAffine(half, M, (hw, hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        wt = 0.82 ** k
        acc += warped * wt
        w_sum += wt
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
# 9-SCENE OPTIMUM 3D KINETIC TYPOGRAPHY + HYBRID HERO TIMELINE (11.111s @ 60FPS)
# ==============================================================================
def render_frame(fi):
    _init_assets()
    t = fi / FPS
    T = _G['T']
    hdr = _G['void_bg'].copy()
    glow = np.zeros((H, W, 3), dtype=np.float32)

    # Beat pulse envelope (108.0 BPM -> 0.5556s per beat)
    beat_p = math.exp(-((t % BEAT) * 10.5))
    zoom_blur = 0.0
    rgb_split = 0
    sdx, sdy = 0.0, 0.0

    # ==========================================================================
    # SCENE 1 (0.000 - 0.650s): 3D EXTRUDED OPTIMUM ∞ LOGO + DUAL KINETIC RINGS
    # ==========================================================================
    if t < 0.650:
        u = clamp01(t / 0.650)
        tz_cam = 1480.0 - 240.0 * ease_out_cubic(u) - 180.0 * ease_in_cubic(clamp01((t - 0.48) / 0.17))
        draw_hyperspace_tunnel(glow, t, speed=950.0, streak_len=95.0, intensity=0.55 + 0.55 * u)

        # Giant hollow wireframe OPTIMUM behind rings (exact reference shot_001 motif!)
        draw_3d_extruded_mask(hdr, glow, T['wf_optimum'], 0.0, -25.0, tz_cam + 320.0,
                              ry=-8.0 + 14.0 * u, scale=1.22, face_col=C_CYAN * 0.45 + C_WHITE * 0.30,
                              extrude_depth=0.0, n_slices=1, alpha=0.42, glow_str=0.35)

        # Outer Chrome-White Dashed Tech Ring (spinning CW) + Glossy Floor Reflection!
        draw_3d_ring(hdr, glow, _G['ring_dash'], 0.0, -35.0, tz_cam + 65.0,
                     rx=8.0, ry=-12.0 + 22.0 * u, rz=t * 95.0, scale=0.96,
                     col_rgb=C_CHROME, alpha=0.90, glow_str=0.55, mirror_floor_y=360.0, mirror_alpha=0.28)

        # Inner Blazing Cyber-Lime OPTIMUM Kinetic Text Ring (spinning CCW) + Mirror Floor!
        draw_3d_ring(hdr, glow, _G['ring_optimum'], 0.0, -35.0, tz_cam + 20.0,
                     rx=8.0, ry=-12.0 + 22.0 * u, rz=-t * 135.0, scale=0.92,
                     col_rgb=C_LIME, alpha=0.98, glow_str=0.92, mirror_floor_y=360.0, mirror_alpha=0.34)

        # Center 3D Extruded Metallic OPTIMUM ∞ Logo rotating cleanly in 3D space!
        ry_logo = -26.0 + 48.0 * ease_in_out_cubic(u)
        sc_logo = 0.72 * ease_out_back(clamp01(t / 0.28), s=1.2) * (1.0 + 0.05 * beat_p)
        draw_3d_extruded_logo(hdr, glow, _G['logo'], 0.0, -35.0, tz_cam - 45.0,
                              rx=4.0, ry=ry_logo, rz=math.sin(t * 5.0) * 3.0,
                              scale=sc_logo, extrude_depth=78.0, n_slices=12,
                              side_tint=C_CYAN * 0.55 + C_CHROME * 0.45, glow_str=0.40,
                              mirror_floor_y=360.0, mirror_alpha=0.35, sheen_u=u * 1.4 - 0.1)

        add_hdr_anamorphic_flare(glow, W * 0.5, H * 0.47, 95.0, C_CYAN * 0.6 + C_LIME * 0.5, intensity=0.85 * (1.0 - 0.3 * u))
        if t > 0.50:
            zoom_blur = ease_in_cubic((t - 0.50) / 0.15) * 0.85
            rgb_split = int(12 * zoom_blur)

    # ==========================================================================
    # SCENE 2 (0.650 - 1.550s): DUAL 3D AD-LIB BLOCK SLAMS ("GO!" -> "now" LASER)
    # ==========================================================================
    elif t < 1.550:
        tl = t - 0.650
        if tl < 0.400:
            # 0.65-1.05s: Electric Violet-Cyan 3D "GO!" Slam!
            u = clamp01(tl / 0.400)
            draw_hyperspace_tunnel(glow, t, speed=2400.0, streak_len=190.0, intensity=1.15)
            tz = 1020.0 + 180.0 * (1.0 - ease_out_expo(u * 2.2)) - 220.0 * ease_in_cubic(clamp01((u - 0.65) / 0.35))
            draw_3d_extruded_mask(hdr, glow, T['go'], 0.0, -35.0, tz,
                                  rx=6.0, ry=-18.0 + 26.0 * u, rz=-4.0 + 6.0 * u,
                                  scale=1.32, face_col=C_VIOLET * 0.45 + C_CYAN * 0.85,
                                  side_col=C_VIOLET * 0.85, rim_col=C_WHITE,
                                  extrude_depth=110.0, n_slices=14, glow_str=0.82,
                                  mirror_floor_y=310.0, mirror_alpha=0.38)
            add_hdr_anamorphic_flare(glow, W * 0.5, H * 0.46, 130.0 * math.exp(-tl * 4.0), C_VIOLET * 0.6 + C_CYAN * 0.6, intensity=1.55)
            sdx, sdy = cam_shake(tl, amp=18.0, decay=20.0, seed=2)
            rgb_split = int(14 * math.exp(-tl * 9.0))
        else:
            # 1.05-1.55s: Chunky Cyber-Lime 3D "now" slamming onto glowing horizontal lime laser -> RADIAL WARP BURST!
            dt = tl - 0.400
            u = clamp01(dt / 0.500)
            draw_hyperspace_tunnel(glow, t, speed=2600.0, streak_len=210.0, intensity=0.95 + 0.8 * ease_in_cubic(u))
            # Blazing Horizontal Cyber-Lime Laser Horizon!
            draw_neon_laser(glow, (0, 675), (W, 675), C_LIME, thick=6.5, intensity=1.75)
            bounce_y = -210.0 * (1.0 - ease_out_back(clamp01(dt / 0.16), s=1.4))
            tz = 1080.0 - 480.0 * ease_in_cubic(clamp01((dt - 0.30) / 0.20))
            draw_3d_extruded_mask(hdr, glow, T['now'], 0.0, 15.0 + bounce_y, tz,
                                  rx=4.0, ry=16.0 - 24.0 * u, rz=-2.5,
                                  scale=1.35, face_col=C_LIME, side_col=C_LIME * 0.42 + C_CYAN * 0.18,
                                  rim_col=C_WHITE, extrude_depth=115.0, n_slices=14, glow_str=0.85,
                                  mirror_floor_y=215.0, mirror_alpha=0.40)
            if dt > 0.26:
                zb = ease_in_cubic((dt - 0.26) / 0.24)
                zoom_blur = zb * 1.15
                rgb_split = int(16 * zb)
            sdx, sdy = cam_shake(dt, amp=20.0, decay=20.0, seed=3)

    # ==========================================================================
    # SCENE 3 (1.550 - 2.850s): CHAPTER "01 — BEYOND" STACKED 3D PERSPECTIVE + MIRROR FLOOR
    # ==========================================================================
    elif t < 2.850:
        tl = t - 1.550
        u = clamp01(tl / 1.300)
        draw_hyperspace_tunnel(glow, t, speed=1100.0, streak_len=95.0, intensity=0.45)

        # Sweeping 3D camera orbit across the stacked 3D words (exact reference 02.45s vibe!)
        cam_ry = -22.0 + 36.0 * ease_in_out_cubic(u)
        cam_rx = 7.0 - 4.0 * u
        cam_rz = -3.5 + 5.0 * u
        tz_base = 1360.0 - 200.0 * ease_out_cubic(clamp01(tl / 0.35)) - 260.0 * ease_in_cubic(clamp01((tl - 1.05) / 0.25))

        # Twin Electric-Cyan Floor Laser Lines underneath stack!
        draw_neon_laser(glow, (0, 748), (W, 835), C_CYAN * 0.8 + C_VIOLET * 0.4, thick=3.5, intensity=1.25)
        draw_neon_laser(glow, (0, 792), (W, 890), C_CYAN, thick=2.2, intensity=0.95)

        # Chapter Index Tag top-right ("01 — BEYOND") with generous breathing room above BEYOND!
        draw_3d_extruded_mask(hdr, glow, T['ch01'], 470.0, -355.0, tz_base + 40.0,
                              rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=1.00,
                              face_col=C_WHITE, extrude_depth=16.0, n_slices=4, glow_str=0.45)

        # Staggered word slam entrances on beat subdivisions!
        p1 = ease_out_back(clamp01(tl / 0.18), s=1.2)
        p2 = ease_out_back(clamp01((tl - 0.14) / 0.18), s=1.2)
        p3 = ease_out_back(clamp01((tl - 0.30) / 0.18), s=1.25)
        p4 = ease_out_back(clamp01((tl - 0.46) / 0.20), s=1.35)

        # Line 1: "BEYOND" (Chunky Chrome White 3D)
        draw_3d_extruded_mask(hdr, glow, T['they_cant'], -145.0, -215.0, tz_base + (1.0 - p1) * 450.0,
                              rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=1.04 * p1,
                              face_col=C_WHITE, side_col=C_CYAN * 0.38 + C_CHROME * 0.30, rim_col=C_ICE,
                              extrude_depth=88.0, n_slices=12, alpha=clamp01(tl / 0.08), glow_str=0.48)

        # Line 2: "EVERY" cleanly left + slanted Cyber-Lime "zero limits" cleanly right (ZERO overlap!)
        if tl >= 0.12:
            draw_3d_extruded_mask(hdr, glow, T['every'], -285.0, -22.0, tz_base - 15.0 + (1.0 - p2) * 420.0,
                                  rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=0.98 * p2,
                                  face_col=C_CHROME, side_col=C_VIOLET * 0.35 + C_CYAN * 0.25, rim_col=C_WHITE,
                                  extrude_depth=86.0, n_slices=12, alpha=clamp01((tl - 0.12) / 0.08), glow_str=0.45)
        if tl >= 0.28:
            draw_3d_extruded_mask(hdr, glow, T['limit_it'], 365.0, -24.0, tz_base - 35.0,
                                  rx=cam_rx, ry=cam_ry, rz=cam_rz - 3.0, scale=0.98 * p3,
                                  face_col=C_LIME, side_col=C_LIME * 0.40, rim_col=C_WHITE,
                                  extrude_depth=45.0, n_slices=8, alpha=clamp01((tl - 0.28) / 0.08), glow_str=0.82)

        # Line 3: Blazing Electric Cyan "LIMITS." + Crisp Glossy Mirror Floor Reflection!!
        if tl >= 0.44:
            draw_3d_extruded_mask(hdr, glow, T['limits'], -25.0, 178.0, tz_base - 55.0 + (1.0 - p4) * 380.0,
                                  rx=cam_rx, ry=cam_ry, rz=cam_rz, scale=1.12 * p4,
                                  face_col=C_CYAN, side_col=C_VIOLET * 0.55 + C_CYAN * 0.35, rim_col=C_WHITE,
                                  extrude_depth=96.0, n_slices=13, alpha=clamp01((tl - 0.44) / 0.08), glow_str=0.88,
                                  mirror_floor_y=335.0, mirror_alpha=0.42)
            sdx, sdy = cam_shake(tl - 0.44, amp=15.0, decay=18.0, seed=4)
            if tl < 0.62:
                add_hdr_anamorphic_flare(glow, W * 0.48, H * 0.64, 115.0 * math.exp(-(tl - 0.44) * 8.0), C_CYAN, intensity=1.45)

        if tl > 1.08:
            zb = ease_in_cubic((tl - 1.08) / 0.22)
            zoom_blur = zb * 1.05
            rgb_split = int(14 * zb)

    # ==========================================================================
    # SCENE 4 (2.850 - 4.450s): HYPERSPACE 3D WARP TUNNEL + TUMBLING WORDS -> DIAGONAL LASER "02"
    # ==========================================================================
    elif t < 4.450:
        tl = t - 2.850
        if tl < 1.000:
            # 2.85-3.85s: Full-Throttle 3D Hyperspace Tunnel with tumbling glowing 3D blocks rushing past camera!
            u = clamp01(tl / 1.000)
            draw_hyperspace_tunnel(glow, t, speed=3600.0, streak_len=280.0, intensity=1.55, cam_roll=tl * 26.0)
            # Word 1: "SPEED" flying right past camera left-to-front
            if tl < 0.55:
                w1 = clamp01(tl / 0.55)
                tz1 = 2250.0 - 1850.0 * ease_in_cubic(w1)
                draw_3d_extruded_mask(hdr, glow, T['speed'], -240.0 + 320.0 * w1, -60.0 + 40.0 * w1, max(350.0, tz1),
                                      rx=-14.0 + 32.0 * w1, ry=35.0 - 70.0 * w1, rz=-18.0 + 36.0 * w1,
                                      scale=1.35, face_col=C_WHITE, side_col=C_CYAN * 0.65,
                                      extrude_depth=95.0, n_slices=10, alpha=math.sin(w1 * math.pi) ** 0.45, glow_str=0.95)
            # Word 2: "UNSTOPPABLE" rushing past right-to-front in blazing Cyber Lime!
            if tl >= 0.35:
                w2 = clamp01((tl - 0.35) / 0.65)
                tz2 = 2300.0 - 1900.0 * ease_in_cubic(w2)
                draw_3d_extruded_mask(hdr, glow, T['no_fear'], 220.0 - 260.0 * w2, 75.0 - 90.0 * w2, max(350.0, tz2),
                                      rx=16.0 - 28.0 * w2, ry=-32.0 + 64.0 * w2, rz=14.0 - 28.0 * w2,
                                      scale=1.25, face_col=C_LIME, side_col=C_CYAN * 0.55,
                                      extrude_depth=90.0, n_slices=10, alpha=math.sin(w2 * math.pi) ** 0.45, glow_str=1.05)
            # Swirling central warp flare
            add_hdr_anamorphic_flare(glow, W * 0.5, H * 0.5, 110.0, C_CYAN * 0.5 + C_VIOLET * 0.6, intensity=1.0 + 0.5 * math.sin(tl * 18.0))
            zoom_blur = 0.58 + 0.32 * math.sin(u * math.pi)
            rgb_split = int(12 * math.sin(u * math.pi))
        else:
            # 3.85-4.45s: Chapter "02 — POWER" Diagonal Electric-Violet/Cyan Laser Slice (exact 03.85s motif!)
            dt = tl - 1.000
            u = clamp01(dt / 0.600)
            draw_hyperspace_tunnel(glow, t, speed=2200.0, streak_len=175.0, intensity=0.85)
            # Blazing steep diagonal laser divider cutting vertically-tilted across screen!
            lx_top = 690.0 - 110.0 * u
            draw_neon_laser(glow, (lx_top, -40), (lx_top + 195.0, H + 40), C_VIOLET * 0.55 + C_CYAN * 0.75, thick=5.5, intensity=1.85)
            tz_s = 1180.0 - 280.0 * ease_in_cubic(clamp01((dt - 0.38) / 0.22))
            p_in = ease_out_back(clamp01(dt / 0.20), s=1.25)
            draw_3d_extruded_mask(hdr, glow, T['ch02'], 380.0, -210.0, tz_s,
                                  ry=-16.0 + 18.0 * u, rz=-5.0, scale=1.05, face_col=C_CYAN, extrude_depth=18.0, n_slices=4, glow_str=0.65)
            draw_3d_extruded_mask(hdr, glow, T['speed'], 165.0, -20.0, tz_s - 35.0,
                                  rx=5.0, ry=-20.0 + 28.0 * u, rz=-4.0, scale=1.25 * p_in,
                                  face_col=C_WHITE, side_col=C_VIOLET * 0.65, rim_col=C_CYAN,
                                  extrude_depth=96.0, n_slices=12, glow_str=0.72, mirror_floor_y=275.0, mirror_alpha=0.35)
            sdx, sdy = cam_shake(dt, amp=16.0, decay=18.0, seed=5)
            if dt > 0.42:
                zoom_blur = ease_in_cubic((dt - 0.42) / 0.18) * 0.95

    # ==========================================================================
    # SCENE 5 (4.450 - 5.250s): "POWER." LOCKED INSIDE ROTATING 3D KINETIC TEXT RING
    # ==========================================================================
    elif t < 5.250:
        tl = t - 4.450
        u = clamp01(tl / 0.800)
        draw_hyperspace_tunnel(glow, t, speed=1400.0, streak_len=110.0, intensity=0.65)
        tz = 1320.0 - 150.0 * ease_out_cubic(clamp01(tl / 0.25)) - 220.0 * ease_in_cubic(clamp01((tl - 0.60) / 0.20))

        # Rotating White/Lime Kinetic Ring ("BUILT DIFFERENT • PURE POWER • OPTIMUM •") + Mirror Floor!
        draw_3d_ring(hdr, glow, _G['ring_power'], 0.0, -25.0, tz + 70.0,
                     rx=10.0, ry=14.0 - 28.0 * u, rz=tl * 165.0, scale=1.02,
                     col_rgb=C_LIME * 0.65 + C_WHITE * 0.45, alpha=0.95, glow_str=0.80,
                     mirror_floor_y=365.0, mirror_alpha=0.32)

        # Center Blazing Electric Cyan 3D "POWER." with Anamorphic Core Flare!
        p_in = ease_out_back(clamp01(tl / 0.22), s=1.3)
        draw_3d_extruded_mask(hdr, glow, T['power_dot'], 0.0, -15.0, tz - 45.0,
                              rx=5.0, ry=14.0 - 28.0 * u, rz=-2.5 + 5.0 * u, scale=1.22 * p_in,
                              face_col=C_CYAN, side_col=C_VIOLET * 0.72, rim_col=C_WHITE,
                              extrude_depth=105.0, n_slices=13, glow_str=0.92,
                              mirror_floor_y=365.0, mirror_alpha=0.40)

        add_hdr_anamorphic_flare(glow, W * 0.5, H * 0.48, 125.0 * (0.65 + 0.5 * math.exp(-tl * 5.0)),
                                 C_CYAN * 0.8 + C_VIOLET * 0.4, intensity=1.45)
        sdx, sdy = cam_shake(tl, amp=17.0, decay=18.0, seed=6)
        rgb_split = int(12 * math.exp(-tl * 8.0))

    # ==========================================================================
    # SCENE 6 (5.250 - 7.700s): LASER BOUNCE "next!" -> HYBRID 3D HERO DROP -> GIANT "unreal"
    # ==========================================================================
    elif t < 7.700:
        tl = t - 5.250
        if tl < 0.650:
            # 5.25-5.90s: Glowing Cyber-Lime "next!" bouncing off horizontal lime laser -> giant Chrome "GEN"!
            u = clamp01(tl / 0.650)
            draw_hyperspace_tunnel(glow, t, speed=1500.0, streak_len=120.0, intensity=0.55)
            draw_neon_laser(glow, (0, 560), (W, 560), C_LIME, thick=6.0, intensity=1.80)
            p_n = ease_out_back(clamp01(tl / 0.20), s=1.35)
            draw_3d_extruded_mask(hdr, glow, T['next_bang'], 0.0, -115.0 - 60.0 * (1.0 - p_n), 1160.0,
                                  ry=-10.0 + 18.0 * u, scale=1.18 * p_n, face_col=C_LIME,
                                  side_col=C_LIME * 0.42, rim_col=C_WHITE, extrude_depth=75.0, n_slices=10, glow_str=0.95)
            if tl >= 0.26:
                pg = ease_out_expo(clamp01((tl - 0.26) / 0.22))
                draw_3d_extruded_mask(hdr, glow, T['gen'], 0.0, 145.0, 1120.0 + (1.0 - pg) * 350.0,
                                      ry=-8.0 + 14.0 * u, scale=1.35, face_col=C_WHITE,
                                      side_col=C_CYAN * 0.55, rim_col=C_ICE, extrude_depth=95.0, n_slices=12,
                                      alpha=clamp01((tl - 0.26) / 0.07), glow_str=0.72, mirror_floor_y=335.0, mirror_alpha=0.32)
            sdx, sdy = cam_shake(tl, amp=14.0, decay=18.0, seed=7)

        elif tl < 1.400:
            # 5.90-6.65s: >>> HYBRID 3D OPTIMUM HERO DROP ("03 — NEXT-GEN" / "BUILT DIFFERENT") <<<
            dt = tl - 0.650
            u = clamp01(dt / 0.750)
            draw_hyperspace_tunnel(glow, t, speed=2800.0, streak_len=230.0, intensity=1.15)
            # Diagonal Electric Plasma Slash Beam cutting behind the leaping hero!
            ep_s = ease_out_expo(clamp01(dt / 0.28))
            draw_neon_laser(glow, (-80, 860), (-80 + 2150 * ep_s, 860 - 650 * ep_s), C_CYAN * 0.7 + C_LIME * 0.5, thick=9.0 * (1.0 - 0.35 * u), intensity=1.95)

            # Massive 3D Extruded "BUILT" (White) + "DIFFERENT" (Electric Cyan-Violet) framed cleanly on Left 60% (ZERO edge clipping, ZERO hero overlap!)
            p_b = ease_out_back(clamp01(dt / 0.22), s=1.2)
            cam_ry = -12.0 + 18.0 * u
            draw_3d_extruded_mask(hdr, glow, T['ch03'], -395.0, -285.0, 1340.0,
                                  ry=cam_ry, scale=0.98, face_col=C_LIME, extrude_depth=14.0, n_slices=4, glow_str=0.65)
            draw_3d_extruded_mask(hdr, glow, T['built'], -365.0, -110.0, 1320.0,
                                  rx=4.0, ry=cam_ry, scale=0.96 * p_b, face_col=C_WHITE,
                                  side_col=C_CYAN * 0.45, rim_col=C_ICE, extrude_depth=84.0, n_slices=12, glow_str=0.55)
            draw_3d_extruded_mask(hdr, glow, T['different'], -295.0, 88.0, 1290.0,
                                  rx=4.0, ry=cam_ry, scale=0.82 * p_b, face_col=C_CYAN * 0.85 + C_VIOLET * 0.35,
                                  side_col=C_VIOLET * 0.72, rim_col=C_WHITE, extrude_depth=88.0, n_slices=12,
                                  glow_str=0.78, mirror_floor_y=320.0, mirror_alpha=0.38)

            # Spotless 0%-Halo 3D Optimum Hero (`pose_slash`) bursting cleanly on Right 40% IN FRONT of background beam!
            h_ep = ease_out_expo(clamp01(dt / 0.32))
            hx = 1710.0 - 255.0 * h_ep - 32.0 * u
            hy = 615.0 - 95.0 * h_ep - 16.0 * u
            for sub_i in range(3):
                sub_dt = max(0.0, dt - sub_i * 0.012)
                se = ease_out_expo(clamp01(sub_dt / 0.32))
                w_a = 0.98 if sub_i == 0 else (0.24 / (sub_i + 0.4))
                tint = C_WHITE if sub_i == 0 else (C_CYAN * 0.8 + C_WHITE * 0.25)
                composite_sprite_2d(hdr, _G['pose_slash'], 1710.0 - 255.0 * se - 32.0 * u, 615.0 - 95.0 * se - 16.0 * u,
                                    target_h=625, rot_deg=-7.0 + 3.0 * u, alpha=w_a, rim_tint=tint,
                                    floor_reflect_y=860 if sub_i == 0 else None)
            # Crackling Cyan-Lime electricity dancing right along hero's raised cyber blade!
            rng_h = np.random.default_rng(int(t * 24) * 31 + 590)
            for k in range(3):
                draw_fractal_lightning(glow, (hx + 10, hy - 50), (hx + 275, hy - 225), rng_h,
                                       C_CYAN if k % 2 == 0 else C_LIME, intensity=1.40, disp=22.0, depth=4, thickness=1, branch_prob=0.35)
            add_hdr_anamorphic_flare(glow, hx + 55, hy - 72, 115.0 * math.exp(-dt * 4.5), C_CYAN * 0.7 + C_LIME * 0.5, intensity=1.45, angle_deg=-18.0)
            sdx, sdy = cam_shake(dt, amp=20.0, decay=18.0, seed=8)
            rgb_split = int(15 * math.exp(-dt * 7.5))
            if dt > 0.56:
                zoom_blur = ease_in_cubic((dt - 0.56) / 0.19) * 0.85

        else:
            # 6.65-7.70s: GIANT BLAZING CYBER-LIME 3D "unreal" + "always" + ROTATING LIME RING + HUGE MIRROR FLOOR!
            dt = tl - 1.400
            u = clamp01(dt / 1.050)
            draw_hyperspace_tunnel(glow, t, speed=1150.0, streak_len=105.0, intensity=0.50)
            tz = 1280.0 - 180.0 * ease_out_cubic(clamp01(dt / 0.30)) - 260.0 * ease_in_cubic(clamp01((dt - 0.82) / 0.23))
            cam_ry = 16.0 - 30.0 * ease_in_out_cubic(u)

            # Giant Glowing Cyber-Lime Circular Kinetic Text Ring ("UNREAL • NEXT GEN • OPTIMUM •") behind!
            draw_3d_ring(hdr, glow, _G['ring_unreal'], 25.0, -35.0, tz + 140.0,
                         rx=6.0, ry=cam_ry, rz=-dt * 125.0, scale=1.18,
                         col_rgb=C_LIME, alpha=0.88, glow_str=0.88, mirror_floor_y=360.0, mirror_alpha=0.28)

            # Stacked crisp White "always" above giant glowing Cyber-Lime 3D "unreal" (exact 07.35s "aku selalu fresh" vibe!)
            p_u = ease_out_back(clamp01(dt / 0.22), s=1.25)
            draw_3d_extruded_mask(hdr, glow, T['always'], -45.0, -185.0, tz - 15.0,
                                  rx=5.0, ry=cam_ry, scale=1.08 * p_u, face_col=C_WHITE,
                                  side_col=C_CYAN * 0.45, extrude_depth=55.0, n_slices=9, glow_str=0.68)
            draw_3d_extruded_mask(hdr, glow, T['unreal'], 0.0, 25.0, tz - 55.0,
                                  rx=5.0, ry=cam_ry, scale=1.32 * p_u * (1.0 + 0.04 * beat_p),
                                  face_col=C_LIME, side_col=C_LIME * 0.45 + C_CYAN * 0.20, rim_col=C_WHITE,
                                  extrude_depth=115.0, n_slices=14, glow_str=1.05,
                                  mirror_floor_y=265.0, mirror_alpha=0.48)
            add_hdr_anamorphic_flare(glow, W * 0.5, H * 0.50, 145.0 * (0.65 + 0.45 * math.exp(-dt * 4.5)), C_LIME, intensity=1.25)
            sdx, sdy = cam_shake(dt, amp=16.0, decay=18.0, seed=9)
            if dt > 0.82:
                zb = ease_in_cubic((dt - 0.82) / 0.23)
                zoom_blur = zb * 1.10
                rgb_split = int(14 * zb)

    # ==========================================================================
    # SCENE 7 (7.700 - 8.750s): WARP -> SYMMETRICAL 3D MIRROR TYPOGRAPHY ("ZERO / in the / LIMITS")
    # ==========================================================================
    elif t < 8.750:
        tl = t - 7.700
        u = clamp01(tl / 1.050)
        draw_hyperspace_tunnel(glow, t, speed=3100.0 if tl < 0.30 else 1350.0, streak_len=240.0 if tl < 0.30 else 115.0, intensity=1.25 if tl < 0.30 else 0.55)

        if tl < 0.26:
            # High-speed warp transition into symmetrical mirror showcase (exact 07.70-08.05s beat!)
            zoom_blur = 0.95 * (1.0 - tl / 0.26)
            rgb_split = int(16 * (1.0 - tl / 0.26))
            add_hdr_anamorphic_flare(glow, W * 0.5, H * 0.5, 130.0, C_CYAN, intensity=1.35)
        else:
            dt = tl - 0.26
            um = clamp01(dt / 0.79)
            tz = 1320.0 - 210.0 * ease_out_cubic(clamp01(dt / 0.28)) - 220.0 * ease_in_cubic(clamp01((dt - 0.58) / 0.21))
            cam_ry = -12.0 + 24.0 * ease_in_out_cubic(um)
            p_m = ease_out_back(clamp01(dt / 0.20), s=1.2)

            # Top Inverted Mirror Reflection of "ZERO" with clean separation gap (ZERO letter collision!)
            draw_3d_extruded_mask(hdr, glow, T['zero'][::-1, :], 0.0, -355.0, tz + 45.0,
                                  rx=-6.0, ry=cam_ry, scale=1.08 * p_m, face_col=C_CYAN * 0.45 + C_WHITE * 0.28,
                                  extrude_depth=24.0, n_slices=4, alpha=0.34, glow_str=0.36)
            # Crisp glowing "ZERO"
            draw_3d_extruded_mask(hdr, glow, T['zero'], 0.0, -135.0, tz - 15.0,
                                  rx=4.0, ry=cam_ry, scale=1.12 * p_m, face_col=C_WHITE,
                                  side_col=C_CYAN * 0.45, rim_col=C_ICE, extrude_depth=84.0, n_slices=11, glow_str=0.65)
            # Center glowing Cyber-Lime italic "in the"
            draw_3d_extruded_mask(hdr, glow, T['in_the'], 0.0, 10.0, tz - 45.0,
                                  rx=4.0, ry=cam_ry, scale=1.06 * p_m, face_col=C_LIME,
                                  side_col=C_LIME * 0.45, extrude_depth=36.0, n_slices=6, glow_str=0.85)
            # Massive Chrome-Cyan "LIMITS" + Crisp Inverted Mirror Floor Reflection!
            draw_3d_extruded_mask(hdr, glow, T['limits_big'], 0.0, 175.0, tz - 30.0,
                                  rx=4.0, ry=cam_ry, scale=1.22 * p_m, face_col=C_CHROME,
                                  side_col=C_CYAN * 0.52, rim_col=C_WHITE, extrude_depth=96.0, n_slices=12,
                                  glow_str=0.70, mirror_floor_y=340.0, mirror_alpha=0.45)
            sdx, sdy = cam_shake(dt, amp=15.0, decay=18.0, seed=10)
            if dt > 0.58:
                zb = ease_in_cubic((dt - 0.58) / 0.21)
                zoom_blur = zb * 1.15
                rgb_split = int(16 * zb)

    # ==========================================================================
    # SCENE 8 (8.750 - 9.800s): CLIMAX STACKED 3D HEADLINES ("PRECISION / OPTIMUM / pure power")
    # ==========================================================================
    elif t < 9.800:
        tl = t - 8.750
        u = clamp01(tl / 1.050)
        draw_hyperspace_tunnel(glow, t, speed=2200.0, streak_len=165.0, intensity=0.85)
        tz = 1320.0 - 180.0 * ease_out_cubic(clamp01(tl / 0.26)) - 260.0 * ease_in_cubic(clamp01((tl - 0.82) / 0.23))
        cam_ry = 18.0 - 36.0 * ease_in_out_cubic(u)
        cam_rz = -3.5 + 7.0 * u

        # Giant Glowing Abyssal-Violet & Cyan Concentric Kinetic Text Ring behind Climax Stack (exact 09.45s vibe!)
        draw_3d_ring(hdr, glow, _G['ring_climax'], 0.0, -25.0, tz + 150.0,
                     rx=8.0, ry=cam_ry, rz=tl * 155.0, scale=1.24,
                     col_rgb=C_VIOLET * 0.62 + C_CYAN * 0.65, alpha=0.92, glow_str=0.90,
                     mirror_floor_y=365.0, mirror_alpha=0.30)

        p1 = ease_out_back(clamp01(tl / 0.18), s=1.2)
        p2 = ease_out_back(clamp01((tl - 0.12) / 0.20), s=1.3)
        p3 = ease_out_back(clamp01((tl - 0.26) / 0.20), s=1.25)

        # Row 1: Chrome-White "PRECISION" (crisp vertical separation!)
        draw_3d_extruded_mask(hdr, glow, T['precision'], -35.0, -242.0, tz + 15.0,
                              rx=5.0, ry=cam_ry, rz=cam_rz, scale=1.06 * p1,
                              face_col=C_WHITE, side_col=C_CYAN * 0.45, rim_col=C_ICE,
                              extrude_depth=88.0, n_slices=12, glow_str=0.58)
        # Row 2: Blazing Electric Cyan "OPTIMUM" (hero climax center!)
        if tl >= 0.10:
            draw_3d_extruded_mask(hdr, glow, T['optimum_hero'], 0.0, -16.0, tz - 50.0,
                                  rx=5.0, ry=cam_ry, rz=cam_rz, scale=1.20 * p2 * (1.0 + 0.04 * beat_p),
                                  face_col=C_CYAN, side_col=C_VIOLET * 0.72, rim_col=C_WHITE,
                                  extrude_depth=110.0, n_slices=14, alpha=clamp01((tl - 0.10) / 0.06), glow_str=0.92,
                                  mirror_floor_y=355.0, mirror_alpha=0.30)
        # Row 3: Glowing Cyber-Lime italic "pure power" + Mirror Floor Reflection (cleanly below OPTIMUM!)
        if tl >= 0.24:
            draw_3d_extruded_mask(hdr, glow, T['smooth_pwr'], -95.0, 205.0, tz - 25.0,
                                  rx=5.0, ry=cam_ry, rz=cam_rz, scale=1.12 * p3,
                                  face_col=C_LIME, side_col=C_LIME * 0.42, rim_col=C_WHITE,
                                  extrude_depth=56.0, n_slices=9, alpha=clamp01((tl - 0.24) / 0.08), glow_str=0.88,
                                  mirror_floor_y=335.0, mirror_alpha=0.42)

        add_hdr_anamorphic_flare(glow, W * 0.5, H * 0.48, 130.0 * math.exp(-tl * 4.2), C_CYAN * 0.7 + C_VIOLET * 0.5, intensity=1.55)
        sdx, sdy = cam_shake(tl, amp=18.0, decay=18.0, seed=11)
        rgb_split = int(14 * math.exp(-tl * 7.0))
        if tl > 0.84:
            zb = ease_in_cubic((tl - 0.84) / 0.21)
            zoom_blur = zb * 1.15
            rgb_split = max(rgb_split, int(16 * zb))

    # ==========================================================================
    # SCENE 9 (9.800 - 11.111s): HYBRID OPTIMUM NEON WRITE-ON SIGNATURE + 3D ∞ LOGO + HERO!
    # ==========================================================================
    else:
        tl = t - 9.800
        u = clamp01(tl / 1.311)

        # Gentle sparkling dark obsidian particle field (exact 10.15-10.85s clean dark luxury outro!)
        rng_p = np.random.default_rng(980)
        for k in range(48):
            px = (rng_p.uniform(0, W) + tl * rng_p.uniform(-22, 22)) % W
            py = (rng_p.uniform(0, H) - tl * rng_p.uniform(18, 52)) % H
            pr = max(1, int(rng_p.uniform(1.5, 3.8)))
            col = [C_CYAN, C_LIME, C_WHITE, C_VIOLET][k % 4] * (0.75 + 0.35 * math.sin(tl * 6.0 + k))
            cv2.circle(glow, (int(px), int(py)), pr, (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA)

        # Refined atmospheric cyan-lime aura centered lower on the neon cursive signature so chrome ∞ logo gleams razor-crisp!
        lx_c, ly_c = 1155.0, 625.0
        pad_a = 520
        x0 = max(0, int(lx_c - pad_a)); x1 = min(W, int(lx_c + pad_a))
        y0 = max(0, int(ly_c - pad_a)); y1 = min(H, int(ly_c + pad_a))
        dx_a = _G['gx'][y0:y1, x0:x1] - lx_c
        dy_a = _G['gy'][y0:y1, x0:x1] - ly_c
        rr_a = np.sqrt(dx_a * dx_a + dy_a * dy_a) + 1e-4
        win_a = np.clip(1.0 - (rr_a / float(pad_a - 25.0)) ** 2, 0.0, 1.0) ** 2.2
        aura = np.exp(-((rr_a / 260.0) ** 1.6)) * win_a * ease_out_cubic(clamp01(tl / 0.35))
        glow[y0:y1, x0:x1] += aura[:, :, None] * (C_LIME * 0.14 + C_CYAN * 0.16)[None, None, :]

        # 1. Left-Side: Spotless 3D Optimum Hero (`pose_hero`) sliding in cleanly with glossy mirror floor + subtle shoulder blade electricity!
        ent_h = ease_out_back(clamp01(tl / 0.38), s=1.08)
        hx = 435.0 - 85.0 * (1.0 - ent_h)
        breathe = 1.0 + 0.008 * math.sin(tl * 3.8)
        composite_sprite_2d(hdr, _G['pose_hero'], hx, 885, target_h=655 * breathe, anchor='bottom',
                            alpha=clamp01(tl / 0.16), floor_reflect_y=876)
        if tl > 0.22:
            rng_he = np.random.default_rng(int(t * 24) * 19 + 991)
            draw_fractal_lightning(glow, (hx + 78, 488), (hx + 252, 434), rng_he, C_CYAN, intensity=1.05, disp=16.0, depth=3, thickness=1, branch_prob=0.25)
            draw_fractal_lightning(glow, (hx + 85, 495), (hx + 248, 440), rng_he, C_LIME, intensity=0.95, disp=14.0, depth=3, thickness=1, branch_prob=0.20)

        # 2. Right-Center Top: Spaced Chrome Header "- POWERED BY -" + Gleaming 3D Extruded Metallic OPTIMUM ∞ Logo!
        if tl >= 0.06:
            ph = ease_out_cubic(clamp01((tl - 0.06) / 0.26))
            draw_3d_extruded_mask(hdr, glow, T['outro_hdr'], 195.0, -295.0, 1320.0,
                                  scale=0.95, face_col=C_CHROME, extrude_depth=10.0, n_slices=3, alpha=ph, glow_str=0.45)

        sc_l = 0.56 * (1.28 - 0.28 * ease_out_back(clamp01(tl / 0.32), s=1.22))
        draw_3d_extruded_logo(hdr, glow, _G['logo'], 195.0, -135.0, 1280.0,
                              rx=3.0, ry=math.sin(tl * 2.2) * 10.0, scale=sc_l,
                              extrude_depth=54.0, n_slices=10, alpha=clamp01(tl / 0.16),
                              side_tint=C_CYAN * 0.55 + C_CHROME * 0.45, glow_str=0.16, sheen_u=tl * 1.15 - 0.12)

        # 3. Right-Center Main: REAL-TIME ANIMATED GLOWING NEON CURSIVE WRITE-ON ("Optimum") + CURVED UNDERLINE SWEEP!
        #    Exact tribute to 10.15s -> 10.85s glowing neon-lime "nabel" write-on!
        w_prog = ease_in_out_cubic(clamp01((tl - 0.10) / 0.72))
        if w_prog > 0.01:
            sc_m = T['outro_script']
            sh_s, sw_s = sc_m.shape
            # Slanted organic calligraphy write-on reveal mask (left-to-right sweep)
            yy_s, xx_s = np.mgrid[0:sh_s, 0:sw_s].astype(np.float32)
            sweep_x = w_prog * (sw_s + 75.0) - 20.0 - (yy_s / float(sh_s)) * 55.0
            reveal = np.clip((sweep_x - xx_s) / 26.0, 0.0, 1.0)
            masked = sc_m * reveal

            # Place cleanly centered at (lx_c, 665) in screen space
            tw_s = int(sw_s * 0.94)
            th_s = int(sh_s * 0.94)
            rs_m = cv2.resize(masked, (tw_s, th_s), interpolation=cv2.INTER_AREA)
            ox_s = int(lx_c - tw_s * 0.5)
            oy_s = int(665 - th_s * 0.5)
            dx0, dy0 = max(0, ox_s), max(0, oy_s)
            dx1, dy1 = min(W, ox_s + tw_s), min(H, oy_s + th_s)
            if dx1 > dx0 and dy1 > dy0:
                sub_m = rs_m[dy0-oy_s:dy1-oy_s, dx0-ox_s:dx1-ox_s]
                # Rich Cyber-Lime to Electric-Cyan horizontal neon gradient + white-hot core!
                gx_n = np.linspace(0.0, 1.0, dx1 - dx0, dtype=np.float32)[None, :, None]
                neon_col = C_LIME[None, None, :] * (1.0 - 0.48 * gx_n) + C_CYAN[None, None, :] * (0.48 * gx_n)
                core_col = C_WHITE[None, None, :] * 0.55 + neon_col * 0.65
                a_s = sub_m[:, :, None]
                hdr[dy0:dy1, dx0:dx1] = hdr[dy0:dy1, dx0:dx1] * (1.0 - a_s * 0.92) + core_col * (a_s * 1.15)
                glow[dy0:dy1, dx0:dx1] += neon_col * (a_s * 1.38)

                # Glossy mirror reflection of the neon cursive "Optimum" on obsidian floor!
                ref_h = int(th_s * 0.42)
                ref_m = cv2.resize(rs_m[::-1, :], (tw_s, ref_h), interpolation=cv2.INTER_AREA)
                ref_m = cv2.GaussianBlur(ref_m, (0, 0), 6.5) * np.linspace(0.30, 0.0, ref_h, dtype=np.float32)[:, None]
                ry0 = 840
                ry1 = min(H, ry0 + ref_h)
                if ry1 > ry0:
                    sub_rm = ref_m[:ry1-ry0, dx0-ox_s:dx1-ox_s][:, :, None]
                    glow[ry0:ry1, dx0:dx1] += neon_col * (sub_rm * 0.95)

            # Blazing laser writing-pen spark riding the active ink tip while writing!
            if w_prog < 0.985:
                tip_x = ox_s + w_prog * tw_s * 0.92 + 25.0
                tip_y = 665.0 + math.sin(w_prog * 22.0) * 32.0
                add_hdr_anamorphic_flare(glow, tip_x, tip_y, 58.0, C_LIME * 0.6 + C_CYAN * 0.6, intensity=1.85, angle_deg=-8.0, cross_str=0.45)

        # 4. Sleek Sweeping Glowing Neon Curved Underline underneath "Optimum" (tl = 0.68 -> 1.12s)!
        ul_u = ease_out_cubic(clamp01((tl - 0.68) / 0.40))
        if ul_u > 0.01:
            n_seg = 48
            xs_u = np.linspace(lx_c - 340.0, lx_c - 340.0 + 680.0 * ul_u, n_seg)
            frac_u = np.linspace(0.0, ul_u, n_seg)
            ys_u = 772.0 + 18.0 * np.sin(frac_u * math.pi)
            pts_u = np.stack([xs_u, ys_u], axis=1).astype(np.int32)
            col_u = C_LIME * 0.65 + C_CYAN * 0.55
            cv2.polylines(glow, [pts_u], False, (float(col_u[0]*1.5), float(col_u[1]*1.5), float(col_u[2]*1.5)), 7, cv2.LINE_AA)
            cv2.polylines(glow, [pts_u], False, (1.8, 1.9, 1.9), 2, cv2.LINE_AA)
            # Glowing spark tip at end of underline sweep!
            add_hdr_anamorphic_flare(glow, float(xs_u[-1]), float(ys_u[-1]), 42.0 * (1.0 - 0.35 * ul_u), C_CYAN * 0.6 + C_LIME * 0.6, intensity=1.45, cross_str=0.35)

        sdx, sdy = cam_shake(tl, amp=11.0, decay=18.0, seed=12)

    # Apply multi-scale optical HDR bloom + optional explosive radial zoom blur + ACES Filmic finish!
    hdr = apply_hdr_bloom(hdr, glow, strength=0.92)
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
            ('01_Logo_Rings',     0.28),
            ('02_AdLib_GO',       0.78),
            ('03_Laser_NOW',      1.24),
            ('04_Ch01_Beyond',    2.25),
            ('05_Warp_Tunnel',    3.30),
            ('06_Ch02_Laser',     4.05),
            ('07_Ring_POWER',     4.82),
            ('08_Laser_NextGen',  5.66),
            ('09_Hero_Drop',      6.18),
            ('10_Giant_Unreal',   7.15),
            ('11_Mirror_Zero',    8.28),
            ('12_Climax_Optimum', 9.28),
            ('13_Outro_WriteOn', 10.35),
            ('14_Outro_Final',   10.92),
        ]
        thumbs = []
        for lbl, tt in tests:
            fi = min(int(round(tt * FPS)), TOTAL_FRAMES - 1)
            rgb = render_frame(fi)
            Image.fromarray(rgb, 'RGB').save(os.path.join(PREV_DIR, f'{lbl}.png'))
            th = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), (480, 270), interpolation=cv2.INTER_AREA)
            cv2.rectangle(th, (0, 0), (265, 24), (0, 0, 0), -1)
            cv2.putText(th, f'{lbl} ({tt:.2f}s)', (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (140, 255, 65), 1, cv2.LINE_AA)
            thumbs.append(th)
        cols, rows = 4, 4
        grid = np.zeros((rows * 270, cols * 480, 3), dtype=np.uint8)
        for i, th in enumerate(thumbs):
            r, c = divmod(i, cols)
            grid[r*270:(r+1)*270, c*480:(c+1)*480] = th
        out_p = os.path.join(PREV_DIR, 'CHECKPOINT2_KINETIC3D_14_PREVIEWS.jpg')
        cv2.imwrite(out_p, grid, [cv2.IMWRITE_JPEG_QUALITY, 94])
        print('Saved', out_p)
        return

    t0 = time.time()
    print(f'Rendering {TOTAL_FRAMES} frames ({TOTAL_FRAMES/FPS:.3f}s @ {FPS:.0f}fps, {W}x{H}) with {args.workers} CPU-Safe workers...')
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
    print(f'DONE! Full HD 60fps VideoOnly -> {VIDEO_ONLY} in {time.time()-t0:.1f}s')


if __name__ == '__main__':
    main()
