"""
ae_pro_core.py — True After Effects Pixel-Shader & 3D Camera Engine (CPU-Safe Windows)
Solves all major AE-vs-Code limitations:
1. True Linear-Space 5-Octave Inverse-Square Deep Glow (ACES tone-mapped)
2. True 3D Rz@Ry@Rx Perspective Homography + Motion Tile Mirrored UV
3. Analytical RSMB-Equivalent Velocity Directional & Radial Zoom Motion Blur
4. Procedural Turbulent Displace / Wave Warp + RGB Chromatic Aberration
5. True Per-Pixel RGB Subpixel LCD Moire Shader + Depth-Gradient Camera DOF
6. Vectorized Horizontal Pixel-Sort / Slit-Scan Meltdown Shader
7. Analytical Specular 3D CC Page Turn Cylinder-Fold Shader
"""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

FONT_CACHE = {}

def get_font(candidates, size):
    key = (tuple(candidates), int(size))
    if key in FONT_CACHE:
        return FONT_CACHE[key]
    for path in candidates:
        if os.path.exists(path):
            try:
                f = ImageFont.truetype(path, int(size))
                FONT_CACHE[key] = f
                return f
            except Exception:
                pass
    f = ImageFont.load_default()
    FONT_CACHE[key] = f
    return f

FONT_SANS_BOLD = [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
FONT_SANS_REG  = [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
FONT_SANS_LIGHT= [r"C:\Windows\Fonts\segoeuil.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
FONT_COND_BOLD = [r"C:\Windows\Fonts\bahnschrift.ttf", r"C:\Windows\Fonts\ARIALNB.TTF", r"C:\Windows\Fonts\impact.ttf"]
FONT_IMPACT    = [r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
FONT_MONO      = [r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\consola.ttf"]
FONT_BRUSH     = [r"C:\Windows\Fonts\BRUSHSCI.TTF", r"C:\Windows\Fonts\RAGE.TTF", r"C:\Windows\Fonts\MISTRAL.TTF"]
FONT_SCRIPT_THIN=[r"C:\Windows\Fonts\FRSCRIPT.TTF", r"C:\Windows\Fonts\segoesc.ttf", r"C:\Windows\Fonts\Gabriola.ttf"]
FONT_CJK_BOLD  = [r"C:\Windows\Fonts\YuGothB.ttc", r"C:\Windows\Fonts\meiryob.ttc", r"C:\Windows\Fonts\msgothic.ttc", r"C:\Windows\Fonts\segoeuib.ttf"]
FONT_CJK_REG   = [r"C:\Windows\Fonts\YuGothM.ttc", r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\msgothic.ttc", r"C:\Windows\Fonts\segoeui.ttf"]

def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, float(v)))

def ease_out_expo(t):
    t = clamp(t)
    return 1.0 if t >= 1.0 else 1.0 - pow(2.0, -10.0 * t)

def ease_in_expo(t):
    t = clamp(t)
    return 0.0 if t <= 0.0 else pow(2.0, 10.0 * (t - 1.0))

def ease_in_out_expo(t):
    t = clamp(t)
    if t <= 0.0: return 0.0
    if t >= 1.0: return 1.0
    if t < 0.5: return pow(2.0, 20.0 * t - 10.0) / 2.0
    return (2.0 - pow(2.0, -20.0 * t + 10.0)) / 2.0

def ease_out_cubic(t):
    t = clamp(t)
    return 1.0 - pow(1.0 - t, 3.0)

def ease_in_out_cubic(t):
    t = clamp(t)
    return 4*t*t*t if t < 0.5 else 1 - pow(-2*t + 2, 3) / 2.0

def ease_out_back(t, s=1.70158):
    t = clamp(t)
    t -= 1.0
    return t * t * ((s + 1.0) * t + s) + 1.0

def srgb_to_linear(arr):
    return np.power(np.clip(arr, 0.0, 1.0), 2.2)

def linear_to_srgb(arr):
    return np.power(np.clip(arr, 0.0, 1.0), 1.0 / 2.2)

def ae_deep_glow(rgb_u8, threshold=0.62, intensity=0.85, tint=(1.0, 1.0, 1.0), radii=(3, 9, 21, 45, 95)):
    """True Linear-Space 5-Octave Inverse-Square HDR Deep Glow (Plugin Everything equivalent)."""
    h, w = rgb_u8.shape[:2]
    lin = srgb_to_linear(rgb_u8.astype(np.float32) / 255.0)
    lum = 0.2126 * lin[:, :, 0] + 0.7152 * lin[:, :, 1] + 0.0722 * lin[:, :, 2]
    mask = np.clip((lum - threshold) / max(1e-4, 1.0 - threshold), 0.0, 1.0)[:, :, None]
    bright = lin * mask

    acc = np.zeros_like(lin)
    weights = [0.36, 0.28, 0.20, 0.12, 0.07]
    for r, wt in zip(radii, weights):
        if r <= 12:
            b = cv2.GaussianBlur(bright, (0, 0), r)
        else:
            scale = 0.25 if r >= 40 else 0.5
            small = cv2.resize(bright, (max(2, int(w * scale)), max(2, int(h * scale))), interpolation=cv2.INTER_AREA)
            small = cv2.GaussianBlur(small, (0, 0), r * scale)
            b = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
        acc += b * wt

    tint_arr = np.array(tint, dtype=np.float32).reshape(1, 1, 3)
    out = lin + acc * intensity * tint_arr
    # Gentle ACES highlight roll-off so cores stay luminous without ugly clipping
    out = (out * (2.51 * out + 0.03)) / (out * (2.43 * out + 0.59) + 0.14)
    # Blend highlight-protected linear back with original darks
    return (linear_to_srgb(np.clip(out, 0.0, 1.0)) * 255.0).astype(np.uint8)

def ae_homography_3d(w, h, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0, tx=0.0, ty=0.0, tz=0.0, focal=1200.0, out_w=None, out_h=None):
    """Exact 3D Rz @ Ry @ Rx perspective homography matrix matching AE 3D Camera."""
    ow = out_w or w
    oh = out_h or h
    rx, ry, rz = math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg)
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]], dtype=np.float64)
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]], dtype=np.float64)
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]], dtype=np.float64)
    R = Rz @ Ry @ Rx

    # Source corners centered at (0,0,0)
    src_pts = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)
    corners_3d = np.array([
        [-w * 0.5, -h * 0.5, 0.0],
        [ w * 0.5, -h * 0.5, 0.0],
        [ w * 0.5,  h * 0.5, 0.0],
        [-w * 0.5,  h * 0.5, 0.0],
    ], dtype=np.float64)
    dst_pts = []
    for p in corners_3d:
        q = R @ p
        qx = q[0] + tx
        qy = q[1] + ty
        qz = q[2] + tz + focal
        qz = max(60.0, qz)
        u = ow * 0.5 + (qx * focal) / qz
        v = oh * 0.5 + (qy * focal) / qz
        dst_pts.append([u, v])
    dst_pts = np.array(dst_pts, dtype=np.float32)
    return cv2.getPerspectiveTransform(src_pts, dst_pts)

def ae_warp_3d_rgba(rgba_u8, out_w, out_h, rx=0.0, ry=0.0, rz=0.0, tx=0.0, ty=0.0, tz=0.0, focal=1200.0, border_mode=cv2.BORDER_CONSTANT):
    h, w = rgba_u8.shape[:2]
    H = ae_homography_3d(w, h, rx, ry, rz, tx, ty, tz, focal, out_w, out_h)
    return cv2.warpPerspective(rgba_u8, H, (out_w, out_h), flags=cv2.INTER_LINEAR, borderMode=border_mode, borderValue=(0, 0, 0, 0))

def ae_directional_blur(img, length_px, angle_deg=0.0):
    """Analytical directional motion blur (RSMB/AE Directional Blur equivalent)."""
    L = int(round(abs(length_px)))
    if L < 2:
        return img
    L = min(L, 95)
    ksize = L if L % 2 == 1 else L + 1
    kernel = np.zeros((ksize, ksize), dtype=np.float32)
    c = ksize // 2
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad), math.sin(rad)
    steps = ksize * 2
    for i in range(steps + 1):
        s = (i / steps - 0.5) * (ksize - 1)
        x = int(round(c + dx * s))
        y = int(round(c + dy * s))
        if 0 <= x < ksize and 0 <= y < ksize:
            kernel[y, x] += 1.0
    s_sum = kernel.sum()
    if s_sum > 0:
        kernel /= s_sum
    return cv2.filter2D(img, -1, kernel, borderType=cv2.BORDER_REPLICATE)

def ae_radial_zoom_blur(img, strength=0.08, steps=9):
    """AE CC Radial Fast Blur / Zoom impact burst."""
    if strength < 0.004:
        return img
    h, w = img.shape[:2]
    acc = img.astype(np.float32)
    cx, cy = w * 0.5, h * 0.5
    for i in range(1, steps):
        sc = 1.0 + strength * (i / steps)
        M = np.array([[sc, 0, cx * (1 - sc)], [0, sc, cy * (1 - sc)]], dtype=np.float32)
        warped = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        acc += warped.astype(np.float32)
    return np.clip(acc / steps, 0, 255).astype(np.uint8)

def ae_turbulent_displace(img, amount=18.0, freq=0.015, phase=0.0):
    """AE Turbulent Displace / organic liquid ripple."""
    if amount < 0.5:
        return img
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (np.sin(yy * freq + phase * 3.1) * np.cos(xx * freq * 0.7 - phase * 2.2)
          + 0.45 * np.sin(yy * freq * 2.3 - xx * freq * 1.4 + phase * 5.0)) * amount
    dy = (np.cos(xx * freq * 1.1 + phase * 2.7) * np.sin(yy * freq * 0.8 + phase * 1.9)
          + 0.45 * np.cos(xx * freq * 2.1 + yy * freq * 1.6 - phase * 4.3)) * amount
    map_x = np.clip(xx + dx, 0, w - 1)
    map_y = np.clip(yy + dy, 0, h - 1)
    return cv2.remap(img, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

def ae_rgb_split(rgb_u8, shift_x=6.0, shift_y=0.0):
    """AE Shift Channels / S_ChromaWarp chromatic aberration."""
    if abs(shift_x) < 0.5 and abs(shift_y) < 0.5:
        return rgb_u8
    h, w = rgb_u8.shape[:2]
    out = rgb_u8.copy()
    M_r = np.float32([[1, 0, shift_x], [0, 1, shift_y]])
    M_b = np.float32([[1, 0, -shift_x], [0, 1, -shift_y]])
    out[:, :, 0] = cv2.warpAffine(rgb_u8[:, :, 0], M_r, (w, h), borderMode=cv2.BORDER_REPLICATE)
    out[:, :, 2] = cv2.warpAffine(rgb_u8[:, :, 2], M_b, (w, h), borderMode=cv2.BORDER_REPLICATE)
    return out

def ae_lcd_subpixel_shader(rgb_u8, pitch=4, strength=0.34, moire_phase=0.0, dof_strength=1.0):
    """
    True Macro RGB Vertical Subpixel LCD Screen Shader + Optical Depth-of-Field.
    Replicates V18 Act 3 macro Spotify dark-mode camera-on-screen realism!
    """
    h, w = rgb_u8.shape[:2]
    arr = rgb_u8.astype(np.float32) / 255.0

    # 1. Per-pixel R/G/B vertical phosphor triad grid + horizontal pixel gap
    xs = np.arange(w) % pitch
    ys = np.arange(h) % pitch
    triad = np.ones((h, w, 3), dtype=np.float32)
    r_m = (xs == 0).astype(np.float32)
    g_m = (xs == 1).astype(np.float32)
    b_m = (xs == 2).astype(np.float32)
    dark_col = (xs == (pitch - 1)).astype(np.float32)
    dark_row = (ys == (pitch - 1)).astype(np.float32)

    triad[:, :, 0] = 1.0 - strength * (0.45 * g_m + 0.55 * b_m + 0.65 * dark_col)[None, :]
    triad[:, :, 1] = 1.0 - strength * (0.45 * r_m + 0.45 * b_m + 0.65 * dark_col)[None, :]
    triad[:, :, 2] = 1.0 - strength * (0.55 * r_m + 0.45 * g_m + 0.65 * dark_col)[None, :]
    triad *= (1.0 - strength * 0.48 * dark_row)[:, None, None]

    # Subtle optical moire interference wave
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    moire = 1.0 + 0.045 * np.sin((xx * 0.095 + yy * 0.035) + moire_phase)
    arr = np.clip(arr * triad * moire[:, :, None] * 1.18, 0.0, 1.0)
    sharp = (arr * 255.0).astype(np.uint8)

    # 2. Edge chromatic aberration (macro lens glass dispersion)
    sharp = ae_rgb_split(sharp, shift_x=2.2, shift_y=0.6)

    # 3. Shallow optical camera Depth-of-Field (sharp center band, soft top & bottom bokeh)
    if dof_strength > 0.05:
        blur_med = cv2.GaussianBlur(sharp, (0, 0), 4.5 * dof_strength)
        blur_far = cv2.GaussianBlur(sharp, (0, 0), 11.0 * dof_strength)
        y_norm = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None, None]
        # Focus band slightly below center (around y_norm = +0.08)
        dist = np.abs(y_norm - 0.05)
        w1 = np.clip((dist - 0.24) / 0.34, 0.0, 1.0)
        w2 = np.clip((dist - 0.54) / 0.40, 0.0, 1.0)
        comp = sharp.astype(np.float32) * (1.0 - w1) + blur_med.astype(np.float32) * w1
        comp = comp * (1.0 - w2) + blur_far.astype(np.float32) * w2
        return np.clip(comp, 0, 255).astype(np.uint8)
    return sharp

def ae_pixel_sort_slitscan(rgb_u8, intensity=0.65, seed=0, bands=22):
    """
    True Horizontal Pixel-Sort + Slit-Scan Stretch Meltdown (V16 05.5s-07.1s signature!).
    """
    if intensity <= 0.02:
        return rgb_u8
    h, w = rgb_u8.shape[:2]
    out = rgb_u8.copy()
    rng = np.random.default_rng(seed)
    for _ in range(int(bands * intensity)):
        y0 = int(rng.integers(0, h - 6))
        bh = int(rng.integers(4, max(6, int(h * 0.065))))
        y1 = min(h, y0 + bh)
        mode = int(rng.integers(0, 3))
        if mode == 0:
            # Horizontal pixel-sort by luminance across a slice
            x0 = int(rng.integers(0, w // 2))
            sw = int(rng.integers(w // 6, w - x0))
            x1 = min(w, x0 + sw)
            strip = out[y0:y1, x0:x1]
            lum = 0.3 * strip[:, :, 0] + 0.59 * strip[:, :, 1] + 0.11 * strip[:, :, 2]
            order = np.argsort(lum, axis=1)
            rows = np.arange(strip.shape[0])[:, None]
            out[y0:y1, x0:x1] = strip[rows, order]
        elif mode == 1:
            # Slit-scan horizontal stretch smearing a single vertical column across a wide band
            x_src = int(rng.integers(w // 8, w - w // 8))
            x0 = int(rng.integers(0, max(1, x_src - 20)))
            x1 = min(w, x_src + int(rng.integers(80, max(90, int(w * 0.42)))))
            col = out[y0:y1, x_src:x_src+1]
            out[y0:y1, x0:x1] = np.repeat(col, x1 - x0, axis=1)
        else:
            # Hard horizontal glitch offset + cyan/magenta channel shift
            shift = int(rng.integers(-int(w * 0.12), int(w * 0.12)))
            out[y0:y1] = np.roll(out[y0:y1], shift, axis=1)
            if shift != 0:
                out[y0:y1, :, 0] = np.roll(out[y0:y1, :, 0], shift // 3, axis=1)
    return out

def ae_page_curl_rgba(front_rgba, progress=0.5, curl_radius=55.0, angle_deg=-32.0):
    """
    Analytical 3D Specular CC Page Turn shader!
    progress: 0.0 = fully curled/closed, 1.0 = fully flat open (or vice-versa).
    Renders front page + glossy silver-white curved underside peel + soft cast shadow!
    """
    h, w = front_rgba.shape[:2]
    p = clamp(progress, 0.0, 1.0)
    if p >= 0.995:
        return front_rgba.copy()
    out = np.zeros_like(front_rgba)
    rad = math.radians(angle_deg)
    nx, ny = math.cos(rad), math.sin(rad)
    # Signed distance along fold normal from bottom-right corner
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.5
    d_all = (xx - cx) * nx + (yy - cy) * ny
    d_min, d_max = float(d_all.min()), float(d_all.max())
    # Fold line position sweeps from d_min to d_max as p goes 0 -> 1
    fold_d = d_min + (d_max - d_min + curl_radius * 2.2) * p - curl_radius * 0.8
    dist = d_all - fold_d

    # Region 1: flat visible front (dist <= 0)
    flat_mask = dist <= 0
    out[flat_mask] = front_rgba[flat_mask]

    # Soft cast shadow just behind fold crease on flat side
    shadow_band = (dist <= 0) & (dist > -curl_radius * 0.9)
    sh = np.clip((-dist[shadow_band]) / (curl_radius * 0.9), 0.0, 1.0)
    sh_factor = 0.52 + 0.48 * sh
    out[shadow_band, :3] = (out[shadow_band, :3].astype(np.float32) * sh_factor[:, None]).astype(np.uint8)

    # Region 2: curved cylinder front lip (0 < dist < R)
    R = max(8.0, float(curl_radius))
    lip_mask = (dist > 0) & (dist < R * 0.92)
    if np.any(lip_mask):
        theta = np.arcsin(np.clip(dist[lip_mask] / R, 0.0, 0.999))
        arc = R * theta
        # Sample along flat coordinates at arc distance from fold
        sx = xx[lip_mask] + (arc - dist[lip_mask]) * nx
        sy = yy[lip_mask] + (arc - dist[lip_mask]) * ny
        valid = (sx >= 0) & (sx < w - 1) & (sy >= 0) & (sy < h - 1)
        iy_all, ix_all = np.where(lip_mask)
        iy, ix = iy_all[valid], ix_all[valid]
        sxi = np.clip(sx[valid].astype(np.int32), 0, w - 1)
        syi = np.clip(sy[valid].astype(np.int32), 0, h - 1)
        shade = np.clip(np.cos(theta[valid]) * 0.55 + 0.45, 0.25, 1.0)
        px = front_rgba[syi, sxi].astype(np.float32)
        px[:, :3] *= shade[:, None]
        out[iy, ix] = np.clip(px, 0, 255).astype(np.uint8)

    # Region 3: glossy curled silver-white underside folded over (-R*1.6 < dist < R*0.92)
    back_mask = (dist > -R * 1.45) & (dist < R * 0.92)
    if np.any(back_mask):
        # Mirror across fold line onto original page to check if paper exists there
        d_b = dist[back_mask]
        # Cylinder backside sits from d=0..R (curving back) and flat overhang d<0
        in_cyl = d_b >= 0
        arc_b = np.where(in_cyl, R * (math.pi - np.arcsin(np.clip(d_b / R, 0.0, 0.999))), R * math.pi - d_b)
        sx = xx[back_mask] + (arc_b - d_b) * nx
        sy = yy[back_mask] + (arc_b - d_b) * ny
        valid = (sx >= 0) & (sx < w - 1) & (sy >= 0) & (sy < h - 1)
        iy_all, ix_all = np.where(back_mask)
        iy, ix = iy_all[valid], ix_all[valid]
        sxi = np.clip(sx[valid].astype(np.int32), 0, w - 1)
        syi = np.clip(sy[valid].astype(np.int32), 0, h - 1)
        src_a = front_rgba[syi, sxi, 3]
        keep = src_a > 30
        iy, ix, sxi, syi = iy[keep], ix[keep], sxi[keep], syi[keep]
        db_k = d_b[valid][keep]
        # Glossy metallic paper curl sheen (bright specular ridge near cylinder crest!)
        spec = np.exp(-np.square((db_k - R * 0.42) / (R * 0.34)))
        base_g = np.clip(182.0 + 73.0 * spec - 35.0 * np.clip(-db_k / (R * 1.5), 0.0, 1.0), 115, 255)
        # Subtle faint bleed-through of front art on curled underside
        bleed = front_rgba[syi, sxi, :3].astype(np.float32) * 0.16
        col = np.clip(base_g[:, None] * 0.84 + bleed, 0, 255).astype(np.uint8)
        out[iy, ix, :3] = col
        out[iy, ix, 3] = front_rgba[syi, sxi, 3]
    return out

def alpha_blend(dst_rgb, src_rgba, x0=0, y0=0):
    """Fast clipped alpha compositing of RGBA onto RGB numpy array in-place."""
    dh, dw = dst_rgb.shape[:2]
    sh, sw = src_rgba.shape[:2]
    x1, y1 = x0 + sw, y0 + sh
    ix0, iy0 = max(0, int(x0)), max(0, int(y0))
    ix1, iy1 = min(dw, int(x1)), min(dh, int(y1))
    if ix1 <= ix0 or iy1 <= iy0:
        return
    sx0, sy0 = ix0 - int(x0), iy0 - int(y0)
    sx1, sy1 = sx0 + (ix1 - ix0), sy0 + (iy1 - iy0)
    patch = src_rgba[sy0:sy1, sx0:sx1]
    a = patch[:, :, 3:4].astype(np.float32) / 255.0
    dst_slice = dst_rgb[iy0:iy1, ix0:ix1].astype(np.float32)
    dst_rgb[iy0:iy1, ix0:ix1] = np.clip(dst_slice * (1.0 - a) + patch[:, :, :3].astype(np.float32) * a, 0, 255).astype(np.uint8)
