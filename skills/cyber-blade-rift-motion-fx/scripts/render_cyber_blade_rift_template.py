import os, math, argparse, subprocess, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

# ==============================================================================
# OPTIMUM // AETHER RIFT — 16:9 HD CYBER-BLADE & DIMENSIONAL RIFT MASTER (30fps)
# Adapted from Scarlet Sheath / Ember Rift (14.60s) -> Completely Re-Themed for
# OPTIMUM (Electric Cyan / Neon Lime / Cyber Lavender / Liquid Chrome + 3D Optimum Logo)
# Featuring ALL 4 Custom 3D Optimum Sword Action/Style Poses + Redesigned Cyber Blade!
# 100% CPU-Safe | Zero Trailing Black Frames (439 frames = 14.633s matching audio!)
# ==============================================================================

W, H = 1280, 720
FPS = 30.0
TOTAL_FRAMES = 439  # 14.633s exact match to 14.6347s audio!

AST_DIR  = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Blade'
WORK_DIR = r'C:\Users\FATHUR\.gemini\antigravity\brain\1954b40c-e418-4f27-9f32-8ff40532e768\scratch\optimum_blade_build'
PREV_DIR = os.path.join(WORK_DIR, 'act_previews_v2')
VIDEO_ONLY = os.path.join(WORK_DIR, 'Optimum_Aether_Rift_VideoOnly.mp4')
os.makedirs(PREV_DIR, exist_ok=True)

# COMPLETELY NEW OPTIMUM THEME PALETTE (Zero Crimson/Fire-Orange!)
PAPER_ICE   = (234, 240, 247)   # #EAF0F7 cool platinum-silver paper
VOID_DARK   = (7, 10, 18)       # #070A12 deep cyber obsidian void
NEON_LIME   = (138, 255, 61)    # #8AFF3D Optimum character accent lime
PLASMA_CYAN = (56, 242, 255)    # #38F2FF electric plasma cyan
LAVENDER    = (179, 136, 255)   # #B388FF Optimum goggle cyber lavender
CHROME_WHT  = (244, 250, 255)   # #F4FAFF liquid chrome highlight
INK_DARK    = (18, 24, 36)      # #121824 crisp editorial ink

def load_font(size, style='heavy'):
    pools = {
        'heavy': ['ariblk.ttf', 'impact.ttf', 'arialbd.ttf'],
        'cond':  ['impact.ttf', 'bahnschrift.ttf', 'ariblk.ttf'],
        'mono':  ['consolab.ttf', 'consola.ttf', 'lucon.ttf'],
        'bold':  ['arialbd.ttf', 'segoeuib.ttf', 'bahnschrift.ttf'],
    }
    for fn in pools.get(style, pools['heavy']):
        p = os.path.join(r'C:\Windows\Fonts', fn)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, int(size))
            except Exception:
                pass
    return ImageFont.load_default()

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
    return 4 * x * x * x if x < 0.5 else 1.0 - ((-2 * x + 2) ** 3) / 2.0
def ease_out_back(x, s=1.5):
    x = clamp01(x)
    return 1.0 + (s + 1.0) * ((x - 1.0) ** 3) + s * ((x - 1.0) ** 2)

def load_rgba(fname):
    im = Image.open(os.path.join(AST_DIR, fname)).convert('RGBA')
    bb = im.getbbox()
    return im.crop(bb) if bb else im

# Load all 7 SPOTLESS Verified 3D Optimum Assets!
POSE_DRAW     = load_rgba('opt_pose_draw.png')
POSE_SLASH    = load_rgba('opt_pose_slash.png')
POSE_SHOULDER = load_rgba('opt_pose_shoulder.png')
POSE_FINISH   = load_rgba('opt_pose_finish.png')
CYBER_SWORD   = load_rgba('opt_cyber_sword.png')
CYBER_SHEATH  = load_rgba('opt_cyber_sheath.png')
OPT_LOGO      = load_rgba('optimum_logo_3d_clean.png')

# Flipped variants for Act 5/6 (Closed cap LEFT, OPEN MOUTH RIGHT, blade tip LEFT, HILT RIGHT, ribbons BOTTOM!)
CYBER_SWORD_FLIP  = CYBER_SWORD.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
CYBER_SHEATH_FLIP = CYBER_SHEATH.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

# Pre-build combined SHEATHED CYBER BLADE (hilt + chrome ∞ guard cleanly locked into cyber sheath!)
def build_sheathed_blade():
    sw, sh = CYBER_SWORD.size
    hw, hh = CYBER_SHEATH.size
    canvas = Image.new('RGBA', (1320, 260), (0, 0, 0, 0))
    # Hilt + ∞ crossguard on left (crop sword up to x=35.5% so blade sits neatly inside sheath!)
    hilt_guard = CYBER_SWORD.crop((0, 0, int(sw * 0.355), sh))
    canvas.alpha_composite(hilt_guard, (10, 22))
    sh_res = CYBER_SHEATH.resize((880, int(hh * (880 / hw))), Image.Resampling.LANCZOS)
    canvas.alpha_composite(sh_res, (395, 24))
    bb = canvas.getbbox()
    return canvas.crop(bb) if bb else canvas

SHEATHED_BLADE      = build_sheathed_blade()
SHEATHED_BLADE_FLIP = SHEATHED_BLADE.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

# Pre-build subtle platinum paper plate with fine studio vignette & micro-grain
def make_paper_plate():
    rng = np.random.default_rng(101)
    base = np.full((H, W, 3), PAPER_ICE, dtype=np.float32)
    noise = rng.normal(0, 2.0, (H, W, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - W * 0.5) / (W * 0.65)) ** 2 + ((yy - H * 0.5) / (H * 0.65)) ** 2)
    vig = np.clip(1.0 - 0.08 * (dist ** 2), 0.88, 1.0)[:, :, None]
    arr = np.clip((base + noise) * vig, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, 'RGB').convert('RGBA')

PAPER_PLATE = make_paper_plate()

def add_screen_glow(canvas_rgba, glow_rgb_img, strength=1.0):
    """True cinematic additive/screen glow composite (never leaves flat muddy borders!)."""
    base_rgb = canvas_rgba.convert('RGB')
    if strength < 0.999:
        glow_rgb_img = Image.fromarray(np.clip(np.array(glow_rgb_img, dtype=np.float32) * strength, 0, 255).astype(np.uint8), 'RGB')
    screened = ImageChops.screen(base_rgb, glow_rgb_img).convert('RGBA')
    return screened

def draw_soft_floor_shadow(canvas, cx, cy, rx, ry, alpha=78):
    sh_im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_im)
    sd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(18, 28, 46, int(alpha)))
    sh_im = sh_im.filter(ImageFilter.GaussianBlur(radius=11))
    canvas.alpha_composite(sh_im)

def paste_sprite(canvas, sprite, cx, cy, target_h=None, target_w=None, rot=0.0, alpha=1.0, shadow=False, anchor='center'):
    sw, sh = sprite.size
    if target_w is not None and target_h is None:
        tw = max(2, int(round(target_w)))
        th = max(2, int(round(sh * (tw / sw))))
    else:
        th = max(2, int(round(target_h or sh)))
        tw = max(2, int(round(sw * (th / sh))))
    sp = sprite.resize((tw, th), Image.Resampling.LANCZOS)
    if abs(rot) > 0.05:
        sp = sp.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)
    if alpha < 0.999:
        sp.putalpha(sp.getchannel('A').point(lambda v: int(v * alpha)))
    pw, ph = sp.size
    x0 = int(round(cx - pw / 2))
    y0 = int(round(cy - ph)) if anchor == 'bottom' else int(round(cy - ph / 2))
    foot_y = cy if anchor == 'bottom' else cy + ph / 2
    if shadow:
        draw_soft_floor_shadow(canvas, cx, foot_y - 4, int(tw * 0.35), max(7, int(th * 0.042)), alpha=int(82 * alpha))
    canvas.alpha_composite(sp, (x0, y0))

def draw_editorial_header(canvas, dark_mode=False):
    """Sleek Top-Left Optimum Editorial Header (matching reference's Scarlet Sheath lockup in new Optimum Theme!)."""
    d = ImageDraw.Draw(canvas)
    txt_main = CHROME_WHT if dark_mode else INK_DARK
    sub_col  = PLASMA_CYAN if dark_mode else (58, 74, 108)
    pill_bg  = (14, 22, 38, 240)

    paste_sprite(canvas, OPT_LOGO, 72, 62, target_w=78)
    d.text((122, 38), "OPTIMUM", fill=txt_main, font=load_font(30, 'heavy'))
    d.text((122, 72), "AETHER RIFT // CYBER BLADE", fill=sub_col, font=load_font(13, 'mono'))
    d.rounded_rectangle([34, 98, 296, 134], radius=6, fill=pill_bg, outline=PLASMA_CYAN, width=2)
    d.text((165, 116), "ZERO  ·  SEVER", fill=NEON_LIME, font=load_font(20, 'heavy'), anchor='mm')
    d.text((34, 144), "OPT-01 // INFINITY GUARD", fill=sub_col, font=load_font(11, 'mono'))

def apply_rgb_split(rgb, dx=8):
    dx = int(dx)
    if abs(dx) < 1:
        return rgb
    out = rgb.copy()
    # Edge-clamped chromatic shift (ZERO circular wrap-around slivers on left/right edges!)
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

def cam_shake(dt, amp=12.0, decay=18.0, seed=1):
    if dt < 0 or dt > 0.35:
        return 0, 0
    mag = amp * math.exp(-decay * dt)
    return int(math.sin(dt * 92 + seed * 3.1) * mag), int(math.cos(dt * 108 + seed * 5.3) * mag * 0.7)

def shift_arr(arr, dx, dy):
    if dx == 0 and dy == 0:
        return arr
    return cv2.warpAffine(arr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

# Helper: build the Iconic Dark-Obsidian & Neon-Lime Cyber Seal Stamp with EXACT 3D Optimum Logo!
def build_optimum_seal_stamp():
    sz = 234
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, sz - 8, sz - 8], radius=22, fill=(12, 18, 30, 250), outline=NEON_LIME, width=6)
    d.rounded_rectangle([20, 20, sz - 20, sz - 20], radius=14, outline=PLASMA_CYAN, width=2)
    for (cx, cy) in [(28, 28), (sz - 28, 28), (28, sz - 28), (sz - 28, sz - 28)]:
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=NEON_LIME)
    lw = 150
    lh = int(OPT_LOGO.height * (lw / OPT_LOGO.width))
    lg = OPT_LOGO.resize((lw, lh), Image.Resampling.LANCZOS)
    im.alpha_composite(lg, ((sz - lw) // 2, 42))
    d.text((sz // 2, 165), "OPTIMUM", fill=CHROME_WHT, font=load_font(28, 'heavy'), anchor='mm')
    d.text((sz // 2, 195), "AETHER · 01", fill=PLASMA_CYAN, font=load_font(13, 'mono'), anchor='mm')
    return im

OPTIMUM_SEAL = build_optimum_seal_stamp()

# Helper: soft additive plasma ignition flare (NO flat vector disk!)
def make_hilt_bloom_layer(hx, hy, radius, intensity=1.0, angle_deg=-12.0):
    g1 = Image.new('RGB', (W, H), (0, 0, 0))
    d1 = ImageDraw.Draw(g1)
    # Outer plasma cyan aura
    r1 = int(radius * 1.45)
    d1.ellipse([hx - r1, hy - r1, hx + r1, hy + r1], fill=(12, 145, 195))
    g1 = g1.filter(ImageFilter.GaussianBlur(radius=max(8, int(radius * 0.72))))

    g2 = Image.new('RGB', (W, H), (0, 0, 0))
    d2 = ImageDraw.Draw(g2)
    # Mid neon lime core + sleek tapered anamorphic sword-collar lens flare!
    r2 = int(radius * 0.58)
    d2.ellipse([hx - r2, hy - r2, hx + r2, hy + r2], fill=(125, 255, 85))
    ang = math.radians(angle_deg)
    fl_len = radius * 3.8
    dx, dy = math.cos(ang) * fl_len, math.sin(ang) * fl_len
    px, py = -math.sin(ang) * max(3, radius * 0.14), math.cos(ang) * max(3, radius * 0.14)
    d2.polygon([(hx - dx, hy - dy), (hx + px, hy + py), (hx + dx, hy + dy), (hx - px, hy - py)], fill=(100, 245, 255))
    # Cross star spike
    ang2 = ang + math.pi / 2.0
    dx2, dy2 = math.cos(ang2) * (radius * 1.8), math.sin(ang2) * (radius * 1.8)
    px2, py2 = -math.sin(ang2) * max(2, radius * 0.08), math.cos(ang2) * max(2, radius * 0.08)
    d2.polygon([(hx - dx2, hy - dy2), (hx + px2, hy + py2), (hx + dx2, hy + dy2), (hx - px2, hy - py2)], fill=(180, 255, 140))
    g2 = g2.filter(ImageFilter.GaussianBlur(radius=max(4, int(radius * 0.22))))

    g3 = Image.new('RGB', (W, H), (0, 0, 0))
    d3 = ImageDraw.Draw(g3)
    r3 = max(5, int(radius * 0.22))
    d3.ellipse([hx - r3, hy - r3, hx + r3, hy + r3], fill=(255, 255, 255))
    g3 = g3.filter(ImageFilter.GaussianBlur(radius=max(2, int(radius * 0.09))))

    comb = ImageChops.add(ImageChops.add(g1, g2), g3)
    if intensity < 0.999:
        comb = Image.fromarray(np.clip(np.array(comb, dtype=np.float32) * intensity, 0, 255).astype(np.uint8), 'RGB')
    return comb

# ==============================================================================
# ACT 1 (0.00 - 1.12s): Platinum Paper Intro -> Swirling Cyber Wind Vortex -> Eclipse
# ==============================================================================
def render_act1(t):
    canvas = PAPER_PLATE.copy()
    d = ImageDraw.Draw(canvas)

    # Expanding dark-indigo/cyan/lime plasma eclipse ring taking over at t >= 0.45s
    if t >= 0.45:
        ep = ease_in_out_cubic((t - 0.45) / 0.67)
        cx_r, cy_r = 710, 360
        r_ring = int(60 + 275 * ease_out_cubic(ep))
        d.ellipse([cx_r - r_ring, cy_r - r_ring, cx_r + r_ring, cy_r + r_ring],
                  fill=(12, 18, 34, int(238 * ep)), outline=PLASMA_CYAN, width=max(4, int(24 * ep)))
        d.ellipse([cx_r - r_ring - 12, cy_r - r_ring - 12, cx_r + r_ring + 12, cy_r + r_ring + 12],
                  outline=NEON_LIME, width=max(2, int(8 * ep)))
        if t > 0.85:
            dp = ease_in_cubic((t - 0.85) / 0.27)
            ov = Image.new('RGBA', (W, H), (*VOID_DARK, int(248 * dp)))
            canvas.alpha_composite(ov)
            d = ImageDraw.Draw(canvas)
            d.ellipse([cx_r - r_ring, cy_r - r_ring, cx_r + r_ring, cy_r + r_ring], outline=PLASMA_CYAN, width=18)
            d.ellipse([cx_r - r_ring + 12, cy_r - r_ring + 12, cx_r + r_ring - 12, cy_r + r_ring - 12], outline=NEON_LIME, width=6)

    # Swirling cyber wind & circuit vortex arcs (t >= 0.34s!)
    if t >= 0.34:
        vp = clamp01((t - 0.34) / 0.78)
        cx_v, cy_v = 670, 365
        for k in range(18):
            ang0 = (k * 20.0 + vp * 260.0) % 360.0
            rad = 95 + (k % 6) * 65 + 45 * (1.0 - vp)
            col = [INK_DARK, PLASMA_CYAN, NEON_LIME, LAVENDER][k % 4]
            if t > 0.90 and col == INK_DARK:
                col = PLASMA_CYAN
            d.arc([cx_v - rad, cy_v - rad, cx_v + rad, cy_v + rad],
                  start=ang0, end=ang0 + 45 + 35 * vp, fill=(*col, int(215 * min(1.0, vp * 2.5))), width=3 if k % 2 else 5)

    # 3D OPTIMUM CHARACTER & REDESIGNED CYBER BLADE!
    if t < 0.44:
        # Cool Opening Pose (opt_pose_finish holding clean neon blade + grounded Sheathed Blade right!)
        draw_soft_floor_shadow(canvas, 868, 636, 72, 13, alpha=70)
        paste_sprite(canvas, POSE_FINISH, 490, 622, target_h=455, anchor='bottom', shadow=True)
        paste_sprite(canvas, SHEATHED_BLADE, 795, 378, target_w=545, rot=-72.0)
    else:
        dp = ease_out_back(clamp01((t - 0.44) / 0.18), s=1.2)
        px_c = int(520 - 55 * clamp01((t - 0.44) / 0.68))
        paste_sprite(canvas, POSE_DRAW, px_c, 620, target_h=int(438 * (0.92 + 0.08 * dp)), anchor='bottom', shadow=(t < 0.88))
        if t > 0.62:
            sp_i = clamp01((t - 0.62) / 0.50)
            bloom = make_hilt_bloom_layer(px_c - 10, 488, radius=32 + 28 * sp_i, intensity=0.85 * sp_i, angle_deg=-10.0)
            canvas = add_screen_glow(canvas, bloom)

    draw_editorial_header(canvas, dark_mode=(t > 0.88))
    return np.array(canvas.convert('RGB'))

# ==============================================================================
# ACT 2 (1.12 - 3.23s): Charging Neon Plasma Vortex -> Explosive Unsheathe Action Slash!
# ==============================================================================
def render_act2(t):
    tl = t - 1.12  # 0.00 -> 2.11s
    canvas = Image.new('RGBA', (W, H), (*VOID_DARK, 255))
    cx, cy = 720, 360

    # 1. Massive Glowing Neon-Cyan / Lime / Lavender Concentric Energy Ring (screen-blended bloom!)
    ring_l = Image.new('RGB', (W, H), (0, 0, 0))
    rd = ImageDraw.Draw(ring_l)
    pulse = 1.0 + 0.035 * math.sin(tl * 16.0)
    r_main = int(282 * pulse)
    rd.ellipse([cx - r_main, cy - r_main, cx + r_main, cy + r_main], fill=(10, 36, 56), outline=PLASMA_CYAN, width=22)
    rd.ellipse([cx - r_main + 16, cy - r_main + 16, cx + r_main - 16, cy + r_main - 16], outline=NEON_LIME, width=8)
    rd.ellipse([cx - r_main - 16, cy - r_main - 16, cx + r_main + 16, cy + r_main + 16], outline=LAVENDER, width=5)
    canvas = add_screen_glow(canvas, ring_l.filter(ImageFilter.GaussianBlur(radius=18)), strength=0.85)
    canvas = add_screen_glow(canvas, ring_l, strength=0.95)

    if tl < 1.66:
        # Phase A (1.12 -> 2.78s): Intense Charging Vortex Sparks + Optimum Hero Crouched in Quick-Draw!
        u = clamp01(tl / 1.66)
        hx, hy = 438, 472  # EXACT glowing neon sword-collar ignition hub of POSE_DRAW!

        # Back swirling vortex arcs (behind character!)
        bg_fx = Image.new('RGB', (W, H), (0, 0, 0))
        bfd = ImageDraw.Draw(bg_fx)
        rng = np.random.default_rng(2026)
        for k in range(36):
            a_base = rng.uniform(0, 360) + tl * rng.uniform(130, 260) * (1 if k % 2 == 0 else -1)
            r_arc = rng.uniform(125, 445)
            col = [PLASMA_CYAN, NEON_LIME, CHROME_WHT, LAVENDER][k % 4]
            w_arc = int(rng.choice([2, 3, 5]))
            bfd.arc([hx - r_arc + 140, hy - r_arc - 70, hx + r_arc + 140, hy + r_arc - 70],
                    start=a_base, end=a_base + rng.uniform(26, 72), fill=col, width=w_arc)
        canvas = add_screen_glow(canvas, bg_fx.filter(ImageFilter.GaussianBlur(radius=5)), strength=0.75)
        canvas = add_screen_glow(canvas, bg_fx, strength=0.9)

        # Place 3D Optimum Quick-Draw Character CRISP & UNOBSCURED!
        jx = int(math.sin(tl * 75) * 3.5 * u)
        jy = int(math.cos(tl * 68) * 2.5 * u)
        paste_sprite(canvas, POSE_DRAW, 442 + jx, 425 + jy, target_h=435, rot=-5.0)

        # Foreground additive plasma hilt-collar bloom + sleek anamorphic sword flare + tiny floating sparks!
        fl_rad = 34 + 28 * u + 14 * (math.sin(tl * 22.0) ** 2)
        bloom = make_hilt_bloom_layer(hx + jx, hy + jy, radius=fl_rad, intensity=0.92, angle_deg=-13.0)
        canvas = add_screen_glow(canvas, bloom)

        # Foreground thin plasma wind streaks sweeping gently across lower blade
        fg_fx = Image.new('RGB', (W, H), (0, 0, 0))
        ffd = ImageDraw.Draw(fg_fx)
        for k in range(14):
            a_base = rng.uniform(0, 360) + tl * rng.uniform(200, 340)
            r_arc = rng.uniform(85, 290)
            col = PLASMA_CYAN if k % 2 == 0 else NEON_LIME
            ffd.arc([hx - r_arc, hy - r_arc, hx + r_arc, hy + r_arc],
                    start=a_base, end=a_base + rng.uniform(18, 42), fill=col, width=3)
        canvas = add_screen_glow(canvas, fg_fx.filter(ImageFilter.GaussianBlur(radius=3)), strength=0.8)

        draw_editorial_header(canvas, dark_mode=True)
        return np.array(canvas.convert('RGB'))

    else:
        # Phase B (2.78 -> 3.23s): EXPLOSIVE FULL-SCREEN CYBER SWORD UNSHEATHE SLASH!!
        u = clamp01((tl - 1.66) / 0.45)
        ep = ease_out_expo(u)
        # Energized solid cyan-lime core inside the big ring!
        d = ImageDraw.Draw(canvas)
        d.ellipse([cx - 274, cy - 274, cx + 274, cy + 274], fill=(14, 108, 138, 225), outline=NEON_LIME, width=14)

        # Blazing full-screen Hard-Light Cyber Blade Slash Beam tearing diagonally across the ring!
        beam = Image.new('RGB', (W, H), (0, 0, 0))
        bd = ImageDraw.Draw(beam)
        x0, y0 = -80, 585
        x1, y1 = int(-80 + (W + 260) * ep), int(585 - 445 * ep)
        bd.line([(x0, y0), (x1, y1)], fill=PLASMA_CYAN, width=54)
        bd.line([(x0, y0), (x1, y1)], fill=NEON_LIME, width=24)
        bd.line([(x0, y0), (x1, y1)], fill=CHROME_WHT, width=10)
        canvas = add_screen_glow(canvas, beam.filter(ImageFilter.GaussianBlur(radius=14)), strength=0.95)
        canvas = add_screen_glow(canvas, beam, strength=1.0)

        # Apply subtle chromatic split to background + slash beam BEFORE compositing hero so hero stays razor-sharp!
        arr_bg = apply_rgb_split(np.array(canvas.convert('RGB')), dx=int(12 * (1.0 - 0.45 * u)))
        canvas = Image.fromarray(arr_bg, 'RGB').convert('RGBA')

        # 3D OPTIMUM CHARACTER LEAPING IN EXPLOSIVE DIAGONAL SLASH (safely framed, ZERO head clipping!)
        sx = int(200 + 730 * ep)
        sy = int(465 - 125 * ep)  # Top stays comfortably below y=110 even with camera shake!
        for goff, ga in [(-125, 0.22), (-62, 0.46)]:
            paste_sprite(canvas, POSE_SLASH, sx + goff, sy + int(-goff * 0.22), target_h=415, rot=-11, alpha=ga)
        paste_sprite(canvas, POSE_SLASH, sx, sy, target_h=428, rot=-11)

        # Thin hot plasma spark line skimming over foreground blade edge
        fg_b = Image.new('RGB', (W, H), (0, 0, 0))
        ImageDraw.Draw(fg_b).line([(x0, y0), (x1, y1)], fill=CHROME_WHT, width=6)
        canvas = add_screen_glow(canvas, fg_b.filter(ImageFilter.GaussianBlur(radius=4)), strength=0.75)

        draw_editorial_header(canvas, dark_mode=True)
        arr = np.array(canvas.convert('RGB'))
        dx, dy = cam_shake(tl - 1.66, amp=13, decay=18, seed=22)
        return shift_arr(arr, dx, dy)

# ==============================================================================
# ACT 3 (3.23 - 3.85s): Pitch-Black Void + Razor-Sharp Curved Cyber Slash Hairline
# ==============================================================================
def render_act3(t):
    tl = t - 3.23  # 0.00 -> 0.62s
    u = clamp01(tl / 0.62)
    canvas = Image.new('RGBA', (W, H), (*VOID_DARK, 255))

    # Glowing Cyber Sheath (open mouth pointing toward top-right!) drifting cleanly at bottom-left
    paste_sprite(canvas, CYBER_SHEATH_FLIP, int(135 - 55 * u), int(630 + 25 * u), target_w=465, rot=17.5)

    # Razor-sharp curved glowing Electric-Cyan / Neon-Lime dimension slash hairline!
    arc_l = Image.new('RGB', (W, H), (0, 0, 0))
    ad = ImageDraw.Draw(arc_l)
    pts = []
    for x in range(0, W + 20, 24):
        frac = x / float(W)
        y = int(505 - 390 * (frac ** 0.78))
        pts.append((x, y))
    thick_glow = int(12 + 18 * ease_in_cubic(u))
    ad.line(pts, fill=PLASMA_CYAN, width=thick_glow)
    ad.line(pts, fill=NEON_LIME, width=max(4, thick_glow // 2))
    ad.line(pts, fill=CHROME_WHT, width=max(2, thick_glow // 4))
    canvas = add_screen_glow(canvas, arc_l.filter(ImageFilter.GaussianBlur(radius=9)), strength=0.95)
    canvas = add_screen_glow(canvas, arc_l, strength=1.0)
    return np.array(canvas.convert('RGB'))

# Pre-build rich radial cyber-sclera gradient plate for Act 4 Dimensional Eye!
def make_eye_sclera_plate():
    yy, xx = np.mgrid[0:H, 0:W]
    dx = (xx - W * 0.5) / 420.0
    dy = (yy - H * 0.5) / 210.0
    r = np.sqrt(dx * dx + dy * dy)
    # Rich cosmic indigo -> glowing teal-blue around iris -> dark anime upper eyelid shadow!
    g_core = np.clip(1.0 - r * 0.82, 0.0, 1.0)
    top_sh = np.clip((yy - (H * 0.5 - 155)) / 135.0, 0.35, 1.0)
    rr = np.clip((14 + 34 * g_core) * top_sh, 0, 255)
    gg = np.clip((20 + 74 * g_core) * top_sh, 0, 255)
    bb = np.clip((44 + 128 * g_core) * top_sh, 0, 255)
    arr = np.dstack([rr, gg, bb]).astype(np.uint8)
    return Image.fromarray(arr, 'RGB').convert('RGBA')

EYE_SCLERA_PLATE = make_eye_sclera_plate()

# ==============================================================================
# ACT 4 (3.85 - 9.95s): OPTIMUM DIMENSIONAL RIFT -> CYBER EYE WITH ∞ CORE -> SPINNING VORTEX -> SLASH!
# ==============================================================================
def render_act4(t):
    tl = t - 3.85  # 0.00 -> 6.10s
    canvas = Image.new('RGBA', (W, H), (*VOID_DARK, 255))

    rift_open = ease_out_expo(clamp01(tl / 0.55))
    zoom_r = 1.0 + 0.16 * ease_in_out_cubic(clamp01((tl - 0.6) / 5.2))
    cx, cy = W // 2, H // 2
    tilt = math.radians(-16.5)

    def rot_pt(lx, ly):
        rx = lx * math.cos(tilt) - ly * math.sin(tilt)
        ry = lx * math.sin(tilt) + ly * math.cos(tilt)
        return (cx + rx * zoom_r, cy + ry * zoom_r)

    half_w = 735.0
    max_h  = 180.0 * rift_open
    top_pts, bot_pts = [], []
    for i in range(41):
        s = -1.0 + 2.0 * (i / 40.0)
        env = max(0.0, (1.0 - s * s)) ** 1.35
        lx = s * half_w
        top_pts.append(rot_pt(lx, -max_h * env))
        bot_pts.append(rot_pt(lx,  max_h * env))
    rift_poly = top_pts + bot_pts[::-1]

    # 1. Background floating plasma dust & subtle cyber ember particles outside rift
    d = ImageDraw.Draw(canvas)
    rng_bg = np.random.default_rng(404)
    for k in range(60):
        px = (rng_bg.uniform(0, W) + tl * rng_bg.uniform(-18, 18)) % W
        py = (rng_bg.uniform(0, H) + tl * rng_bg.uniform(-14, 14)) % H
        pr = rng_bg.uniform(1.5, 3.8)
        col = [PLASMA_CYAN, NEON_LIME, LAVENDER][k % 3]
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(*col, 160))

    # 2. Render INTERIOR of the Dimensional Rift (clipped strictly inside rift_poly mask!)
    inner = Image.new('RGBA', (W, H), (10, 14, 28, 255))

    if tl < 0.62:
        # 3.85 - 4.47s: Blinding white-cyan/neon-lime rift tear opening!
        flash_u = 1.0 - clamp01((tl - 0.30) / 0.32)
        c_fill = (int(22 + 225 * flash_u), int(48 + 205 * flash_u), int(75 + 180 * flash_u), 255)
        ImageDraw.Draw(inner).rectangle([0, 0, W, H], fill=c_fill)
    elif tl < 3.95:
        # 4.47 - 7.80s: LUSH AAA CYBER-LAVENDER & ELECTRIC-CYAN OPTIMUM EYE OPENING + BLINKING!
        open_amt = ease_out_cubic(clamp01((tl - 0.62) / 0.48))
        if 3.30 <= tl <= 3.54:
            bl_u = (tl - 3.30) / 0.24
            open_amt = abs(math.cos(bl_u * math.pi)) ** 1.8

        inner = EYE_SCLERA_PLATE.copy()
        ir_r = int(126 * zoom_r)

        # Multi-layered additive luminous cyber iris!
        iris_glow = Image.new('RGB', (W, H), (0, 0, 0))
        igd = ImageDraw.Draw(iris_glow)
        # Outer luminous cyan/lavender halo ring
        igd.ellipse([cx - ir_r - 10, cy - ir_r - 10, cx + ir_r + 10, cy + ir_r + 10], fill=(16, 48, 108), outline=LAVENDER, width=10)
        igd.ellipse([cx - ir_r, cy - ir_r, cx + ir_r, cy + ir_r], fill=(18, 62, 128), outline=PLASMA_CYAN, width=7)
        # 48 delicate glowing iris energy fibers (alternating electric cyan, lavender, neon lime!)
        for k in range(48):
            ang = math.radians(k * 7.5 + tl * 14.0)
            col = PLASMA_CYAN if k % 4 in (0, 2) else (NEON_LIME if k % 4 == 1 else LAVENDER)
            r_in = ir_r * (0.42 if k % 2 == 0 else 0.54)
            r_out = ir_r * 0.94
            igd.line([(cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in),
                      (cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out)], fill=col, width=2 if k % 2 else 3)
        # Inner blazing cyan energy collar around pupil
        pr = int(ir_r * 0.48)
        igd.ellipse([cx - pr - 6, cy - pr - 6, cx + pr + 6, cy + pr + 6], outline=NEON_LIME, width=4)

        inner = add_screen_glow(inner, iris_glow.filter(ImageFilter.GaussianBlur(radius=10)), strength=0.82)
        inner = add_screen_glow(inner, iris_glow, strength=0.92)

        # Crisp obsidian pupil + subtle anime upper lid shadow + gleaming metallic Optimum ∞ hologram!
        idraw = ImageDraw.Draw(inner)
        idraw.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], fill=(5, 8, 16, 255), outline=PLASMA_CYAN, width=3)
        # Subtle cyan halo behind Optimum logo inside pupil
        lg_halo = Image.new('RGB', (W, H), (0, 0, 0))
        ImageDraw.Draw(lg_halo).ellipse([cx - int(pr * 0.85), cy - int(pr * 0.55), cx + int(pr * 0.85), cy + int(pr * 0.55)], fill=(25, 130, 165))
        inner = add_screen_glow(inner, lg_halo.filter(ImageFilter.GaussianBlur(radius=14)), strength=0.65)
        paste_sprite(inner, OPT_LOGO, cx, cy, target_w=int(ir_r * 0.88), alpha=0.94)

        # Glossy anime specular catchlights (top-left primary + bottom-right secondary!)
        idraw = ImageDraw.Draw(inner)
        idraw.ellipse([cx - int(ir_r * 0.58), cy - int(ir_r * 0.50), cx - int(ir_r * 0.30), cy - int(ir_r * 0.24)], fill=(245, 252, 255, 230))
        idraw.ellipse([cx + int(ir_r * 0.34), cy + int(ir_r * 0.28), cx + int(ir_r * 0.48), cy + int(ir_r * 0.42)], fill=(140, 248, 255, 185))

        # Eyelid shutters closing cleanly during open/blink
        if open_amt < 0.98:
            lid_h = int((1.0 - open_amt) * 195 * zoom_r)
            idraw.rectangle([0, 0, W, cy - int(170 * zoom_r) + lid_h], fill=(10, 14, 26, 255))
            idraw.rectangle([0, cy + int(170 * zoom_r) - lid_h, W, H], fill=(10, 14, 26, 255))
    else:
        # 7.80 - 9.95s: AAA HYPNOTIC SPINNING PLASMA TURBINE VORTEX RING!
        vt = tl - 3.95
        inner = Image.new('RGBA', (W, H), (6, 10, 22, 255))
        vr = int(134 * zoom_r)
        v_glow = Image.new('RGB', (W, H), (0, 0, 0))
        vd = ImageDraw.Draw(v_glow)
        # Outer blazing plasma ring
        vd.ellipse([cx - vr, cy - vr, cx + vr, cy + vr], fill=(10, 28, 52), outline=PLASMA_CYAN, width=18)
        vd.ellipse([cx - vr + 10, cy - vr + 10, cx + vr - 10, cy + vr - 10], outline=NEON_LIME, width=6)
        # 24 overlapping glowing spiral turbine arcs spinning fast!
        for k in range(24):
            ang0 = (k * 15.0 + vt * 330.0) % 360.0
            rad_s = vr * (0.35 + 0.58 * ((k % 6) / 5.0))
            col = [PLASMA_CYAN, NEON_LIME, CHROME_WHT, LAVENDER][k % 4]
            vd.arc([cx - rad_s, cy - rad_s, cx + rad_s, cy + rad_s],
                   start=ang0, end=ang0 + 58, fill=col, width=4 if k % 2 else 6)
        inner = add_screen_glow(inner, v_glow.filter(ImageFilter.GaussianBlur(radius=12)), strength=0.90)
        inner = add_screen_glow(inner, v_glow, strength=0.95)
        paste_sprite(inner, OPT_LOGO, cx, cy, target_w=int(vr * 0.86), rot=vt * 45.0, alpha=0.82)

    # Composite clipped rift interior onto void
    rmask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(rmask).polygon(rift_poly, fill=255)
    canvas.paste(inner, (0, 0), rmask)

    # 3. Blazing Multi-Layer Neon Rim + Crackling Electric-Cyan/Lime/Lavender Lightning Tendrils!
    rim = Image.new('RGB', (W, H), (0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.polygon(rift_poly, outline=PLASMA_CYAN, width=24)
    rd.polygon(rift_poly, outline=NEON_LIME, width=11)
    rd.polygon(rift_poly, outline=CHROME_WHT, width=4)
    rng_l = np.random.default_rng(int(t * 15) + 44)
    for k in range(28):
        idx_p = int(rng_l.integers(2, len(rift_poly) - 2))
        bx, by = rift_poly[idx_p]
        ang = math.atan2(by - cy, bx - cx) + rng_l.uniform(-0.5, 0.5)
        pts_l = [(bx, by)]
        cur_x, cur_y = bx, by
        for seg in range(4):
            step_l = rng_l.uniform(16, 36)
            ang += rng_l.uniform(-0.65, 0.65)
            cur_x += math.cos(ang) * step_l
            cur_y += math.sin(ang) * step_l
            pts_l.append((cur_x, cur_y))
        lc = [PLASMA_CYAN, NEON_LIME, LAVENDER][k % 3]
        rd.line(pts_l, fill=lc, width=2)
    canvas = add_screen_glow(canvas, rim.filter(ImageFilter.GaussianBlur(radius=12)), strength=0.95)
    canvas = add_screen_glow(canvas, rim, strength=1.0)

    # 4. SECOND EXPLOSIVE SWORD ACTION CLIMAX (9.18 -> 9.95s, tl >= 5.33s!):
    if tl >= 5.33:
        su = clamp01((tl - 5.33) / 0.77)
        sp = ease_out_expo(clamp01(su / 0.35))
        sl = Image.new('RGB', (W, H), (0, 0, 0))
        sd = ImageDraw.Draw(sl)
        sx0, sy0 = 1340, 145
        sx1, sy1 = int(1340 - 1420 * sp), int(145 + 435 * sp)
        sd.line([(sx0, sy0), (sx1, sy1)], fill=PLASMA_CYAN, width=36)
        sd.line([(sx0, sy0), (sx1, sy1)], fill=NEON_LIME, width=16)
        sd.line([(sx0, sy0), (sx1, sy1)], fill=CHROME_WHT, width=7)
        if su > 0.25:
            rng_s = np.random.default_rng(int(t * 30))
            for k in range(20):
                ang = rng_s.uniform(0, 6.28)
                sd.line([(cx, cy), (cx + math.cos(ang) * 780, cy + math.sin(ang) * 780)],
                        fill=[CHROME_WHT, PLASMA_CYAN, NEON_LIME][k % 3], width=3)
        canvas = add_screen_glow(canvas, sl.filter(ImageFilter.GaussianBlur(radius=10)), strength=0.95)
        canvas = add_screen_glow(canvas, sl, strength=1.0)

        # Apply strong chromatic RGB split to the Rift + Slash Rays BEFORE compositing hero so hero stays razor-sharp!
        arr_bg = apply_rgb_split(np.array(canvas.convert('RGB')), dx=int(15 * math.sin(su * math.pi)))
        canvas = Image.fromarray(arr_bg, 'RGB').convert('RGBA')

        # 3D Optimum Action Slash Hero gliding crisply across the cleaved dimensional rift!
        if su > 0.20:
            hu = clamp01((su - 0.20) / 0.80)
            hx = int(1020 - 690 * ease_out_cubic(hu))
            hy = int(285 + 165 * ease_out_cubic(hu))
            paste_sprite(canvas, POSE_SLASH, hx + 68, hy - 22, target_h=380, rot=10, alpha=0.35)
            paste_sprite(canvas, POSE_SLASH, hx, hy, target_h=395, rot=10, alpha=0.98)

        arr = np.array(canvas.convert('RGB'))
        dx, dy = cam_shake(tl - 5.33, amp=15, decay=15, seed=99)
        return shift_arr(arr, dx, dy)

    return np.array(canvas.convert('RGB'))

# ==============================================================================
# ACT 5 (9.95 - 12.75s): Halftone Manga Wipe -> Mid-Air Blade Spin -> Blade-Tip-First Sheath CLICK -> Macro Pan!
# ==============================================================================
def render_act5(t):
    tl = t - 9.95  # 0.00 -> 2.80s
    canvas = PAPER_PLATE.copy()
    d = ImageDraw.Draw(canvas)

    # 1. Manga Halftone Dot Sweep Transition from Obsidian Void -> Platinum Paper (tl < 0.72s!)
    if tl < 0.72:
        wp = ease_out_cubic(tl / 0.72)
        ht = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(ht)
        band_half = int(42 + 640 * wp)
        for y in range(0, H, 18):
            for x in range(0, W, 18):
                line_y = 560.0 - 380.0 * (x / float(W))
                dist = abs(y - line_y)
                if dist > band_half:
                    if dist > band_half + 110:
                        hd.rectangle([x, y, x + 18, y + 18], fill=(*VOID_DARK, 255))
                    else:
                        u_d = (dist - band_half) / 110.0
                        r = max(2, int(10 * u_d))
                        col = VOID_DARK if (x + y) % 54 != 0 else PLASMA_CYAN
                        hd.ellipse([x + 9 - r, y + 9 - r, x + 9 + r, y + 9 + r], fill=(*col, 240))
        canvas.alpha_composite(ht)

    # 2. Twin Crisp Diagonal Electric-Cyan & Neon-Lime Slash Track Lines across paper (tl < 2.15s)
    if tl < 2.15:
        l_al = int(235 * clamp01(1.0 - max(0.0, (tl - 1.75) / 0.40)))
        d.line([(-40, 585), (W + 40, 170)], fill=(*PLASMA_CYAN, l_al), width=10)
        d.line([(-40, 585), (W + 40, 170)], fill=(*NEON_LIME, l_al), width=4)
        d.line([(-40, 565), (W + 40, 150)], fill=(*INK_DARK, int(l_al * 0.65)), width=2)
        rng_sp = np.random.default_rng(510)
        for k in range(38):
            sx = rng_sp.uniform(60, W - 60)
            line_y = 585.0 - 415.0 * (sx / float(W))
            sy = line_y + rng_sp.uniform(-160, 160)
            sr = rng_sp.uniform(2.5, 9.0)
            col = [NEON_LIME, PLASMA_CYAN, INK_DARK, LAVENDER][k % 4]
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(*col, l_al))

    # Exact diagonal unit axis along +17.5 deg (bottom-left -> top-right)!
    ANG_DEG = 17.5
    ang_r = math.radians(ANG_DEG)
    ux, uy = math.cos(ang_r), -math.sin(ang_r)  # (+0.9537, -0.3007)
    # Normal vector (up-left perpendicular to blade) to align blade spine cleanly with sheath mouth!
    nx, ny = -uy, ux  # (-0.3007, -0.9537) -> wait: (-uy, ux) = (+0.3007, +0.9537) downward; let's verify!
    # Wait: (ux, uy) = (0.9537, -0.3007). Perpendicular UP-LEFT is (-0.3007, -0.9537).
    # In CYBER_SHEATH_FLIP (width 470, height ~108): the sheath bar occupies the UPPER ~60% (so center of sheath BAR is shifted slightly UP from sprite center by ~16px along (-0.30, -0.95)!).
    upx, upy = -math.sin(ang_r), -math.cos(ang_r)

    if tl < 1.85:
        # Phase A (9.95 -> 11.80s): Mid-Air Spinning Cyber Blade Swooping BLADE-TIP-FIRST into Open Sheath Mouth -> CLICK!!
        sh_p = ease_out_cubic(clamp01(tl / 0.95))
        sh_x = 245.0 + 215.0 * sh_p   # settles cleanly at (460, 445)
        sh_y = 513.0 - 68.0 * sh_p

        if tl < 1.02:
            # CYBER_SWORD_FLIP (BLADE TIP ON LEFT, HILT ON RIGHT!) spinning cleanly inside frame into exact +17.5 deg alignment!
            sp_u = ease_in_out_cubic(tl / 1.02)
            # End pose at sp_u=1.0 is cleanly right outside the open sheath mouth (offset = +530px along axis -> zero pre-overlap!)
            end_bx = sh_x + 530.0 * ux + 18.0 * upx
            end_by = sh_y + 530.0 * uy + 18.0 * upy
            start_bx, start_by = 865.0, 315.0  # Fully visible inside 720p frame from frame 0 of Act 5!
            bx = start_bx + (end_bx - start_bx) * sp_u + 42.0 * math.sin(sp_u * math.pi)
            by = start_by + (end_by - start_by) * sp_u - 35.0 * math.sin(sp_u * math.pi)
            brot = -78.0 + (ANG_DEG + 78.0) * sp_u
            sw_w = int(525 + 110 * sp_u)
            # Always draw SWORD first then SHEATH on top so tip can NEVER visually clip over the sheath collar!
            paste_sprite(canvas, CYBER_SWORD_FLIP, bx, by, target_w=sw_w, rot=brot)
            paste_sprite(canvas, CYBER_SHEATH_FLIP, sh_x, sh_y, target_w=470, rot=ANG_DEG)
        else:
            # 10.97 -> 11.80s: Blade SLIDES BLADE-TIP-FIRST STRAIGHT INSIDE THE OPEN SHEATH -> METALLIC CLICK SHOCKWAVE!!
            in_u = ease_in_cubic(clamp01((tl - 1.02) / 0.58))
            # Smooth coaxial entry from +530px (tip just at open mouth) -> +118px (∞ crossguard locked flush!)
            off = 530.0 - 412.0 * in_u
            bx = sh_x + off * ux + 18.0 * upx
            by = sh_y + off * uy + 18.0 * upy
            paste_sprite(canvas, CYBER_SWORD_FLIP, bx, by, target_w=635, rot=ANG_DEG)
            paste_sprite(canvas, CYBER_SHEATH_FLIP, sh_x, sh_y, target_w=470, rot=ANG_DEG)

            # Iconic Circular Neon-Cyan/Lime Sheath-Click Shockwave Ping right at the EXACT locking ∞ collar!
            if tl >= 1.58:
                cu = clamp01((tl - 1.58) / 0.27)
                px_c = int(sh_x + 225.0 * ux + 16.0 * upx)
                py_c = int(sh_y + 225.0 * uy + 16.0 * upy)
                rc = int(16 + 158 * ease_out_expo(cu))
                ca = int(245 * (1.0 - cu * 0.72))
                d = ImageDraw.Draw(canvas)
                d.ellipse([px_c - rc, py_c - rc, px_c + rc, py_c + rc], outline=(*PLASMA_CYAN, ca), width=5)
                d.ellipse([px_c - int(rc * 0.74), py_c - int(rc * 0.74), px_c + int(rc * 0.74), py_c + int(rc * 0.74)],
                          outline=(*NEON_LIME, ca), width=3)
                for k in range(8):
                    ang = math.radians(k * 45.0)
                    d.line([(px_c + math.cos(ang) * (rc * 0.48), py_c + math.sin(ang) * (rc * 0.48)),
                            (px_c + math.cos(ang) * (rc * 1.24), py_c + math.sin(ang) * (rc * 1.24))],
                           fill=(*PLASMA_CYAN, ca), width=3)
                if cu < 0.55:
                    gl = make_hilt_bloom_layer(px_c, py_c, radius=24 * (1.0 - cu), intensity=0.9, angle_deg=ANG_DEG)
                    canvas = add_screen_glow(canvas, gl)
        return np.array(canvas.convert('RGB'))

    else:
        # Phase B (11.80 -> 12.75s): SEAMLESS Macro Zoom Pan Along Sheathed Cyber Blade -> Rotating Upright Into Act 6!
        u = clamp01((tl - 1.85) / 0.95)
        # Peak macro zoom EARLY while horizontal (u ~ 0.28 -> 1.34x), then smoothly pull back to 1.0x BEFORE vertical turn so hilt & tip NEVER clip top/bottom!
        zm = 1.0 + 0.34 * math.sin(clamp01(u / 0.68) * math.pi)
        rot_b = ANG_DEG + (105.5 - ANG_DEG) * ease_in_out_cubic(clamp01((u - 0.28) / 0.72))
        bx = 560.0 + (685.0 - 560.0) * ease_in_out_cubic(u)
        by = 412.0 + (372.0 - 412.0) * ease_in_out_cubic(u)
        tw_b = int((682.0 + (545.0 - 682.0) * ease_in_out_cubic(u)) * zm)
        paste_sprite(canvas, SHEATHED_BLADE_FLIP, bx, by, target_w=tw_b, rot=rot_b)
        return np.array(canvas.convert('RGB'))

# ==============================================================================
# ACT 6 (12.75 - 14.633s): Iconic Cool Hero Shoulder Pose + Upright Sheathed Blade + 3D OPTIMUM Logo Seal Stamp!
# ==============================================================================
def render_act6(t):
    tl = t - 12.75  # 0.00 -> 1.883s
    canvas = PAPER_PLATE.copy()
    d = ImageDraw.Draw(canvas)

    # Subtle architectural cyber-grid framing hairlines on clean platinum studio canvas
    d.line([(48, 48), (168, 48)], fill=(170, 188, 212, 195), width=2)
    d.line([(48, 48), (48, 122)], fill=(170, 188, 212, 195), width=2)
    d.line([(W - 48, H - 48), (W - 168, H - 48)], fill=(170, 188, 212, 195), width=2)
    d.line([(W - 48, H - 48), (W - 48, H - 122)], fill=(170, 188, 212, 195), width=2)
    d.text((62, 58), "OPTIMUM // AETHER RIFT", fill=(105, 124, 152, 220), font=load_font(14, 'mono'))

    # Center: Upright Sheathed Cyber Blade settling continuously from Act 5 (+105.5 deg) with soft floor contact shadow!
    sett = ease_out_cubic(clamp01(tl / 0.38))
    draw_soft_floor_shadow(canvas, 756, 636, 72, 13, alpha=70)
    paste_sprite(canvas, SHEATHED_BLADE_FLIP, 685, 372, target_w=545, rot=105.5 - 3.5 * (1.0 - sett))

    # Left-center: 3D OPTIMUM CHARACTER STRIKING ULTRA-COOL SHOULDER-REST SWAGGER POSE!
    ent = ease_out_back(clamp01(tl / 0.35), s=1.1)
    breathe = 1.0 + 0.011 * math.sin(tl * 3.8)
    paste_sprite(canvas, POSE_SHOULDER, int(378 - 35 * (1.0 - ent)), 628, target_h=int(478 * breathe), anchor='bottom', shadow=True)

    # 13.45s -> 14.633s (tl >= 0.70s): ICONIC 3D METALLIC OPTIMUM LOGO SEAL STAMP SLAMS DOWN WITH NEON SPLATTER!
    dx, dy = 0, 0
    if tl >= 0.70:
        su = clamp01((tl - 0.70) / 0.20)
        sc_stamp = 1.65 - 0.65 * ease_out_back(su, s=1.2)
        sx, sy = 1005, 412  # Generous breathing room right of upright cyber blade — ZERO splatter overlap!
        rng_st = np.random.default_rng(1345)
        sp_p = ease_out_expo(clamp01((tl - 0.70) / 0.45))
        for k in range(32):
            ang = rng_st.uniform(0, 6.28)
            dist = 98 + rng_st.uniform(18, 92) * sp_p
            px = sx + math.cos(ang) * dist
            py = sy + math.sin(ang) * dist
            pr = rng_st.uniform(2.5, 8.0)
            col = [NEON_LIME, PLASMA_CYAN, LAVENDER, INK_DARK][k % 4]
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(*col, 235))

        paste_sprite(canvas, OPTIMUM_SEAL, sx, sy, target_w=int(232 * sc_stamp), alpha=clamp01(su * 2.2))
        dx, dy = cam_shake(tl - 0.70, amp=11, decay=24, seed=13)

    arr = np.array(canvas.convert('RGB'))
    return shift_arr(arr, dx, dy)


def render_frame(fi):
    t = fi / FPS
    if t < 1.12:
        return render_act1(t)
    elif t < 3.23:
        return render_act2(t)
    elif t < 3.85:
        return render_act3(t)
    elif t < 9.95:
        return render_act4(t)
    elif t < 12.75:
        return render_act5(t)
    else:
        return render_act6(t)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview-only', action='store_true')
    args = ap.parse_args()

    if args.preview_only:
        tests = [
            ('CP_01_Act1_Open',     0.20),
            ('CP_02_Act1_Draw',     0.75),
            ('CP_03_Act2_Vortex',   2.10),
            ('CP_04_Act2_Slash',    3.05),
            ('CP_05_Act4_OptEye',   5.80),
            ('CP_06_Act4_Vortex',   8.50),
            ('CP_07_Act4_Cleave',   9.60),
            ('CP_08_Act5_Spin',    10.45),
            ('CP_09_Act5_PreIn',   11.05),
            ('CP_10_Act5_Click',   11.68),
            ('CP_11_Act5_Macro',   12.35),
            ('CP_12_Act6_Hero',    14.10),
        ]
        thumbs = []
        for lbl, tt in tests:
            fi = min(int(round(tt * FPS)), TOTAL_FRAMES - 1)
            rgb = render_frame(fi)
            Image.fromarray(rgb, 'RGB').save(os.path.join(PREV_DIR, f'{lbl}.png'))
            th = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), (480, 270), interpolation=cv2.INTER_AREA)
            cv2.rectangle(th, (0, 0), (310, 26), (0, 0, 0), -1)
            cv2.putText(th, f'{lbl} ({tt:.2f}s)', (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (138, 255, 61), 1, cv2.LINE_AA)
            thumbs.append(th)
        cols, rows = 2, 6
        grid = np.zeros((rows * 270, cols * 480, 3), dtype=np.uint8)
        for i, th in enumerate(thumbs):
            r, c = divmod(i, cols)
            grid[r*270:(r+1)*270, c*480:(c+1)*480] = th
        cv2.imwrite(os.path.join(PREV_DIR, 'CHECKPOINT2_V2_12_PREVIEWS.jpg'), grid, [cv2.IMWRITE_JPEG_QUALITY, 94])
        print('Saved CHECKPOINT2_V2_12_PREVIEWS.jpg!')
        return

    print(f'Rendering {TOTAL_FRAMES} frames ({TOTAL_FRAMES/FPS:.3f}s @ {FPS:.0f}fps, {W}x{H}) — 100% CPU-Safe...')
    proc = subprocess.Popen([
        'ffmpeg', '-y', '-threads', '4',
        '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
        VIDEO_ONLY
    ], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for fi in range(TOTAL_FRAMES):
        rgb = render_frame(fi)
        proc.stdin.write(rgb.tobytes())
        if fi % 60 == 0:
            print(f'  Rendered frame {fi:3d}/{TOTAL_FRAMES} ({fi/FPS:5.2f}s)')

    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0, 'FFmpeg encode failed!'
    print(f'DONE! Full video -> {VIDEO_ONLY}')

if __name__ == '__main__':
    main()
