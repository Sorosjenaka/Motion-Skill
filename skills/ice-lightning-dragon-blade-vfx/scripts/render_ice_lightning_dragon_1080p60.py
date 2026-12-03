import os, sys, math, time, argparse, subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image

# ==============================================================================
# OPTIMUM // ICE & LIGHTNING DRAGON EDITION V5 — FULL HD 1920x1080 @ 60.0 FPS (880 FRAMES)
# - 100% ZERO-DEFECT SURGICAL CUTOUTS: SOLID HANDLE GRIP + 0% BLACK RIM ON ∞ GUARD & HERO!
# - LIVE CRACKLING CYAN-LIME ELECTRICITY DANCING ALONG THE SWORD BLADE IN EVERY ACT!
# - ACT 1-2: ICE-LIGHTNING PLASMA STORM VORTEX (ZERO plain flat circular arcs!)
# - ACT 4: GLACIAL ICE BLAST & FREEZING CRYSTAL SPIKES IMMEDIATELY ON PORTAL OPENING (3.85s+)
#          & DRAGON EYE AWAKENING/BLINK (4.45-7.80s) -> FULL ICE + LIGHTNING OVERCHARGE (7.80-9.18s)!
# - ACT 6: PURE 3D METALLIC OPTIMUM LOGO ONLY (ZERO text, ZERO simple circles!) WITH
#          WINDOW-TAPERED VOLUMETRIC GOD-RAYS + EMBRACING ∞ LIGHTNING + 18 ICE SHARDS!
# - 100% DARK OBSIDIAN THEME | 100% CPU-Safe (4 Workers + FFmpeg -threads 4, 0% GPU!)
# ==============================================================================

W, H = 1920, 1080
FPS = 60.0
TOTAL_FRAMES = 880  # 14.667s exact match to 48kHz pro master audio!

BRAIN_DIR  = r'C:\Users\FATHUR\.gemini\antigravity\brain\1954b40c-e418-4f27-9f32-8ff40532e768'
AST_DIR    = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps'
WORK_DIR   = os.path.join(BRAIN_DIR, 'scratch', 'optimum_dark_60fps')
PREV_DIR   = os.path.join(WORK_DIR, 'previews_v5_ice_portal')
VIDEO_ONLY = os.path.join(WORK_DIR, 'Optimum_IceLightning_V5_1080p60_VideoOnly.mp4')
DRAGON_IMG = os.path.join(BRAIN_DIR, 'opt_living_dragon_eye_1795096208744.jpg')
os.makedirs(PREV_DIR, exist_ok=True)

# LINEAR HDR COLORS (RGB float32) — DEEP DARK OBSIDIAN + GLACIAL ICE + ELECTRIC CYAN + ACID LIME + DEEP VIOLET
C_VOID    = np.array([0.004, 0.007, 0.015], dtype=np.float32)
C_ICE     = np.array([0.55,  0.96,  1.00 ], dtype=np.float32)  # Glacial Ice-Dragon Blue-White
C_CYAN    = np.array([0.04,  0.92,  1.00 ], dtype=np.float32)  # Electric Plasma Cyan
C_EMERALD = np.array([0.14,  1.00,  0.54 ], dtype=np.float32)  # Cyber Emerald
C_LIME    = np.array([0.52,  1.00,  0.18 ], dtype=np.float32)  # Acid Sword Lime
C_VIOLET  = np.array([0.42,  0.18,  1.00 ], dtype=np.float32)  # Deep Abyssal Violet
C_WHITE   = np.array([1.00,  1.00,  1.00 ], dtype=np.float32)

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
        return np.concatenate([rgb, arr[:, :, 3:4]], axis=2)

    _G['pose_draw']  = load_rgba_lin('pose_draw.png')
    _G['pose_slash'] = load_rgba_lin('pose_slash.png')
    _G['pose_hero']  = load_rgba_lin('pose_hero.png')
    _G['sword']      = load_rgba_lin('cyber_sword.png')
    _G['sheath']     = load_rgba_lin('cyber_sheath_clean.png')
    _G['sheathed']   = load_rgba_lin('cyber_sheathed_flush.png')
    _G['logo']       = load_rgba_lin('optimum_logo.png')

    _G['sword_flip']    = _G['sword'][:, ::-1, :].copy()
    _G['sheath_flip']   = _G['sheath'][:, ::-1, :].copy()
    _G['sheathed_flip'] = _G['sheathed'][:, ::-1, :].copy()

    # 8K Living Ancient Cyber-Dragon Eye
    dg_raw = np.array(Image.open(DRAGON_IMG).convert('RGB'), dtype=np.float32) / 255.0
    dg_res = cv2.resize(dg_raw, (W, H), interpolation=cv2.INTER_CUBIC)
    _G['dragon_eye'] = np.power(np.clip(dg_res, 0.0, 1.0), 2.10) * 1.18

    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    _G['gx'] = gx
    _G['gy'] = gy

    # Deep dark obsidian luxury studio backdrop with subtle glossy floor horizon
    dx = (gx - W * 0.5) / (W * 0.50)
    dy = (gy - H * 0.44) / (H * 0.56)
    spot = np.exp(-(dx * dx + dy * dy) * 1.85)[:, :, None]
    bg_studio = C_VOID[None, None, :] + np.array([0.006, 0.017, 0.036], dtype=np.float32)[None, None, :] * spot
    fl_u = np.clip((gy - 842.0) / 238.0, 0.0, 1.0)[:, :, None]
    horizon_line = np.exp(-(((gy - 850.0) / 20.0) ** 2))[:, :, None] * spot
    bg_studio = bg_studio * (1.0 - 0.42 * fl_u) + np.array([0.005, 0.015, 0.028], dtype=np.float32)[None, None, :] * horizon_line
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
    _G['grain_pool'] = [rng_n.normal(0.0, 0.0052, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(16)]

    # Shattered-glass organic dimensional rift profile
    n_s = 65
    top_j, bot_j = [], []
    notches_t = [(-0.52, 0.14, 0.05), (-0.18, -0.10, 0.04), (0.28, 0.16, 0.045), (0.64, -0.11, 0.04)]
    notches_b = [(-0.60, -0.12, 0.045), (-0.24, 0.15, 0.045), (0.16, -0.11, 0.04), (0.54, 0.14, 0.05)]
    for i in range(n_s):
        s = -1.0 + 2.0 * (i / float(n_s - 1))
        base_e = (max(0.0, 1.0 - s * s)) ** 1.15
        nt = sum(amp * math.exp(-(((s - pos) / wid) ** 2)) for (pos, amp, wid) in notches_t)
        nb = sum(amp * math.exp(-(((s - pos) / wid) ** 2)) for (pos, amp, wid) in notches_b)
        top_j.append((s, -(base_e + nt * base_e)))
        bot_j.append((s,  (base_e + nb * base_e)))
    _G['rift_facets_top'] = top_j
    _G['rift_facets_bot'] = bot_j

    # 42 solid beveled 3D refractive obsidian-glass portal shards
    rng_sh = np.random.default_rng(8809)
    shards = []
    for k in range(42):
        s_pos = rng_sh.uniform(-0.92, 0.92)
        side = -1.0 if k % 2 == 0 else 1.0
        nv = int(rng_sh.choice([3, 4]))
        rx_sh = rng_sh.uniform(28.0, 88.0)
        ry_sh = rng_sh.uniform(10.0, 32.0)
        angs = np.sort(rng_sh.uniform(0, 2 * math.pi, nv))
        poly = [(math.cos(a) * rx_sh * rng_sh.uniform(0.75, 1.25),
                 math.sin(a) * ry_sh * rng_sh.uniform(0.65, 1.25)) for a in angs]
        shards.append({
            's': s_pos, 'side': side, 'poly': np.array(poly, dtype=np.float32),
            'drift_d': rng_sh.uniform(28.0, 195.0),
            'drift_ang': rng_sh.uniform(-0.48, 0.48),
            'rot0': rng_sh.uniform(0, 360.0),
            'rot_spd': rng_sh.uniform(-24.0, 24.0),
            'explode_spd': rng_sh.uniform(720.0, 1850.0),
            'explode_rot': rng_sh.uniform(-380.0, 380.0),
            'col_idx': k % 3,
            'depth_sc': rng_sh.uniform(0.65, 1.45),
            'gloss': rng_sh.uniform(0.18, 0.52),
        })
    _G['portal_shards'] = shards

    # Permanent razor-thin shattered mirror cracks radiating into pitch-black void
    rng_web = np.random.default_rng(4420)
    portal_webs = []
    for k in range(28):
        s_pos = rng_web.uniform(-0.94, 0.94)
        side = -1.0 if k % 2 == 0 else 1.0
        ang_off = rng_web.uniform(-0.55, 0.55)
        segs = [(rng_web.uniform(35, 95), rng_web.uniform(-0.48, 0.48)) for _ in range(int(rng_web.integers(4, 7)))]
        br_segs = [(rng_web.uniform(25, 65), rng_web.uniform(-0.65, 0.65)) for _ in range(3)]
        portal_webs.append({'s': s_pos, 'side': side, 'ang_off': ang_off, 'segs': segs, 'br_segs': br_segs, 'col': k % 3})
    _G['portal_webs'] = portal_webs

    # 48 bold 3D faceted glacial ice crystal clusters freezing immediately along the opening portal rim!
    rng_ir = np.random.default_rng(5044)
    portal_ice_rim = []
    for k in range(48):
        s_pos = -0.94 + 1.88 * (k / 47.0) + rng_ir.uniform(-0.02, 0.02)
        s_pos = max(-0.96, min(0.96, s_pos))
        side = -1.0 if k % 2 == 0 else 1.0
        inward = (k % 5 == 0)
        # Bigger jagged glacier spears at the corners & mid-flanks so the frozen portal looks unmistakably ICE!
        is_hero_cluster = (k % 3 == 0)
        portal_ice_rim.append({
            's': s_pos,
            'side': side,
            'inward': inward,
            'len': rng_ir.uniform(95.0, 185.0) if (is_hero_cluster and not inward) else (rng_ir.uniform(48.0, 115.0) if not inward else rng_ir.uniform(36.0, 78.0)),
            'wid': rng_ir.uniform(22.0, 42.0) if (is_hero_cluster and not inward) else (rng_ir.uniform(12.0, 26.0) if not inward else rng_ir.uniform(10.0, 20.0)),
            'ang_jit': rng_ir.uniform(-0.46, 0.46),
            'delay': rng_ir.uniform(0.00, 0.36),
            'sub_n': int(rng_ir.choice([2, 3])) if is_hero_cluster else int(rng_ir.choice([1, 2])),
            'sub_ang': rng_ir.uniform(0.28, 0.56) * (1.0 if k % 2 == 0 else -1.0),
            'explode_spd': rng_ir.uniform(820.0, 1950.0),
            'explode_rot': rng_ir.uniform(-420.0, 420.0),
            'col_idx': k % 3,
        })
    _G['portal_ice_rim'] = portal_ice_rim

    # 78 floating sub-zero diamond frost dust motes & tiny glacial ice needles billowing out as the portal opens!
    rng_fd = np.random.default_rng(5088)
    frost_motes = []
    for k in range(78):
        frost_motes.append({
            's': rng_fd.uniform(-0.95, 0.95),
            'side': -1.0 if k % 2 == 0 else 1.0,
            'spd': rng_fd.uniform(55.0, 195.0),
            'phase': rng_fd.uniform(0.0, 1.0),
            'ang_off': rng_fd.uniform(-0.62, 0.62),
            'sz': rng_fd.uniform(2.5, 11.5),
            'is_shard': (k % 3 == 0),
            'rot0': rng_fd.uniform(0.0, 360.0),
            'rot_spd': rng_fd.uniform(-55.0, 55.0),
            'col_idx': k % 3,
        })
    _G['frost_motes'] = frost_motes

    # Act 3 spacetime fracture cracks
    rng_cr = np.random.default_rng(3650)
    cracks = []
    for k in range(26):
        frac = rng_cr.uniform(0.08, 0.92)
        x0 = frac * W
        y0 = 760.0 - 585.0 * (frac ** 0.78)
        ang = rng_cr.uniform(0, 2 * math.pi)
        pts = [(x0, y0)]
        cx_c, cy_c = x0, y0
        for _ in range(int(rng_cr.integers(4, 8))):
            st_len = rng_cr.uniform(28, 76)
            ang += rng_cr.uniform(-0.75, 0.75)
            cx_c += math.cos(ang) * st_len
            cy_c += math.sin(ang) * st_len
            pts.append((cx_c, cy_c))
        cracks.append({'pts': np.array(pts, dtype=np.float32), 'delay': rng_cr.uniform(0.0, 0.14), 'col': k % 3})
    _G['cracks'] = cracks

# ==============================================================================
# PRO FRACTAL LIGHTNING, ICE-DRAGON FROST CRYSTALS & SWORD ELECTRICITY PRIMITIVES!
# ==============================================================================
def draw_fractal_lightning(glow_buf, p0, p1, rng_l, col_rgb, intensity=1.65, disp=26.0, depth=4, thickness=2, branch_prob=0.38):
    """True midpoint-displacement recursive branching fractal lightning bolt (white-hot plasma core + colored electric aura)!"""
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
            off = rng_l.uniform(-cur_d, cur_d)
            mid = mid + np.array([nx * off, ny * off], dtype=np.float32)
            new_pts.append(mid)
            new_pts.append(b)
            # Fork secondary lightning branches!
            if lvl in (1, 2) and rng_l.random() < branch_prob:
                ang_b = math.atan2(seg[1], seg[0]) + rng_l.uniform(-0.85, 0.85)
                blen = ln * rng_l.uniform(0.55, 1.15)
                b_end = mid + np.array([math.cos(ang_b) * blen, math.sin(ang_b) * blen], dtype=np.float32)
                branches.append((mid, b_end, cur_d * 0.52))
        pts = new_pts
        cur_d *= 0.54

    ipts = np.round(np.array(pts)).astype(np.int32)
    c_aura = col_rgb * (intensity * 0.92)
    c_core = (C_WHITE * 0.85 + col_rgb * 0.35) * (intensity * 1.15)
    cv2.polylines(glow_buf, [ipts], False, (float(c_aura[0]), float(c_aura[1]), float(c_aura[2])), max(2, thickness + 2), cv2.LINE_AA)
    cv2.polylines(glow_buf, [ipts], False, (float(c_core[0]), float(c_core[1]), float(c_core[2])), max(1, thickness), cv2.LINE_AA)

    for (ba, bb, bd) in branches:
        draw_fractal_lightning(glow_buf, ba, bb, rng_l, col_rgb, intensity=intensity * 0.65, disp=bd, depth=max(2, depth - 2), thickness=1, branch_prob=0.0)

def draw_ice_frost_crystal(glow_buf, cx_i, cy_i, radius, rot_deg, col_rgb, intensity=1.25):
    """Razor-sharp asymmetric Ice-Dragon glacial crystal shard / frost spear (ZERO cute Christmas snowflakes!)."""
    ang = math.radians(rot_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    # Elongated faceted diamond ice spear
    p_tip  = (int(cx_i + ca * radius * 1.45), int(cy_i + sa * radius * 1.45))
    p_tail = (int(cx_i - ca * radius * 0.75), int(cy_i - sa * radius * 0.75))
    p_l    = (int(cx_i + nx * radius * 0.28), int(cy_i + ny * radius * 0.28))
    p_r    = (int(cx_i - nx * radius * 0.28), int(cy_i - ny * radius * 0.28))
    pts = np.array([p_tip, p_l, p_tail, p_r], dtype=np.int32)
    c_fill = col_rgb * (intensity * 0.42)
    c_edge = (C_WHITE * 0.75 + col_rgb * 0.45) * intensity
    cv2.fillPoly(glow_buf, [pts], (float(c_fill[0]), float(c_fill[1]), float(c_fill[2])), lineType=cv2.LINE_AA)
    cv2.polylines(glow_buf, [pts], True, (float(c_edge[0]), float(c_edge[1]), float(c_edge[2])), 1, cv2.LINE_AA)
    cv2.line(glow_buf, p_tail, p_tip, (float(c_edge[0]*1.1), float(c_edge[1]*1.1), float(c_edge[2]*1.1)), 1, cv2.LINE_AA)

def draw_glacial_ice_spike(hdr, glow, bx, by, length, width, ang_rad, col_rgb, intensity=1.05):
    """Solid refractive 3D faceted glacial ice prism (rich glacier-sapphire refraction + bright diamond specular facet + icy inner veins)."""
    if length < 4.0 or width < 2.0:
        return
    ca, sa = math.cos(ang_rad), math.sin(ang_rad)
    nx, ny = -sa, ca
    # Base anchored cleanly on rim -> bold asymmetric faceted crystal glacier spear!
    p_base = (bx - ca * length * 0.16, by - sa * length * 0.16)
    p_l1   = (bx + nx * width * 0.56 + ca * length * 0.14, by + ny * width * 0.56 + sa * length * 0.14)
    p_l2   = (bx + nx * width * 0.36 + ca * length * 0.60, by + ny * width * 0.36 + sa * length * 0.60)
    p_tip  = (bx + ca * length, by + sa * length)
    p_r2   = (bx - nx * width * 0.32 + ca * length * 0.54, by - ny * width * 0.32 + sa * length * 0.54)
    p_r1   = (bx - nx * width * 0.54 + ca * length * 0.10, by - ny * width * 0.54 + sa * length * 0.10)
    p_mid  = (bx + nx * width * 0.06 + ca * length * 0.42, by + ny * width * 0.06 + sa * length * 0.42)

    pts = np.array([p_base, p_l1, p_l2, p_tip, p_r2, p_r1], dtype=np.int32)
    # 3 distinct 3D light-catching crystal facets (lit ice face, deep glacier blue shadow face, bright tip facet!)
    pts_hi  = np.array([p_base, p_l1, p_l2, p_mid], dtype=np.int32)
    pts_tip = np.array([p_mid, p_l2, p_tip, p_r2], dtype=np.int32)
    pts_lo  = np.array([p_base, p_mid, p_r2, p_r1], dtype=np.int32)

    x0 = max(0, int(pts[:, 0].min()) - 2); x1 = min(W, int(pts[:, 0].max()) + 3)
    y0 = max(0, int(pts[:, 1].min()) - 2); y1 = min(H, int(pts[:, 1].max()) + 3)
    if x1 <= x0 or y1 <= y0:
        return

    rh, rw = y1 - y0, x1 - x0
    off = np.array([[x0, y0]], dtype=np.int32)
    l_hi  = pts_hi - off
    l_tip = pts_tip - off
    l_lo  = pts_lo - off
    l_all = pts - off

    m_hi  = np.zeros((rh, rw), dtype=np.float32)
    m_tip = np.zeros((rh, rw), dtype=np.float32)
    m_lo  = np.zeros((rh, rw), dtype=np.float32)
    cv2.fillPoly(m_hi,  [l_hi],  1.0, lineType=cv2.LINE_AA)
    cv2.fillPoly(m_tip, [l_tip], 1.0, lineType=cv2.LINE_AA)
    cv2.fillPoly(m_lo,  [l_lo],  1.0, lineType=cv2.LINE_AA)

    # Rich translucent glacier-blue refraction with crisp frost highlights (unmistakably SOLID 3D ICE!)
    col_lo  = (np.array([0.02, 0.18, 0.44], dtype=np.float32) + col_rgb * 0.22) * (0.85 * intensity)
    col_hi  = (np.array([0.14, 0.62, 0.92], dtype=np.float32) + C_ICE * 0.35) * (0.78 * intensity)
    col_tip = (C_WHITE * 0.52 + C_ICE * 0.58) * (0.82 * intensity)

    sub = hdr[y0:y1, x0:x1]
    a_lo  = m_lo[:, :, None]  * 0.84
    a_hi  = m_hi[:, :, None]  * 0.80
    a_tip = m_tip[:, :, None] * 0.86
    sub = sub * (1.0 - a_lo)  + col_lo[None, None, :]  * a_lo
    sub = sub * (1.0 - a_hi)  + col_hi[None, None, :]  * a_hi
    sub = sub * (1.0 - a_tip) + col_tip[None, None, :] * a_tip
    hdr[y0:y1, x0:x1] = sub

    # Crisp icy specular facet edges & internal refraction ridge on glow buffer
    c_rim   = (C_ICE * 0.72 + C_CYAN * 0.45) * (0.78 * intensity)
    c_ridge = (C_WHITE * 1.15 + C_ICE * 0.45) * (1.05 * intensity)
    g_sub = glow[y0:y1, x0:x1]
    cv2.polylines(g_sub, [l_all], True, (float(c_rim[0]), float(c_rim[1]), float(c_rim[2])), 1, cv2.LINE_AA)
    cv2.line(g_sub, tuple(l_all[0]), tuple(l_all[3]), (float(c_ridge[0]), float(c_ridge[1]), float(c_ridge[2])), 1, cv2.LINE_AA)
    cv2.line(g_sub, tuple(l_tip[0]), tuple(l_all[2]), (float(c_rim[0]*0.9), float(c_rim[1]*0.9), float(c_rim[2]*0.9)), 1, cv2.LINE_AA)

def sample_fbm_2d(gx, gy, scale, dx=0.0, dy=0.0):
    """True 2D world-space FBM cloud sampler (ZERO concentric contour striping!)."""
    fbm = _G['fbm']
    ns = fbm.shape[0]
    u = ((gx / float(scale) + dx) * ns).astype(np.int32) % ns
    v = ((gy / float(scale) + dy) * ns).astype(np.int32) % ns
    return fbm[v, u]

def draw_sword_blade_electricity(glow_buf, p_hilt, p_tip, t, intensity=1.45, n_bolts=4, seed_base=500):
    """Live crackling Electric-Cyan & Acid-Lime plasma lightning arcs dancing directly along the Cyber Sword cutting edge!"""
    # Snap seed at 24Hz so electricity feels authentically energetic & alive at 60fps!
    rng_e = np.random.default_rng(int(t * 24) * 37 + seed_base)
    p0 = np.array(p_hilt, dtype=np.float32)
    p1 = np.array(p_tip, dtype=np.float32)
    vec = p1 - p0
    ln = float(np.linalg.norm(vec)) + 1e-4
    nx, ny = -vec[1] / ln, vec[0] / ln
    norm = np.array([nx, ny], dtype=np.float32)

    for k in range(n_bolts):
        u0 = rng_e.uniform(0.02, 0.35)
        u1 = rng_e.uniform(max(u0 + 0.25, 0.55), 1.02)
        a = p0 + vec * u0 + norm * rng_e.uniform(-12.0, 12.0)
        b = p0 + vec * u1 + norm * rng_e.uniform(-16.0, 16.0)
        # Match the exact Cyan-to-Acid-Lime color gradient of our Cyber Sword!
        col = C_CYAN if k % 2 == 0 else (C_LIME * 0.72 + C_CYAN * 0.45)
        draw_fractal_lightning(glow_buf, a, b, rng_e, col, intensity=intensity, disp=ln * 0.048, depth=4, thickness=1, branch_prob=0.35)

    # Tiny crackling electric sparks snapping off the razor edge!
    for k in range(8):
        u = rng_e.uniform(0.05, 1.0)
        sp = p0 + vec * u + norm * rng_e.uniform(-22.0, 22.0)
        col = C_LIME if k % 2 == 0 else C_CYAN
        cv2.circle(glow_buf, (int(sp[0]), int(sp[1])), 2, (float(col[0]*intensity*1.2), float(col[1]*intensity*1.2), float(col[2]*intensity*1.2)), -1, cv2.LINE_AA)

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
        sp[:, :, :3] += band * np.array([0.85, 1.30, 1.50], dtype=np.float32)[None, None, :] * sp[:, :, 3:4]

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
        ref[:, :, :3] *= np.array([0.68, 0.88, 1.08], dtype=np.float32)[None, None, :]
        _blit_rgba(hdr, ref, x0, int(round(floor_reflect_y)), 1.0)

    _blit_rgba(hdr, sp, x0, y0, alpha)

def add_hdr_anamorphic_flare(glow, hx, hy, radius, col_rgb, intensity=1.1, angle_deg=0.0, cross_str=0.35):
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
    win = np.clip(1.0 - (r / max(1.0, float(pad * 0.94))) ** 2, 0.0, 1.0) ** 2
    core = np.exp(-((r / (radius * 0.24)) ** 1.7)) * 1.85
    halo = np.exp(-((r / (radius * 0.95)) ** 1.45)) * 0.45
    streak = np.exp(-np.abs(ly) / max(1.5, radius * 0.05)) * np.exp(-((lx / (radius * 2.8)) ** 2)) * 0.95
    cross  = np.exp(-np.abs(lx) / max(1.4, radius * 0.045)) * np.exp(-((ly / (radius * 1.15)) ** 2)) * cross_str
    field = (halo + streak + cross)[:, :, None] * col_rgb[None, None, :] + core[:, :, None] * C_WHITE[None, None, :]
    glow[y0:y1, x0:x1] += field * (intensity * win[:, :, None])

def add_soft_back_aura(hdr, cx, cy, rx, ry, col_rgb, intensity=0.12):
    dx = (_G['gx'] - cx) / max(1.0, float(rx))
    dy = (_G['gy'] - cy) / max(1.0, float(ry))
    g = np.exp(-(dx * dx + dy * dy) * 1.65)[:, :, None]
    hdr += g * col_rgb[None, None, :] * intensity

def apply_deep_optical_bloom(hdr, glow_buf, strength=1.0):
    g_half = cv2.resize(glow_buf, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    g_qtr  = cv2.resize(g_half, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b1 = cv2.GaussianBlur(glow_buf, (0, 0), 3.6)
    b2 = cv2.resize(cv2.GaussianBlur(g_half, (0, 0), 9.0), (W, H), interpolation=cv2.INTER_LINEAR)
    b3 = cv2.resize(cv2.GaussianBlur(g_qtr,  (0, 0), 15.0), (W, H), interpolation=cv2.INTER_LINEAR)
    return hdr + (glow_buf * 0.85 + b1 * 0.45 + b2 * 0.28 + b3 * 0.18) * strength

def aces_filmic_finish(hdr, frame_idx, vignette_str=0.26):
    if vignette_str > 0.001:
        dx = (_G['gx'] - W * 0.5) / (W * 0.58)
        dy = (_G['gy'] - H * 0.5) / (H * 0.58)
        vig = np.clip(1.0 - vignette_str * (dx * dx + dy * dy), 0.52, 1.0)[:, :, None]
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

def draw_saber_ring_hdr(glow_buf, cx, cy, radius, t, thick=12.0, intensity=1.15, fill_dark=False, hdr_base=None, inner_storm=False):
    """Turbulent FBM Ice-Lightning Saber Ring with optional swirling inner plasma storm nebula (ZERO plain thin vector arcs!)."""
    pad = int(radius + 115)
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
        hdr_base[y0:y1, x0:x1] = hdr_base[y0:y1, x0:x1] * (1.0 - inside * 0.96) + np.array([0.002, 0.005, 0.012], dtype=np.float32)[None, None, :] * (inside * 0.96)

    dist = np.abs(r_w - radius)
    core  = np.exp(-((dist / (thick * 0.20)) ** 1.9)) * 1.85
    mid   = np.exp(-((dist / (thick * 0.85)) ** 1.45)) * 0.95
    outer = np.exp(-((dist / (thick * 2.2)) ** 1.3)) * 0.34

    lime_mix = np.clip(0.5 + 0.5 * np.sin(ang * 3.0 + t * 4.5 + n1 * 3.2), 0.0, 1.0)[:, :, None]
    col_mid = C_CYAN[None, None, :] * (1.0 - 0.50 * lime_mix) + C_LIME[None, None, :] * (0.50 * lime_mix)
    field = (
        core[:, :, None]  * C_WHITE[None, None, :] +
        mid[:, :, None]   * col_mid +
        outer[:, :, None] * (C_VIOLET[None, None, :] * 0.58 + C_CYAN[None, None, :] * 0.42)
    )

    # Organic swirling volumetric FBM storm clouds inside the ring (replaces cheap thin circular vector lines!)
    if inner_storm:
        r_norm = r / max(1.0, radius)
        in_env = np.clip((1.0 - r_norm) * 2.8, 0.0, 1.0) * np.clip(r_norm * 2.2, 0.0, 1.0)
        swirl_ang = ang + (1.0 - r_norm) * 3.4 - t * 2.6
        n_swirl = sample_fbm_polar(r_norm * 1.35, swirl_ang, t, speed_r=-0.75, speed_a=0.35)
        wisp = np.power(np.clip(n_swirl * 0.85 + 0.25, 0.0, 1.0), 2.1) * in_env
        storm_col = C_CYAN[None, None, :] * 0.52 + C_VIOLET[None, None, :] * 0.38 + C_ICE[None, None, :] * 0.22
        field += wisp[:, :, None] * storm_col * 0.55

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
        mask_w[:, :, None] * (C_CYAN * 0.78 + C_VIOLET * 0.32)[None, None, :] +
        mask_m[:, :, None] * (C_LIME * 0.52 + C_CYAN * 0.68)[None, None, :] +
        mask_c[:, :, None] * (C_WHITE * 1.75)[None, None, :]
    ) * intensity

# ==============================================================================
# ACT 1 (0.00 - 1.12s): DARK OBSIDIAN STUDIO -> ELECTRIC BLADE SPARKS -> ECLIPSE STORM!
# ==============================================================================
def render_act1(t, fi):
    hdr = _G['studio_bg'].copy()
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)
    cam_z = 1.0 + 0.045 * ease_in_out_cubic(t / 1.12)

    rng_p = np.random.default_rng(101)
    for k in range(36):
        px = (rng_p.uniform(0, W) + t * rng_p.uniform(-22, 22)) % W
        py = (rng_p.uniform(0, H) - t * rng_p.uniform(10, 38)) % H
        pr = max(1, int(rng_p.uniform(1.5, 3.2)))
        col = [C_CYAN, C_LIME, C_ICE][k % 3] * 0.75
        cv2.circle(bg_glow, (int(px), int(py)), pr, (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA)

    if t >= 0.42:
        ep = ease_in_out_cubic((t - 0.42) / 0.70)
        rc_x, rc_y = 1110.0, 535.0
        r_ec = 75.0 + 355.0 * ease_out_cubic(ep)
        draw_saber_ring_hdr(bg_glow, rc_x, rc_y, r_ec, t, thick=7.0 + 7.0 * ep, intensity=1.18 * ep, fill_dark=True, hdr_base=hdr, inner_storm=True)
        # Crackling fractal lightning arcs jumping around the expanding eclipse ring (ZERO plain thin vector lines!)
        rng_e1 = np.random.default_rng(int(t * 20) + 111)
        for k in range(8):
            a0 = rng_e1.uniform(0, 2 * math.pi)
            a1 = a0 + rng_e1.uniform(0.5, 1.15)
            p0 = (rc_x + math.cos(a0) * r_ec, rc_y + math.sin(a0) * r_ec)
            p1 = (rc_x + math.cos(a1) * r_ec, rc_y + math.sin(a1) * r_ec)
            col = [C_CYAN, C_ICE, C_LIME][k % 3]
            draw_fractal_lightning(bg_glow, p0, p1, rng_e1, col, intensity=1.25 * ep, disp=24.0, depth=3, thickness=1, branch_prob=0.3)
        if t > 0.80:
            dp = ease_in_cubic((t - 0.80) / 0.32)
            hdr *= (1.0 - 0.85 * dp)

    hdr = apply_deep_optical_bloom(hdr, bg_glow)

    if t < 0.44:
        fl = math.sin(t * 3.5) * 5.0
        composite_sprite(hdr, _G['pose_hero'], 735, 868, target_h=650 * cam_z, anchor='bottom', floor_reflect_y=860)
        composite_sprite(hdr, _G['sheathed'], 1215, 515 + fl, target_w=760 * cam_z, rot_deg=-72.0, floor_reflect_y=866)
        # Subtle cyan-lime electricity crackling cleanly along hero's shoulder blade!
        draw_sword_blade_electricity(fg_glow, (815, 462), (990, 408), t, intensity=0.95, n_bolts=2, seed_base=110)
    else:
        dp = ease_out_back(clamp01((t - 0.44) / 0.22), s=1.15)
        px_c = 760.0 - 85.0 * ease_in_out_cubic((t - 0.44) / 0.68)
        composite_sprite(hdr, _G['pose_draw'], px_c, 875, target_h=640 * (0.92 + 0.08 * dp), anchor='bottom',
                         floor_reflect_y=868 if t < 0.92 else None)
        if t < 0.58:
            fu = 1.0 - (t - 0.44) / 0.14
            add_hdr_anamorphic_flare(fg_glow, px_c, 620, 90, C_CYAN, intensity=0.85 * (fu ** 2), angle_deg=-8.0, cross_str=0.2)
        if t > 0.52:
            sp_i = clamp01((t - 0.52) / 0.60)
            # Live cyan-lime electricity crackling across the half-drawn sword blade!
            draw_sword_blade_electricity(fg_glow, (px_c - 125, 695), (px_c + 125, 738), t, intensity=1.15 * sp_i, n_bolts=3, seed_base=144)
            add_hdr_anamorphic_flare(fg_glow, px_c - 42, 706, 36 + 24 * sp_i, C_CYAN * 0.65 + C_LIME * 0.55, intensity=0.95 * sp_i, angle_deg=-9.0, cross_str=0.28)

    hdr = apply_deep_optical_bloom(hdr, fg_glow, strength=0.75)
    return aces_filmic_finish(hdr, fi)

# ==============================================================================
# ACT 2 (1.12 - 3.23s): ICE-LIGHTNING STORM VORTEX + ELECTRIC SWORD -> 60FPS MOTION-BLUR SLASH!
# ==============================================================================
def render_act2(t, fi):
    tl = t - 1.12
    hdr = np.broadcast_to(C_VOID, (H, W, 3)).copy()
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)
    cx, cy = 1110.0, 535.0

    beat_p = math.exp(-((tl % 0.4644) * 9.5))
    r_main = 425.0 + 12.0 * beat_p
    # Turbulent FBM Saber Ring + Swirling Inner Ice-Plasma Storm Clouds (ZERO plain thin vector arcs!)
    draw_saber_ring_hdr(bg_glow, cx, cy, r_main, t, thick=13.0 + 3.0 * beat_p, intensity=1.22 + 0.22 * beat_p, inner_storm=True)

    if tl < 1.66:
        u = clamp01(tl / 1.66)
        hx, hy = 638.0, 712.0

        # Dynamic high-voltage fractal lightning arcs crackling along the storm ring & snapping toward the charging blade!
        rng_l2 = np.random.default_rng(int(t * 22) + 2026)
        for k in range(11):
            a0 = rng_l2.uniform(0, 2 * math.pi)
            a1 = a0 + rng_l2.uniform(0.45, 1.25)
            r0 = r_main * rng_l2.uniform(0.88, 1.06)
            r1 = r_main * rng_l2.uniform(0.86, 1.08)
            p0 = (cx + math.cos(a0) * r0, cy + math.sin(a0) * r0)
            p1 = (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1)
            col = [C_CYAN, C_ICE, C_LIME, C_VIOLET][k % 4]
            draw_fractal_lightning(bg_glow, p0, p1, rng_l2, col, intensity=1.10 + 0.55 * u, disp=34.0, depth=4, thickness=1, branch_prob=0.38)

        # 2 high-voltage lightning tethers arcing directly from the Saber ring INTO the charging sword collar!
        for k in range(2):
            a_t = rng_l2.uniform(2.2, 3.8)
            p_ring = (cx + math.cos(a_t) * r_main, cy + math.sin(a_t) * r_main)
            draw_fractal_lightning(bg_glow, p_ring, (hx, hy), rng_l2, C_CYAN if k == 0 else C_LIME,
                                   intensity=1.05 + 0.65 * u, disp=45.0, depth=4, thickness=2, branch_prob=0.4)

        # 55 orbiting plasma sparks & tiny glacial frost needles spiraling around the storm ring!
        rng_orb = np.random.default_rng(2099)
        for k in range(55):
            spd = rng_orb.uniform(1.6, 3.8) * (1 if k % 2 == 0 else -1)
            ang = rng_orb.uniform(0, 6.283) + tl * spd
            rad = rng_orb.uniform(140, 560)
            px = cx + math.cos(ang) * rad
            py = cy + math.sin(ang) * rad
            px0 = cx + math.cos(ang - spd * 0.04) * rad
            py0 = cy + math.sin(ang - spd * 0.04) * rad
            col = [C_CYAN, C_ICE, C_LIME][k % 3] * (0.95 + 0.5 * u)
            cv2.line(bg_glow, (int(px0), int(py0)), (int(px), int(py)), (float(col[0]), float(col[1]), float(col[2])), 2, cv2.LINE_AA)

        hdr = apply_deep_optical_bloom(hdr, bg_glow)

        # Crisp 3D Optimum Quick-Draw Character ON TOP!
        vib = 4.0 * (u ** 1.6)
        jx = math.sin(tl * 85.0) * vib
        jy = math.cos(tl * 72.0) * vib * 0.7
        composite_sprite(hdr, _G['pose_draw'], 675 + jx, 625 + jy, target_h=650 * (1.0 + 0.04 * u), rot_deg=-3.5)

        # LIVE CYAN-LIME ELECTRICITY CRACKLING ALONG THE UNSHEATHING CYBER SWORD BLADE!
        draw_sword_blade_electricity(fg_glow, (535 + jx, 695 + jy), (820 + jx, 742 + jy), t, intensity=1.25 + 0.55 * u, n_bolts=4, seed_base=222)

        # Physical plasma sparks shooting from hilt collar
        rng_sp = np.random.default_rng(2202)
        for k in range(28):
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
        # Phase B (2.78 -> 3.23s): EXPLOSIVE 60FPS MOTION-BLURRED ELECTRIC CYBER SLASH!!
        dt_s = tl - 1.66
        u = clamp01(dt_s / 0.45)
        ep = ease_out_expo(u)

        dx_g = _G['gx'] - cx
        dy_g = _G['gy'] - cy
        rr = np.sqrt(dx_g * dx_g + dy_g * dy_g)
        in_ring = np.clip((416.0 - rr) / 20.0, 0.0, 1.0)[:, :, None]
        hdr += in_ring * (C_CYAN * 0.09 + C_VIOLET * 0.06)[None, None, :] * (1.15 - 0.35 * u)

        x0, y0 = -120.0, 880.0
        x1 = -120.0 + (W + 340.0) * ep
        y1 = 880.0 - 670.0 * ep
        draw_plasma_slash_beam(bg_glow, x0, y0, x1, y1, width=22.0 * (1.0 - 0.28 * u), intensity=1.85)
        # Crackling cyan-lime lightning trailing along the diagonal slash beam!
        draw_sword_blade_electricity(bg_glow, (x0 + 180, y0 - 60), (x1, y1), t, intensity=1.55, n_bolts=4, seed_base=288)
        add_hdr_anamorphic_flare(bg_glow, min(W - 80, x1), max(80, y1), 85.0 * (1.0 - 0.3 * u), C_LIME * 0.6 + C_CYAN * 0.8, intensity=1.45, angle_deg=-17.5, cross_str=0.25)

        hdr = apply_deep_optical_bloom(hdr, bg_glow)
        rgb_bg = apply_rgb_split_clamped(aces_filmic_finish(hdr, fi, vignette_str=0.22), dx=int(16 * math.exp(-dt_s * 6.0)))
        hdr_post = np.power(rgb_bg.astype(np.float32) / 255.0, 2.2)

        # Spotless ZERO-BLACK-HALO 5-subframe motion-blurred 3D Optimum Leap (`pose_slash`)!
        sx_lead, sy_lead = 340.0 + 995.0 * ep, 680.0 - 155.0 * ep
        for sub_i in range(5):
            sub_t = max(0.0, dt_s - sub_i * 0.0085)
            sub_ep = ease_out_expo(clamp01(sub_t / 0.45))
            sx = 340.0 + 995.0 * sub_ep
            sy = 680.0 - 155.0 * sub_ep
            w_a = 0.94 if sub_i == 0 else (0.24 / (sub_i + 0.6))
            tint = C_WHITE if sub_i == 0 else (C_CYAN * 0.78 + C_WHITE * 0.25)
            composite_sprite(hdr_post, _G['pose_slash'], sx, sy, target_h=625, rot_deg=-8.0, alpha=w_a, rim_tint=tint)

        # Live cyan-lime electricity crackling right along the hero's swung sword blade!
        draw_sword_blade_electricity(fg_glow, (sx_lead - 30, sy_lead - 35), (sx_lead + 290, sy_lead - 215), t, intensity=1.45, n_bolts=3, seed_base=299)
        draw_plasma_slash_beam(fg_glow, x0, y0, x1, y1, width=5.5, intensity=0.80)
        hdr_post = hdr_post + fg_glow * 0.48

        rgb = np.round(np.clip(np.power(np.clip(hdr_post, 0.0, 1.0), 1.0 / 2.2), 0.0, 1.0) * 255.0).astype(np.uint8)
        sdx, sdy = cam_shake(dt_s, amp=20.0, decay=16.0, seed=22)
        return shift_rgb(rgb, sdx, sdy)

# ==============================================================================
# ACT 3 (3.23 - 3.85s): PITCH-BLACK VACUUM HAIRLINE -> SPACETIME GLASS FRACTURE CRACKS!
# ==============================================================================
def render_act3(t, fi):
    tl = t - 3.23
    u = clamp01(tl / 0.62)
    hdr = np.broadcast_to(np.array([0.002, 0.004, 0.009], dtype=np.float32), (H, W, 3)).copy()
    glow = np.zeros((H, W, 3), dtype=np.float32)

    composite_sprite(hdr, _G['sheath_flip'], 225.0 - 75.0 * u, 940.0 + 30.0 * u, target_w=680, rot_deg=17.5)

    xs = np.linspace(0, W, 96)
    ys = 760.0 - 585.0 * ((xs / float(W)) ** 0.78)
    pts = np.stack([xs, ys], axis=1).astype(np.int32)
    m_out = np.zeros((H, W), dtype=np.float32)
    m_in  = np.zeros((H, W), dtype=np.float32)
    th_out = int(5 + 14 * ease_in_cubic(u))
    th_in  = max(2, int(2 + 5 * ease_in_cubic(u)))
    cv2.polylines(m_out, [pts], False, 1.0, thickness=th_out, lineType=cv2.LINE_AA)
    cv2.polylines(m_in,  [pts], False, 1.0, thickness=th_in,  lineType=cv2.LINE_AA)
    glow += m_out[:, :, None] * (C_CYAN * 1.15 + C_ICE * 0.42)[None, None, :] + m_in[:, :, None] * (C_WHITE * 2.1)[None, None, :]

    if tl >= 0.35:
        cr_u = clamp01((tl - 0.35) / 0.27)
        for cr in _G['cracks']:
            local_p = clamp01((cr_u - cr['delay']) / 0.65)
            if local_p <= 0.01:
                continue
            pts_c = cr['pts']
            n_seg = len(pts_c) - 1
            f_seg = local_p * n_seg
            full_s = int(f_seg)
            frac_s = f_seg - full_s
            draw_pts = list(pts_c[:full_s + 1])
            if full_s < n_seg:
                draw_pts.append(pts_c[full_s] * (1.0 - frac_s) + pts_c[full_s + 1] * frac_s)
            arr_p = np.array(draw_pts, dtype=np.int32)
            col = [C_CYAN, C_ICE, C_VIOLET][cr['col']] * (1.6 + 0.8 * cr_u)
            cv2.polylines(glow, [arr_p], False, (float(col[0]), float(col[1]), float(col[2])), 3, cv2.LINE_AA)
            cv2.polylines(glow, [arr_p], False, (2.2, 2.2, 2.2), 1, cv2.LINE_AA)

    hdr = apply_deep_optical_bloom(hdr, glow)
    return aces_filmic_finish(hdr, fi)

def render_living_dragon_eye_layer(tl, zoom_r, beat_e):
    base = _G['dragon_eye']
    glance_x = 28.0 * math.sin(clamp01((tl - 0.6) / 1.8) * math.pi) * math.exp(-max(0.0, tl - 1.2) * 0.7)
    glance_y = 8.0 * math.sin(tl * 1.45)
    sc = 1.04 + 0.16 * ease_in_out_cubic(clamp01((tl - 0.55) / 5.25)) + 0.015 * beat_e
    narrow = 0.42 * ease_in_out_cubic(clamp01((tl - 0.85) / 1.15)) + 0.06 * math.sin(tl * 2.8) + 0.05 * beat_e

    gx, gy = _G['gx'], _G['gy']
    dx = (gx - W * 0.5) / sc + glance_x
    dy = (gy - H * 0.5) / sc + glance_y
    zone = np.exp(-((dx / 235.0) ** 2 + (dy / 290.0) ** 2))
    src_x = W * 0.5 + dx * (1.0 + narrow * zone)
    src_y = H * 0.5 + dy * (1.0 - 0.06 * narrow * zone)

    warped = cv2.remap(base, src_x.astype(np.float32), src_y.astype(np.float32),
                       interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    iris_zone = np.exp(-((dx / 380.0) ** 2 + (dy / 310.0) ** 2))[:, :, None]
    warped = warped * (1.0 + (0.22 * beat_e + 0.10 * math.sin(tl * 3.8)) * iris_zone)
    return warped

def draw_crystal_shard(hdr, glow, cx_s, cy_s, poly, rot_deg, scale, col_rgb, gloss=0.35, edge_int=1.15):
    rad = math.radians(rot_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    rot_m = np.array([[ca, -sa], [sa, ca]], dtype=np.float32)
    pts = (poly * scale) @ rot_m.T
    pts[:, 0] += cx_s
    pts[:, 1] += cy_s
    ipts = pts.astype(np.int32)
    x0, x1 = max(0, int(ipts[:, 0].min()) - 2), min(W, int(ipts[:, 0].max()) + 3)
    y0, y1 = max(0, int(ipts[:, 1].min()) - 2), min(H, int(ipts[:, 1].max()) + 3)
    if x1 <= x0 or y1 <= y0:
        return
    lpts = ipts.copy()
    lpts[:, 0] -= x0
    lpts[:, 1] -= y0
    rh, rw = y1 - y0, x1 - x0
    mask = np.zeros((rh, rw), dtype=np.float32)
    cv2.fillPoly(mask, [lpts], 1.0, lineType=cv2.LINE_AA)
    ly, lx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    u_g = ((lx / max(1.0, float(rw))) * 0.75 + (ly / max(1.0, float(rh))) * 0.55)
    spec = np.power(np.clip(1.0 - np.abs(u_g - 0.35) * 1.8, 0.0, 1.0), 2.2) * gloss
    glass_col = (
        np.array([0.008, 0.016, 0.032], dtype=np.float32)[None, None, :] +
        col_rgb[None, None, :] * (0.09 + 0.32 * spec[:, :, None]) +
        C_WHITE[None, None, :] * (0.28 * spec[:, :, None])
    )
    a = mask[:, :, None] * 0.88
    hdr[y0:y1, x0:x1] = hdr[y0:y1, x0:x1] * (1.0 - a) + glass_col * a
    c_dim = col_rgb * (edge_int * 0.38)
    c_hi  = (col_rgb * 0.65 + C_WHITE * 0.55) * edge_int
    cv2.polylines(glow[y0:y1, x0:x1], [lpts], True, (float(c_dim[0]), float(c_dim[1]), float(c_dim[2])), 1, cv2.LINE_AA)
    cv2.line(glow[y0:y1, x0:x1], tuple(lpts[0]), tuple(lpts[1]), (float(c_hi[0]), float(c_hi[1]), float(c_hi[2])), 1, cv2.LINE_AA)

# ==============================================================================
# ACT 4 (3.85 - 9.95s): SHATTERED CRYSTAL PORTAL + LIVING ICE & LIGHTNING DRAGON EYE!
# ZERO CIRCLES ON DRAGON EYE -> PURE ICE-DRAGON FROST CRYSTALS + LIGHTNING-DRAGON BOLTS!
# ==============================================================================
def render_act4(t, fi):
    tl = t - 3.85
    hdr = np.broadcast_to(np.array([0.003, 0.005, 0.012], dtype=np.float32), (H, W, 3)).copy()
    glow = np.zeros((H, W, 3), dtype=np.float32)

    cx, cy = W * 0.5, H * 0.5
    rift_open = ease_out_expo(clamp01(tl / 0.56))
    zoom_r = 1.0 + 0.14 * ease_in_out_cubic(clamp01((tl - 0.55) / 5.25))
    tilt = math.radians(-14.0)
    ct, st = math.cos(tilt), math.sin(tilt)

    half_w = 1040.0
    max_h  = 345.0 * rift_open

    def local_to_screen(lx, ly):
        return (cx + (lx * ct - ly * st) * zoom_r, cy + (lx * st + ly * ct) * zoom_r)

    top_pts = [local_to_screen(s * half_w, ey * max_h) for (s, ey) in _G['rift_facets_top']]
    bot_pts = [local_to_screen(s * half_w, ey * max_h) for (s, ey) in _G['rift_facets_bot']]
    rift_poly = np.array(top_pts + bot_pts[::-1], dtype=np.int32)

    mask_u8 = np.zeros((H, W), dtype=np.uint8)
    cv2.fillPoly(mask_u8, [rift_poly], 255, lineType=cv2.LINE_AA)
    inside_m = (cv2.GaussianBlur(mask_u8, (7, 7), 1.8).astype(np.float32) / 255.0)

    border_u8 = np.zeros((H, W), dtype=np.uint8)
    cv2.polylines(border_u8, [rift_poly], True, 255, thickness=3, lineType=cv2.LINE_AA)
    rim_dist = cv2.distanceTransform(255 - border_u8, cv2.DIST_L2, 3)

    beat_e = math.exp(-(((tl - 0.55) % 0.4644) * 8.5))
    if tl < 3.95:
        # 100% CONTINUOUS awakening sequence (ZERO branch jump!):
        # - Scaly dark eyelid sits closed behind the glacial portal blast, then smoothly opens across tl=0.28..0.92 (4.13s..4.77s)
        # - Natural reptilian blink at tl=3.25..3.53 (7.10s..7.38s)
        inner = render_living_dragon_eye_layer(tl, zoom_r, beat_e)
        open_amt = ease_out_cubic(clamp01((tl - 0.28) / 0.64))
        if 3.25 <= tl <= 3.53:
            bl_u = (tl - 3.25) / 0.28
            open_amt = abs(math.cos(bl_u * math.pi)) ** 2.0
        if open_amt < 0.995:
            dx_l = (_G['gx'] - cx) / zoom_r
            dy_l = (_G['gy'] - cy) / zoom_r
            ly_l = -dx_l * st + dy_l * ct
            lid_gap = open_amt * 320.0
            lid_m = np.clip((np.abs(ly_l) - lid_gap) / 18.0, 0.0, 1.0)[:, :, None]
            sh_m = np.clip((np.abs(ly_l) - (lid_gap - 38.0)) / 38.0, 0.0, 1.0)[:, :, None]
            inner = inner * (1.0 - 0.55 * sh_m) * (1.0 - lid_m) + np.array([0.005, 0.009, 0.018], dtype=np.float32)[None, None, :] * lid_m
        # Smooth glacial cryo-flash veil over the opening portal (fades continuously to 0.0 by tl=0.52!)
        if tl < 0.54:
            fu = (1.0 - clamp01((tl - 0.06) / 0.46)) ** 1.45
            inner = inner * (1.0 - 0.88 * fu) + (C_ICE * 1.25 + C_WHITE * 0.85)[None, None, :] * (fu * 0.92)
    else:
        # >>> 7.80 - 9.95s: ICE-DRAGON FROST + LIGHTNING-DRAGON GOD OVERCHARGE (ZERO CIRCLES!!) <<<
        vt = tl - 3.95
        charge_u = clamp01(vt / 1.35)
        inner = render_living_dragon_eye_layer(tl, zoom_r, beat_e)

        # 1. Glacial Ice-Dragon Frost Shimmer & Sub-Zero Mist sweeping outward from the iris & obsidian scales!
        dx_d = _G['gx'] - cx
        dy_d = _G['gy'] - cy
        rr_d = np.sqrt(dx_d * dx_d + dy_d * dy_d)
        ang_d = np.arctan2(dy_d, dx_d)
        fbm_ice = sample_fbm_polar(rr_d / 340.0, ang_d, t, speed_r=-0.95, speed_a=0.12)
        frost_ring = np.exp(-(((rr_d - (240.0 + 180.0 * charge_u)) / 185.0) ** 2)) * np.clip(fbm_ice * 0.9 + 0.35, 0.0, 1.0)
        # Glacial cool shift + shimmering ice mist radiating off the dragon's eye!
        inner = inner * (1.0 + 0.38 * charge_u) + frost_ring[:, :, None] * (C_ICE * 0.55 + C_CYAN * 0.35)[None, None, :] * (0.45 + 0.65 * charge_u)

        # 2. Razor-Sharp Glacial Ice-Dragon Crystal Spears bursting outward around the scales & iris rim (NEVER covering black slit!)
        ice_layer = np.zeros((H, W, 3), dtype=np.float32)
        rng_ice = np.random.default_rng(7801)
        for k in range(28):
            ang_c = rng_ice.uniform(0, 2 * math.pi)
            r_c = rng_ice.uniform(210, 580) * zoom_r
            ic_x = cx + math.cos(ang_c) * r_c
            ic_y = cy + math.sin(ang_c) * r_c * 0.68
            appear = clamp01((charge_u - rng_ice.uniform(0.0, 0.42)) / 0.32)
            if appear > 0.02:
                rad_c = rng_ice.uniform(16, 46) * ease_out_cubic(appear)
                # Point each razor ice shard outward from the dragon's eye!
                draw_ice_frost_crystal(ice_layer, ic_x, ic_y, rad_c, math.degrees(ang_c),
                                       C_ICE if k % 2 == 0 else C_CYAN, intensity=1.15 * appear)
        # Sparkling sub-zero diamond ice dust drifting rapidly outward from the eye!
        for k in range(55):
            ang_p = rng_ice.uniform(0, 6.283)
            dist_p = (rng_ice.uniform(135, 480) + vt * rng_ice.uniform(110, 260)) % 660.0
            px = cx + math.cos(ang_p) * dist_p
            py = cy + math.sin(ang_p) * dist_p * 0.72
            col_p = (C_ICE if k % 2 == 0 else C_WHITE) * (1.1 + 0.5 * charge_u)
            cv2.circle(ice_layer, (int(px), int(py)), int(rng_ice.choice([1, 2, 3])), (float(col_p[0]), float(col_p[1]), float(col_p[2])), -1, cv2.LINE_AA)

        # 3. HIGH-VOLTAGE LIGHTNING-DRAGON CORONA BOLTS erupting from the iris perimeter (keeping vertical BLACK SLIT razor-sharp & fierce!)
        rng_bolt = np.random.default_rng(int(t * 24) * 19 + 8844)
        n_bolts = int(10 + 12 * charge_u)
        for k in range(n_bolts):
            ang_b = (k * (2 * math.pi / max(1, n_bolts))) + rng_bolt.uniform(-0.28, 0.28)
            r_start = rng_bolt.uniform(105.0, 175.0) * zoom_r
            r_end   = rng_bolt.uniform(310.0, 680.0) * zoom_r * (0.75 + 0.35 * charge_u)
            p_a = (cx + math.cos(ang_b) * r_start * 0.85, cy + math.sin(ang_b) * r_start)
            p_b = (cx + math.cos(ang_b) * r_end, cy + math.sin(ang_b) * r_end * 0.68)
            col_b = [C_ICE, C_CYAN, C_WHITE, C_VIOLET][k % 4]
            draw_fractal_lightning(ice_layer, p_a, p_b, rng_bolt, col_b,
                                   intensity=1.25 + 0.85 * charge_u, disp=38.0 + 18.0 * charge_u, depth=4, thickness=2 if k % 3 == 0 else 1, branch_prob=0.48)

        # Keep vertical black reptilian slit pupil fiercely dark & readable (subtle perimeter aura only, NO blinding blob over pupil!)
        slit_protect = np.clip((np.abs(dx_d) / 48.0) ** 2 + (dy_d / 185.0) ** 2, 0.0, 1.0)
        slit_protect = np.clip(slit_protect * 1.4, 0.15, 1.0)[:, :, None]
        inner = inner + ice_layer * (0.92 * slit_protect)
        glow += ice_layer * (inside_m[:, :, None] * 0.52 * slit_protect)

    hdr = hdr * (1.0 - inside_m[:, :, None]) + inner * inside_m[:, :, None]

    # ==========================================================================
    # V5 GLACIAL ICE-DRAGON PORTAL OPENING & EYE EMERGENCE VFX (3.85s -> 9.18s)
    # 1) True 2D world-space volumetric billowing cryo-mist (ZERO concentric zebra ripples!)
    # 2) Subtle hoarfrost rim glaze around the outer dark dragon scales (keeping pupil 100% razor-sharp!)
    # 3) 48 bold 3D translucent glacier-blue ice crystal clusters freezing along the opening portal rim!
    # 4) 78 drifting sparkling sub-zero diamond frost motes & tiny ice needles!
    # ==========================================================================
    ang_p = np.arctan2(_G['gy'] - cy, _G['gx'] - cx)
    # Use 2D world-space FBM for portal rim turbulence & volumetric cold mist -> 100% silky organic clouds, ZERO contour bands!
    fbm_w1 = sample_fbm_2d(_G['gx'], _G['gy'], scale=540.0, dx=-t * 0.14, dy=-t * 0.08)
    fbm_w2 = sample_fbm_2d(_G['gx'], _G['gy'], scale=220.0, dx=t * 0.18,  dy=-t * 0.15)
    fbm_w3 = sample_fbm_2d(_G['gx'], _G['gy'], scale=95.0,  dx=-t * 0.24, dy=t * 0.20)

    # 1. Silky Volumetric Sub-Zero Dry-Ice Cryo-Mist expanding outward from the torn portal rim starting at tl=0.00!
    cryo_burst = ease_out_expo(clamp01(tl / 0.72))
    cryo_surge = 1.0 + 0.65 * math.exp(-max(0.0, tl - 0.10) * 1.55)
    mist_spread = 115.0 + 215.0 * cryo_burst + (75.0 if tl >= 3.95 else 0.0)
    mist_tex = np.clip(0.55 * fbm_w1 + 0.35 * fbm_w2 + 0.22 * fbm_w3 + 0.42, 0.0, 1.0)
    mist_cloud = np.power(mist_tex, 1.85)
    # Smooth Gaussian falloff away from portal border -> zero zebra bands, zero box edges!
    mist_env_out = np.exp(-((rim_dist / mist_spread) ** 1.55)) * (1.0 - 0.85 * inside_m)
    mist_env_in  = np.exp(-((rim_dist / 88.0) ** 1.65)) * inside_m
    mist_col = np.array([0.22, 0.78, 1.00], dtype=np.float32) * 0.75 + C_WHITE * 0.28
    cryo_fade = clamp01(1.0 - max(0.0, tl - 5.33) / 0.45)
    glow += ((mist_cloud * (mist_env_out * 0.42 + mist_env_in * 0.30))[:, :, None] * mist_col[None, None, :]) * (rift_open * cryo_surge * cryo_fade)

    # Subtle frosty ice-glaze creeping across the outer obsidian dragon scales framing the eye
    frost_edge = np.exp(-((rim_dist / 52.0) ** 1.6)) * inside_m * np.clip(fbm_w2 * 0.75 + 0.52, 0.0, 1.0)
    hdr += (frost_edge[:, :, None] * (C_ICE * 0.22 + C_WHITE * 0.10)[None, None, :]) * (rift_open * cryo_fade)

    # Crisp icy-blue shattered glacial portal rim (tighter core so 3D translucent ice spikes POP dramatically!)
    rim_w = np.maximum(0.0, rim_dist + (fbm_w2 * 6.0 + fbm_w3 * 3.0) * rift_open)
    r_core = np.exp(-((rim_w / 2.6) ** 1.9)) * 1.45
    r_mid  = np.exp(-((rim_w / 11.5) ** 1.50)) * 0.78
    r_out  = np.exp(-((rim_w / 34.0) ** 1.30)) * 0.28
    glow += (
        r_core[:, :, None] * C_WHITE[None, None, :] +
        r_mid[:, :, None]  * (np.array([0.16, 0.82, 1.00], dtype=np.float32) * 0.95)[None, None, :] +
        r_out[:, :, None]  * (C_CYAN * 0.45 + C_VIOLET * 0.45)[None, None, :]
    ) * rift_open

    # Permanent razor-thin frozen mirror cracks radiating into pitch-black void (crystallized frost-rime webbing!)
    web_grow = ease_out_expo(clamp01(tl / 0.68))
    for wb in _G['portal_webs']:
        s_p = wb['s']
        base_ey = (max(0.0, 1.0 - s_p * s_p)) ** 1.15
        bx, by = local_to_screen(s_p * half_w, wb['side'] * base_ey * max_h)
        ang_w = math.atan2(by - cy, bx - cx) + wb['ang_off']
        pts_w = [(int(bx), int(by))]
        cur_x, cur_y = bx, by
        br_origin = None
        for idx_s, (slen, d_ang) in enumerate(wb['segs']):
            ang_w += d_ang
            cur_x += math.cos(ang_w) * slen * web_grow
            cur_y += math.sin(ang_w) * slen * web_grow
            pts_w.append((int(cur_x), int(cur_y)))
            if idx_s == 1:
                br_origin = (cur_x, cur_y, ang_w + 0.65)
        col_w = ([C_ICE, C_CYAN, C_ICE][wb['col']] * 0.72 + C_WHITE * 0.50) * (0.86 * web_grow)
        cv2.polylines(glow, [np.array(pts_w, dtype=np.int32)], False, (float(col_w[0]), float(col_w[1]), float(col_w[2])), 2, cv2.LINE_AA)
        cv2.polylines(glow, [np.array(pts_w, dtype=np.int32)], False, (float(C_WHITE[0]*0.8*web_grow), float(C_WHITE[1]*0.8*web_grow), float(C_WHITE[2]*0.8*web_grow)), 1, cv2.LINE_AA)
        if br_origin is not None:
            bx2, by2, ang2 = br_origin
            pts_b = [(int(bx2), int(by2))]
            for slen, d_ang in wb['br_segs']:
                ang2 += d_ang
                bx2 += math.cos(ang2) * slen * web_grow
                by2 += math.sin(ang2) * slen * web_grow
                pts_b.append((int(bx2), int(by2)))
            cv2.polylines(glow, [np.array(pts_b, dtype=np.int32)], False, (float(col_w[0]*0.72), float(col_w[1]*0.72), float(col_w[2]*0.72)), 1, cv2.LINE_AA)

    # 42 solid 3D refractive obsidian-glass shards peeling off & exploding on cleave
    peel_p = ease_out_expo(clamp01(tl / 0.85))
    is_cleave = (tl >= 5.33)
    dt_c = max(0.0, tl - 5.33)
    for sh in _G['portal_shards']:
        s_pos = sh['s']
        side  = sh['side']
        base_ey = (max(0.0, 1.0 - s_pos * s_pos)) ** 1.15
        bx0, by0 = local_to_screen(s_pos * half_w, side * base_ey * max_h)
        out_ang = math.atan2(by0 - cy, bx0 - cx) + sh['drift_ang']
        dist_f = sh['drift_d'] * peel_p + math.sin(tl * 2.0 + sh['rot0']) * 8.0
        sc_f = sh['depth_sc'] * (0.42 + 0.58 * peel_p)
        rot_f = sh['rot0'] + tl * sh['rot_spd']
        if is_cleave:
            dist_f += sh['explode_spd'] * (dt_c ** 1.15)
            sc_f *= (1.0 + 2.4 * dt_c * sh['depth_sc'])
            rot_f += sh['explode_rot'] * dt_c
        sx_p = bx0 + math.cos(out_ang) * dist_f
        sy_p = by0 + math.sin(out_ang) * dist_f
        col_s = [C_ICE, C_CYAN, C_VIOLET][sh['col_idx']]
        draw_crystal_shard(hdr, glow, sx_p, sy_p, sh['poly'], rot_f, sc_f, col_s, gloss=sh['gloss'] + 0.14, edge_int=1.10 if not is_cleave else 1.65)

    # 38 SOLID 3D FACETED GLACIAL ICE SPIKES FREEZING IMMEDIATELY ALONG THE OPENING PORTAL RIM (3.85s -> 9.95s)!
    # Growing cleanly as the dimensional rift cracks open, glistening throughout the dragon eye emergence & blink,
    # then violently shattering outward with the glass cleave at 9.18s!
    ice_boost = 1.0 + (0.28 * clamp01((tl - 3.95) / 1.1) if tl >= 3.95 else 0.0)
    for spk in _G['portal_ice_rim']:
        grow_u = ease_out_back(clamp01((tl - spk['delay']) / 0.44), s=1.18)
        if grow_u <= 0.02:
            continue
        s_p = spk['s']
        base_ey = (max(0.0, 1.0 - s_p * s_p)) ** 1.15
        bx0, by0 = local_to_screen(s_p * half_w, spk['side'] * base_ey * max_h)
        out_ang = math.atan2(by0 - cy, bx0 - cx)
        ang_s = (out_ang + math.pi if spk['inward'] else out_ang) + spk['ang_jit']
        cur_len = spk['len'] * grow_u * zoom_r * ice_boost
        cur_wid = spk['wid'] * grow_u * zoom_r
        px_i, py_i = bx0, by0
        if is_cleave:
            # Shatter outward on cleave!
            px_i += math.cos(out_ang) * spk['explode_spd'] * (dt_c ** 1.12)
            py_i += math.sin(out_ang) * spk['explode_spd'] * (dt_c ** 1.12)
            ang_s += math.radians(spk['explode_rot'] * dt_c)
        col_i = [C_ICE, C_CYAN, C_WHITE][spk['col_idx']]
        int_i = (0.98 + 0.25 * math.sin(tl * 4.2 + s_p * 9.0)) * (1.28 if is_cleave else 1.0)
        draw_glacial_ice_spike(hdr, glow, px_i, py_i, cur_len, cur_wid, ang_s, col_i, intensity=int_i)
        # Secondary & tertiary crystal cluster side-spurs for unmistakable jagged 3D glacier silhouette!
        if spk['sub_n'] >= 2:
            draw_glacial_ice_spike(hdr, glow, px_i, py_i, cur_len * 0.66, cur_wid * 0.68, ang_s + spk['sub_ang'], C_ICE, intensity=int_i * 0.94)
        if spk['sub_n'] >= 3:
            draw_glacial_ice_spike(hdr, glow, px_i, py_i, cur_len * 0.54, cur_wid * 0.60, ang_s - spk['sub_ang'] * 0.92, C_CYAN, intensity=int_i * 0.90)

    # 78 DRIFTING SUB-ZERO DIAMOND FROST MOTES & FLOATING ICE NEEDLES BILLOWING OUT FROM PORTAL OPENING (3.85s+)!
    mote_env = ease_out_cubic(clamp01(tl / 0.35))
    for mt in _G['frost_motes']:
        s_p = mt['s']
        base_ey = (max(0.0, 1.0 - s_p * s_p)) ** 1.15
        bx0, by0 = local_to_screen(s_p * half_w, mt['side'] * base_ey * max_h)
        out_ang = math.atan2(by0 - cy, bx0 - cx) + mt['ang_off']
        life = (tl * 0.42 + mt['phase']) % 1.0
        dist_m = (18.0 + mt['spd'] * (0.45 + 1.45 * life)) * (1.0 + 3.2 * dt_c if is_cleave else 1.0)
        mx_p = bx0 + math.cos(out_ang) * dist_m
        my_p = by0 + math.sin(out_ang) * dist_m
        if mx_p < -20 or mx_p > W + 20 or my_p < -20 or my_p > H + 20:
            continue
        fade_m = math.sin(life * math.pi) * mote_env
        col_m = [C_ICE, C_WHITE, C_CYAN][mt['col_idx']]
        if mt['is_shard']:
            draw_ice_frost_crystal(glow, mx_p, my_p, mt['sz'] * (0.7 + 0.4 * fade_m), mt['rot0'] + tl * mt['rot_spd'], col_m, intensity=1.05 * fade_m)
        else:
            c_dot = col_m * (1.35 * fade_m)
            cv2.circle(glow, (int(mx_p), int(my_p)), max(1, int(mt['sz'] * 0.38)), (float(c_dot[0]), float(c_dot[1]), float(c_dot[2])), -1, cv2.LINE_AA)

    # SECOND CLIMAX RIFT CLEAVE (9.18 -> 9.95s, tl >= 5.33s)!
    if is_cleave:
        su = clamp01(dt_c / 0.77)
        sp = ease_out_expo(clamp01(su / 0.32))
        sx0, sy0 = 2020.0, 210.0
        sx1 = 2020.0 - 2160.0 * sp
        sy1 = 210.0 + 660.0 * sp
        draw_plasma_slash_beam(glow, sx0, sy0, sx1, sy1, width=24.0 * (1.0 - 0.3 * su), intensity=1.95)
        draw_sword_blade_electricity(glow, (sx0 - 150, sy0 + 50), (sx1, sy1), t, intensity=1.6, n_bolts=4, seed_base=918)

        if su > 0.14:
            rng_s = np.random.default_rng(918)
            ray_fade = clamp01(1.0 - (su - 0.25) / 0.75)
            for k in range(26):
                ang_s = rng_s.uniform(0, 6.283) + dt_c * rng_s.uniform(-0.35, 0.35)
                r0 = rng_s.uniform(45, 130) + dt_c * 450.0
                r1 = r0 + rng_s.uniform(350, 960)
                col = [C_WHITE, C_CYAN, C_ICE][k % 3] * (1.45 * ray_fade)
                cv2.line(glow, (int(cx + math.cos(ang_s)*r0), int(cy + math.sin(ang_s)*r0)),
                         (int(cx + math.cos(ang_s)*r1), int(cy + math.sin(ang_s)*r1)),
                         (float(col[0]), float(col[1]), float(col[2])), 3, cv2.LINE_AA)
            add_hdr_anamorphic_flare(glow, cx, cy, 115.0 * ray_fade, C_ICE, intensity=1.55 * ray_fade, angle_deg=-14.0, cross_str=0.25)

        hdr = apply_deep_optical_bloom(hdr, glow)
        rgb_bg = apply_rgb_split_clamped(aces_filmic_finish(hdr, fi, vignette_str=0.24), dx=int(18 * math.sin(su * math.pi)))
        hdr_post = np.power(rgb_bg.astype(np.float32) / 255.0, 2.2)

        if su > 0.15:
            fg_e = np.zeros((H, W, 3), dtype=np.float32)
            hu0 = ease_out_cubic(clamp01((dt_c - 0.12) / 0.65))
            hx0, hy0 = 1540.0 - 1020.0 * hu0, 420.0 + 245.0 * hu0
            for sub_i in range(4):
                dt_sub = max(0.0, dt_c - 0.12 - sub_i * 0.0085)
                hu = ease_out_cubic(clamp01(dt_sub / 0.65))
                hx_p = 1540.0 - 1020.0 * hu
                hy_p = 420.0 + 245.0 * hu
                w_a = 0.94 if sub_i == 0 else (0.25 / (sub_i + 0.5))
                composite_sprite(hdr_post, _G['pose_slash'], hx_p, hy_p, target_h=580, rot_deg=8.0, alpha=w_a)
            # Live cyan-lime blade electricity along hero's sword during rift cleave!
            draw_sword_blade_electricity(fg_e, (hx0 - 15, hy0 - 30), (hx0 + 220, hy0 - 245), t, intensity=1.45, n_bolts=3, seed_base=955)
            hdr_post = hdr_post + fg_e * 0.55

        rgb = np.round(np.clip(np.power(np.clip(hdr_post, 0.0, 1.0), 1.0 / 2.2), 0.0, 1.0) * 255.0).astype(np.uint8)
        sdx, sdy = cam_shake(dt_c, amp=20.0, decay=14.0, seed=99)
        return shift_rgb(rgb, sdx, sdy)

    hdr = apply_deep_optical_bloom(hdr, glow)
    return aces_filmic_finish(hdr, fi)

# ==============================================================================
# ACT 5 (9.95 - 12.75s): DARK HALFTONE WIPE -> ELECTRIC SPINNING BLADE -> FLUSH CLICK -> MACRO GLIDE!
# ==============================================================================
def render_act5(t, fi):
    tl = t - 9.95
    hdr = _G['studio_bg'].copy()
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)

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

    hdr = apply_deep_optical_bloom(hdr, bg_glow)

    ANG_DEG = 17.5
    ang_r = math.radians(ANG_DEG)
    ux, uy = math.cos(ang_r), -math.sin(ang_r)
    upx, upy = -math.sin(ang_r), -math.cos(ang_r)

    SH_W = 655.0
    SW_W = 920.0

    if tl < 1.85:
        sh_p = ease_out_cubic(clamp01(tl / 0.95))
        sh_x = 395.0 + 305.0 * sh_p
        sh_y = 766.0 - 96.0 * sh_p

        if tl < 1.02:
            # 60fps 3-subframe motion-blurred spinning sword (ZERO BLACK HALO + HOLLOW ∞!)
            sp_u0 = ease_in_out_cubic(clamp01(tl / 1.02))
            end_bx0 = sh_x + 785.0 * ux + 8.0 * upx
            end_by0 = sh_y + 785.0 * uy + 8.0 * upy
            bx0 = 1285.0 + (end_bx0 - 1285.0) * sp_u0 + 58.0 * math.sin(sp_u0 * math.pi)
            by0 = 455.0 + (end_by0 - 455.0) * sp_u0 - 48.0 * math.sin(sp_u0 * math.pi)
            brot0 = -78.0 + (ANG_DEG + 78.0) * sp_u0
            sw_cur0 = 780.0 + (SW_W - 780.0) * sp_u0

            for sub_i in range(3):
                t_sub = max(0.0, tl - sub_i * 0.008)
                sp_u = ease_in_out_cubic(clamp01(t_sub / 1.02))
                bx = 1285.0 + (end_bx0 - 1285.0) * sp_u + 58.0 * math.sin(sp_u * math.pi)
                by = 455.0 + (end_by0 - 455.0) * sp_u - 48.0 * math.sin(sp_u * math.pi)
                brot = -78.0 + (ANG_DEG + 78.0) * sp_u
                sw_cur = 780.0 + (SW_W - 780.0) * sp_u
                w_a = 0.88 if sub_i == 0 else (0.24 / (sub_i + 0.5))
                composite_sprite(hdr, _G['sword_flip'], bx, by, target_w=sw_cur, rot_deg=brot, alpha=w_a)
            composite_sprite(hdr, _G['sheath_flip'], sh_x, sh_y, target_w=SH_W, rot_deg=ANG_DEG)

            # LIVE CRACKLING CYAN-LIME ELECTRICITY RIDING RIGHT ALONG THE SPINNING BLADE EDGE!
            br = math.radians(brot0)
            bux, buy = math.cos(br), -math.sin(br)
            # In sword_flip, blade extends from +0.16*SW (guard) to -0.49*SW (tip)!
            p_guard = (bx0 + bux * (sw_cur0 * 0.16), by0 + buy * (sw_cur0 * 0.16))
            p_tip   = (bx0 - bux * (sw_cur0 * 0.48), by0 - buy * (sw_cur0 * 0.48))
            draw_sword_blade_electricity(fg_glow, p_guard, p_tip, t, intensity=1.45, n_bolts=4, seed_base=505)
        else:
            in_u = ease_in_cubic(clamp01((tl - 1.02) / 0.58))
            off = 785.0 - 635.0 * in_u
            bx = sh_x + off * ux + 8.0 * upx
            by = sh_y + off * uy + 8.0 * upy
            composite_sprite(hdr, _G['sword_flip'], bx, by, target_w=SW_W, rot_deg=ANG_DEG)
            composite_sprite(hdr, _G['sheath_flip'], sh_x, sh_y, target_w=SH_W, rot_deg=ANG_DEG)

            # Live cyan-lime electricity crackling on the EXPOSED part of the blade as it slides inside the titanium scabbard!
            if in_u < 0.96:
                p_guard = (bx + ux * (SW_W * 0.16), by + uy * (SW_W * 0.16))
                p_mouth = (sh_x + ux * 324.0 + 8.0 * upx, sh_y + uy * 324.0 + 8.0 * upy)
                draw_sword_blade_electricity(fg_glow, p_guard, p_mouth, t, intensity=1.40 * (1.0 - in_u * 0.4), n_bolts=3, seed_base=540)

            # >>> 11.580s ELECTRIC-PLASMA CLICK DISCHARGE (Turbulent FBM shockwave + branching electric burst, ZERO plain circles!) <<<
            if tl >= 1.58:
                cu = clamp01((tl - 1.58) / 0.27)
                px_c = sh_x + 324.0 * ux + 8.0 * upx
                py_c = sh_y + 324.0 * uy + 8.0 * upy
                r_sw = 28.0 + 215.0 * ease_out_expo(cu)
                ca = (1.0 - cu * 0.80) * 1.35
                draw_saber_ring_hdr(fg_glow, px_c, py_c, r_sw, t * 2.5, thick=5.5, intensity=ca)
                # Crackling lock-discharge lightning sparks radiating from the ∞ guard seam!
                rng_cl = np.random.default_rng(int(t * 30) + 1158)
                for k in range(6):
                    a_c = k * (math.pi / 3.0) + rng_cl.uniform(-0.3, 0.3)
                    d_end = r_sw * rng_cl.uniform(0.65, 1.15)
                    draw_fractal_lightning(fg_glow, (px_c, py_c), (px_c + math.cos(a_c)*d_end, py_c + math.sin(a_c)*d_end),
                                           rng_cl, C_CYAN if k % 2 == 0 else C_LIME, intensity=1.4 * (1.0 - cu), disp=22.0, depth=3, thickness=1, branch_prob=0.25)
                add_hdr_anamorphic_flare(fg_glow, px_c, py_c, 52.0 * (1.0 - cu * 0.55), C_CYAN * 0.65 + C_LIME * 0.55,
                                         intensity=1.35 * (1.0 - cu * 0.65), angle_deg=ANG_DEG, cross_str=0.42)
    else:
        u = clamp01((tl - 1.85) / 0.95)
        zm = 1.0 + 0.28 * math.sin(clamp01(u / 0.66) * math.pi)
        rot_b = ANG_DEG + (104.5 - ANG_DEG) * ease_in_out_cubic(clamp01((u - 0.24) / 0.76))
        bx = 815.0 + (1010.0 - 815.0) * ease_in_out_cubic(u)
        by = 630.0 + (545.0 - 630.0) * ease_in_out_cubic(u)
        tw_b = (915.0 + (780.0 - 915.0) * ease_in_out_cubic(u)) * zm
        composite_sprite(hdr, _G['sheathed_flip'], bx, by, target_w=tw_b, rot_deg=rot_b)

    hdr = apply_deep_optical_bloom(hdr, fg_glow, strength=0.78)
    return aces_filmic_finish(hdr, fi)

# ==============================================================================
# ACT 6 (12.75 - 14.667s): AWE-INSPIRING DARK LUXURY FINALE — PURE 3D OPTIMUM LOGO!
# ZERO TEXT | ZERO SIMPLE CIRCLES -> TURBULENT FBM ICE-PLASMA NOVA + EMBRACING ∞ LIGHTNING + GOD-RAYS!
# ==============================================================================
def render_act6(t, fi):
    tl = t - 12.75
    hdr = _G['studio_bg'].copy()
    bg_glow = np.zeros((H, W, 3), dtype=np.float32)
    fg_glow = np.zeros((H, W, 3), dtype=np.float32)

    add_soft_back_aura(hdr, 555, 560, 380, 440, C_CYAN * 0.42 + C_VIOLET * 0.58, intensity=0.11)

    # Floating glacial frost crystal dust & embers rising slowly in dark studio!
    rng_f = np.random.default_rng(606)
    for k in range(42):
        px = (rng_f.uniform(0, W) + tl * rng_f.uniform(-16, 16)) % W
        py = (rng_f.uniform(0, H) - tl * rng_f.uniform(16, 44)) % H
        col = [C_CYAN, C_ICE, C_LIME, C_VIOLET][k % 4] * 0.78
        cv2.circle(bg_glow, (int(px), int(py)), int(rng_f.uniform(1, 3.0)), (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA)

    sdx, sdy = 0.0, 0.0
    lx_c, ly_c = 1475.0, 515.0

    if tl >= 0.60:
        dt_l = tl - 0.60
        nova_p = ease_out_expo(clamp01(dt_l / 0.52))
        # Fast explosive plasma shockwave that dissipates completely by dt_l = 0.55s (ZERO static boring circle!)
        nova_fade = clamp01(1.0 - dt_l / 0.55)

        # 1. WINDOW-TAPERED RADIAL VOLUMETRIC GOD-RAYS & FBM ICE-PLASMA NEBULA (ZERO SQUARE BOX EDGE!)
        pad_l = 440
        x0 = max(0, int(lx_c - pad_l)); x1 = min(W, int(lx_c + pad_l))
        y0 = max(0, int(ly_c - pad_l)); y1 = min(H, int(ly_c + pad_l))
        dx_l = _G['gx'][y0:y1, x0:x1] - lx_c
        dy_l = _G['gy'][y0:y1, x0:x1] - ly_c
        rr_l = np.sqrt(dx_l * dx_l + dy_l * dy_l) + 1e-4
        ang_l = np.arctan2(dy_l, dx_l)
        # Strict smooth radial falloff reaching 0.0000 inside pad_l -> 100% IMPOSSIBLE to ever show a box edge!
        win_l = (np.clip(1.0 - (rr_l / float(pad_l - 25.0)) ** 2, 0.0, 1.0) ** 2.2)

        rays = (0.5 + 0.5 * np.sin(ang_l * 12.0 + dt_l * 0.85)) ** 3.2 * 0.62 + (0.5 + 0.5 * np.cos(ang_l * 7.0 - dt_l * 0.55)) ** 2.8 * 0.48
        r_env = np.exp(-((rr_l / 260.0) ** 1.4)) * clamp01(dt_l / 0.22) * win_l
        fbm_neb = sample_fbm_polar(rr_l / 240.0, ang_l, t * 0.75, speed_r=-0.45, speed_a=0.14)
        neb_cloud = np.power(np.clip(fbm_neb * 0.78 + 0.32, 0.0, 1.0), 1.9) * r_env
        bg_glow[y0:y1, x0:x1] += (
            (rays * r_env * 0.42)[:, :, None] * (C_ICE * 0.55 + C_CYAN * 0.45)[None, None, :] +
            (neb_cloud * 0.48)[:, :, None] * (C_CYAN * 0.50 + C_VIOLET * 0.45 + C_LIME * 0.14)[None, None, :]
        )

        # 2. FAST TRANSIENT EXPLOSIVE ICE-LIGHTNING SHOCKWAVE BURST (vanishes cleanly after impact -> NO boring static circle!)
        if nova_fade > 0.02:
            r_shock = 85.0 + 340.0 * nova_p
            draw_saber_ring_hdr(bg_glow, lx_c, ly_c, r_shock, t * 2.2, thick=10.0 * nova_fade + 2.0, intensity=1.10 * (nova_fade ** 1.4))

        # 3. 18 RAZOR-SHARP 3D GLACIAL CRYSTAL SHARDS & DIAMOND SPARKLES radiating dramatically behind the 3D Chrome Logo!
        rng_lc = np.random.default_rng(1335)
        sh_exp = ease_out_expo(clamp01(dt_l / 0.55))
        for k in range(18):
            a_ic = rng_lc.uniform(0, 6.283) + dt_l * rng_lc.uniform(-0.12, 0.12)
            d_ic = rng_lc.uniform(155, 315) * sh_exp + dt_l * rng_lc.uniform(8.0, 22.0)
            ic_x = lx_c + math.cos(a_ic) * d_ic
            ic_y = ly_c + math.sin(a_ic) * d_ic * 0.72
            twinkle = 0.62 + 0.38 * math.sin(dt_l * 5.5 + k * 1.9)
            draw_ice_frost_crystal(bg_glow, ic_x, ic_y, rng_lc.uniform(12, 34), math.degrees(a_ic),
                                   [C_ICE, C_CYAN, C_LIME][k % 3], intensity=0.92 * twinkle)

        # 4. HIGH-VOLTAGE ELECTRIC LIGHTNING CRACKLING DIRECTLY ALONG THE OUTER CONTOUR OF THE 3D SILVER ∞ LOGO!
        #    Trace the two circular lobes of the Optimum ∞ emblem (left lobe @ lx_c-112, right lobe @ lx_c+112, r~108) -> hugs the real logo shape!
        rng_l6 = np.random.default_rng(int(t * 20) * 17 + 6600)
        for k in range(8):
            lobe_cx = lx_c - 110.0 if (k % 2 == 0) else lx_c + 110.0
            a0 = rng_l6.uniform(0, 2 * math.pi)
            a1 = a0 + rng_l6.uniform(0.65, 1.35)
            r0 = rng_l6.uniform(102.0, 126.0)
            r1 = rng_l6.uniform(106.0, 145.0)
            p0 = (lobe_cx + math.cos(a0) * r0, ly_c + math.sin(a0) * r0 * 0.96)
            p1 = (lobe_cx + math.cos(a1) * r1, ly_c + math.sin(a1) * r1 * 0.96)
            col_e = [C_CYAN, C_ICE, C_LIME, C_VIOLET][k % 4]
            draw_fractal_lightning(bg_glow, p0, p1, rng_l6, col_e,
                                   intensity=1.18 + 0.55 * math.exp(-dt_l * 4.5), disp=22.0, depth=4, thickness=1, branch_prob=0.40)

        # 2 dramatic long lightning tendrils snapping outward horizontally from the left & right chrome tips of ∞!
        for sgn in (-1.0, 1.0):
            p_start = (lx_c + sgn * 218.0, ly_c + rng_l6.uniform(-25, 25))
            p_end   = (lx_c + sgn * rng_l6.uniform(300, 395), ly_c + rng_l6.uniform(-110, 110))
            draw_fractal_lightning(bg_glow, p_start, p_end, rng_l6, C_ICE if sgn > 0 else C_CYAN,
                                   intensity=1.05 + 0.5 * math.exp(-dt_l * 4.0), disp=28.0, depth=4, thickness=1, branch_prob=0.35)

        if dt_l < 0.45:
            fl_u = math.exp(-dt_l * 8.5)
            add_hdr_anamorphic_flare(bg_glow, lx_c, ly_c, 130.0, C_ICE, intensity=1.55 * fl_u, angle_deg=0.0, cross_str=0.28)

        sdx, sdy = cam_shake(dt_l, amp=13.0, decay=22.0, seed=13)

    hdr = apply_deep_optical_bloom(hdr, bg_glow, strength=0.85)

    # 1. Center: Flush Single-Guard Upright Cyber Blade (100% HOLLOW ∞ + ZERO BLACK HALO) + Glossy Floor Reflection!
    sett = ease_out_cubic(clamp01(tl / 0.36))
    fl_b = math.sin(tl * 3.0) * 4.5
    composite_sprite(hdr, _G['sheathed_flip'], 985, 545 + fl_b, target_w=780, rot_deg=104.5 - 2.5 * (1.0 - sett), floor_reflect_y=882)

    # 2. Left-Center: 3D OPTIMUM HERO STRIKING COOL SHOULDER-REST SWAGGER POSE + Exact Shoulder-Blade Electricity!
    ent = ease_out_back(clamp01(tl / 0.38), s=1.05)
    breathe = 1.0 + 0.008 * math.sin(tl * 3.4)
    hx_c = 515.0 - 70.0 * (1.0 - ent)
    composite_sprite(hdr, _G['pose_hero'], hx_c, 882, target_h=685 * breathe, anchor='bottom', alpha=clamp01(tl / 0.14), floor_reflect_y=874)
    if tl > 0.25:
        # Exact coordinates along his shoulder-rest glowing blade!
        draw_sword_blade_electricity(fg_glow, (hx_c + 82, 466), (hx_c + 268, 412), t, intensity=1.05, n_bolts=2, seed_base=612)

    # 3. Right-Center (13.35s+): PURE GLEAMING 3D METALLIC OPTIMUM LOGO ONLY (ZERO BLACK RIM, ZERO TEXT, ZERO BORING CIRCLE!)
    if tl >= 0.60:
        dt_l = tl - 0.60
        su = clamp01(dt_l / 0.22)
        sc_logo = 1.50 - 0.50 * ease_out_back(su, s=1.18)
        sheen_pos = (dt_l - 0.16) * 1.35
        composite_sprite(hdr, _G['logo'], lx_c, ly_c, target_w=445.0 * sc_logo, alpha=clamp01(su * 2.2), sheen_u=sheen_pos)

    hdr = apply_deep_optical_bloom(hdr, fg_glow, strength=0.72)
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
            ('V5_01_Act3_CrackIce',     3.78),
            ('V5_02_Act4_PortalIce',    4.28),
            ('V5_03_Act4_EyeAwakenIce', 4.88),
            ('V5_04_Act4_EyeFocusIce',  5.95),
            ('V5_05_Act4_IceLightning', 8.65),
            ('V5_06_Act5_ElecBlade',   10.65),
            ('V5_07_Act5_Click',       11.64),
            ('V5_08_Act6_LogoNova',    13.65),
            ('V5_09_Act6_CleanFinale', 14.25),
        ]
        thumbs = []
        for lbl, tt in tests:
            fi = min(int(round(tt * FPS)), TOTAL_FRAMES - 1)
            rgb = render_frame(fi)
            Image.fromarray(rgb, 'RGB').save(os.path.join(PREV_DIR, f'{lbl}.png'))
            th = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), (640, 360), interpolation=cv2.INTER_AREA)
            cv2.rectangle(th, (0, 0), (350, 28), (0, 0, 0), -1)
            cv2.putText(th, f'{lbl} ({tt:.2f}s)', (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.60, (138, 255, 61), 1, cv2.LINE_AA)
            thumbs.append(th)
        cols, rows = 3, 3
        grid = np.zeros((rows * 360, cols * 640, 3), dtype=np.uint8)
        for i, th in enumerate(thumbs):
            r, c = divmod(i, cols)
            grid[r*360:(r+1)*360, c*640:(c+1)*640] = th
        out_p = os.path.join(PREV_DIR, 'CHECKPOINT2_V5_ICE_PORTAL_9_PREVIEWS.jpg')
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
