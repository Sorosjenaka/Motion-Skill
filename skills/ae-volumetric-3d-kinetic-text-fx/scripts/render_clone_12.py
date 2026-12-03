import os
import sys
import math
import time
import subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw

from ae_shader_engine import (
    ae_cc_glass_bevel,
    ae_cc_light_burst_layer,
    ae_chromatic_aberration,
    ae_deep_glow_layer,
    ae_directional_blur,
    ae_ease,
    ae_warp_3d,
    ae_wave_warp,
    clamp01,
    composite_ae_title,
    draw_4point_star,
    draw_bokeh_orb,
    draw_chromatic_ember,
    get_font,
    get_mask_bbox,
    lerp,
    linear_to_srgb_u8,
    make_fluid_texture,
    render_per_char_3d_mask,
    render_text_mask_pil,
)

W, H = 1280, 720
FPS = 30.0
TOTAL_DUR = 42.70
TOTAL_FRAMES = int(round(TOTAL_DUR * FPS))  # 1281 frames

REF_VIDEO = r"C:\Users\FATHUR\.gemini\antigravity\brain\a6f85481-b240-4163-af7a-417c3e1c288b\.user_uploaded\media_1795737432587_b70eb2f3.mp4"
ORIG_AUDIO = r"D:\Video Experiment\shortform-9x16-studio\public\assets\audio\ref12_original_song.mp3"
OUT_VIDEO_D = r"D:\Video Experiment\AE_Clone_12_Master_16x9_30fps.mp4"
OUT_VIDEO_W = r"c:\Users\FATHUR\Downloads\Video Experiment\AE_Clone_12_Master_16x9_30fps.mp4"

FLUIDS = {}
def get_fluid(style: str, t: float) -> np.ndarray:
    if style not in FLUIDS:
        FLUIDS[style] = make_fluid_texture(H, W, style, 0.0)
    base = FLUIDS[style]
    dx = int(round(t * 20)) % W
    dy = int(round(math.sin(t * 0.75) * 10))
    return np.roll(np.roll(base, dx, axis=1), dy, axis=0)

def stamp_sublabel(img_lin: np.ndarray, text: str, font_key: str, size: int, cx: float, cy: float, color=(1.32, 1.32, 1.32), rz_deg=0.0, alpha=1.0, tracking=1.8, glow: float = 0.28):
    if alpha <= 0.01:
        return
    m = render_text_mask_pil(W, H, text, font_key, size, cx, cy, tracking=tracking)
    if abs(rz_deg) > 0.2:
        m = ae_warp_3d(m.astype(np.float32), rz_deg=rz_deg, cx=cx, cy=cy)
        a = np.clip(m / 255.0, 0.0, 1.0) * alpha
    else:
        a = (m.astype(np.float32) / 255.0) * alpha
    col = np.array(color, dtype=np.float32)[None, None, :]
    layer = a[:, :, None] * col
    if glow > 0.01:
        img_lin += cv2.GaussianBlur(layer, (0, 0), 4.0) * glow
    img_lin[:] = img_lin * (1.0 - a[:, :, None] * 0.92) + layer

def draw_ps_shapes_tight(img_lin: np.ndarray, t_local: float, fade: float, drop_bottom_px: float = 0.0):
    """Luminous neon PlayStation icons cleanly clear of letter stems (blue X & white O dropped into clean black void below kx/ri!)."""
    if fade <= 0.01:
        return
    dy = drop_bottom_px / H
    shapes = [
        (0.375, 0.372, "circle", (0.28, 1.25, 1.65), 9),           # cyan O top-left
        (0.562, 0.352, "square", (1.05, 0.45, 1.65), 9),           # pink-violet square top-right
        (0.465, 0.352, "plus",   (1.30, 1.38, 1.55), 5),           # sparkle + top-mid
        (0.355, 0.625 + dy, "cross",  (0.28, 0.85, 1.95), 11),     # bright blue X cleanly below kx/ri!
        (0.455, 0.648 + dy, "circle", (1.38, 1.42, 1.60), 9),      # white O cleanly below!
        (0.618, 0.622 + dy, "tri",    (0.28, 1.65, 0.58), 10),     # neon green triangle cleanly below zv/vn!
        (0.640, 0.415, "plus",   (0.48, 1.38, 1.65), 5),           # cyan sparkle right
    ]
    im = np.zeros((H, W, 3), dtype=np.float32)
    for idx, (rx, ry, kind, col, sz) in enumerate(shapes):
        ang = t_local * (1.0 if idx % 2 == 0 else -0.9) + idx
        px = int(rx * W + math.cos(ang) * 5)
        py = int(ry * H + math.sin(ang * 0.85) * 4)
        c = tuple(float(v * fade) for v in col)
        if kind == "circle":
            cv2.circle(im, (px, py), sz, c, 3, cv2.LINE_AA)
        elif kind == "square":
            cv2.rectangle(im, (px - sz, py - sz), (px + sz, py + sz), c, 3, cv2.LINE_AA)
        elif kind == "tri":
            pts = np.array([[px, py - sz], [px - sz, py + sz], [px + sz, py + sz]], np.int32)
            cv2.polylines(im, [pts], True, c, 3, cv2.LINE_AA)
        elif kind == "cross":
            cv2.line(im, (px - sz, py - sz), (px + sz, py + sz), c, 4, cv2.LINE_AA)
            cv2.line(im, (px + sz, py - sz), (px - sz, py + sz), c, 4, cv2.LINE_AA)
        else:
            cv2.line(im, (px - sz, py), (px + sz, py), c, 2, cv2.LINE_AA)
            cv2.line(im, (px, py - sz), (px, py + sz), c, 2, cv2.LINE_AA)
    img_lin += cv2.GaussianBlur(im, (0, 0), 1.4) * 0.95 + cv2.GaussianBlur(im, (0, 0), 7.5) * 0.95

def draw_pixel_ghost_boo(img_lin: np.ndarray, alpha_out: np.ndarray, cx: float, cy: float, size: float):
    """Opaque 8-bit pixel Boo ghost with CLEAN BLACK MASK CLEAR behind it (ZERO letter-stroke bleed-through!)."""
    sprite = [
        "...WWWWW...",
        "..WWWWWWW..",
        ".WWWWWWWWW.",
        ".WWKWWWKWW.",
        "WWWRWWWRWWW",
        "WWWWWWWWWWW",
        "WWKKKKKKKWW",
        "WWWRRKKRRWW",
        ".WWWWWWWWW.",
        ".WW.WWW.WW.",
        "..W..W..W..",
    ]
    rows = len(sprite)
    cols = len(sprite[0])
    cell = size / rows
    x0 = cx - (cols * cell) * 0.5
    y0 = cy - (rows * cell) * 0.5

    # Clear background letters strictly inside ghost silhouette (+3px pad) so zero white stroke bleeds behind eyes/mouth!
    pad_box = (max(0, int(x0 - 4)), max(0, int(y0 - 4)), min(W, int(x0 + cols * cell + 4)), min(H, int(y0 + rows * cell + 4)))
    img_lin[pad_box[1]:pad_box[3], pad_box[0]:pad_box[2]] = 0.0
    alpha_out[pad_box[1]:pad_box[3], pad_box[0]:pad_box[2]] = 0.0

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cmap = {
        "W": (255, 255, 255, 255),
        "K": (14, 12, 18, 255),
        "R": (255, 30, 42, 255),
    }
    for r_i, row in enumerate(sprite):
        for c_i, ch in enumerate(row):
            if ch in cmap:
                px0 = int(round(x0 + c_i * cell))
                py0 = int(round(y0 + r_i * cell))
                px1 = int(round(x0 + (c_i + 1) * cell))
                py1 = int(round(y0 + (r_i + 1) * cell))
                dr.rectangle((px0, py0, px1, py1), fill=cmap[ch])
    arr = np.array(im, dtype=np.float32) / 255.0
    rgb = np.power(arr[:, :, :3], 2.2) * 1.25
    a = arr[:, :, 3]
    img_lin[:] = img_lin * (1.0 - a[:, :, None]) + rgb * a[:, :, None]
    alpha_out[:] = np.maximum(alpha_out, a)

def render_curved_serif(img_lin: np.ndarray, text: str, font_key: str, font_size: int, cx: float, cy: float, radius: float, start_angle_deg: float, step_deg: float, color=(1.32, 1.28, 1.24), alpha: float = 1.0, depth_scale_slope: float = 0.0):
    if alpha <= 0.01:
        return
    fnt = get_font(font_key, font_size)
    acc = np.zeros((H, W), dtype=np.float32)
    n = len(text)
    for idx, ch in enumerate(text):
        if ch == " ":
            continue
        u = (idx - (n - 1) * 0.5) / max(1.0, (n - 1) * 0.5)
        ang_deg = start_angle_deg + (idx - (n - 1) * 0.5) * step_deg
        ang_rad = math.radians(ang_deg)
        px = cx + math.sin(ang_rad) * radius
        py = cy - math.cos(ang_rad) * radius
        im = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(im)
        bb = dr.textbbox((0, 0), ch, font=fnt)
        dr.text((px - (bb[2] + bb[0]) * 0.5, py - (bb[3] + bb[1]) * 0.5), ch, fill=255, font=fnt)
        ch_scale = 1.0 + depth_scale_slope * (-u)
        rot_arr = ae_warp_3d(np.array(im, dtype=np.float32), rz_deg=ang_deg, scale=ch_scale, cx=px, cy=py)
        acc = np.maximum(acc, rot_arr)
    a = np.clip(acc / 255.0, 0.0, 1.0) * alpha
    col = np.array(color, dtype=np.float32)[None, None, :]
    img_lin += a[:, :, None] * col

def render_lyric_void(t: float, tint_rgb=(0.0018, 0.0003, 0.0032), edge_rgb=(0.0068, 0.0008, 0.0095), ember_col1=(1.85, 0.20, 0.03), ember_col2=(1.42, 0.95, 1.02), count: int = 12, bokeh_orbs=None, clear_center: bool = False) -> np.ndarray:
    """Deep near-black void with subtle dark-purple atmospheric fog + large soft out-of-focus bokeh orbs + crisp sparks."""
    img = np.zeros((H, W, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.5)
    ny = (yy - H * 0.5) / (H * 0.5)
    rad_center = np.exp(-(nx * nx + ny * ny) * 1.65)
    rad_corner = np.clip((nx * nx + ny * ny - 0.50) * 0.90, 0.0, 1.0)
    for c in range(3):
        img[:, :, c] = rad_center * tint_rgb[c] + rad_corner * edge_rgb[c]

    if bokeh_orbs:
        for ox, oy, orad, ocol in bokeh_orbs:
            px = W * ox + math.sin(t * 0.75 + ox * 7.0) * 12.0
            py = H * oy + math.cos(t * 0.65 + oy * 5.0) * 10.0
            draw_bokeh_orb(img, px, py, orad, ocol, softness=0.82)

    for i in range(count):
        bx = ((i * 217 + t * (20 + (i % 3) * 11) * (1 if i % 2 == 0 else -1)) % (W + 60)) - 30
        by = ((i * 151 - t * (16 + (i % 4) * 9)) % (H + 60)) - 30
        if clear_center and (W * 0.30 < bx < W * 0.70) and (H * 0.36 < by < H * 0.54):
            continue
        r = 2.8 + (i % 4) * 2.1
        col = ember_col1 if i % 2 == 0 else ember_col2
        gain = 0.55 + (i % 3) * 0.28
        draw_chromatic_ember(img, bx, by, r, tuple(v * gain for v in col), fringe_px=2.2)
    return img

# ==============================================================================
# MASTER V6 FINAL PRECISION 1:1 CALIBRATED FRAME RENDERER (ALL 19 SHOTS OF 12.mp4!)
# ==============================================================================
def render_frame(frame_idx: int) -> np.ndarray:
    t = frame_idx / FPS
    img = np.zeros((H, W, 3), dtype=np.float32)

    # --------------------------------------------------------------------------
    # SHOT 01: Marin (00.00s - 01.95s) — Softer Rounded Bold Sans + Deep Magenta-Violet Marbling (-45% Center Bloom) + Tight EDITED BY!
    # --------------------------------------------------------------------------
    if t < 1.95:
        if t < 0.22:
            draw_4point_star(img, W * 0.52, H * 0.88, 20 * clamp01(t / 0.2), (1.15, 0.24, 0.92))
            return linear_to_srgb_u8(img)
        lt = t - 0.22
        fade_out = 1.0 - clamp01((t - 1.55) / 0.35)
        z_rec = lerp(0.0, 240.0, clamp01((t - 1.45) / 0.45))

        def per_ch(i, n, ch, cx, cy):
            e = ae_ease((lt - i * 0.045) / 0.55, "snap")
            offsets = [(-175, -135, -36), (-50, 140, 28), (18, -110, -24), (80, 125, 32), (170, -120, -30)]
            ox, oy, orz = offsets[i % len(offsets)]
            return {
                "tx": lerp(ox, 0.0, e), "ty": lerp(oy, 0.0, e), "tz": lerp(-220.0, z_rec, e),
                "rz": lerp(orz, 0.0, e), "rx": lerp(36.0 if i % 2 == 0 else -36.0, 0.0, e),
                "scale": lerp(0.65, 1.0, e), "alpha": clamp01((lt - i * 0.04) / 0.14) * fade_out,
            }

        # Softer narrower rounded bold sans (Berlin Sans FB Bold!) matching Marin's smooth curved terminals!
        mask = render_per_char_3d_mask(W, H, "Marin", "berlin_b", 168, W * 0.5, H * 0.48, per_ch, tracking=-6, scale_x=0.95, scale_y=1.08)
        fluid = get_fluid("marin_pink_glass", t)
        fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=9.0, spec_strength=0.88, spec_power=26, rim_color=(1.42, 0.42, 1.22), rim_strength=0.78, stroke_px=3)
        img = composite_ae_title(
            fg, a, W * 0.5, H * 0.48,
            ray_decay=0.868, ray_intensity=0.20, ray_tint=(1.32, 0.25, 1.02),
            glow_intensity=0.30, glow_radius=0.82, glow_tint=(1.30, 0.22, 0.98),
            top_bloom=0.08, core_bloom=0.04
        )
        _, _, _, y1 = get_mask_bbox(a)
        stamp_sublabel(img, "EDITED BY", "sans_bold", 16, W * 0.478, y1 - 2, (1.35, 1.18, 1.35), alpha=clamp01((lt - 0.55) / 0.25) * fade_out, tracking=2.0, glow=0.22)

    # --------------------------------------------------------------------------
    # SHOT 02: GHOST (01.95s - 03.95s) — -20% Compact Tight Arcade GH[PixelBoo]S(T) + Clean Opaque Ghost + Crisp Tight EDITED BY!
    # --------------------------------------------------------------------------
    elif t < 3.95:
        lt = t - 1.95
        enter = ae_ease(lt / 0.45, "snap")
        exit_u = ae_ease((lt - 1.25) / 0.65, "expo_in")
        sc = lerp(1.0, 0.06, exit_u)
        fade = 1.0 - clamp01((lt - 1.75) / 0.20)

        # Compact tight arcade proportions (-20% width!) — T subtly fades in after 2.95s so at 2.8s it matches GH[ghost]S cleanly!
        m_gh = render_text_mask_pil(W, H, "GH", "franklin_hv", 94, W * 0.432, H * 0.50, tracking=-4, scale_x=1.06, scale_y=0.92)
        m_s = render_text_mask_pil(W, H, "S", "franklin_hv", 94, W * 0.556, H * 0.50, tracking=-4, scale_x=1.06, scale_y=0.92)
        t_vis = clamp01((lt - 1.00) / 0.22) * (1.0 - exit_u)
        m_t = render_text_mask_pil(W, H, "T", "franklin_hv", 94, W * 0.602, H * 0.50, tracking=-4, scale_x=1.06, scale_y=0.92)
        mask = np.maximum(m_gh, m_s)
        if t_vis > 0.02:
            mask = np.maximum(mask, (m_t.astype(np.float32) * t_vis).astype(np.uint8))

        small_m = cv2.resize(mask, (W // 3, H // 3), interpolation=cv2.INTER_NEAREST)
        mask = cv2.resize(small_m, (W, H), interpolation=cv2.INTER_NEAREST)
        a = mask.astype(np.float32) / 255.0
        fg = np.zeros((H, W, 3), dtype=np.float32)
        fg[:, :, 0] = a * 1.25
        fg[:, :, 1] = a * 1.25
        fg[:, :, 2] = a * 1.32
        # Opaque pixel ghost cleanly clears behind itself (zero letter-stroke bleed!)
        draw_pixel_ghost_boo(fg, a, W * 0.498, H * 0.500, 74.0)

        tx = lerp(-320.0, 0.0, enter)
        fg = ae_warp_3d(fg, tx=tx, scale=sc, cx=W * 0.5, cy=H * 0.5)
        a = ae_warp_3d(a, tx=tx, scale=sc, cx=W * 0.5, cy=H * 0.5)
        if lt < 0.38:
            fg = ae_directional_blur(fg, int(lerp(36, 2, enter)), 0.0)
        fg *= fade
        a *= fade

        img = composite_ae_title(
            fg, a, W * 0.498, H * 0.50,
            ray_decay=0.885, ray_intensity=0.28, ray_tint=(1.05, 1.05, 1.12),
            glow_intensity=0.30, glow_radius=0.78, glow_tint=(1.08, 1.08, 1.15),
            top_bloom=0.10, core_bloom=0.06
        )
        _, y0, _, y1 = get_mask_bbox(a)
        # Smaller, tighter directly above ghost head without heavy white bloom!
        stamp_sublabel(img, "EDITED BY", "sans_bold", 12, W * 0.498, y0 - 6, (1.28, 1.28, 1.28), alpha=clamp01((lt - 0.35) / 0.22) * (1.0 - exit_u) * fade, tracking=2.0, glow=0.12)
        if 0.40 < lt < 1.38:
            sq_a = clamp01((lt - 0.40) / 0.18) * (1.0 - exit_u) * fade
            sx, sy = int(W * 0.562), int(y1 + 14)
            sq_red = np.zeros((H, W, 3), dtype=np.float32)
            cv2.rectangle(sq_red, (sx - 11, sy - 11), (sx + 11, sy + 11), (1.55 * sq_a, 0.14 * sq_a, 0.16 * sq_a), -1)
            sq_w = np.zeros((H, W, 3), dtype=np.float32)
            cv2.rectangle(sq_w, (sx - 6, sy - 6), (sx + 6, sy + 6), (1.55 * sq_a, 1.55 * sq_a, 1.55 * sq_a), -1)
            img += sq_red * 0.72 + cv2.GaussianBlur(sq_red, (0, 0), 8.0) * 0.95 + sq_w

    # --------------------------------------------------------------------------
    # SHOT 03: Slax (03.95s - 05.90s) — ALREADY 86% LOCKED! Sharpened Dark Chrome Contrast!
    # --------------------------------------------------------------------------
    elif t < 5.90:
        lt = t - 3.95
        enter = ae_ease(lt / 0.52, "snap")
        exit_u = ae_ease((lt - 1.30) / 0.55, "expo_in")
        tilt = lerp(-8.0, -5.0, ae_ease(lt / 1.1, "smooth"))
        fade = 1.0 - clamp01((lt - 1.75) / 0.20)

        def per_ch(i, n, ch, cx, cy):
            e = ae_ease((lt - i * 0.07) / 0.42, "snap")
            ex_a = (1.0 - clamp01((lt - 1.28) / 0.20)) if i < 3 else (1.0 - clamp01((lt - 1.72) / 0.20))
            ex_tx = lerp(0.0, (W * 0.5 - cx), exit_u) if i == 3 else 0.0
            ex_sc = lerp(1.0, 0.45, exit_u) if i == 3 else lerp(1.0, 0.1, exit_u)
            return {
                "tx": lerp(-85.0, 0.0, e) + ex_tx, "ty": lerp(30.0, 0.0, e),
                "ry": lerp(-24.0, 0.0, e), "scale": lerp(0.75, 1.0, e) * ex_sc,
                "alpha": clamp01((lt - i * 0.06) / 0.12) * ex_a,
            }

        mask = render_per_char_3d_mask(W, H, "Slax", "franklin_hvi", 150, W * 0.506, H * 0.470, per_ch, tracking=-3, scale_x=1.02)
        fluid = get_fluid("slax_icy_chrome", t)
        fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=8.5, spec_strength=1.02, spec_power=26, rim_color=(0.82, 1.38, 1.65), rim_strength=0.72, stroke_px=3)

        fg = ae_warp_3d(fg, rz_deg=tilt, scale=lerp(1.06, 0.98, enter), cx=W * 0.506, cy=H * 0.470) * fade
        a = ae_warp_3d(a, rz_deg=tilt, scale=lerp(1.06, 0.98, enter), cx=W * 0.506, cy=H * 0.470) * fade

        img = composite_ae_title(
            fg, a, W * 0.506, H * 0.470,
            ray_decay=0.892, ray_intensity=0.32, ray_tint=(0.78, 1.18, 1.55),
            glow_intensity=0.40, glow_radius=0.86, glow_tint=(0.52, 1.05, 1.52),
            top_bloom=0.11, core_bloom=0.06
        )

        bar_a = clamp01((lt - 0.12) / 0.18) * (1.0 - clamp01((lt - 1.25) / 0.20)) * fade
        if bar_a > 0.01:
            bar_layer = np.zeros((H, W, 3), dtype=np.float32)
            bw = int(lerp(30, 195, ae_ease((lt - 0.12) / 0.35, "snap")))
            cv2.line(bar_layer, (int(W * 0.365), int(H * 0.570)), (int(W * 0.365 + bw), int(H * 0.570)), (0.55 * bar_a, 1.55 * bar_a, 1.95 * bar_a), 6, cv2.LINE_AA)
            bar_layer = ae_warp_3d(bar_layer, rz_deg=tilt, cx=W * 0.506, cy=H * 0.470)
            bar_streak = ae_directional_blur(bar_layer, 29, tilt)
            img += bar_layer + bar_streak * 0.85 + cv2.GaussianBlur(bar_layer, (0, 0), 8.0) * 0.95

        sub_txt = "edited" if lt < 0.55 else "edited by"
        stamp_sublabel(img, sub_txt, "sans_italic", 27, W * 0.572, H * 0.580, (1.38, 1.44, 1.55), rz_deg=tilt, alpha=clamp01((lt - 0.30) / 0.20) * (1.0 - clamp01((lt - 1.28) / 0.18)) * fade, tracking=1.0, glow=0.34)

    # --------------------------------------------------------------------------
    # SHOT 04: kxrlzv (05.90s - 08.05s) — -10% Scale + High-Contrast Chrome (-30% Bloom) + Bottom PS X/O Dropped Clear!
    # --------------------------------------------------------------------------
    elif t < 8.05:
        lt = t - 5.90
        tilt = lerp(-8.0, -5.0, ae_ease((lt - 0.55) / 1.1, "smooth"))
        fade = 1.0 - clamp01((lt - 1.85) / 0.25)

        def per_ch(i, n, ch, cx, cy):
            e = ae_ease((lt - i * 0.08) / 0.55, "snap")
            return {
                "ty": lerp(-175.0 if i % 2 == 0 else 180.0, 0.0, e), "tz": lerp(-260.0, 0.0, e),
                "rx": lerp(44.0 if i % 2 == 0 else -44.0, 0.0, e), "scale": lerp(1.4, 1.0, e),
                "alpha": clamp01((lt - i * 0.07) / 0.15) * fade,
            }

        mask = render_per_char_3d_mask(W, H, "kxrlzv", "gill_ub", 122, W * 0.5, H * 0.475, per_ch, tracking=-2)
        fluid = get_fluid("cobalt_marble", t)
        fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=8.0, spec_strength=0.92, spec_power=26, rim_color=(0.75, 1.30, 1.68), rim_strength=0.75, stroke_px=3)
        fg = ae_warp_3d(fg, rz_deg=tilt, cx=W * 0.5, cy=H * 0.475)
        a = ae_warp_3d(a, rz_deg=tilt, cx=W * 0.5, cy=H * 0.475)

        img = composite_ae_title(
            fg, a, W * 0.50, H * 0.475,
            ray_decay=0.880, ray_intensity=0.25, ray_tint=(0.58, 0.98, 1.52),
            glow_intensity=0.30, glow_radius=0.82, glow_tint=(0.48, 0.80, 1.52),
            top_bloom=0.08, core_bloom=0.03
        )
        draw_ps_shapes_tight(img, lt, clamp01((lt - 0.65) / 0.30) * fade, drop_bottom_px=12.0)
        # Nudged 8px left centered cleanly under 'rl' with heavier bold weight!
        stamp_sublabel(img, "Edited by", "bold", 24, W * 0.526, H * 0.568, (1.38, 1.44, 1.54), rz_deg=tilt * 0.75, alpha=clamp01((lt - 0.85) / 0.25) * fade, tracking=0.5, glow=0.32)

    # --------------------------------------------------------------------------
    # SHOT 05: Ellie (08.05s - 09.95s) — ALREADY 88% LOCKED! Subtle Organic Texture Inside Letters!
    # --------------------------------------------------------------------------
    elif t < 9.95:
        if t < 8.35:
            return linear_to_srgb_u8(img)
        lt = t - 8.35
        fade = 1.0 - clamp01((lt - 1.35) / 0.25)

        def per_ch(i, n, ch, cx, cy):
            e = ae_ease(lt / 0.48, "snap")
            side = -1.0 if i < 2 else 1.0
            return {"tx": lerp((260.0 + abs(i - 2) * 80.0) * side, 0.0, e), "motion_blur": int(lerp(36, 0, e)), "alpha": clamp01(lt / 0.14) * fade}

        mask = render_per_char_3d_mask(W, H, "Ellie", "gill_ub", 148, W * 0.5, H * 0.50, per_ch, tracking=-3, scale_x=0.87)
        a = mask.astype(np.float32) / 255.0
        clouds = get_fluid("marin_pink_glass", t)
        mottle = 0.84 + 0.24 * np.clip(clouds[:, :, 0], 0.0, 1.0)
        fg = np.zeros((H, W, 3), dtype=np.float32)
        fg[:, :, 0] = a * 1.36 * mottle
        fg[:, :, 1] = a * 1.22 * mottle
        fg[:, :, 2] = a * 1.30 * mottle

        img = composite_ae_title(
            fg, a, W * 0.5, H * 0.5,
            ray_decay=0.865, ray_intensity=0.22, ray_tint=(1.30, 0.72, 1.08),
            glow_intensity=0.44, glow_radius=0.82, glow_tint=(1.30, 0.58, 1.02),
            top_bloom=0.14, core_bloom=0.14
        )
        if lt > 0.35:
            df = clamp01((lt - 0.35) / 0.25) * fade * 0.52
            sparks = [
                (0.415, 0.375, 5.5), (0.462, 0.342, 4.0), (0.495, 0.398, 6.2),
                (0.558, 0.355, 4.8), (0.592, 0.415, 3.8), (0.438, 0.595, 4.5), (0.562, 0.578, 5.0),
            ]
            for sx, sy, sr in sparks:
                draw_4point_star(img, W * sx, H * sy, sr, (1.25 * df, 0.92 * df, 1.15 * df))

    # --------------------------------------------------------------------------
    # SHOT 06: vrum (09.95s - 11.75s)
    # --------------------------------------------------------------------------
    elif t < 11.75:
        lt = t - 9.95
        fade = 1.0 - clamp01((lt - 1.35) / 0.32)
        if t > 11.45:
            draw_chromatic_ember(img, W * 0.38, H * 0.45, 6, (1.35, 0.28, 0.08))
            return linear_to_srgb_u8(img)

        def per_ch(i, n, ch, cx, cy):
            e = ae_ease((lt - i * 0.09) / 0.38, "snap")
            return {"tx": lerp(-55.0, 0.0, e), "ty": lerp(18.0, 0.0, e), "scale": lerp(0.82, 1.0, e), "alpha": clamp01((lt - i * 0.08) / 0.12) * fade}

        mask = render_per_char_3d_mask(W, H, "vrum", "bodoni_r", 152, W * 0.5, H * 0.50, per_ch, tracking=8)
        a = mask.astype(np.float32) / 255.0
        rng = np.random.default_rng(frame_idx)
        edge = cv2.Canny(mask, 60, 150).astype(np.float32) / 255.0
        shimmer = edge * (rng.random((H, W), dtype=np.float32) > 0.48) * 0.65
        fg = np.zeros((H, W, 3), dtype=np.float32)
        fg[:, :, 0] = (a * 1.18 + shimmer) * fade
        fg[:, :, 1] = (a * 1.20 + shimmer) * fade
        fg[:, :, 2] = (a * 1.30 + shimmer * 1.15) * fade
        if lt > 0.72:
            bar_a = clamp01((lt - 0.72) / 0.18) * fade
            cv2.line(fg, (int(W * 0.505), int(H * 0.405)), (int(W * 0.562), int(H * 0.405)), (1.30 * bar_a, 1.30 * bar_a, 1.40 * bar_a), 4, cv2.LINE_AA)
        img = composite_ae_title(
            fg, a, W * 0.5, H * 0.5,
            ray_decay=0.885, ray_intensity=0.28, ray_tint=(0.92, 1.05, 1.32),
            glow_intensity=0.34, glow_radius=0.82, glow_tint=(0.90, 0.98, 1.28), top_bloom=0.10, core_bloom=0.05
        )

    # --------------------------------------------------------------------------
    # SHOT 07: is this gonna happen (11.75s - 13.95s) — Flat/Arched 'is this' (ZERO Stray Dot!) + Deep Blurred 'gonna' + Large Out-of-Focus Bokeh Orbs!
    # --------------------------------------------------------------------------
    elif t < 13.95:
        lt = t - 11.75
        if lt < 0.85:
            bokeh_orbs = [
                (0.14, 0.24, 22, (1.15, 0.16, 0.04)),
                (0.86, 0.26, 26, (1.25, 0.20, 0.06)),
                (0.20, 0.78, 20, (0.95, 0.12, 0.16)),
                (0.82, 0.76, 24, (1.30, 0.18, 0.04)),
                (0.62, 0.66, 16, (1.20, 0.16, 0.03)),
            ]
            img = render_lyric_void(t, tint_rgb=(0.0010, 0.0002, 0.0012), edge_rgb=(0.0036, 0.0004, 0.0032), ember_col1=(2.05, 0.18, 0.02), ember_col2=(1.45, 0.94, 1.00), count=14, bokeh_orbs=bokeh_orbs, clear_center=True)
            txt_layer = np.zeros((H, W, 3), dtype=np.float32)

            # Flat/gently arched 'is this' (ZERO upward-right tilt, ZERO stray dot between words!)
            is_layer = np.zeros((H, W, 3), dtype=np.float32)
            render_curved_serif(is_layer, "is this", "bodoni_b", 162, W * 0.49, H * 2.20, 1320, 0.0, 3.6, (1.48, 1.44, 1.40), clamp01(lt / 0.16), depth_scale_slope=0.22)
            is_layer = ae_warp_3d(is_layer, rx_deg=8.0, ry_deg=-18.0, rz_deg=0.0, scale=1.06, cx=W * 0.49, cy=H * 0.44)
            txt_layer += ae_chromatic_aberration(is_layer, shift_x=5.0)

            # Deeply defocused perspective-receding fiery crimson-orange 'gonna'!
            if lt > 0.22:
                gu = ae_ease((lt - 0.22) / 0.48, "snap")
                m_g = render_text_mask_pil(W, H, "gonna", "bodoni_i", 84, W * 0.565, H * 0.585, tracking=2)
                m_g = ae_warp_3d(m_g.astype(np.float32), rx_deg=24, ry_deg=-26, rz_deg=lerp(24, 38, gu), tz=lerp(180, 65, gu), cx=W * 0.565, cy=H * 0.585)
                ga = np.clip(cv2.GaussianBlur(m_g, (0, 0), 8.5) / 255.0, 0, 1) * clamp01((lt - 0.22) / 0.14)
                g_rgb = ga[:, :, None] * np.array([2.25, 0.14, 0.01], np.float32)[None, None, :]
                txt_layer += g_rgb + cv2.GaussianBlur(g_rgb, (0, 0), 15.0) * 0.70

            img += txt_layer + ae_deep_glow_layer(txt_layer, intensity=0.52, radius_scale=0.95, tint=(1.35, 0.45, 0.30))
        else:
            # 13.5s: Diagonal 'gonna happen' + Large Soft Out-of-Focus Red/Orange/White Circular Bokeh Orbs!
            bokeh_orbs = [
                (0.85, 0.18, 28, (1.35, 0.24, 0.06)),
                (0.90, 0.78, 30, (1.28, 0.22, 0.06)),
                (0.14, 0.22, 24, (1.05, 0.16, 0.24)),
                (0.18, 0.80, 26, (1.25, 0.24, 0.06)),
                (0.74, 0.42, 18, (1.35, 0.28, 0.08)),
            ]
            img = render_lyric_void(t, tint_rgb=(0.0010, 0.0002, 0.0010), edge_rgb=(0.0032, 0.0004, 0.0030), ember_col1=(2.10, 0.16, 0.02), ember_col2=(1.48, 0.96, 1.05), count=14, bokeh_orbs=bokeh_orbs)
            txt_layer = np.zeros((H, W, 3), dtype=np.float32)

            p = clamp01((lt - 0.85) / 1.15)
            roll = lerp(158.0, 72.0, ae_ease(p, "whip"))
            sc = lerp(1.02, 1.14, p)

            m_h = render_text_mask_pil(W, H, "happen", "bodoni_b", 144, W * 0.51, H * 0.50, tracking=16)
            h_3d = ae_warp_3d(m_h.astype(np.float32), rx_deg=18, ry_deg=24, rz_deg=roll, scale=sc, cx=W * 0.51, cy=H * 0.50)
            h_rgb = (np.clip(h_3d / 255.0, 0, 1))[:, :, None] * np.array([1.46, 1.42, 1.38], np.float32)[None, None, :]
            h_rgb = ae_directional_blur(h_rgb, 9, roll)

            m_g = render_text_mask_pil(W, H, "gonna", "bodoni_i", 104, W * 0.49, H * 0.415, tracking=1)
            g_3d = ae_warp_3d(m_g.astype(np.float32), rx_deg=18, ry_deg=24, rz_deg=roll + 5.0, scale=sc, cx=W * 0.51, cy=H * 0.50)
            g_3d = cv2.GaussianBlur(g_3d, (0, 0), 3.0)
            g_rgb = (np.clip(g_3d / 255.0, 0, 1))[:, :, None] * np.array([2.35, 0.06, 0.01], np.float32)[None, None, :]
            g_rgb = ae_directional_blur(g_rgb, 11, roll + 5.0)
            g_rgb = ae_chromatic_aberration(g_rgb, shift_x=5.0)

            txt_layer += h_rgb + g_rgb + cv2.GaussianBlur(g_rgb, (0, 0), 12.0) * 0.62
            txt_layer = ae_chromatic_aberration(txt_layer, shift_x=4.5)
            img += txt_layer + ae_deep_glow_layer(txt_layer, intensity=0.52, radius_scale=0.92, tint=(1.35, 0.38, 0.18))

    # --------------------------------------------------------------------------
    # SHOT 08: Been waiting / and waiting + Tritranvn (13.95s - 15.45s)
    # --------------------------------------------------------------------------
    elif t < 15.45:
        lt = t - 13.95
        img = render_lyric_void(t, tint_rgb=(0.0012, 0.0002, 0.0008), edge_rgb=(0.0032, 0.0005, 0.0010), ember_col1=(1.85, 0.18, 0.03), ember_col2=(1.35, 0.90, 0.72), count=14)
        txt = np.zeros((H, W, 3), dtype=np.float32)
        if lt < 0.90:
            p = ae_ease(lt / 0.85, "snap")
            render_curved_serif(txt, "Been waiting", "bodoni_b", 96, W * 0.50, H * 0.84, 290, lerp(-26, 14, p), 9.2, (1.38, 1.32, 1.28), 1.0)
            txt = ae_warp_3d(txt, rx_deg=16.0, rz_deg=lerp(-14, 14, p), scale=lerp(0.95, 1.12, p), cx=W * 0.5, cy=H * 0.5)
            txt = ae_chromatic_aberration(txt, shift_x=5.0)
        else:
            p = ae_ease((lt - 0.90) / 0.35, "snap")
            m_aw = render_text_mask_pil(W, H, "and waiting", "bodoni_b", 104, W * 0.5, H * 0.47, tracking=2)
            txt += (m_aw.astype(np.float32) / 255.0)[:, :, None] * np.array([1.65, 0.12, 0.05], np.float32)[None, None, :]
            stamp_sublabel(txt, "Tritranvn", "bodoni_i", 28, W * 0.52, H * 0.580, (1.35, 1.35, 1.35), alpha=p, tracking=1.5, glow=0.24)
            txt = ae_warp_3d(txt, scale=lerp(1.10, 1.0, p), cx=W * 0.5, cy=H * 0.5)
            img[::4, :, :] *= 0.65
        img += txt + ae_deep_glow_layer(txt, intensity=0.45, radius_scale=0.86, tint=(1.32, 0.32, 0.16))

    # --------------------------------------------------------------------------
    # SHOT 09: FOR / you TO / MAKE A MOVE / Luminous White-Edged Bokeh Left BG + Large Glowing Red-Orange Bokeh Around 'Ooo' (15.45s - 19.30s)
    # --------------------------------------------------------------------------
    elif t < 19.30:
        lt = t - 15.45
        bokeh_orbs = [
            (0.36, 0.38, 36, (1.35, 0.32, 0.08)),
            (0.45, 0.66, 32, (1.42, 0.38, 0.10)),
            (0.52, 0.28, 28, (1.28, 0.28, 0.08)),
            (0.72, 0.68, 34, (1.30, 0.34, 0.10)),
            (0.24, 0.74, 30, (1.15, 0.24, 0.06)),
            (0.78, 0.32, 26, (1.25, 0.42, 0.14)),
        ]
        img = render_lyric_void(t, tint_rgb=(0.0014, 0.0005, 0.0006), edge_rgb=(0.0038, 0.0012, 0.0009), ember_col1=(1.95, 0.24, 0.03), ember_col2=(1.42, 0.85, 0.55), count=10, bokeh_orbs=bokeh_orbs)
        txt = np.zeros((H, W, 3), dtype=np.float32)

        if lt < 0.55:
            p = ae_ease(lt / 0.45, "snap")
            m = render_text_mask_pil(W, H, "FOR", "bodoni_b", 224, W * 0.5, H * 0.5, tracking=14)
            txt += (m.astype(np.float32) / 255.0)[:, :, None] * np.array([1.40, 1.34, 1.28], np.float32)[None, None, :]
            txt = ae_warp_3d(txt, rz_deg=-18.0 + p * 6.0, scale=lerp(0.85, 1.15, p), cx=W * 0.5, cy=H * 0.5)
        elif lt < 1.15:
            p = ae_ease((lt - 0.55) / 0.50, "snap")
            m_to = render_text_mask_pil(W, H, "TO", "bodoni_b", 100, W * 0.34, H * 0.46)
            m_mk = render_text_mask_pil(W, H, "MAKE", "bodoni_b", 136, W * 0.58, H * 0.50, tracking=6)
            m_a = render_text_mask_pil(W, H, "A", "bodoni_b", 66, W * 0.36, H * 0.62)
            txt += ((m_to.astype(np.float32) + m_mk.astype(np.float32) + m_a.astype(np.float32)) / 255.0)[:, :, None] * np.array([1.36, 1.32, 1.28], np.float32)[None, None, :]
            stamp_sublabel(txt, "you", "bodoni_i", 64, W * 0.42, H * 0.34, (1.65, 0.20, 0.05), rz_deg=-15, alpha=1.0 - p * 0.6, glow=0.26)
            txt = ae_warp_3d(txt, rz_deg=lerp(-22.0, 14.0, p), scale=lerp(0.95, 1.10, p), cx=W * 0.5, cy=H * 0.5)
        elif lt < 2.65:
            # 17.6s: BRIGHT LUMINOUS WHITE-EDGED BOKEH BLUR on left BG text (zero muddy brown!) + Pure Silver-White 'Ooo'!
            p = ae_ease((lt - 1.15) / 1.45, "snap")
            m_prev1 = render_text_mask_pil(W, H, "MAKE", "bodoni_b", 220, W * 0.16, H * 0.30, tracking=8)
            m_prev2 = render_text_mask_pil(W, H, "MOVE", "bodoni_b", 220, W * 0.16, H * 0.54, tracking=8)
            prev_m = np.maximum(m_prev1, m_prev2)
            prev_rim = cv2.dilate(cv2.Canny(prev_m, 40, 120), np.ones((5, 5), np.uint8)).astype(np.float32)
            prev_comb = prev_rim * 0.95 + prev_m.astype(np.float32) * 0.22
            prev_3d = ae_warp_3d(prev_comb, ry_deg=26, rz_deg=-16, tx=lerp(50, -130, p), scale=lerp(1.18, 1.55, p), cx=W * 0.20, cy=H * 0.42)
            prev_bl = cv2.GaussianBlur(prev_3d, (0, 0), lerp(14.0, 22.0, p))
            txt += (np.clip(prev_bl / 255.0, 0, 1))[:, :, None] * np.array([1.22, 1.05, 0.96], np.float32)[None, None, :]

            m_O1 = render_text_mask_pil(W, H, "O", "bodoni_b", 150, W * 0.568, H * 0.46)
            m_o2 = render_text_mask_pil(W, H, "o", "bodoni_b", 108, W * 0.618, H * 0.46)
            m_o3 = render_text_mask_pil(W, H, "o", "bodoni_b", 76,  W * 0.654, H * 0.46)
            ooo = np.maximum(np.maximum(m_O1, m_o2), m_o3)
            ooo_3d = ae_warp_3d(ooo.astype(np.float32), ry_deg=-14, rz_deg=-26.0, scale=lerp(0.90, 1.18, p), cx=W * 0.605, cy=H * 0.46)
            oa = np.clip(ooo_3d / 255.0, 0, 1)
            o_erode = cv2.erode(oa, np.ones((5, 5), np.uint8))
            o_rim = np.clip(oa - o_erode, 0, 1)
            o_rgb = (oa * 1.24 + o_rim * 0.55)[:, :, None] * np.array([1.04, 1.04, 1.08], np.float32)[None, None, :]
            txt += o_rgb
        elif lt < 3.45:
            p = clamp01((lt - 2.65) / 0.80)
            m_O = render_text_mask_pil(W, H, "O", "bodoni_b", 190, W * 0.5, H * 0.5)
            o_zoom = ae_warp_3d(m_O.astype(np.float32), rx_deg=lerp(48, 16, p), scale=lerp(1.2, 6.5, ae_ease(p, "expo_in")), cx=W * 0.5, cy=H * 0.5)
            txt += (np.clip(o_zoom / 255.0, 0, 1))[:, :, None] * np.array([1.52, 1.46, 1.48], np.float32)[None, None, :]
        else:
            p = clamp01((lt - 3.45) / 0.40)
            cv2.circle(txt, (W // 2, H // 2), int(24 + p * 160), (1.38, 0.95, 1.02), 16, cv2.LINE_AA)
            txt += ae_cc_light_burst_layer(txt, W * 0.5, H * 0.5, decay=0.92, intensity=0.68 * (1.0 - p * 0.4), tint=(1.25, 0.72, 0.82))

        txt = ae_chromatic_aberration(txt, shift_x=3.2)
        img += txt + ae_deep_glow_layer(txt, intensity=0.38, radius_scale=0.85, tint=(1.20, 0.72, 0.55))

    # --------------------------------------------------------------------------
    # SHOT 10: Before. / I + Before / 3-SIDED GIANT FLARED SERIF WINDOW Framing Bright Center Italic 'A' on Pitch-Black #08030A (19.30s - 24.40s)
    # --------------------------------------------------------------------------
    elif t < 24.40:
        lt = t - 19.30
        img = render_lyric_void(t, tint_rgb=(0.0014, 0.0008, 0.0009), edge_rgb=(0.0032, 0.0014, 0.0018), ember_col1=(1.55, 0.55, 0.78), ember_col2=(1.45, 1.38, 1.48), count=16)
        txt = np.zeros((H, W, 3), dtype=np.float32)

        if lt < 0.95:
            p = ae_ease(lt / 0.65, "snap")
            m = render_text_mask_pil(W, H, "Before.", "bodoni_i", 132, W * 0.5, H * 0.5, tracking=4)
            txt += (m.astype(np.float32) / 255.0)[:, :, None] * np.array([1.38, 1.32, 1.35], np.float32)[None, None, :]
            txt = ae_warp_3d(txt, rz_deg=lerp(-32, -14, p), scale=lerp(0.75, 1.05, p), cx=W * 0.5, cy=H * 0.5)
        elif lt < 1.65:
            p = ae_ease((lt - 0.95) / 0.55, "snap")
            m_i = render_text_mask_pil(W, H, "I", "bodoni_i", 248, W * 0.51, H * 0.5)
            txt += (m_i.astype(np.float32) / 255.0)[:, :, None] * np.array([1.38, 1.32, 1.35], np.float32)[None, None, :]
            stamp_sublabel(txt, "Before", "bodoni_i", 42, W * 0.445, H * 0.52, (1.42, 0.38, 0.48), rz_deg=-86, alpha=0.95, glow=0.25)
            txt = ae_warp_3d(txt, rz_deg=lerp(14, -4, p), scale=lerp(0.88, 1.12, p), cx=W * 0.5, cy=H * 0.5)
        elif lt < 2.55:
            # 21.5s EXACT VERTICAL-SPANNING (~-82°) GIANT FLARED SERIF 'AK' WITH 100% CLEAN OPEN DARK CENTER APERTURE!
            p = ae_ease((lt - 1.65) / 0.85, "snap")
            sc_bg = lerp(1.12, 1.34, p)
            m_left = render_text_mask_pil(W, H, "A", "serif_bold", 680, W * 0.21, H * 0.44)
            m_left = ae_warp_3d(m_left.astype(np.float32), rx_deg=8, rz_deg=-82.0, scale=sc_bg, cx=W * 0.21, cy=H * 0.46)
            m_right = render_text_mask_pil(W, H, "K", "serif_bold", 680, W * 0.79, H * 0.54)
            m_right = ae_warp_3d(m_right.astype(np.float32), rx_deg=8, rz_deg=-82.0, scale=sc_bg, cx=W * 0.79, cy=H * 0.54)
            giant_m = np.maximum(m_left, m_right)
            # Carve guaranteed clean open dark aperture around center italic 'A' so giant strokes NEVER crowd/overlap it!
            yy_a, xx_a = np.mgrid[0:H, 0:W].astype(np.float32)
            ap = np.clip((((xx_a - W * 0.50) / (W * 0.13)) ** 2 + ((yy_a - H * 0.48) / (H * 0.24)) ** 2 - 0.55) / 0.75, 0.0, 1.0)
            giant_bl = cv2.GaussianBlur(giant_m * ap, (0, 0), 3.0)
            giant_rgb = (np.clip(giant_bl / 255.0, 0, 1))[:, :, None] * np.array([1.35, 1.24, 1.32], np.float32)[None, None, :]
            txt += giant_rgb
            img += ae_cc_light_burst_layer(giant_rgb, W * 0.50, H * 0.48, decay=0.90, intensity=0.38, tint=(1.35, 0.94, 1.18))

            stamp_sublabel(txt, "A", "bodoni_bi", int(lerp(100, 138, p)), W * 0.50, H * 0.48, (1.78, 1.72, 1.80), alpha=clamp01((lt - 1.70) / 0.20), glow=0.58)
            draw_4point_star(img, W * 0.50, H * 0.47, 28, (1.52, 1.38, 1.50))
            for bx, by, br in [(0.18, 0.28, 18), (0.34, 0.72, 14), (0.68, 0.26, 20), (0.82, 0.64, 22)]:
                draw_bokeh_orb(img, W * bx, H * by, br, (1.25, 0.85, 1.12), softness=0.72)
        elif lt < 3.45:
            p = clamp01((lt - 2.55) / 0.90)
            m_mv = render_text_mask_pil(W, H, "MOVE", "bodoni_i", 142, W * 0.5, H * 0.5, tracking=10)
            fade_m = 1.0 - clamp01((p - 0.35) / 0.45)
            txt += (m_mv.astype(np.float32) / 255.0)[:, :, None] * np.array([1.38, 1.28, 1.34], np.float32)[None, None, :] * fade_m
            txt = ae_warp_3d(txt, tx=p * 110, ty=p * 55, scale=1.0 + p * 0.40, cx=W * 0.5, cy=H * 0.5)
            for b in range(16):
                ang = b * 0.95
                dist = (35 + (b % 5) * 44) * (0.4 + p * 2.1)
                draw_chromatic_ember(img, W * 0.5 + math.cos(ang) * dist * 1.35, H * 0.5 + math.sin(ang) * dist * 0.85, 4.5 + (b % 3) * 2.5, (1.45, 0.45, 0.62))
        else:
            p = (lt - 3.45) / 1.65
            for k in range(3):
                u = (p * 1.3 + k * 0.32) % 1.05
                rad = int(28 * (13.0 ** u))
                px = int(W * (0.58 - u * 0.36))
                py = int(H * (0.36 + u * 0.38))
                al = clamp01(u / 0.14) * (1.0 - clamp01((u - 0.82) / 0.18))
                cv2.ellipse(txt, (px, py), (rad, int(rad * 0.85)), -28, 0, 360, (1.35 * al, 1.20 * al, 1.28 * al), max(3, int(4 + u * 16)), cv2.LINE_AA)

        txt = ae_chromatic_aberration(txt, shift_x=3.2)
        img += txt + ae_deep_glow_layer(txt, intensity=0.55, radius_scale=0.96, tint=(1.35, 0.65, 0.85))

    # --------------------------------------------------------------------------
    # SHOT 11: MIZ Blurred Glitch Title (24.40s - 25.55s)
    # --------------------------------------------------------------------------
    elif t < 25.55:
        lt = t - 24.40
        fade = 1.0 - clamp01((lt - 0.85) / 0.28)
        m = render_text_mask_pil(W, H, "MIZ", "franklin_hv", 156, W * 0.5, H * 0.5, tracking=14, scale_x=1.20)
        a = m.astype(np.float32) / 255.0
        fg = np.zeros((H, W, 3), dtype=np.float32)
        if lt < 0.48:
            fg[:, :, :] = a[:, :, None] * 1.22
            fg = cv2.GaussianBlur(fg, (0, 0), lerp(20.0, 6.0, lt / 0.48))
        else:
            fg[:, :, 0] = a * 1.28
            fg[:, :, 1] = a * 1.02
            fg[:, :, 2] = a * 0.34
            fg = ae_chromatic_aberration(fg, shift_x=9.0)
            fg = cv2.GaussianBlur(fg, (0, 0), 3.5)
        img = (fg + ae_deep_glow_layer(fg, intensity=0.38, radius_scale=0.84, tint=(0.95, 0.85, 1.32))) * fade

    # --------------------------------------------------------------------------
    # SHOT 12: tritranvn (25.55s - 28.80s) — ALREADY 83%! Deeper Chrome Marbling (-25% Bloom) + Blue X Nudged Clear Below r/i!
    # --------------------------------------------------------------------------
    elif t < 28.80:
        if t < 25.85:
            return linear_to_srgb_u8(img)
        lt = t - 25.85
        tilt = lerp(-7.5, -5.0, ae_ease((lt - 1.25) / 1.1, "smooth"))
        ex_u = ae_ease((lt - 2.35) / 0.55, "expo_in")
        fade = 1.0 - clamp01((lt - 2.70) / 0.25)

        def per_ch(i, n, ch, cx, cy):
            e = ae_ease((lt - i * 0.065) / 0.65, "snap")
            ox = (i - 4.0) * 80.0
            oy = -195.0 if i % 2 == 0 else 195.0
            rz_in = 175.0 if i == 1 else (36.0 if i % 2 == 0 else -40.0)
            return {
                "tx": lerp(ox, 0.0, e) + (i - 4.0) * 260.0 * ex_u,
                "ty": lerp(oy, 0.0, e) + (-130.0 if i % 2 == 0 else 130.0) * ex_u,
                "rz": lerp(rz_in, 0.0, e), "scale": lerp(0.55, 1.0, e),
                "alpha": clamp01((lt - i * 0.06) / 0.14) * fade,
            }

        mask = render_per_char_3d_mask(W, H, "tritranvn", "gill_ub", 118, W * 0.5, H * 0.475, per_ch, tracking=1)
        fluid = get_fluid("cobalt_marble", t)
        fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=7.5, spec_strength=0.92, spec_power=26, rim_color=(0.76, 1.30, 1.68), rim_strength=0.75, stroke_px=3)
        fg = ae_warp_3d(fg, rz_deg=tilt, cx=W * 0.5, cy=H * 0.475)
        a = ae_warp_3d(a, rz_deg=tilt, cx=W * 0.5, cy=H * 0.475)

        img = composite_ae_title(
            fg, a, W * 0.5, H * 0.475,
            ray_decay=0.885, ray_intensity=0.26, ray_tint=(0.62, 1.02, 1.52),
            glow_intensity=0.32, glow_radius=0.84, glow_tint=(0.52, 0.82, 1.52),
            top_bloom=0.09, core_bloom=0.04
        )
        draw_ps_shapes_tight(img, lt, clamp01((lt - 1.05) / 0.30) * (1.0 - ex_u), drop_bottom_px=8.0)
        stamp_sublabel(img, "Edited by", "sans_bold", 25, W * 0.538, H * 0.574, (1.40, 1.44, 1.54), rz_deg=tilt * 0.75, alpha=clamp01((lt - 1.20) / 0.28) * (1.0 - ex_u), tracking=1.0, glow=0.32)

    # --------------------------------------------------------------------------
    # SHOT 13: Lilouvi (28.80s - 30.95s) — Bright Sky-Blue/White Marbled Chrome in Tighter Condensed Sans!
    # --------------------------------------------------------------------------
    elif t < 30.95:
        lt = t - 28.80
        fade = 1.0 - clamp01((lt - 1.85) / 0.28)
        mask = render_text_mask_pil(W, H, "Lilouvi", "gill_ub", 158, W * 0.5, H * 0.48, tracking=-3, scale_x=0.86)
        if lt < 0.48:
            edges = cv2.dilate(cv2.Canny(mask, 50, 140), np.ones((3, 3), np.uint8)).astype(np.float32) / 255.0
            fg = np.stack([edges * 0.35, edges * 1.15, edges * 1.55], axis=2)
            a = edges
        else:
            p = ae_ease((lt - 0.48) / 0.35, "snap")
            fluid = get_fluid("lilouvi_ice", t)
            fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=8.5, spec_strength=0.95, spec_power=26, rim_color=(0.82, 1.32, 1.65), rim_strength=0.75, stroke_px=3)
            fg = ae_warp_3d(fg, scale=lerp(1.12, 1.0, p), cx=W * 0.5, cy=H * 0.48)
            a = ae_warp_3d(a, scale=lerp(1.12, 1.0, p), cx=W * 0.5, cy=H * 0.48)
        fg *= fade
        a *= fade
        img = composite_ae_title(
            fg, a, W * 0.5, H * 0.48,
            ray_decay=0.880, ray_intensity=0.25, ray_tint=(0.75, 1.18, 1.55),
            glow_intensity=0.28, glow_radius=0.82, glow_tint=(0.56, 1.02, 1.52),
            top_bloom=0.08, core_bloom=0.03
        )
        if lt >= 0.48:
            _, _, _, y1 = get_mask_bbox(a)
            stamp_sublabel(img, "EDITED BY", "sans_bold", 18, W * 0.495, y1 + 11, (0.85, 1.35, 1.68), alpha=ae_ease((lt - 0.48) / 0.35, "snap") * fade, tracking=2.2, glow=0.28)

    # --------------------------------------------------------------------------
    # SHOT 14: Angela (30.95s - 33.15s) — Letter-Hugging Angled Rainbow Aura (ZERO Oversized Box!) + Lighter Quirky Flared Display Font!
    # --------------------------------------------------------------------------
    elif t < 33.15:
        lt = t - 30.95
        if lt > 1.95:
            return linear_to_srgb_u8(img)
        fade = 1.0 - clamp01((lt - 1.65) / 0.30)
        word = "Angela"
        tilt = -2.5

        # Lighter quirky flared display semi-serif (Calisto Bold with curly 'g' descender & playful baseline bounce!), -10% scale!
        mask = render_text_mask_pil(W, H, word, "calisto_b", 114, W * 0.5, H * 0.485, tracking=4, jitter_y=[-6, 4, -3, 5, -4, 3])
        a = ae_warp_3d((mask.astype(np.float32) / 255.0), rz_deg=tilt, cx=W * 0.5, cy=H * 0.485) * clamp01((lt - 0.20) / 0.22) * fade
        x0, y0, x1, y1 = get_mask_bbox(a)

        # TIGHT LETTER-CONFORMING ANGLED SHARD AURA derived directly from the dilated letters themselves (NEVER a wide rectangular box!)
        dil = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33)))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        # Angled left shard clip matching original Angela's crisp slanted left glow edge!
        left_cut = np.clip(((xx - (x0 - 12)) + (yy - H * 0.485) * 0.38) / 14.0, 0.0, 1.0)
        aura_mask = cv2.GaussianBlur(dil * left_cut, (0, 0), 11.0)

        u_x = np.clip((xx - x0) / max(1.0, (x1 - x0)), 0.0, 1.0)
        w1 = np.clip(1.0 - u_x * 2.0, 0.0, 1.0)
        w2 = np.clip(1.0 - np.abs(u_x - 0.5) * 2.0, 0.0, 1.0)
        w3 = np.clip((u_x - 0.5) * 2.0, 0.0, 1.0)
        aura = np.zeros((H, W, 3), dtype=np.float32)
        aura[:, :, 0] = (w1 * 0.10 + w2 * 0.06 + w3 * 1.18) * aura_mask * 1.12 * fade
        aura[:, :, 1] = (w1 * 1.28 + w2 * 0.80 + w3 * 0.14) * aura_mask * 1.12 * fade
        aura[:, :, 2] = (w1 * 0.24 + w2 * 1.48 + w3 * 1.30) * aura_mask * 1.12 * fade
        img = aura + ae_cc_light_burst_layer(aura, W * 0.5, H * 0.485, decay=0.875, intensity=0.28, tint=(0.95, 1.15, 1.25))

        # Crisp bright white 'Angela' cleanly ON TOP!
        txt_rgb = np.repeat(a[:, :, None] * 1.48, 3, axis=2)
        img = img * (1.0 - a[:, :, None] * 0.92) + txt_rgb + cv2.GaussianBlur(txt_rgb, (0, 0), 3.5) * 0.18

        # Nudged closer up tightly under 'ng'!
        stamp_sublabel(img, "EDITED BY", "sans_bold", 15, W * 0.440, y1 + 5, (1.42, 1.42, 1.42), rz_deg=tilt, alpha=clamp01((lt - 0.70) / 0.25) * fade, tracking=2.0, glow=0.25)
        if lt > 0.65:
            sf = clamp01((lt - 0.65) / 0.20) * fade
            draw_4point_star(img, x0 - 4, y0 + 2, 24 * sf, (1.05, 1.58, 0.92))
            draw_4point_star(img, x1 + 4, y1 + 4, 30 * sf, (0.88, 1.58, 1.72))

    # --------------------------------------------------------------------------
    # SHOT 15: Dave (33.15s - 35.75s) — DRAMATIC HIGH-CONTRAST BLACK/NAVY + WHITE METALLIC LIQUID CHROME!
    # --------------------------------------------------------------------------
    elif t < 35.75:
        lt = t - 33.15
        if lt < 0.25:
            return linear_to_srgb_u8(img)
        lt -= 0.25
        enter = ae_ease(lt / 0.45, "snap")
        tilt = lerp(-2.0, -7.0, ae_ease((lt - 0.40) / 0.90, "smooth"))
        split_u = ae_ease((lt - 1.85) / 0.45, "expo_in")
        fade = 1.0 - clamp01((lt - 2.25) / 0.15)

        if split_u < 0.08:
            mask = render_text_mask_pil(W, H, "Dave", "franklin_hvi", 146, W * 0.5, H * 0.49, tracking=2, scale_x=1.42)
            fluid = get_fluid("dave_ocean_chrome", t)
            fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=8.5, spec_strength=1.18, spec_power=28, rim_color=(0.72, 1.42, 1.75), rim_strength=0.82, stroke_px=3)
            fg = ae_warp_3d(fg, rz_deg=tilt, scale=lerp(1.06, 0.98, enter), cx=W * 0.5, cy=H * 0.49)
            a = ae_warp_3d(a, rz_deg=tilt, scale=lerp(1.06, 0.98, enter), cx=W * 0.5, cy=H * 0.49)

            img = composite_ae_title(
                fg, a, W * 0.50, H * 0.49,
                ray_decay=0.890, ray_intensity=0.30, ray_tint=(0.62, 1.18, 1.65),
                glow_intensity=0.34, glow_radius=0.84, glow_tint=(0.42, 1.02, 1.65),
                top_bloom=0.09, core_bloom=0.04
            )
            stamp_sublabel(img, "EDITED BY", "sans_bold", 17, W * 0.474, H * 0.418, (1.28, 1.48, 1.68), rz_deg=tilt, alpha=clamp01((lt - 0.50) / 0.25), tracking=2.4, glow=0.32)
        else:
            gap = int(lerp(20, 290, split_u))
            cv2.rectangle(img, (W // 2 - gap - 90, H // 2 - 65), (W // 2 - gap, H // 2 + 65), (0.85, 0.30, 1.15), -1)
            cv2.rectangle(img, (W // 2 + gap, H // 2 - 65), (W // 2 + gap + 90, H // 2 + 65), (1.05, 0.95, 1.25), -1)
            for k, ch in enumerate("edited"):
                stamp_sublabel(img, ch, "sans_bold", 18, W * 0.5, H * 0.41 + k * 24, (1.28, 1.10, 1.45), alpha=fade)
            img += ae_cc_light_burst_layer(img, W * 0.5, H * 0.5, decay=0.88, intensity=0.32, tint=(0.95, 0.55, 1.35))
        img *= fade

    # --------------------------------------------------------------------------
    # SHOT 16: Vani (35.75s - 37.75s) — ALREADY 89% LOCKED (STRONGEST MATCH)!
    # --------------------------------------------------------------------------
    elif t < 37.75:
        lt = t - 35.75
        shatter_u = ae_ease((lt - 1.38) / 0.55, "expo_in")
        fade = 1.0 - clamp01((lt - 1.80) / 0.20)

        if shatter_u < 0.15:
            mask = render_text_mask_pil(W, H, "Vani", "gill_ub_cd", 168, W * 0.5, H * 0.48, tracking=3, scale_x=0.98)
            fluid = get_fluid("vani_purple_silk", t)
            fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=8.5, spec_strength=1.02, spec_power=24, rim_color=(1.38, 0.72, 1.65), rim_strength=0.68, stroke_px=3)
            sc = lerp(1.12, 0.96, ae_ease(lt / 1.35, "smooth"))
            fg = ae_warp_3d(fg, scale=sc, cx=W * 0.5, cy=H * 0.48)
            a = ae_warp_3d(a, scale=sc, cx=W * 0.5, cy=H * 0.48)
            img = composite_ae_title(
                fg, a, W * 0.5, H * 0.48,
                ray_decay=0.888, ray_intensity=0.32, ray_tint=(1.28, 0.52, 1.62),
                glow_intensity=0.46, glow_radius=0.88, glow_tint=(1.18, 0.38, 1.58),
                top_bloom=0.13, core_bloom=0.08
            )
            _, _, _, y1 = get_mask_bbox(a)
            stamp_sublabel(img, "Edited by", "sans_bold", 21, W * 0.452, y1 + 10, (1.38, 1.30, 1.48), alpha=clamp01((lt - 0.35) / 0.22), tracking=1.0, glow=0.30)
        else:
            for idx, ang in enumerate([-2.4, -0.7, 0.5, 2.2, 3.0]):
                dist = lerp(35, 350 + idx * 35, shatter_u)
                cv2.ellipse(img, (int(W * 0.5 + math.cos(ang) * dist), int(H * 0.5 + math.sin(ang) * dist * 0.72)), (22, 11), math.degrees(ang), 0, 360, (1.15, 0.58, 1.48), -1, cv2.LINE_AA)
            img += ae_cc_light_burst_layer(img, W * 0.5, H * 0.5, decay=0.88, intensity=0.32, tint=(1.15, 0.62, 1.48))
        img *= fade

    # --------------------------------------------------------------------------
    # SHOT 17: Ethan (37.75s - 39.00s) — +8% Larger + Dark-Purple Mottled Interior (-50% Center White Bloom!) + Crisp Thin Violet-White Rim!
    # --------------------------------------------------------------------------
    elif t < 39.00:
        lt = t - 37.75
        enter = ae_ease(lt / 0.28, "snap")
        fade = 1.0 - clamp01((lt - 0.95) / 0.22)
        if lt < 1.05:
            mask = render_text_mask_pil(W, H, "Ethan", "franklin_hv", 164, W * 0.5, H * 0.50, tracking=1, scale_x=1.05)
            fluid = get_fluid("ethan_lavender_glass", t)
            fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=8.0, spec_strength=0.82, spec_power=28, rim_color=(1.18, 0.98, 1.68), rim_strength=0.88, stroke_px=3)
            fg = ae_warp_3d(fg, scale=lerp(1.14, 1.0, enter), cx=W * 0.5, cy=H * 0.50) * fade
            a = ae_warp_3d(a, scale=lerp(1.14, 1.0, enter), cx=W * 0.5, cy=H * 0.50) * fade
            img = composite_ae_title(
                fg, a, W * 0.5, H * 0.50,
                ray_decay=0.875, ray_intensity=0.22, ray_tint=(0.92, 0.72, 1.55),
                glow_intensity=0.24, glow_radius=0.80, glow_tint=(0.78, 0.58, 1.52),
                top_bloom=0.06, core_bloom=0.0
            )
            _, y0, _, _ = get_mask_bbox(a)
            stamp_sublabel(img, "EDITED BY", "sans_bold", 18, W * 0.532, y0 + 10, (1.42, 1.38, 1.58), alpha=clamp01((lt - 0.18) / 0.18) * fade, tracking=2.0, glow=0.26)
        else:
            for ox, oy in [(0.46, 0.52), (0.51, 0.48), (0.55, 0.53)]:
                draw_bokeh_orb(img, W * ox, H * oy, 7, (0.45, 1.35, 0.35), 0.65)

    # --------------------------------------------------------------------------
    # SHOT 18: Leo (39.00s - 41.35s) — ALREADY 84%! Sharper White-Green Specular Mottling + Brighter Firefly Glints!
    # --------------------------------------------------------------------------
    elif t < 41.35:
        lt = t - 39.00
        enter = ae_ease(lt / 0.72, "snap")
        exit_u = ae_ease((lt - 1.75) / 0.55, "expo_in")
        tilt = lerp(-2.0, -6.5, ae_ease((lt - 0.65) / 0.85, "smooth"))
        sc = lerp(0.28, 1.04, enter) * lerp(1.0, 0.55, exit_u)
        fade = 1.0 - clamp01((lt - 2.10) / 0.25)

        mask = render_text_mask_pil(W, H, "Leo", "berlin_b", 162, W * 0.5, H * 0.50, tracking=3)
        fluid = get_fluid("leo_emerald_marble", t)
        fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=8.0, spec_strength=1.08, spec_power=26, rim_color=(0.88, 1.58, 0.72), rim_strength=0.72, stroke_px=3)
        fg = ae_warp_3d(fg, rz_deg=tilt, scale=sc, cx=W * 0.5, cy=H * 0.50) * fade
        a = ae_warp_3d(a, rz_deg=tilt, scale=sc, cx=W * 0.5, cy=H * 0.50) * fade

        img = composite_ae_title(
            fg, a, W * 0.5, H * 0.50,
            ray_decay=0.882, ray_intensity=0.26, ray_tint=(0.52, 1.48, 0.40),
            glow_intensity=0.42, glow_radius=0.88, glow_tint=(0.42, 1.48, 0.30),
            top_bloom=0.11, core_bloom=0.06
        )
        stamp_sublabel(img, "EDITED BY", "sans_bold", 19, W * 0.486, H * 0.428, (1.38, 1.52, 1.32), rz_deg=tilt, alpha=clamp01((lt - 0.65) / 0.25) * fade, tracking=2.0, glow=0.32)

        for k in range(14):
            u = k / 13.0
            fx = W * (0.28 + u * 0.44) + math.sin(lt * 2.2 + k * 1.4) * 14
            fy = H * (0.64 - u * 0.24) + math.cos(lt * 1.9 + k) * 24
            r = 5.5 + (k % 3) * 3.8
            bright = 1.30 if k >= 9 else 1.0
            col = (0.58 * fade * bright, 1.52 * fade * bright, 0.42 * fade * bright) if k % 3 != 0 else (1.35 * fade * bright, 1.62 * fade * bright, 1.15 * fade * bright)
            draw_bokeh_orb(img, fx, fy, r, col, softness=0.78)
        for sx, sy, sr in [(0.425, 0.465, 10), (0.558, 0.475, 11)]:
            draw_bokeh_orb(img, W * sx, H * sy, sr * fade, (1.25, 1.62, 1.08), softness=0.75)

    # --------------------------------------------------------------------------
    # SHOT 19: TVDAEPX (41.35s - 42.70s) — Chunky Rounded Bubbly Display (Cooper Black!) + Multi-Hue Tie-Dye Marbled Swirls + Razor 4-Point Cross Glints!
    # --------------------------------------------------------------------------
    else:
        lt = t - 41.35
        enter = ae_ease(lt / 0.72, "snap")
        fade = 1.0 - clamp01((lt - 1.22) / 0.12)

        def per_ch(i, n, ch, cx, cy):
            side = i - (n - 1) * 0.5
            return {"tx": lerp(side * 190.0, 0.0, enter), "motion_blur": int(lerp(36, 0, enter)), "alpha": clamp01(lt / 0.16) * fade}

        # Chunky organic bubbly Cooper Black display + subtle liquid wave displacement!
        mask = render_per_char_3d_mask(
            W, H, "TVDAEPX", "cooper", 118, W * 0.5, H * 0.48, per_ch,
            tracking=20, jitter_y=[-5, 4, -3, 5, -4, 3, -5]
        )
        mask = ae_wave_warp(mask, amp_x=3.5, amp_y=4.5, freq_x=0.026, freq_y=0.028, phase=lt * 2.2)
        fluid = get_fluid("tvdaepx_holo_pearl", t)
        fg, a = ae_cc_glass_bevel(mask, fluid, bevel_px=8.0, spec_strength=1.05, spec_power=24, rim_color=(1.42, 1.32, 1.48), rim_strength=0.72, stroke_px=3)
        img = composite_ae_title(
            fg, a, W * 0.5, H * 0.48,
            ray_decay=0.908, ray_intensity=0.34, ray_tint=(1.18, 1.05, 1.32),
            glow_intensity=0.38, glow_radius=0.90, glow_tint=(1.15, 0.95, 1.30),
            top_bloom=0.11, core_bloom=0.06
        )
        _, _, _, y1 = get_mask_bbox(a)
        stamp_sublabel(img, "Edited by", "bodoni_i", 24, W * 0.50, y1 + 9, (1.42, 1.38, 1.28), alpha=clamp01((lt - 0.65) / 0.22) * fade, tracking=1.4, glow=0.28)
        if lt > 0.65:
            sf = clamp01((lt - 0.65) / 0.22) * fade
            # Razor-crisp needle 4-point cross glints tucked right near the letters (zero soft round bokeh blobs!)
            for sx, sy, sr in [(0.33, 0.40, 22), (0.55, 0.39, 20), (0.44, 0.56, 18), (0.67, 0.42, 20)]:
                draw_4point_star(img, W * sx, H * sy, sr * sf, (1.55, 1.42, 1.05))

    return linear_to_srgb_u8(img, exposure=1.02)


def make_side_by_side_preview():
    out_dir = r"D:\Video Experiment\qc_ae_clone_12_compare_v7"
    os.makedirs(out_dir, exist_ok=True)
    cap = cv2.VideoCapture(REF_VIDEO)
    times = [1.0, 2.8, 4.7, 7.2, 9.2, 12.3, 13.5, 17.6, 21.5, 27.6, 30.2, 32.2, 34.5, 36.8, 38.3, 40.3, 42.4]
    rows = []
    for ts in times:
        f_idx = int(round(ts * FPS))
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ok, ref_bgr = cap.read()
        if not ok:
            continue
        ref_r = cv2.resize(ref_bgr, (640, 360), interpolation=cv2.INTER_AREA)
        clone_bgr = cv2.cvtColor(render_frame(f_idx), cv2.COLOR_RGB2BGR)
        clone_r = cv2.resize(clone_bgr, (640, 360), interpolation=cv2.INTER_AREA)
        cv2.putText(ref_r, f"ORIGINAL 12.mp4 @ {ts:.1f}s", (14, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 230, 255), 2, cv2.LINE_AA)
        cv2.putText(clone_r, f"AE CLONE V7 @ {ts:.1f}s", (14, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (80, 255, 120), 2, cv2.LINE_AA)
        rows.append(np.hstack([ref_r, clone_r]))
    cap.release()
    for sheet_idx in range(0, len(rows), 6):
        grid = np.vstack(rows[sheet_idx:sheet_idx + 6])
        p = os.path.join(out_dir, f"compare_sheet_{sheet_idx // 6 + 1:02d}.jpg")
        cv2.imwrite(p, grid, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print("SAVED:", p)


def render_full_video():
    t0 = time.time()
    cmd = [
        "ffmpeg", "-y", "-threads", "4",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", ORIG_AUDIO,
        "-map", "0:v:0", "-map", "1:a:0",
        "-t", f"{TOTAL_DUR:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart",
        OUT_VIDEO_D,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(TOTAL_FRAMES):
        proc.stdin.write(render_frame(fi).tobytes())
        if fi % 120 == 0 or fi == TOTAL_FRAMES - 1:
            print(f"Rendered {fi + 1}/{TOTAL_FRAMES} ({(fi + 1) / TOTAL_FRAMES * 100:.1f}%) in {time.time() - t0:.1f}s", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("FFmpeg render failed")
    import shutil
    shutil.copy2(OUT_VIDEO_D, OUT_VIDEO_W)
    print(f"DONE! {OUT_VIDEO_D} & {OUT_VIDEO_W} rendered in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    if "--preview" in sys.argv:
        make_side_by_side_preview()
    else:
        render_full_video()
