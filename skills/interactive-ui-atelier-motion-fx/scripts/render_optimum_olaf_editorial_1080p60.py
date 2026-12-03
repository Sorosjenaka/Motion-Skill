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

SCRATCH_DIR = r'C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f\scratch\optimum_olaf_editorial'
WEB_AST = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Official_Web'
DARK_AST = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps'
PREV_DIR = os.path.join(SCRATCH_DIR, 'previews_v1')
VIDEO_ONLY = os.path.join(SCRATCH_DIR, 'Optimum_OlafUI_Editorial_1080p60_VideoOnly.mp4')
os.makedirs(PREV_DIR, exist_ok=True)

# === THEME: WARM SWISS ARCHITECTURAL ATELIER × LIQUID MERCURY × SIGNAL VERMILION ===
# RGB tuples (0..255) for PIL and normalized float32 RGB for OpenCV/NumPy compositing
COL_DARK_BG     = (17, 16, 15)       # #11100F Espresso-Obsidian
COL_DARK_GRID   = (38, 34, 30)       # #26221E Bronze-Taupe Grid
COL_LIGHT_BG    = (245, 240, 230)    # #F5F0E6 Warm Alabaster Drafting Paper
COL_LIGHT_GRID  = (224, 215, 200)    # #E0D7C8 Warm Taupe Hairline Grid
COL_INK         = (23, 21, 19)       # #171513 Carbon Espresso Ink
COL_INK_MUTED   = (132, 122, 110)    # #847A6E Warm Slate Ink
COL_VERMILION   = (232, 77, 28)      # #E84D1C Signal Vermilion
COL_AMBER       = (236, 160, 44)     # #ECA02C Burnished Amber-Gold
COL_COBALT      = (36, 86, 211)      # #2456D3 MIT Blueprint Cobalt
COL_MERCURY     = (212, 220, 228)    # #D4DCE4 Liquid Mercury Chrome
COL_EMERALD     = (30, 148, 104)     # #1E9468 Mainnet Live Status
COL_IVORY       = (252, 249, 243)    # #FCF9F3 Warm Hardware Ivory
COL_PURE_BLACK  = (11, 10, 10)       # #0B0A0A Studio Lockup Black

# Fonts
F_BOLD     = r'C:\Windows\Fonts\segoeuib.ttf'
F_SEMI     = r'C:\Windows\Fonts\seguisb.ttf' if os.path.exists(r'C:\Windows\Fonts\seguisb.ttf') else r'C:\Windows\Fonts\segoeuib.ttf'
F_REG      = r'C:\Windows\Fonts\segoeui.ttf'
F_LIGHT    = r'C:\Windows\Fonts\segoeuil.ttf'
F_BAHN     = r'C:\Windows\Fonts\bahnschrift.ttf'
F_SERIF_I  = r'C:\Windows\Fonts\georgiai.ttf'
F_SERIF_BI = r'C:\Windows\Fonts\georgiaz.ttf'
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


def _load_rgba(path, max_dim=None):
    im = Image.open(path).convert('RGBA')
    if max_dim is not None:
        im.thumbnail((max_dim, max_dim), Image.LANCZOS)
    return im


def _make_circle_avatar(im_rgba, size, ring_col=None, ring_w=0, bg_col=None):
    src = im_rgba.copy()
    w, h = src.size
    m = min(w, h)
    src = src.crop(((w - m) // 2, (h - m) // 2, (w + m) // 2, (h + m) // 2))
    inner = max(8, size - ring_w * 2)
    src = src.resize((inner, inner), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    if bg_col is not None:
        d0 = ImageDraw.Draw(out)
        d0.ellipse([ring_w, ring_w, size - ring_w - 1, size - ring_w - 1], fill=bg_col + (255,))
    mask = Image.new('L', (inner, inner), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, inner - 1, inner - 1], fill=255)
    out.paste(src, (ring_w, ring_w), mask)
    if ring_col is not None and ring_w > 0:
        # 2x anti-aliased ring
        s2 = size * 2
        ring_img = Image.new('RGBA', (s2, s2), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ring_img)
        dr.ellipse([ring_w, ring_w, s2 - ring_w - 1, s2 - ring_w - 1], outline=ring_col + (255,), width=ring_w * 2)
        ring_img = ring_img.resize((size, size), Image.LANCZOS)
        out = Image.alpha_composite(out, ring_img)
    return out


def _make_rounded_card(im_rgba, cw, ch, radius=26, bg_col=(24, 22, 20), border_col=(212, 220, 228, 120), pad=14, fit='contain'):
    card = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    # Anti-aliased rounded mask at 2x
    m2 = Image.new('L', (cw * 2, ch * 2), 0)
    ImageDraw.Draw(m2).rounded_rectangle([0, 0, cw * 2 - 1, ch * 2 - 1], radius=radius * 2, fill=255)
    mask = m2.resize((cw, ch), Image.LANCZOS)

    bg = Image.new('RGBA', (cw, ch), bg_col + (255,))
    src = im_rgba.copy()
    inner_w, inner_h = max(8, cw - pad * 2), max(8, ch - pad * 2)
    if fit == 'cover':
        sc = max(inner_w / src.width, inner_h / src.height)
        nw, nh = int(round(src.width * sc)), int(round(src.height * sc))
        src = src.resize((nw, nh), Image.LANCZOS)
        x0 = (nw - inner_w) // 2
        y0 = (nh - inner_h) // 2
        src = src.crop((x0, y0, x0 + inner_w, y0 + inner_h))
        bg.paste(src, (pad, pad), src)
    else:
        src.thumbnail((inner_w, inner_h), Image.LANCZOS)
        px = (cw - src.width) // 2
        py = (ch - src.height) // 2
        bg.paste(src, (px, py), src)

    card.paste(bg, (0, 0), mask)
    if border_col is not None:
        b2 = Image.new('RGBA', (cw * 2, ch * 2), (0, 0, 0, 0))
        ImageDraw.Draw(b2).rounded_rectangle([2, 2, cw * 2 - 3, ch * 2 - 3], radius=radius * 2, outline=border_col, width=4)
        card = Image.alpha_composite(card, b2.resize((cw, ch), Image.LANCZOS))
    return card


def _make_grid_bg(bg_rgb, grid_rgb, step=64, grain_sigma=2.2, rays=False):
    arr = np.zeros((H, W, 3), dtype=np.float32)
    arr[:, :] = np.array(bg_rgb, dtype=np.float32)

    # Architectural subtle vignette / ambient light gradient
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.5)
    ny = (yy - H * 0.5) / (H * 0.5)
    r2 = nx * nx + ny * ny

    if bg_rgb[0] < 60:
        # Dark atelier wide silky warm studio top-left amber glow + subtle cool balance
        glow1 = np.exp(-(((xx - W * 0.24) / 820.0) ** 2 + ((yy - H * 0.20) / 620.0) ** 2))
        glow2 = np.exp(-(((xx - W * 0.80) / 760.0) ** 2 + ((yy - H * 0.78) / 580.0) ** 2))
        arr += glow1[:, :, None] * np.array([22.0, 13.0, 6.0], dtype=np.float32)
        arr += glow2[:, :, None] * np.array([8.0, 11.0, 22.0], dtype=np.float32)
        if rays:
            ang = np.arctan2(yy + 180.0, xx + 220.0)
            beam = (0.5 + 0.5 * np.sin(ang * 14.0)) ** 3.2 * np.exp(-r2 * 0.35)
            arr += beam[:, :, None] * np.array([22.0, 13.0, 5.0], dtype=np.float32)
    else:
        # Warm alabaster paper soft subtle radial studio brightness
        arr -= np.clip(r2 * 6.5, 0.0, 11.0)[:, :, None]

    # Hairline grid lines
    g_col = np.array(grid_rgb, dtype=np.float32)
    arr[::step, :] = arr[::step, :] * 0.42 + g_col * 0.58
    arr[:, ::step] = arr[:, ::step] * 0.42 + g_col * 0.58

    # Micro crosshairs at major intersections every 4 steps
    major = step * 4
    for y in range(major, H, major):
        for x in range(major, W, major):
            arr[max(0, y - 5):min(H, y + 6), x] = arr[max(0, y - 5):min(H, y + 6), x] * 0.2 + g_col * 0.8
            arr[y, max(0, x - 5):min(W, x + 6)] = arr[y, max(0, x - 5):min(W, x + 6)] * 0.2 + g_col * 0.8

    # Subtle tactile drafting grain
    rng = np.random.default_rng(77 if bg_rgb[0] < 60 else 88)
    arr += rng.normal(0.0, grain_sigma, (H, W, 1)).astype(np.float32)
    return np.clip(arr, 0, 255).astype(np.uint8)


def _catmull_rom_chain(pts, n_per_seg=28):
    if len(pts) < 2:
        return np.array(pts, dtype=np.float32)
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = [np.array(p, dtype=np.float32) for p in P[i - 1:i + 3]]
        ts = np.linspace(0.0, 1.0, n_per_seg, endpoint=(i == len(P) - 3))
        for t in ts:
            t2, t3 = t * t, t * t * t
            pt = 0.5 * (
                (2 * p1)
                + (-p0 + p2) * t
                + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                + (-p0 + 3 * p1 - 3 * p2 + p3) * t3
            )
            out.append(pt)
    return np.array(out, dtype=np.float32)


def _build_cursive_optimum_strokes():
    """
    Hand-crafted continuous architectural monoline calligraphic splines for 'Optimum'
    plus sweeping underline flourish. Normalized coords in canvas around center (960, 520).
    """
    cx, cy = 960.0, 505.0
    sc = 1.08

    def tr(pts):
        return [(cx + (x - 420.0) * sc, cy + (y - 0.0) * sc) for (x, y) in pts]

    # Stroke 1: Elegant calligraphic 'O'
    s_O = _catmull_rom_chain(tr([
        (108, -72), (74, -84), (30, -64), (10, -14), (18, 44),
        (54, 72), (102, 56), (126, 8), (118, -50), (88, -74), (66, -42), (96, -12), (144, 18)
    ]), 24)

    # Stroke 2: Continuous connected 'p t i m u m'
    s_ptimum = _catmull_rom_chain(tr([
        # enter 'p' upstroke -> smooth curved descender -> bounce back up into bowl
        (144, 18), (176, -34), (168, 36), (156, 104), (158, 114), (168, 102), (174, 42), (182, -24),
        (214, -36), (236, -12), (224, 34), (190, 44), (176, 30),
        # glide into 't' tall stem -> loop down to baseline
        (232, 34), (274, -18), (300, -108), (288, -26), (280, 32), (304, 42),
        # glide into 'i' stem -> baseline
        (338, 12), (354, -26), (344, 30), (366, 42),
        # glide into 'm' (3 smooth rounded arches)
        (398, 10), (416, -28), (408, 36), (418, -6), (446, -28), (464, -4), (456, 38),
        (468, -6), (498, -28), (518, -2), (512, 36), (534, 42),
        # glide into 'u' (smooth cup)
        (566, 8), (582, -26), (572, 26), (594, 42), (624, 14), (636, -26), (626, 32), (648, 42),
        # glide into final 'm' (3 smooth arches + graceful exit tail)
        (680, 10), (698, -28), (690, 36), (700, -6), (728, -28), (746, -4), (738, 38),
        (750, -6), (780, -28), (800, -2), (794, 36), (824, 40), (854, 14)
    ]), 16)

    # Stroke 3: Crisp 't' crossbar
    s_tbar = _catmull_rom_chain(tr([(262, -64), (294, -68), (328, -64)]), 16)

    # Stroke 4: 'i' dot
    s_idot = _catmull_rom_chain(tr([(359, -62), (362, -59), (358, -56), (355, -59), (359, -62)]), 8)

    # Stroke 5: Sweeping editorial underline flourish right beneath 'Optimum'
    s_under = _catmull_rom_chain(tr([
        (30, 118), (240, 134), (480, 132), (720, 114), (868, 92)
    ]), 28)

    strokes = [s_O, s_ptimum, s_tbar, s_idot, s_under]
    # Compute cumulative arc lengths so pen speed feels natural & uniform
    seg_lens = []
    for st in strokes:
        diffs = np.diff(st, axis=0)
        d = np.sqrt((diffs[:, 0] ** 2) + (diffs[:, 1] ** 2))
        cum = np.concatenate([[0.0], np.cumsum(d)])
        seg_lens.append(cum)
    return strokes, seg_lens


def _init_assets():
    if _G.get('ready'):
        return

    _G['bg_dark']      = _make_grid_bg(COL_DARK_BG, COL_DARK_GRID, step=64, grain_sigma=2.0, rays=False)
    _G['bg_dark_rays'] = _make_grid_bg(COL_DARK_BG, COL_DARK_GRID, step=64, grain_sigma=2.0, rays=True)
    _G['bg_light']     = _make_grid_bg(COL_LIGHT_BG, COL_LIGHT_GRID, step=64, grain_sigma=2.2, rays=False)

    # Load ALL verified real Optimum official assets
    _G['blob_asset']    = _load_rgba(os.path.join(WEB_AST, 'blob_asset.png'), 560)
    _G['blob_peanut']   = _load_rgba(os.path.join(WEB_AST, 'blob_peanut.png'), 360)
    _G['blob_sphere']   = _load_rgba(os.path.join(WEB_AST, 'blob_sphere.png'), 200)
    _G['blob_triangle'] = _load_rgba(os.path.join(WEB_AST, 'blob_triangle.png'), 340)
    _G['rlnc_diagram']  = _load_rgba(os.path.join(WEB_AST, 'rlnc_diagram.png'), 960)
    _G['chart_spread']  = _load_rgba(os.path.join(WEB_AST, 'x_chart_spread.webp'), 960)
    _G['chart_slots']   = _load_rgba(os.path.join(WEB_AST, 'x_chart_slots.webp'), 960)
    _G['mainnet_gfx']   = _load_rgba(os.path.join(WEB_AST, 'x_mainnet_launch.webp'), 800)
    _G['docs_logo']     = _load_rgba(os.path.join(WEB_AST, 'docs_logo_dark.png'), 900)
    _G['op_webclip']    = _load_rgba(os.path.join(WEB_AST, 'op_webclip.png'), 256)
    _G['x_avatar']      = _load_rgba(os.path.join(WEB_AST, 'x_avatar.jpg'), 256)
    _G['founder_muriel']= _load_rgba(os.path.join(WEB_AST, 'founder_muriel.webp'), 380)
    _G['founder_kent']  = _load_rgba(os.path.join(WEB_AST, 'founder_kent.webp'), 380)

    # Official Optimum 3D mascot bust (cropped cleanly to head+shoulders for OlafMotion finale & badge!)
    hero_full = _load_rgba(os.path.join(DARK_AST, 'pose_hero.png'))
    # Crop tight around head & upper torso for charming mascot bust
    alpha_h = np.array(hero_full)[:, :, 3]
    ys, xs = np.where(alpha_h > 25)
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    bust_y1 = y0 + int((y1 - y0) * 0.56)
    mascot_bust = hero_full.crop((max(0, x0 - 8), max(0, y0 - 8), min(hero_full.width, x1 + 8), min(hero_full.height, bust_y1)))
    mascot_bust.thumbnail((330, 330), Image.LANCZOS)
    # Apply silky 38px vertical bottom alpha feather so torso melts smoothly into studio obsidian!
    mb_arr = np.array(mascot_bust)
    fh = min(40, mb_arr.shape[0] // 4)
    fade_v = np.linspace(1.0, 0.0, fh, dtype=np.float32)[:, None] ** 1.4
    mb_arr[-fh:, :, 3] = np.clip(mb_arr[-fh:, :, 3].astype(np.float32) * fade_v, 0, 255).astype(np.uint8)
    _G['mascot_bust'] = Image.fromarray(mb_arr, 'RGBA')

    # Circular avatar badges
    _G['avatar_chrome_vermilion'] = _make_circle_avatar(_G['x_avatar'], 124, ring_col=COL_VERMILION, ring_w=6)
    _G['avatar_hub_icon']         = _make_circle_avatar(_G['op_webclip'], 106, ring_col=COL_VERMILION, ring_w=5, bg_col=COL_IVORY)
    _G['avatar_muriel_sm']        = _make_circle_avatar(_G['founder_muriel'], 74, ring_col=COL_AMBER, ring_w=4, bg_col=(36, 33, 30))

    # Partner logos (circular / clean rounded chips)
    partner_files = [
        'partner_blk.png', 'partner_obl.png', 'partner_puf.png',
        'partner_lug.png', 'partner_stf.png', 'partner_tws.png',
        'partner_gfm.png', 'partner_sim.png', 'partner_evr.jpg'
    ]
    _G['partners'] = [_load_rgba(os.path.join(WEB_AST, pf), 180) for pf in partner_files]

    # Pre-built Shot 3 orbiting cards (10 real Optimum visual cards!)
    card_specs = [
        (_G['blob_asset'],     (28, 25, 23), (232, 77, 28, 175),  'contain', 18),
        (_G['chart_spread'],   (248, 244, 236), (236, 160, 44, 185), 'cover', 10),
        (_G['rlnc_diagram'],   (250, 247, 240), (36, 86, 211, 185),  'contain', 12),
        (_G['partners'][0],    (24, 22, 34), (212, 220, 228, 165), 'contain', 18),
        (_G['blob_triangle'],  (26, 24, 22), (236, 160, 44, 175), 'contain', 16),
        (_G['chart_slots'],    (248, 244, 236), (232, 77, 28, 185),  'cover', 10),
        (_G['founder_muriel'], (30, 27, 25), (236, 160, 44, 175), 'contain', 10),
        (_G['partners'][1],    (18, 36, 34), (30, 148, 104, 180), 'contain', 16),
        (_G['partners'][2],    (26, 24, 34), (212, 220, 228, 165), 'contain', 16),
        (_G['blob_peanut'],    (26, 24, 22), (232, 77, 28, 175),  'contain', 16),
    ]
    _G['orbit_cards'] = []
    for idx, (im, bgc, bdc, fitm, pad) in enumerate(card_specs):
        sz = (280, 210) if idx in (1, 2, 5) else (220, 220)
        _G['orbit_cards'].append(_make_rounded_card(im, sz[0], sz[1], radius=30, bg_col=bgc, border_col=bdc, pad=pad, fit=fitm))

    # Shot 6 real Optimum plate embeds (high-res crisp chart & RLNC diagram cards)
    _G['plate_chart_spread'] = _make_rounded_card(_G['chart_spread'], 420, 220, radius=20, bg_col=COL_IVORY, border_col=(23, 21, 19, 80), pad=10, fit='contain')
    _G['plate_chart_slots']  = _make_rounded_card(_G['chart_slots'], 420, 220, radius=20, bg_col=COL_IVORY, border_col=(23, 21, 19, 80), pad=10, fit='contain')
    _G['plate_rlnc_diag']    = _make_rounded_card(_G['rlnc_diagram'], 420, 300, radius=20, bg_col=COL_IVORY, border_col=(23, 21, 19, 80), pad=10, fit='contain')

    # Pre-built Shot 7 real telemetry preview card
    _G['dock_chart_thumb'] = _make_rounded_card(_G['chart_spread'], 340, 140, radius=16, bg_col=COL_IVORY, border_col=(232, 77, 28, 140), pad=8, fit='contain')

    # Pre-built Cursive Optimum Splines for Shot 8
    _G['cursive_strokes'], _G['cursive_lens'] = _build_cursive_optimum_strokes()

    # Pre-built clean official wordmark (docs_logo cropped tight + tinted versions)
    dl = _G['docs_logo']
    dl_a = np.array(dl)[:, :, 3]
    dys, dxs = np.where(dl_a > 20)
    dl_tight = dl.crop((int(dxs.min()), int(dys.min()), int(dxs.max()) + 1, int(dys.max()) + 1))
    dl_tight.thumbnail((620, 160), Image.LANCZOS)
    _G['wordmark_ivory'] = dl_tight

    # Also build official metallic ∞ mark crop (left ~22% of docs_logo_dark) + x_avatar chrome ring
    _G['ready'] = True


# === DRAWING HELPERS (PIL & NUMPY COMPOSITING) ===

def paste_centered(canvas_pil, sprite_rgba, cx, cy, scale=1.0, angle_deg=0.0, alpha=1.0, blur_px=0.0, chroma_px=0.0):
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
    if chroma_px > 0.5:
        arr = np.array(im)
        sh = int(round(chroma_px))
        r = np.roll(arr[:, :, 0], -sh, axis=1)
        b = np.roll(arr[:, :, 2], sh, axis=1)
        a = np.maximum(arr[:, :, 3], np.maximum(np.roll(arr[:, :, 3], -sh, axis=1), np.roll(arr[:, :, 3], sh, axis=1)) // 2)
        arr[:, :, 0] = r
        arr[:, :, 2] = b
        arr[:, :, 3] = a
        im = Image.fromarray(arr, 'RGBA')
    if alpha < 0.996:
        arr = np.array(im)
        arr[:, :, 3] = np.clip(arr[:, :, 3].astype(np.float32) * alpha, 0, 255).astype(np.uint8)
        im = Image.fromarray(arr, 'RGBA')
    px = int(round(cx - im.width * 0.5))
    py = int(round(cy - im.height * 0.5))
    canvas_pil.alpha_composite(im, dest=(px, py))


def draw_soft_shadow_pill(canvas_pil, x0, y0, x1, y1, radius, fill_rgba, border_rgba=None, border_w=2, shadow_alpha=46, shadow_blur=24, shadow_dy=12):
    w = max(4, int(round(x1 - x0)))
    h = max(4, int(round(y1 - y0)))
    pad = shadow_blur * 2 + abs(shadow_dy) + 8
    layer = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    if shadow_alpha > 0:
        sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle(
            [pad, pad + shadow_dy, pad + w, pad + h + shadow_dy],
            radius=radius,
            fill=(18, 15, 12, shadow_alpha),
        )
        sh = sh.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
        layer = Image.alpha_composite(layer, sh)

    dr = ImageDraw.Draw(layer)
    dr.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius, fill=fill_rgba, outline=border_rgba, width=border_w if border_rgba else 0)
    canvas_pil.alpha_composite(layer, dest=(int(round(x0 - pad)), int(round(y0 - pad))))


def draw_multiplayer_cursor(canvas_pil, tip_x, tip_y, label, pill_col=COL_COBALT, text_col=COL_IVORY, scale=1.0, glow_col=None):
    if glow_col is not None:
        g_sz = int(170 * scale)
        g = Image.new('RGBA', (g_sz, g_sz), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([g_sz // 4, g_sz // 4, g_sz * 3 // 4, g_sz * 3 // 4], fill=glow_col + (155,))
        g = g.filter(ImageFilter.GaussianBlur(radius=24 * scale))
        canvas_pil.alpha_composite(g, dest=(int(tip_x - g_sz // 2), int(tip_y - g_sz // 2)))

    # Crisp vector cursor pointer polygon
    pts = np.array([
        [0, 0], [0, 34], [9, 26], [17, 40], [23, 36], [15, 23], [27, 23]
    ], dtype=np.float32) * scale
    pts[:, 0] += tip_x
    pts[:, 1] += tip_y
    dr = ImageDraw.Draw(canvas_pil)
    poly = [(float(p[0]), float(p[1])) for p in pts]
    dr.polygon(poly, fill=pill_col + (255,), outline=COL_IVORY + (255,))

    if label:
        f = ImageFont.truetype(F_BOLD, max(12, int(round(20 * scale))))
        tb = dr.textbbox((0, 0), label, font=f)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        px0 = tip_x + 22 * scale
        py0 = tip_y + 26 * scale
        pad_x, pad_y = 14 * scale, 8 * scale
        rx0, ry0 = px0, py0
        rx1, ry1 = px0 + tw + pad_x * 2, py0 + th + pad_y * 2
        draw_soft_shadow_pill(canvas_pil, rx0, ry0, rx1, ry1, radius=int(12 * scale),
                              fill_rgba=pill_col + (248,), border_rgba=COL_IVORY + (90,), border_w=2,
                              shadow_alpha=55, shadow_blur=10, shadow_dy=5)
        dr = ImageDraw.Draw(canvas_pil)
        dr.text((rx0 + pad_x - tb[0], ry0 + pad_y - tb[1]), label, font=f, fill=text_col + (255,))


def draw_precision_pointer(canvas_pil, tip_x, tip_y, scale=1.0, pressed=False):
    sc = scale * (0.88 if pressed else 1.0)
    pts = np.array([
        [0, 0], [0, 42], [11, 32], [20, 48], [27, 44], [18, 28], [32, 28]
    ], dtype=np.float32) * sc
    pts[:, 0] += tip_x
    pts[:, 1] += tip_y
    dr = ImageDraw.Draw(canvas_pil)
    # Soft drop shadow
    sh_poly = [(float(p[0] + 3), float(p[1] + 5)) for p in pts]
    dr.polygon(sh_poly, fill=(0, 0, 0, 95))
    poly = [(float(p[0]), float(p[1])) for p in pts]
    dr.polygon(poly, fill=(20, 18, 17, 255), outline=(252, 249, 243, 255))


def draw_text_centered(dr, cx, cy, text, font, fill):
    tb = dr.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    dr.text((cx - tw * 0.5 - tb[0], cy - th * 0.5 - tb[1]), text, font=font, fill=fill)
    return tw, th


def warp_25d_rgba(img_rgba, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0, zoom=1.0, tx=0.0, ty=0.0, out_w=W, out_h=H):
    """True pinhole 3D perspective plane warp for 2.5D UI macro tilts & pill ladders."""
    arr = np.array(img_rgba)
    sh, sw = arr.shape[:2]
    f = 1550.0
    cx, cy = out_w * 0.5, out_h * 0.5

    rx, ry, rz = math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg)
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]], dtype=np.float32)
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]], dtype=np.float32)
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]], dtype=np.float32)
    R = Rz @ Ry @ Rx

    hw, hh = sw * 0.5, sh * 0.5
    corners_3d = np.array([[-hw, -hh, 0], [hw, -hh, 0], [hw, hh, 0], [-hw, hh, 0]], dtype=np.float32)
    rot = corners_3d @ R.T
    tz = f / max(0.05, zoom)
    zs = np.maximum(220.0, rot[:, 2] + tz)
    dst = np.zeros((4, 2), dtype=np.float32)
    dst[:, 0] = cx + tx + (rot[:, 0] * f) / zs
    dst[:, 1] = cy + ty + (rot[:, 1] * f) / zs

    src = np.array([[0, 0], [sw - 1, 0], [sw - 1, sh - 1], [0, sh - 1]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(arr, M, (out_w, out_h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return Image.fromarray(warped, 'RGBA')


# === SHOT 1 & 2 (0.00 - 2.07s) & SHOT 3 (2.07 - 3.43s): MULTI-TOOL WORDMARK "Optimum" ===

def draw_optimum_wordmark_layer(t, scale_mul=1.0, alpha_mul=1.0, include_cursor=True):
    """Renders OlafMotion-inspired multi-tool 'Optimum' wordmark in Warm Swiss Atelier theme."""
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)

    # Letter slots horizontally centered across W=1920
    # Letters: O   p   t   i   m   u   m
    base_y = 540.0
    xs = [495, 656, 795, 902, 1052, 1218, 1384]

    f_heavy  = ImageFont.truetype(F_BOLD, 198)
    f_sans   = ImageFont.truetype(F_SEMI, 192)
    f_italic = ImageFont.truetype(F_SERIF_I, 212)
    f_mono_s = ImageFont.truetype(F_MONO_B, 21)
    f_mono_t = ImageFont.truetype(F_MONO, 19)

    # Halftone shockwave ring behind 'm' at 0.52 - 1.05s (mirroring OlafMotion's halftone flash!)
    if 0.48 <= t <= 1.25:
        hu = clamp01((t - 0.48) / 0.77)
        ring_r = 120.0 + 420.0 * ease_out_cubic(hu)
        ring_a = int(175 * math.sin(hu * math.pi))
        if ring_a > 4:
            # Halftone dotted ring in Burnished Amber
            for deg in range(0, 360, 6):
                rad = math.radians(deg)
                for dr_off, dot_r in [(-22, 4), (0, 6), (22, 4)]:
                    rr = ring_r + dr_off
                    dx = 1052 + rr * math.cos(rad)
                    dy = base_y + rr * math.sin(rad)
                    dr.ellipse([dx - dot_r, dy - dot_r, dx + dot_r, dy + dot_r], fill=COL_AMBER + (ring_a,))

    # Staggered kinetic pop-in timings for each glyph (0.00 - 0.85s)
    ent = [ease_out_back(clamp01((t - i * 0.055) / 0.34), s=1.35) for i in range(7)]

    # 1. 'O' inside Signal Vermilion Frame Bounding Box (Slot #50,256 / 182ms P95)
    o_sc = max(0.01, ent[0])
    o_y = base_y + (1.0 - o_sc) * 45.0
    bx0, by0, bx1, by1 = xs[0] - 84, o_y - 102, xs[0] + 84, o_y + 92
    dr.rectangle([bx0, by0, bx1, by1], fill=(232, 77, 28, 22), outline=COL_VERMILION + (240,), width=3)
    # 4 crisp corner handles
    for hx, hy in [(bx0, by0), (bx1, by0), (bx0, by1), (bx1, by1)]:
        dr.rectangle([hx - 6, hy - 6, hx + 6, hy + 6], fill=COL_IVORY + (255,), outline=COL_VERMILION + (255,), width=2)
    # Top frame tag & bottom dimension pill
    dr.text((bx0 + 2, by0 - 28), "Slot #50,256", font=f_mono_t, fill=COL_MERCURY + (205,))
    draw_soft_shadow_pill(layer, bx0 + 6, by1 + 10, bx0 + 148, by1 + 42, radius=7,
                          fill_rgba=COL_VERMILION + (248,), shadow_alpha=40, shadow_blur=8, shadow_dy=3)
    dr = ImageDraw.Draw(layer)
    draw_text_centered(dr, bx0 + 77, by1 + 26, "182ms P95", f_mono_s, COL_IVORY + (255,))
    draw_text_centered(dr, xs[0], o_y - 8, "O", f_heavy, COL_IVORY + (255,))

    # 2. 'p' styled in Burnished Amber-Gold with vertical vector stem handle
    p_sc = max(0.01, ent[1])
    p_y = base_y + (1.0 - p_sc) * -42.0
    draw_text_centered(dr, xs[1], p_y - 4, "p", f_heavy, COL_AMBER + (255,))
    # Vertical vector stem handle on left of 'p'
    vx = xs[1] - 58
    dr.line([(vx, p_y - 114), (vx, p_y + 104)], fill=COL_IVORY + (185,), width=2)
    for hy in [p_y - 114, p_y + 104]:
        dr.ellipse([vx - 5, hy - 5, vx + 5, hy + 5], fill=COL_AMBER + (255,), outline=COL_IVORY + (255,), width=2)

    # 3. 't' rendered as Architectural Blueprint Wireframe Outline + Bezier slider below
    t_sc = max(0.01, ent[2])
    t_y = base_y + (1.0 - t_sc) * 38.0
    tb_t = dr.textbbox((0, 0), "t", font=f_sans)
    tw_t, th_t = tb_t[2] - tb_t[0], tb_t[3] - tb_t[1]
    dr.text((xs[2] - tw_t * 0.5 - tb_t[0], t_y - 12 - th_t * 0.5 - tb_t[1]), "t", font=f_sans,
            fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=COL_MERCURY + (245,))
    # Vector Bezier anchor nodes around 't'
    for nx, ny in [(xs[2] - 28, t_y - 46), (xs[2] + 34, t_y - 46), (xs[2] - 4, t_y + 72)]:
        dr.ellipse([nx - 4, ny - 4, nx + 4, ny + 4], fill=COL_COBALT + (255,), outline=COL_IVORY + (255,), width=1)

    # Horizontal Telemetry Scrubber Slider underneath 't' & 'i'
    sl_x0, sl_x1, sl_y = xs[2] - 50, xs[3] + 44, base_y + 114
    dr.line([(sl_x0, sl_y), (sl_x1, sl_y)], fill=COL_COBALT + (245,), width=4)
    knob_x = lerp(sl_x0 + 18, sl_x1 - 24, 0.5 + 0.45 * math.sin(t * 2.8))
    dr.ellipse([sl_x0 - 5, sl_y - 5, sl_x0 + 5, sl_y + 5], fill=COL_COBALT + (255,))
    dr.ellipse([sl_x1 - 5, sl_y - 5, sl_x1 + 5, sl_y + 5], fill=COL_COBALT + (255,))
    dr.ellipse([knob_x - 8, sl_y - 8, knob_x + 8, sl_y + 8], fill=COL_IVORY + (255,), outline=COL_COBALT + (255,), width=3)

    # 4. 'i' clean Brushed Mercury sans
    i_sc = max(0.01, ent[3])
    i_y = base_y + (1.0 - i_sc) * -36.0
    draw_text_centered(dr, xs[3], i_y - 14, "i", f_heavy, COL_MERCURY + (255,))

    # 5. 'm' — Hero Morph: Luminous Amber Flash Box (0.52-0.84s) -> Italic Signal Vermilion Serif 'm'!
    m_y = base_y
    if 0.50 <= t < 0.78:
        # Bright vertical/horizontal flash morph box like OlafMotion shot_001!
        fu = (t - 0.50) / 0.28
        bw = lerp(52, 168, ease_out_cubic(fu))
        bh = lerp(220, 96, ease_out_cubic(fu))
        col_f = COL_IVORY if fu < 0.45 else COL_AMBER
        dr.rounded_rectangle([xs[4] - bw * 0.5, m_y - bh * 0.5, xs[4] + bw * 0.5, m_y + bh * 0.5], radius=14, fill=col_f + (255,))
    else:
        m_sc = max(0.01, ent[4])
        draw_text_centered(dr, xs[4], m_y - 10 + (1.0 - m_sc) * 28.0, "m", f_italic, COL_VERMILION + (255,))

    # 6. 'u' clean crisp Blueprint Outline
    u_sc = max(0.01, ent[5])
    u_y = base_y + (1.0 - u_sc) * -34.0
    tb_u = dr.textbbox((0, 0), "u", font=f_sans)
    tw_u, th_u = tb_u[2] - tb_u[0], tb_u[3] - tb_u[1]
    dr.text((xs[5] - tw_u * 0.5 - tb_u[0], u_y - 4 - th_u * 0.5 - tb_u[1]), "u", font=f_sans,
            fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=COL_IVORY + (240,))

    # 7. Final 'm' inside Dashed Copper-Amber Packet-Shard Box
    m2_sc = max(0.01, ent[6])
    m2_y = base_y + (1.0 - m2_sc) * 38.0
    dx0, dy0, dx1, dy1 = xs[6] - 88, m2_y - 78, xs[6] + 88, m2_y + 84
    # Dashed rectangle perimeter
    dash_col = COL_AMBER + (225,)
    for x in range(int(dx0), int(dx1), 16):
        dr.line([(x, dy0), (min(int(dx1), x + 9), dy0)], fill=dash_col, width=2)
        dr.line([(x, dy1), (min(int(dx1), x + 9), dy1)], fill=dash_col, width=2)
    for y in range(int(dy0), int(dy1), 16):
        dr.line([(dx0, y), (dx0, min(int(dy1), y + 9))], fill=dash_col, width=2)
        dr.line([(dx1, y), (dx1, min(int(dy1), y + 9))], fill=dash_col, width=2)
    draw_text_centered(dr, xs[6], m2_y - 4, "m", f_heavy, COL_AMBER + (255,))

    # Subtle Swiss technical sub-caption above/below wordmark
    f_cap = ImageFont.truetype(F_MONO_B, 20)
    cap_a = int(205 * clamp01((t - 0.35) / 0.45))
    draw_text_centered(dr, W * 0.5, 360, "UNIVERSAL DATA ACCELERATION NETWORK  •  POWERED BY MIT RLNC", f_cap, COL_MERCURY + (cap_a,))

    # Multiplayer cursor tagged 'mump2p' glides up to click italic 'm'
    if include_cursor and t >= 0.42:
        cu = ease_out_cubic(clamp01((t - 0.42) / 0.65))
        cx_c = lerp(1240, xs[4] + 22, cu) + math.sin(t * 3.0) * 4.0
        cy_c = lerp(795, base_y + 38, cu) + math.cos(t * 2.5) * 3.0
        draw_multiplayer_cursor(layer, cx_c, cy_c, "mump2p", pill_col=COL_COBALT, text_col=COL_IVORY, scale=1.08, glow_col=COL_COBALT)

    if abs(scale_mul - 1.0) > 1e-3 or alpha_mul < 0.996:
        out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        paste_centered(out, layer, W * 0.5, H * 0.5, scale=scale_mul, alpha=alpha_mul)
        return out
    return layer


def render_shot_1_2_3(t):
    """0.00 - 3.433s: Dark Atelier Grid -> Multi-tool 'Optimum' -> Bokeh Real Optimum Cards Burst -> Implode to Light!"""
    bg = _G['bg_dark_rays'].copy()
    canvas = Image.fromarray(bg, 'RGB').convert('RGBA')

    # Subtle ambient liquid-chrome Optimum metaball floating softly in background depth
    paste_centered(canvas, _G['blob_asset'], 1580 + math.sin(t * 1.1) * 16, 480 + math.cos(t * 0.9) * 14,
                   scale=1.18, angle_deg=t * 4.0, alpha=0.22, blur_px=9.0)
    paste_centered(canvas, _G['blob_peanut'], 280 - math.sin(t * 1.3) * 14, 720,
                   scale=1.10, angle_deg=-18.0 + t * 5.0, alpha=0.20, blur_px=8.0)

    if t < 2.067:
        # Shots 1 & 2: Subtle breathing push-in on 'Optimum' wordmark
        zoom = 0.95 + 0.08 * ease_out_cubic(clamp01(t / 1.95))
        wm = draw_optimum_wordmark_layer(t, scale_mul=zoom, alpha_mul=1.0, include_cursor=True)
        canvas.alpha_composite(wm)

        # Crisp 2-frame warm alabaster flash at 1.96 - 2.067s (mirroring OlafMotion shot_002 end!)
        if t >= 1.95:
            fu = clamp01((t - 1.95) / 0.117)
            fa = int(245 * math.sin(fu * math.pi))
            flash = Image.new('RGBA', (W, H), COL_LIGHT_BG + (fa,))
            canvas.alpha_composite(flash)
        return np.array(canvas.convert('RGB'))

    else:
        # Shot 3 (2.067 - 3.433s): Radial Orbiting Bokeh Explosion of 10 REAL Optimum Visual Cards -> Implode!
        tl = t - 2.067
        dur = 3.433 - 2.067  # 1.366s
        u = clamp01(tl / dur)

        # Burst out (0.0 -> 0.65) then vacuum implode into center star cluster (0.65 -> 1.0)
        if u < 0.68:
            eu = ease_out_cubic(u / 0.68)
            r_mul = 0.25 + 1.08 * eu
            wm_sc = 0.88 + 0.16 * eu
            wm_al = 1.0
            card_blur_base = 2.8 + 4.5 * eu
        else:
            iu = ease_in_cubic((u - 0.68) / 0.32)
            r_mul = 1.33 * (1.0 - 0.96 * iu)
            wm_sc = 1.04 * (1.0 - 0.82 * iu)
            wm_al = max(0.0, 1.0 - iu * 1.15)
            card_blur_base = 7.3 - 4.0 * iu

        # Wordmark sits crisp in the focal center
        wm = draw_optimum_wordmark_layer(2.05 + tl * 0.2, scale_mul=max(0.08, wm_sc), alpha_mul=wm_al, include_cursor=(u < 0.72))
        canvas.alpha_composite(wm)

        # 10 REAL Optimum cards orbiting in dramatic foreground/midground bokeh
        angles = np.linspace(0.0, 2 * math.pi, 10, endpoint=False) + 0.22
        radii  = [560, 680, 620, 740, 580, 690, 610, 730, 570, 660]
        tilts  = [-18, 14, -12, 22, -24, 16, -15, 20, -10, 18]
        for idx, card in enumerate( _G['orbit_cards'] ):
            ang = angles[idx] + tl * 0.32 * (1 if idx % 2 == 0 else -1)
            rad = radii[idx] * r_mul
            cx = W * 0.5 + math.cos(ang) * rad * 1.16
            cy = H * 0.5 + math.sin(ang) * rad * 0.76
            sc = (0.78 + 0.42 * (idx % 3) * 0.5) * (0.28 + 0.88 * min(1.0, r_mul))
            if u >= 0.68:
                sc *= max(0.08, 1.0 - 0.85 * ease_in_cubic((u - 0.68) / 0.32))
            blur = max(0.5, card_blur_base * (0.55 + 0.5 * (idx % 2)))
            paste_centered(canvas, card, cx, cy, scale=sc, angle_deg=tilts[idx] + tl * 14.0,
                           alpha=0.92, blur_px=blur, chroma_px=4.5 * min(1.0, r_mul))

        # Final 0.24s flash/dissolve cleanly onto Warm Alabaster Paper!
        if u > 0.80:
            wu = ease_in_cubic((u - 0.80) / 0.20)
            light_bg = Image.fromarray(_G['bg_light'], 'RGB').convert('RGBA')
            arr_c = np.array(canvas.convert('RGB')).astype(np.float32)
            arr_l = np.array(light_bg.convert('RGB')).astype(np.float32)
            blended = (arr_c * (1.0 - wu) + arr_l * wu).astype(np.uint8)
            return blended

        return np.array(canvas.convert('RGB'))


# === SHOT 4 (3.433 - 5.633s): WARM ALABASTER RADIAL ARCHITECTURE WHEEL -> PILL MORPH ===

def render_shot_4(t):
    tl = t - 3.433
    dur = 5.633 - 3.433  # 2.200s
    canvas = Image.fromarray(_G['bg_light'].copy(), 'RGB').convert('RGBA')
    dr = ImageDraw.Draw(canvas)

    cx, cy = W * 0.5, H * 0.5

    # Match-cut Morph phase at end (1.88s -> 2.20s): Center circle slides left & extrudes into Frosted Magnifying Pill!
    if tl >= 1.88:
        mu = ease_in_out_cubic(clamp01((tl - 1.88) / 0.32))
        pill_x0 = lerp(cx - 78, cx - 430, mu)
        pill_x1 = lerp(cx + 78, cx + 430, mu)
        pill_y0 = cy - 82
        pill_y1 = cy + 82
        draw_soft_shadow_pill(canvas, pill_x0, pill_y0, pill_x1, pill_y1, radius=82,
                              fill_rgba=COL_IVORY + (248,), border_rgba=COL_VERMILION + (int(lerp(245, 70, mu)),),
                              border_w=3, shadow_alpha=int(lerp(28, 52, mu)), shadow_blur=24, shadow_dy=12)
        # Warm vermilion sweep highlight inside pill during morph
        dr = ImageDraw.Draw(canvas)
        ring_cx = pill_x0 + 82
        ring_r = 62
        dr.ellipse([ring_cx - ring_r, cy - ring_r, ring_cx + ring_r, cy + ring_r],
                   fill=COL_IVORY + (255,), outline=COL_VERMILION + (245,), width=5)
        paste_centered(canvas, _G['avatar_chrome_vermilion'], ring_cx, cy, scale=0.95 * mu, alpha=mu)
        return np.array(canvas.convert('RGB'))

    # Bloom-in (0.0 -> 0.42s) & collapse-out (1.68 -> 1.88s)
    bloom = ease_out_back(clamp01(tl / 0.42), s=1.35)
    ret   = 1.0 - ease_in_cubic(clamp01((tl - 1.66) / 0.22))
    ring_sc = bloom * ret

    # Subtle architectural technical header on alabaster paper
    f_hdr = ImageFont.truetype(F_MONO_B, 20)
    hdr_a = int(175 * clamp01(tl / 0.35) * ret)
    draw_text_centered(dr, cx, 98, "OPTIMUM ARCHITECTURE  •  MODULAR ACCELERATION STACK", f_hdr, COL_INK_MUTED + (hdr_a,))

    # Outer dial track ring
    R_outer = 258.0 * ring_sc
    R_inner = 78.0 * clamp01(tl / 0.25)
    if R_outer > 20:
        dr.ellipse([cx - R_outer, cy - R_outer, cx + R_outer, cy + R_outer],
                   outline=(206, 196, 180, int(235 * ret)), width=4)

        # Rotating Signal Vermilion radar selector wedge!
        # Steps cleanly onto single distinct nodes matching audio ticks: 3.82, 4.24, 4.66, 5.08s
        wedge_stops = [205.0, 180.0, -25.0, 0.0, 25.0]
        step_t = [0.0, 0.38, 0.80, 1.22, 1.64]
        ang_deg = wedge_stops[0]
        for si in range(len(step_t) - 1):
            if tl >= step_t[si]:
                su = ease_in_out_cubic(clamp01((tl - step_t[si]) / max(0.01, step_t[si + 1] - step_t[si])))
                ang_deg = lerp(wedge_stops[si], wedge_stops[si + 1], su)

        # Draw translucent Signal Vermilion pie wedge
        w_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        wdr = ImageDraw.Draw(w_layer)
        wdr.pieslice([cx - R_outer, cy - R_outer, cx + R_outer, cy + R_outer],
                     start=ang_deg - 19, end=ang_deg + 19,
                     fill=COL_VERMILION + (int(95 * ret),))
        wdr.pieslice([cx - R_outer * 0.92, cy - R_outer * 0.92, cx + R_outer * 0.92, cy + R_outer * 0.92],
                     start=ang_deg - 17, end=ang_deg + 17,
                     fill=COL_AMBER + (int(48 * ret),))
        canvas.alpha_composite(w_layer)
        dr = ImageDraw.Draw(canvas)

        # 6 Perimeter Tool Pills + bottom pill ('MIT Research ···') matching OlafMotion layout!
        # Left column (3): RLNC Coding, mump2p, Signal
        # Right column (3): Accelerate, libp2p Mesh, 27+ Partners
        nodes = [
            # (angle_deg, side, key, label, pill_dx, pill_dy)
            (205, 'L', 'R', 'RLNC Coding',  -425, -142),
            (180, 'L', 'M', 'mump2p',       -455,    0),
            (155, 'L', 'S', 'Signal',       -425,  142),
            (-25, 'R', 'A', 'Accelerate',    425, -142),
            (  0, 'R', 'L', 'libp2p Mesh',   455,    0),
            ( 25, 'R', 'P', '27+ Partners',  425,  142),
        ]
        f_pill = ImageFont.truetype(F_SEMI, 25)
        f_key  = ImageFont.truetype(F_MONO_B, 18)

        for ni, (ndeg, side, kchar, lbl, pdx, pdy) in enumerate(nodes):
            nrad = math.radians(ndeg)
            # Node circle right on dial track
            nx = cx + math.cos(nrad) * R_outer
            ny = cy + math.sin(nrad) * R_outer
            is_hi = (abs(((ang_deg - ndeg + 180) % 360) - 180) < 13.5) and (tl > 0.25)

            dot_r = 28 * ring_sc
            dot_fill = COL_VERMILION if is_hi else COL_IVORY
            dot_brd  = COL_VERMILION if is_hi else (196, 186, 170)
            draw_soft_shadow_pill(canvas, nx - dot_r, ny - dot_r, nx + dot_r, ny + dot_r, radius=int(dot_r),
                                  fill_rgba=dot_fill + (int(250 * ret),), border_rgba=dot_brd + (int(240 * ret),),
                                  border_w=2, shadow_alpha=int(32 * ret), shadow_blur=10, shadow_dy=4)
            dr = ImageDraw.Draw(canvas)
            draw_text_centered(dr, nx, ny, kchar, f_key, (COL_IVORY if is_hi else COL_INK) + (int(255 * ret),))

            # Label pill floating outside dial
            px = cx + pdx * ring_sc
            py = cy + pdy * ring_sc
            pw, ph = 248, 56
            fill_p = (255, 248, 242) if is_hi else COL_IVORY
            brd_p  = COL_VERMILION if is_hi else (216, 206, 190)
            draw_soft_shadow_pill(canvas, px - pw * 0.5, py - ph * 0.5, px + pw * 0.5, py + ph * 0.5,
                                  radius=28, fill_rgba=fill_p + (int(248 * ret),),
                                  border_rgba=brd_p + (int(245 * ret),), border_w=(3 if is_hi else 2),
                                  shadow_alpha=int(36 * ret), shadow_blur=14, shadow_dy=6)
            dr = ImageDraw.Draw(canvas)
            # Small key badge inside left of pill
            kx0 = px - pw * 0.5 + 16
            dr.rounded_rectangle([kx0, py - 15, kx0 + 30, py + 15], radius=8,
                                 fill=(COL_VERMILION if is_hi else (234, 226, 214)) + (int(255 * ret),))
            draw_text_centered(dr, kx0 + 15, py, kchar, f_key, (COL_IVORY if is_hi else COL_INK_MUTED) + (int(255 * ret),))
            # Label text
            dr.text((kx0 + 42, py - 16), lbl, font=f_pill, fill=(COL_VERMILION if is_hi else COL_INK) + (int(255 * ret),))

        # Bottom pill: 'MIT Research ···'
        bp_y = cy + 322 * ring_sc
        draw_soft_shadow_pill(canvas, cx - 135, bp_y - 26, cx + 135, bp_y + 26, radius=26,
                              fill_rgba=COL_IVORY + (int(248 * ret),), border_rgba=(212, 202, 186, int(235 * ret)),
                              border_w=2, shadow_alpha=int(32 * ret), shadow_blur=12, shadow_dy=5)
        dr = ImageDraw.Draw(canvas)
        draw_text_centered(dr, cx, bp_y, "MIT Research  •••", ImageFont.truetype(F_SEMI, 22), COL_INK + (int(240 * ret),))

    # Center hub ring (persists cleanly into the pill morph!)
    draw_soft_shadow_pill(canvas, cx - R_inner, cy - R_inner, cx + R_inner, cy + R_inner, radius=int(R_inner),
                          fill_rgba=COL_IVORY + (255,), border_rgba=COL_VERMILION + (245,), border_w=5,
                          shadow_alpha=36, shadow_blur=16, shadow_dy=6)
    paste_centered(canvas, _G['avatar_hub_icon'], cx, cy, scale=0.92 * clamp01(tl / 0.25), alpha=1.0)

    return np.array(canvas.convert('RGB'))


# === SHOT 5 (5.633 - 8.500s): 3D-TILTED FROSTED MAGNIFYING PILL CAROUSEL OF REAL OPTIMUM METRICS ===

def render_shot_5(t):
    tl = t - 5.633
    dur = 8.500 - 5.633  # 2.867s
    u_all = clamp01(tl / dur)
    # Continuous subtle optical pan across warm alabaster drafting paper (eliminates static background!)
    pan_x = int(round(-28.0 * u_all))
    pan_y = int(round(-18.0 * u_all))
    bg_panned = np.roll(np.roll(_G['bg_light'], pan_y, axis=0), pan_x, axis=1)
    canvas = Image.fromarray(bg_panned, 'RGB').convert('RGBA')
    cx, cy = W * 0.5, H * 0.5

    # Subtle ambient liquid-chrome Optimum metaballs gliding in corner studio depth
    paste_centered(canvas, _G['blob_sphere'], 215 + 32 * u_all, 225 + 18 * math.sin(tl * 1.3),
                   scale=1.18, alpha=0.22, blur_px=6.5)
    paste_centered(canvas, _G['blob_peanut'], 1690 - 36 * u_all, 835 - 16 * math.cos(tl * 1.1),
                   scale=0.92, angle_deg=-14.0 + 10.0 * u_all, alpha=0.20, blur_px=7.0)

    # Real verified Optimum pipeline & Ethereum Mainnet benchmark metrics
    items = [
        "Encode Shards",
        "mump2p · 2–4x Faster",
        "93% Blocks First",
        "$7.7B+ ETH Boosted",
        "234ms P95 Lead",
        "Zero Consensus Change",
    ]
    # Smooth stepped easing between indices: 1 -> 2 -> 3 -> 4 (aligned to audio detents 5.90, 6.55, 7.25, 7.95s)
    kf_t   = [0.00, 0.25, 0.72, 0.96, 1.42, 1.66, 2.12, 2.38, 2.87]
    kf_idx = [0.65, 1.00, 1.00, 2.00, 2.00, 3.00, 3.00, 4.00, 4.00]
    scroll_idx = kf_idx[-1]
    for k in range(len(kf_t) - 1):
        if tl < kf_t[k + 1]:
            u = ease_in_out_cubic(clamp01((tl - kf_t[k]) / max(0.001, kf_t[k + 1] - kf_t[k])))
            scroll_idx = lerp(kf_idx[k], kf_idx[k + 1], u)
            break

    # 1. Background tilted 2.5D vertical ladder (muted slate ink behind frosted pill)
    ladder = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ldr = ImageDraw.Draw(ladder)
    f_lad = ImageFont.truetype(F_SEMI, 68)
    row_h = 152.0
    for idx, txt in enumerate(items):
        dy = (idx - scroll_idx) * row_h
        if abs(dy) > 540:
            continue
        dist = abs(dy)
        al = int(clamp01(1.0 - dist / 460.0) * 145)
        ldr.text((cx - 265, cy + dy - 38), txt, font=f_lad, fill=COL_INK_MUTED + (al,))

    ladder_3d = warp_25d_rgba(ladder, rx_deg=8.0, ry_deg=-10.0 + 3.5 * u_all, rz_deg=-6.5 + 1.2 * math.sin(tl * 1.1), zoom=1.01 + 0.03 * u_all)
    canvas.alpha_composite(ladder_3d)

    # Eyebrow micro telemetry header
    dr = ImageDraw.Draw(canvas)
    draw_text_centered(dr, cx, 102, "ETHEREUM MAINNET TELEMETRY  •  3.44M ETH TVB  •  50,256 SLOTS",
                       ImageFont.truetype(F_MONO_B, 21), COL_INK_MUTED + (195,))

    # 2. Centered Warm Opaque Frosted-Glass Magnifying Pill Bar (zero background bleed!)
    pw, ph = 900, 168
    pill_dy = math.sin(tl * 2.2) * 3.5
    px0, py0, px1, py1 = cx - pw * 0.5, cy - ph * 0.5 + pill_dy, cx + pw * 0.5, cy + ph * 0.5 + pill_dy
    draw_soft_shadow_pill(canvas, px0, py0, px1, py1, radius=84,
                          fill_rgba=(253, 250, 245, 255), border_rgba=(222, 212, 198, 255),
                          border_w=3, shadow_alpha=54, shadow_blur=28, shadow_dy=16)

    # Magnified crisp text clipped strictly INSIDE the pill bar!
    pill_txt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pdr = ImageDraw.Draw(pill_txt)
    f_mag = ImageFont.truetype(F_BOLD, 62)
    for idx, txt in enumerate(items):
        dy = (idx - scroll_idx) * 140.0
        if abs(dy) > 165:
            continue
        pdr.text((px0 + 186, cy + pill_dy + dy - 36), txt, font=f_mag, fill=COL_INK + (255,))
    pmask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(pmask).rounded_rectangle([px0 + 168, py0 + 12, px1 - 24, py1 - 12], radius=72, fill=255)
    pt_arr = np.array(pill_txt)
    pt_arr[:, :, 3] = np.minimum(pt_arr[:, :, 3], np.array(pmask))
    canvas.alpha_composite(Image.fromarray(pt_arr, 'RGBA'))

    # Continuous sweeping optical warm-ivory glass specular sheen gliding smoothly across pill!
    sheen_x = lerp(px0 + 60, px1 - 120, (tl * 0.55) % 1.0)
    sh_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sdr = ImageDraw.Draw(sh_layer)
    sdr.rounded_rectangle([px0 + 28, py0 + 8, px1 - 28, py0 + 36], radius=16, fill=(255, 255, 255, 110))
    sdr.polygon([(sheen_x - 36, py0 + 4), (sheen_x + 48, py0 + 4), (sheen_x - 4, py1 - 4), (sheen_x - 88, py1 - 4)],
                fill=(255, 248, 236, 68))
    sh_arr = np.array(sh_layer)
    pmask_full = Image.new('L', (W, H), 0)
    ImageDraw.Draw(pmask_full).rounded_rectangle([px0, py0, px1, py1], radius=84, fill=255)
    sh_arr[:, :, 3] = np.minimum(sh_arr[:, :, 3], np.array(pmask_full))
    canvas.alpha_composite(Image.fromarray(sh_arr, 'RGBA'))

    # Left circular badge: real Optimum Liquid-Chrome Avatar (x_avatar.jpg) inside Signal Vermilion ring!
    av_x = px0 + 84
    paste_centered(canvas, _G['avatar_chrome_vermilion'], av_x, cy + pill_dy, scale=1.02 + 0.03 * math.sin(tl * 4.5), angle_deg=math.sin(tl * 2.2) * 5.0)

    # Subtle live status dot & counter bottom right of pill
    dr = ImageDraw.Draw(canvas)
    draw_text_centered(dr, cx, 960, "LIVE BENCHMARK  •  HUB.GETOPTIMUM.XYZ",
                       ImageFont.truetype(F_MONO_B, 20), COL_VERMILION + (200,))

    return np.array(canvas.convert('RGB'))


# === SHOT 6 (8.500 - 9.500s): MODULAR SWISS EDITORIAL COLOR-PLATE & REAL CHART WIPE ===

def render_shot_6(t):
    tl = t - 8.500
    u = clamp01(tl / 1.000)

    # Flip underlying background cleanly while all 5 vertical plates blanket 100% of screen at u=0.45..0.55!
    if u < 0.48:
        base_rgb = render_shot_5(8.499)
    else:
        base_rgb = _G['bg_dark'].copy()
    canvas = Image.fromarray(base_rgb, 'RGB').convert('RGBA')
    dr = ImageDraw.Draw(canvas)

    # 5 tightly overlapping full-bleed architectural vertical slabs sweeping cleanly across 100% width!
    plates = [
        # (x0, x1, col, dir_y, delay, dur, embed_key, label)
        (  -20,  415, COL_VERMILION,  1, 0.00, 0.84, None,                 "mump2p"),
        (  385,  815, COL_MERCURY,   -1, 0.04, 0.84, 'plate_chart_spread', "182.2ms P95"),
        (  785, 1185, COL_AMBER,      1, 0.08, 0.84, None,                 "93% FIRST"),
        ( 1155, 1575, COL_COBALT,    -1, 0.12, 0.84, 'plate_rlnc_diag',    "MIT RLNC"),
        ( 1545, 1940, COL_INK,        1, 0.16, 0.84, 'plate_chart_slots',  "$7.7B+ TVB"),
    ]
    f_pl = ImageFont.truetype(F_BOLD, 40)
    for x0, x1, pcol, dir_y, dly, pdur, ekey, lbl in plates:
        pu = clamp01((u - dly) / pdur)
        if pu <= 0.001 or pu >= 0.999:
            continue
        pos_u = ease_in_out_cubic(pu)
        py_center = lerp(-H * 0.78, H * 1.78, pos_u) if dir_y > 0 else lerp(H * 1.78, -H * 0.78, pos_u)
        ph = H * 1.50
        y0, y1 = int(py_center - ph * 0.5), int(py_center + ph * 0.5)
        dr.rectangle([x1, y0, x1 + 16, y1], fill=(0, 0, 0, 58))
        dr.rectangle([x0, y0, x1, y1], fill=pcol + (255,))
        pcx = (x0 + x1) * 0.5
        txt_col = COL_INK if pcol in (COL_MERCURY, COL_AMBER) else COL_IVORY
        draw_text_centered(dr, pcx, py_center - 155, lbl, f_pl, txt_col + (245,))
        if ekey is not None:
            paste_centered(canvas, _G[ekey], pcx, py_center + 35, scale=0.88)
            dr = ImageDraw.Draw(canvas)

    # Trailing floating ivory icon tile previewing Shot 7 (at u > 0.78)
    if u > 0.78:
        tu = ease_out_back((u - 0.78) / 0.22, s=1.2)
        tile_sz = int(172 * tu)
        if tile_sz > 16:
            draw_soft_shadow_pill(canvas, W * 0.5 - tile_sz * 0.5, H * 0.5 - tile_sz * 0.5,
                                  W * 0.5 + tile_sz * 0.5, H * 0.5 + tile_sz * 0.5,
                                  radius=38, fill_rgba=COL_IVORY + (255,), shadow_alpha=70, shadow_blur=24, shadow_dy=12)
            paste_centered(canvas, _G['blob_peanut'], W * 0.5, H * 0.5, scale=0.40 * tu)

    return np.array(canvas.convert('RGB'))


# === SHOT 7 (9.500 - 12.067s): DARK ATELIER FLOATING HARDWARE DOCK + REAL TELEMETRY + 2.5D MACRO CLICK ===

def _draw_dock_icon(canvas_pil, cx, cy, kind, active=False, ss=3):
    """Draw razor-sharp supersampled vector dock icons so 1.88x 2.5D macro zoom stays 4K-crisp."""
    box = 72
    s = box * ss
    c = s // 2
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    col = COL_IVORY + (255,) if active else COL_INK + (242,)
    if kind == 'cursor':
        pts = [(c - 10*ss, c - 15*ss), (c - 10*ss, c + 15*ss), (c - 1*ss, c + 8*ss),
               (c + 8*ss, c + 17*ss), (c + 12*ss, c + 13*ss), (c + 4*ss, c + 5*ss), (c + 13*ss, c + 5*ss)]
        dr.polygon(pts, fill=col)
    elif kind == 'grid':
        for dx in (-12, 2):
            for dy in (-12, 2):
                dr.rounded_rectangle([c + dx*ss, c + dy*ss, c + (dx+10)*ss, c + (dy+10)*ss], radius=2*ss, outline=col, width=2*ss)
    elif kind == 'rlnc':
        dr.line([(c - 14*ss, c - 10*ss), (c + 14*ss, c + 10*ss)], fill=col, width=3*ss)
        dr.line([(c - 14*ss, c + 10*ss), (c + 14*ss, c - 10*ss)], fill=col, width=3*ss)
        for ox, oy in [(-14, -10), (14, 10), (-14, 10), (14, -10)]:
            dr.ellipse([c + (ox-4)*ss, c + (oy-4)*ss, c + (ox+4)*ss, c + (oy+4)*ss], fill=col)
    elif kind == 'bolt':
        pts = [(c + 2*ss, c - 17*ss), (c - 12*ss, c + 2*ss), (c - 1*ss, c + 2*ss),
               (c - 4*ss, c + 17*ss), (c + 12*ss, c - 3*ss), (c + 1*ss, c - 3*ss)]
        dr.polygon(pts, fill=col)
    elif kind == 'infinity':
        dr.ellipse([c - 22*ss, c - 11*ss, c + 1*ss, c + 11*ss], outline=col, width=4*ss)
        dr.ellipse([c - 1*ss, c - 11*ss, c + 22*ss, c + 11*ss], outline=col, width=4*ss)
    elif kind == 'chart':
        dr.rectangle([c - 15*ss, c + 2*ss, c - 8*ss, c + 14*ss], fill=col)
        dr.rectangle([c - 3*ss, c - 7*ss, c + 4*ss, c + 14*ss], fill=col)
        dr.rectangle([c + 9*ss, c - 15*ss, c + 16*ss, c + 14*ss], fill=col)
    elif kind == 'nodes':
        dr.ellipse([c - 16*ss, c - 16*ss, c + 16*ss, c + 16*ss], outline=col, width=2*ss)
        dr.ellipse([c - 5*ss, c - 5*ss, c + 5*ss, c + 5*ss], fill=col)
    im = im.resize((box, box), Image.LANCZOS)
    canvas_pil.alpha_composite(im, dest=(int(round(cx - box * 0.5)), int(round(cy - box * 0.5))))


def render_shot_7(t):
    tl = t - 9.500
    dur = 12.067 - 9.500  # 2.567s
    canvas = Image.fromarray(_G['bg_dark'].copy(), 'RGB').convert('RGBA')

    # Phase A (0.00 -> 0.85s): Ivory tile expands horizontally into Hardware Dock + Telemetry Row below
    exp_u = ease_out_expo(clamp01((tl - 0.25) / 0.60))
    # Phase B (1.05 -> 2.567s): Dramatic 2.5D Tilted Macro Close-Up Zoom onto the Dock as pointer clicks '∞'!
    z_u   = ease_in_out_cubic(clamp01((tl - 1.02) / 0.88))
    clicked = tl >= 1.72

    # Build UI plane cleanly on transparent RGBA layer so we can apply true 2.5D macro perspective tilt!
    ui = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cx, dock_y = W * 0.5, 495.0

    dock_w = lerp(176, 860, exp_u)
    dock_h = lerp(172, 114, exp_u)
    draw_soft_shadow_pill(ui, cx - dock_w * 0.5, dock_y - dock_h * 0.5,
                          cx + dock_w * 0.5, dock_y + dock_h * 0.5,
                          radius=int(lerp(38, 30, exp_u)), fill_rgba=COL_IVORY + (255,),
                          border_rgba=(220, 210, 195, 240), border_w=2, shadow_alpha=85, shadow_blur=28, shadow_dy=14)

    dr = ImageDraw.Draw(ui)
    if exp_u < 0.25:
        paste_centered(ui, _G['blob_peanut'], cx, dock_y, scale=0.40 * (1.0 - exp_u * 2.5))
    else:
        ic_a = clamp01((exp_u - 0.20) / 0.55)
        icons = ['cursor', 'grid', 'rlnc', 'bolt', 'infinity', 'chart', 'nodes']
        spacing = 108
        start_x = cx - spacing * 3
        for idx, kind in enumerate(icons):
            ix = start_x + idx * spacing
            is_active = (kind == 'infinity') and (tl >= 1.48)
            if is_active:
                # Glowing Signal Vermilion active button!
                glow_b = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(glow_b).rounded_rectangle([ix - 46, dock_y - 46, ix + 46, dock_y + 46], radius=22,
                                                         fill=COL_VERMILION + (160 if clicked else 95,))
                glow_b = glow_b.filter(ImageFilter.GaussianBlur(radius=16))
                ui.alpha_composite(glow_b)
                dr = ImageDraw.Draw(ui)
                btn_sc = 0.92 if (1.72 <= tl <= 1.88) else 1.0
                bw = 42 * btn_sc
                dr.rounded_rectangle([ix - bw, dock_y - bw, ix + bw, dock_y + bw], radius=20, fill=COL_VERMILION + (255,))
            elif kind == 'cursor' and tl < 1.48:
                dr.rounded_rectangle([ix - 40, dock_y - 40, ix + 40, dock_y + 40], radius=18, fill=COL_COBALT + (int(240 * ic_a),))
            _draw_dock_icon(ui, ix, dock_y, kind, active=(is_active or (kind == 'cursor' and tl < 1.48)))
            dr = ImageDraw.Draw(ui)

        # Crisp micro label right below active '∞' button in macro zoom
        if tl >= 1.45:
            la = int(235 * clamp01((tl - 1.45) / 0.25))
            draw_text_centered(dr, start_x + 4 * spacing, dock_y + 84, "MUMP2P  •  SIGNAL",
                               ImageFont.truetype(F_MONO_B, 17), COL_AMBER + (la,))

    # Lower Row (visible before macro zoom sweeps past it): Real Founder Avatar + Partner Strip + Live Telemetry Card + Vermilion 'Deploy' Button
    row_a = clamp01((tl - 0.45) / 0.35) * (1.0 - clamp01((tl - 1.25) / 0.40))
    if row_a > 0.02:
        row_y = 700.0
        # Real Telemetry Preview Card (Left-Center)
        draw_soft_shadow_pill(ui, 520, row_y - 86, 1080, row_y + 86, radius=24,
                              fill_rgba=(26, 24, 22, int(245 * row_a)), border_rgba=(72, 65, 58, int(220 * row_a)),
                              border_w=2, shadow_alpha=int(65 * row_a), shadow_blur=18, shadow_dy=10)
        paste_centered(ui, _G['dock_chart_thumb'], 705, row_y, scale=0.95, alpha=row_a)
        dr = ImageDraw.Draw(ui)
        dr.text((888, row_y - 60), "p95 SPREAD", font=ImageFont.truetype(F_MONO_B, 18), fill=COL_MERCURY + (int(200 * row_a),))
        dr.text((888, row_y - 34), "182.2ms", font=ImageFont.truetype(F_BOLD, 38), fill=COL_AMBER + (int(255 * row_a),))
        dr.text((888, row_y + 16), "vs 391.9ms", font=ImageFont.truetype(F_MONO, 19), fill=COL_INK_MUTED + (int(230 * row_a),))
        dr.text((888, row_y + 42), "2.2x TIGHTER", font=ImageFont.truetype(F_MONO_B, 19), fill=COL_EMERALD + (int(255 * row_a),))

        # Founder Muriel Avatar + Verified Partner Chips + Vermilion 'Deploy' CTA (Right-Center)
        paste_centered(ui, _G['avatar_muriel_sm'], 1148, row_y - 34, scale=1.0, alpha=row_a)
        # 4 real partner micro-badges
        for pi in range(4):
            pc = _make_circle_avatar(_G['partners'][pi], 42, ring_col=COL_MERCURY, ring_w=2, bg_col=(28, 26, 24))
            paste_centered(ui, pc, 1126 + pi * 44, row_y + 42, scale=1.0, alpha=row_a)

        # Vermilion 'Deploy' CTA Pill
        draw_soft_shadow_pill(ui, 1215, row_y - 64, 1405, row_y + 2, radius=18,
                              fill_rgba=COL_VERMILION + (int(255 * row_a),), shadow_alpha=int(55 * row_a), shadow_blur=16, shadow_dy=8)
        dr = ImageDraw.Draw(ui)
        draw_text_centered(dr, 1310, row_y - 31, "Deploy", ImageFont.truetype(F_BOLD, 28), COL_IVORY + (int(255 * row_a),))

    # Precision black pointer starts cleanly clear of telemetry chart & moves onto '∞' button to click at tl=1.72s!
    if tl >= 0.65:
        pu = ease_in_out_cubic(clamp01((tl - 0.65) / 0.92))
        target_x = (W * 0.5 - 108 * 3) + 4 * 108 + 10
        px = lerp(435, target_x, pu)
        py = lerp(575, dock_y + 16, pu)
        draw_precision_pointer(ui, px, py, scale=1.22, pressed=(1.72 <= tl <= 1.92))

    # Apply true 2.5D tilted macro perspective camera swoop (matching OlafMotion shot_007!)
    # Tilts gracefully into left-to-right diagonal macro perspective focusing right onto the glowing '∞' click!
    rx_d = lerp(0.0, 6.0, z_u)
    ry_d = lerp(0.0, -14.0, z_u)
    rz_d = lerp(0.0, 5.2, z_u)
    zoom = lerp(1.00, 1.88, z_u)
    tx   = lerp(0.0, -175.0, z_u)
    ty   = lerp(0.0, 145.0, z_u)
    ui_3d = warp_25d_rgba(ui, rx_deg=rx_d, ry_deg=ry_d, rz_deg=rz_d, zoom=zoom, tx=tx, ty=ty)
    canvas.alpha_composite(ui_3d)

    # Multiplayer cursor '@get_optimum' floats in cleanly above dock right before Shot 8!
    if tl >= 2.02:
        mu = ease_out_cubic(clamp01((tl - 2.02) / 0.50))
        draw_multiplayer_cursor(canvas, lerp(520, 650, mu), lerp(240, 360, mu),
                                "@get_optimum", pill_col=COL_VERMILION, text_col=COL_IVORY, scale=0.95, glow_col=COL_AMBER)

    return np.array(canvas.convert('RGB'))


# === SHOT 8 (12.067 - 16.433s): LIVE GLOWING CURSOR HANDWRITING "Optimum" -> DEPLOY PILL IRIS EXPLOSION ===

def render_shot_8(t):
    tl = t - 12.067
    dur = 16.433 - 12.067  # 4.366s
    canvas = Image.fromarray(_G['bg_dark'].copy(), 'RGB').convert('RGBA')

    # Subtle ambient liquid-chrome Optimum metaballs floating quietly in background corners
    paste_centered(canvas, _G['blob_triangle'], 240, 260 + math.sin(tl * 1.4) * 12, scale=0.85, angle_deg=tl * 6.0, alpha=0.22, blur_px=6.0)
    paste_centered(canvas, _G['blob_sphere'], 1690, 820 + math.cos(tl * 1.2) * 12, scale=1.15, alpha=0.26, blur_px=5.0)

    # Seamless exit: render the EXACT 2.5D tilted hardware dock from Shot 7 gliding smoothly off bottom!
    if tl < 0.36:
        ex = ease_in_cubic(tl / 0.36)
        ui_ex = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        cx_d, dy_d = W * 0.5, 495.0
        draw_soft_shadow_pill(ui_ex, cx_d - 430, dy_d - 57, cx_d + 430, dy_d + 57, radius=30,
                              fill_rgba=COL_IVORY + (255,), border_rgba=(220, 210, 195, 240), border_w=2,
                              shadow_alpha=85, shadow_blur=28, shadow_dy=14)
        dr_ex = ImageDraw.Draw(ui_ex)
        icons = ['cursor', 'grid', 'rlnc', 'bolt', 'infinity', 'chart', 'nodes']
        sx_d = cx_d - 108 * 3
        for idx, kind in enumerate(icons):
            ix = sx_d + idx * 108
            is_act = (kind == 'infinity')
            if is_act:
                dr_ex.rounded_rectangle([ix - 42, dy_d - 42, ix + 42, dy_d + 42], radius=20, fill=COL_VERMILION + (255,))
            _draw_dock_icon(ui_ex, ix, dy_d, kind, active=is_act)
            dr_ex = ImageDraw.Draw(ui_ex)
        draw_precision_pointer(ui_ex, sx_d + 4 * 108 + 10, dy_d + 16, scale=1.22, pressed=False)
        ui_ex_3d = warp_25d_rgba(ui_ex, rx_deg=6.0, ry_deg=-14.0, rz_deg=5.2, zoom=1.88, tx=-175.0, ty=145.0 + ex * 590.0)
        canvas.alpha_composite(ui_ex_3d)

    # Continuous monoline calligraphic handwriting of 'Optimum' + sweeping underline (tl = 0.18s -> 3.45s)
    strokes = _G['cursive_strokes']
    slens   = _G['cursive_lens']
    # Timing budgets per stroke (total 3.25s: O=0.55, ptimum=1.80, tbar=0.18, idot=0.12, underline=0.60)
    s_windows = [
        (0.18, 0.72),  # 'O'
        (0.75, 2.55),  # 'ptimum'
        (2.58, 2.76),  # 't' bar
        (2.79, 2.90),  # 'i' dot
        (2.94, 3.55),  # underline flourish
    ]

    # Draw crisp anti-aliased strokes on OpenCV high-res layer (smooth ivory + soft amber tip glow!)
    stroke_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    tip_pos = None
    active_writing = False

    for si, (t0, t1) in enumerate(s_windows):
        if tl < t0:
            continue
        prog = clamp01((tl - t0) / max(0.01, t1 - t0))
        st = strokes[si]
        cum = slens[si]
        tot = cum[-1]
        if tot <= 1e-3:
            continue
        target_d = prog * tot
        idx = int(np.searchsorted(cum, target_d))
        pts_draw = st[:max(2, min(len(st), idx + 1))].copy()
        if idx < len(st) and idx > 0 and prog < 1.0:
            seg_d = max(1e-5, cum[idx] - cum[idx - 1])
            frac = clamp01((target_d - cum[idx - 1]) / seg_d)
            interp_pt = st[idx - 1] * (1.0 - frac) + st[idx] * frac
            pts_draw[-1] = interp_pt
        tip_pos = (float(pts_draw[-1][0]), float(pts_draw[-1][1]))
        if prog < 1.0:
            active_writing = True

        # Soft warm amber glow pass + sharp warm ivory monoline core
        pts_i = np.round(pts_draw).astype(np.int32).reshape(-1, 1, 2)
        thick = 5 if si < 4 else 4
        if si == 3:
            # Crisp 'i' dot circle
            cv2.circle(stroke_rgba, (int(round(st[0][0])), int(round(st[0][1]))), 6, COL_IVORY + (255,), -1, cv2.LINE_AA)
        else:
            cv2.polylines(stroke_rgba, [pts_i], False, COL_IVORY + (255,), thick, cv2.LINE_AA)

    # Subtle warm optical halo around strokes
    glow_cv = cv2.GaussianBlur(stroke_rgba[:, :, 3], (0, 0), 9.0)
    glow_layer = np.zeros((H, W, 4), dtype=np.uint8)
    glow_layer[:, :, 0] = COL_AMBER[0]
    glow_layer[:, :, 1] = COL_AMBER[1]
    glow_layer[:, :, 2] = COL_AMBER[2]
    glow_layer[:, :, 3] = np.clip(glow_cv.astype(np.float32) * 0.42, 0, 255).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(glow_layer, 'RGBA'))
    canvas.alpha_composite(Image.fromarray(stroke_rgba, 'RGBA'))

    # Editorial subtitle reveals smoothly beneath the underline!
    if tl >= 2.75:
        sa = int(230 * clamp01((tl - 2.75) / 0.55))
        dr = ImageDraw.Draw(canvas)
        draw_text_centered(dr, W * 0.5, 720, "DATA MOVEMENT SETS THE CEILING.  OPTIMUM RAISES IT.",
                           ImageFont.truetype(F_MONO_B, 25), COL_MERCURY + (sa,))
        draw_text_centered(dr, W * 0.5, 762, "2–4X FASTER  •  93% BLOCKS FIRST  •  $7.7B+ ETH BOOSTED  •  MIT RLNC",
                           ImageFont.truetype(F_MONO, 20), COL_AMBER + (int(sa * 0.92),))

    # Glowing live multiplayer cursor '@get_optimum' locked directly to the moving cursive pen tip!
    if tip_pos is not None:
        cx_p, cy_p = tip_pos
        if not active_writing and tl > 3.55:
            # Rest cleanly at right end of underline
            cx_p += math.sin((tl - 3.55) * 4.0) * 5.0
        draw_multiplayer_cursor(canvas, cx_p, cy_p, "@get_optimum",
                                pill_col=COL_VERMILION, text_col=COL_IVORY, scale=1.05,
                                glow_col=(COL_AMBER if active_writing else COL_VERMILION))

    # Glowing 'Deploy Signal' pill pops center (3.60 - 4.00s) -> Organic Warm-Alabaster Iris Wipe (3.92 - 4.366s)!
    if tl >= 3.58:
        pu = ease_out_back(clamp01((tl - 3.58) / 0.34), s=1.35)
        bw, bh = 250 * pu, 72 * pu
        # Optical Vermilion bloom behind pill
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rounded_rectangle([W * 0.5 - bw * 0.65, H * 0.5 - bh * 0.8, W * 0.5 + bw * 0.65, H * 0.5 + bh * 0.8],
                                             radius=40, fill=COL_VERMILION + (165,))
        gl = gl.filter(ImageFilter.GaussianBlur(radius=34))
        canvas.alpha_composite(gl)
        draw_soft_shadow_pill(canvas, W * 0.5 - bw * 0.5, H * 0.5 - bh * 0.5, W * 0.5 + bw * 0.5, H * 0.5 + bh * 0.5,
                              radius=int(36 * pu), fill_rgba=COL_VERMILION + (255,), shadow_alpha=70, shadow_blur=20, shadow_dy=10)
        if pu > 0.45:
            dr = ImageDraw.Draw(canvas)
            draw_text_centered(dr, W * 0.5, H * 0.5, "Deploy Signal",
                               ImageFont.truetype(F_BOLD, max(12, int(28 * pu))), COL_IVORY + (255,))

    if tl >= 3.92:
        # Smooth organic liquid Warm-Alabaster iris bloom (matching OlafMotion 16.33 - 16.43s!)
        iu = ease_in_cubic(clamp01((tl - 3.92) / 0.446))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dx = xx - W * 0.5
        dy = yy - H * 0.5
        ang = np.arctan2(dy, dx)
        dist = np.sqrt(dx * dx + dy * dy)
        wobble = 1.0 + 0.042 * np.sin(ang * 5.0 + tl * 6.5) + 0.028 * np.cos(ang * 3.0 - tl * 4.5)
        rad = (120.0 + 1350.0 * iu) * wobble
        mask = np.clip((rad - dist) / 72.0, 0.0, 1.0)[:, :, None]
        arr_c = np.array(canvas.convert('RGB')).astype(np.float32)
        arr_l = _G['bg_light'].astype(np.float32)
        out_arr = (arr_c * (1.0 - mask) + arr_l * mask).astype(np.uint8)
        return out_arr

    return np.array(canvas.convert('RGB'))


# === SHOT 9 (16.433 - 17.200s): WARM ALABASTER UNDULATING 3D LIQUID-AMBER/MERCURY WAVE RIBBON CTA ===

def render_shot_9(t):
    tl = t - 16.433
    dur = 17.200 - 16.433  # 0.767s
    u = clamp01(tl / dur)
    canvas = Image.fromarray(_G['bg_light'].copy(), 'RGB').convert('RGBA')

    # Build sculptural frosted CTA pill with warm liquid gradient edge glow (Vermilion + Amber + Cobalt + Mercury)
    pw, ph = 920, 186
    pill = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    # Soft gradient mesh interior right inside pill!
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    nx, ny = xx / pw, yy / ph
    # Wave-modulated warm iridescent pools
    w1 = np.exp(-(((nx - (0.24 + 0.06 * math.sin(tl * 6.0))) / 0.24) ** 2 + ((ny - 0.55) / 0.55) ** 2))
    w2 = np.exp(-(((nx - (0.76 - 0.06 * math.cos(tl * 5.0))) / 0.24) ** 2 + ((ny - 0.45) / 0.55) ** 2))
    w3 = np.exp(-(((nx - 0.52) / 0.26) ** 2 + ((ny - 0.25) / 0.48) ** 2))

    # Flatness transition: bold liquid gradient ribbon -> sleek elevated alabaster-ivory pill with subtle warm rim!
    flat_u = ease_out_cubic(clamp01(tl / 0.46))
    sat_mul = lerp(1.0, 0.36, flat_u)

    col = np.zeros((ph, pw, 3), dtype=np.float32)
    col[:, :] = np.array(COL_IVORY, dtype=np.float32)
    col += w1[:, :, None] * (np.array(COL_VERMILION, dtype=np.float32) - col) * (0.72 * sat_mul)
    col += w2[:, :, None] * (np.array(COL_COBALT, dtype=np.float32) - col) * (0.62 * sat_mul)
    col += w3[:, :, None] * (np.array(COL_AMBER, dtype=np.float32) - col) * (0.68 * sat_mul)
    col = np.clip(col, 0, 255).astype(np.uint8)

    pmask = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(pmask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=92, fill=255)
    pill_rgb = Image.fromarray(col, 'RGB').convert('RGBA')
    pill_rgb.putalpha(pmask)
    # Border sheen
    pdr = ImageDraw.Draw(pill_rgb)
    pdr.rounded_rectangle([2, 2, pw - 3, ph - 3], radius=92, outline=(255, 255, 255, 210), width=4)
    draw_text_centered(pdr, pw * 0.5, ph * 0.5, "Start on getoptimum.xyz", ImageFont.truetype(F_SEMI, 64), COL_INK + (255,))

    # Apply 3D sinusoidal wave-warp that smoothly flattens to 0! (Signature OlafMotion shot_009 effect!)
    wave_amp = 42.0 * ((1.0 - flat_u) ** 1.4)
    p_arr = np.array(pill_rgb)
    pad_y = 70
    padded = np.zeros((ph + pad_y * 2, pw, 4), dtype=np.uint8)
    padded[pad_y:pad_y + ph, :] = p_arr
    if wave_amp > 0.35:
        map_y, map_x = np.mgrid[0:padded.shape[0], 0:pw].astype(np.float32)
        wave_dy = wave_amp * np.sin((map_x / pw) * 2.4 * math.pi + tl * 9.0)
        warped = cv2.remap(padded, map_x, map_y - wave_dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    else:
        warped = padded

    # Ground shadow underneath sculptural ribbon pill
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([W * 0.5 - 390, H * 0.5 + 88, W * 0.5 + 390, H * 0.5 + 148], fill=(28, 22, 16, 48))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=26))
    canvas.alpha_composite(sh)

    # Slight click scale bounce at tl=0.45s
    click_sc = 0.96 if (0.45 <= tl <= 0.58) else 1.0
    paste_centered(canvas, Image.fromarray(warped, 'RGBA'), W * 0.5, H * 0.5, scale=click_sc)

    # Precision cursor hovers & clicks 'getoptimum.xyz'
    cu = ease_out_cubic(clamp01(tl / 0.44))
    draw_precision_pointer(canvas, lerp(1380, 1215, cu), lerp(680, 560, cu), scale=1.18, pressed=(0.45 <= tl <= 0.58))

    # Crisp radial shutter snap-to-obsidian at very end (0.64 -> 0.767s)
    if tl > 0.64:
        su = ease_in_cubic((tl - 0.64) / 0.127)
        arr_c = np.array(canvas.convert('RGB')).astype(np.float32)
        arr_b = np.full_like(arr_c, COL_PURE_BLACK, dtype=np.float32)
        return (arr_c * (1.0 - su) + arr_b * su).astype(np.uint8)

    return np.array(canvas.convert('RGB'))


# === SHOT 10 (17.200 - 19.000s): MINIMAL DEEP OBSIDIAN LOCKUP (OFFICIAL OPTIMUM EMBLEM + 3D MASCOT) ===

def render_shot_10(t):
    tl = t - 17.200
    dur = 19.000 - 17.200  # 1.800s
    canvas = Image.new('RGBA', (W, H), COL_PURE_BLACK + (255,))

    # Subtle radial warm amber/mercury bloom on pure studio black (0.0 -> 0.40s swirl snap!)
    if tl < 0.42:
        su = 1.0 - ease_out_cubic(tl / 0.42)
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        gdr = ImageDraw.Draw(gl)
        r_g = 280 * su + 80
        gdr.ellipse([W * 0.5 - r_g * 1.3, H * 0.5 - r_g * 0.85, W * 0.5 + r_g * 1.3, H * 0.5 + r_g * 0.85],
                    fill=COL_VERMILION + (int(115 * su),))
        gdr.ellipse([W * 0.5 - r_g * 0.8, H * 0.5 - r_g * 0.8, W * 0.5 + r_g * 0.8, H * 0.5 + r_g * 0.8],
                    fill=COL_AMBER + (int(95 * su),))
        gl = gl.filter(ImageFilter.GaussianBlur(radius=54))
        canvas.alpha_composite(gl)

    # Graceful fade/scale out at final 0.28s (tl = 1.52 -> 1.80s) + living studio push-in (eliminates static hold!)
    out_u = ease_in_cubic(clamp01((tl - 1.50) / 0.30))
    g_al  = 1.0 - out_u
    g_sc  = (1.0 + 0.045 * (tl / dur)) * (1.0 - 0.14 * out_u)

    # Official Optimum Wordmark + Chrome Metaball morph:
    in_u   = ease_out_back(clamp01(tl / 0.42), s=1.35)
    split_u = ease_in_out_cubic(clamp01((tl - 0.52) / 0.38))

    logo_cx = lerp(W * 0.5, W * 0.5 - 240.0, split_u)
    logo_cy = 500.0

    # Living breathing warm champagne spotlight + floating subtle warm atelier dust motes
    sp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sp_dx = math.sin(tl * 2.1) * 45.0
    sp_r  = 520.0 + 38.0 * math.sin(tl * 3.0)
    ImageDraw.Draw(sp).ellipse([W * 0.5 - sp_r + sp_dx, 250, W * 0.5 + sp_r + sp_dx, 750], fill=(236, 160, 44, int((24 + 8 * math.sin(tl * 3.5)) * g_al)))
    sp = sp.filter(ImageFilter.GaussianBlur(radius=65))
    canvas.alpha_composite(sp)

    # Subtle ambient liquid-chrome bokeh orb & rising warm dust particles
    paste_centered(canvas, _G['blob_sphere'], 190 + tl * 22.0, 240 - tl * 18.0, scale=0.88, alpha=0.14 * g_al, blur_px=8.0)
    paste_centered(canvas, _G['blob_triangle'], 1730 - tl * 20.0, 815 - tl * 16.0, scale=0.68, angle_deg=tl * 10.0, alpha=0.13 * g_al, blur_px=8.0)
    mdr = ImageDraw.Draw(canvas)
    for mi in range(18):
        mx = ((mi * 173 + 90) + math.sin(tl * 1.4 + mi) * 28.0) % W
        my = ((mi * 119 + 140) - tl * (34.0 + (mi % 4) * 12.0)) % H
        mr = 2 + (mi % 2)
        mcol = COL_AMBER if mi % 2 == 0 else COL_MERCURY
        mdr.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=mcol + (int((65 + 35 * math.sin(tl * 3.0 + mi)) * g_al),))

    # Official Optimum 7K wordmark ('∞ptimum') cleanly scaled & anchored left-center!
    paste_centered(canvas, _G['wordmark_ivory'], logo_cx, logo_cy, scale=0.88 * in_u * g_sc, alpha=g_al)

    # Subtle vertical vermilion hairline divider between official wordmark and 3D mascot
    if split_u > 0.15:
        div_a = int(165 * clamp01((split_u - 0.15) / 0.65) * g_al)
        dr = ImageDraw.Draw(canvas)
        dr.line([(W * 0.5 + 115, logo_cy - 78), (W * 0.5 + 115, logo_cy + 78)], fill=COL_VERMILION + (div_a,), width=3)

    # Smiling Optimum 3D Goggles Mascot Bust pops in RIGHT with playful nod/wink-tilt (mirroring OlafMotion finale!)
    if tl >= 0.55:
        mu = ease_out_back(clamp01((tl - 0.55) / 0.42), s=1.55)
        nod_deg = 7.0 * math.sin(max(0.0, tl - 0.85) * 7.5) * math.exp(-max(0.0, tl - 0.85) * 3.5)
        paste_centered(canvas, _G['mascot_bust'], W * 0.5 + 310.0, logo_cy - 6.0,
                       scale=0.86 * mu * g_sc, angle_deg=nod_deg, alpha=min(1.0, mu) * g_al)

    # Crisp verified official links & metrics footer
    if tl >= 0.72:
        fa = int(230 * clamp01((tl - 0.72) / 0.35) * g_al)
        dr = ImageDraw.Draw(canvas)
        draw_text_centered(dr, W * 0.5, 738, "GETOPTIMUM.XYZ   •   @GET_OPTIMUM   •   HUB.GETOPTIMUM.XYZ",
                           ImageFont.truetype(F_MONO_B, 26), COL_MERCURY + (fa,))
        draw_text_centered(dr, W * 0.5, 782, "UNIVERSAL DATA ACCELERATION  •  MIT RLNC  •  $7.7B+ ETH BOOSTED",
                           ImageFont.truetype(F_MONO, 21), COL_AMBER + (int(fa * 0.92),))

    return np.array(canvas.convert('RGB'))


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
            ('E01_WordmarkMorph',    0.66),
            ('E02_WordmarkLock',     1.40),
            ('E03_BokehRealCards',   2.62),
            ('E04_RadialWheel',      4.35),
            ('E05_PillMorph',        5.50),
            ('E06_LensMetrics',      6.85),
            ('E07_TileWipeCharts',   8.98),
            ('E08_DockTelemetry',   10.25),
            ('E09_MacroClick25D',   11.65),
            ('E10_CursiveWriteOn',  15.55),
            ('E11_LiquidRibbonCTA', 16.82),
            ('E12_ObsidianLockup',  18.25),
        ]
        thumbs = []
        for name, ts in tests:
            fi = min(N_FRAMES - 1, int(round(ts * FPS)))
            rgb = render_frame(fi)
            out_p = os.path.join(PREV_DIR, f'{name}.png')
            cv2.imwrite(out_p, cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
            th = cv2.resize(rgb, (640, 360), interpolation=cv2.INTER_AREA)
            cv2.rectangle(th, (0, 0), (310, 28), (15, 14, 13), -1)
            cv2.putText(th, f'{name} ({ts:.2f}s)', (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (245, 240, 230), 1, cv2.LINE_AA)
            thumbs.append(th)

        cols, rows = 4, 3
        sheet = np.zeros((rows * 360, cols * 640, 3), dtype=np.uint8)
        for i, th in enumerate(thumbs):
            r, c = divmod(i, cols)
            sheet[r * 360:(r + 1) * 360, c * 640:(c + 1) * 640] = th
        sheet_p = os.path.join(PREV_DIR, 'CHECKPOINT2_OLAF_EDITORIAL_12PREVIEWS.jpg')
        cv2.imwrite(sheet_p, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
        print(f"Saved {sheet_p}")
        return

    print(f"Rendering Optimum OlafUI Editorial {N_FRAMES} frames ({DUR:.3f}s @ {FPS}fps, {W}x{H}) with {args.workers} CPU-Safe workers...")
    t0 = time.time()
    ff_cmd = [
        'ffmpeg', '-y', '-threads', '4',
        '-f', 'rawvideo', '-vcodec', 'rawvideo',
        '-s', f'{W}x{H}', '-pix_fmt', 'rgb24', '-r', str(FPS),
        '-i', '-',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '16',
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
