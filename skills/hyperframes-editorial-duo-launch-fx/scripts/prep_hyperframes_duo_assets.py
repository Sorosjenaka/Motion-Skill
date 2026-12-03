import os
import shutil
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BRAIN = r'C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f'
SCR = os.path.join(BRAIN, 'scratch', 'optimum_hyperframes_duo')
CUT_DIR = os.path.join(SCR, 'cutouts')
BG_DIR = os.path.join(SCR, 'backdrops')
os.makedirs(CUT_DIR, exist_ok=True)
os.makedirs(BG_DIR, exist_ok=True)

POSE_SOURCES = {
    'ronin_overhead':      os.path.join(BRAIN, 'ronin_pose_overhead_v3_1795185926017.jpg'),
    'ronin_profile_phone': os.path.join(BRAIN, 'ronin_pose_profile_phone_1795185758923.jpg'),
    'ronin_tired_phone':   os.path.join(BRAIN, 'ronin_pose_tired_phone_v2_1795185897355.jpg'),
    'ronin_throw_phone':   os.path.join(BRAIN, 'ronin_pose_throw_phone_v2_1795185842474.jpg'),
    'optimum_presenting':  os.path.join(BRAIN, 'optimum_pose_presenting_1795185833184.jpg'),
}

BG_SOURCES = {
    'bg_persian_rug.jpg':       os.path.join(BRAIN, 'bg_persian_rug_1795185997511.jpg'),
    'bg_cyan_couch.jpg':        os.path.join(BRAIN, 'bg_cyan_couch_1795185835616.jpg'),
    'bg_rooftop_city.jpg':      os.path.join(BRAIN, 'bg_rooftop_city_1795185848731.jpg'),
    'bg_industrial_window.jpg': os.path.join(BRAIN, 'bg_industrial_window_1795185826517.jpg'),
    'bg_warm_studio_desk.jpg':  os.path.join(BRAIN, 'bg_warm_studio_desk_1795185837667.jpg'),
}


def extract_zero_halo_cutout(bgr, protect_dark_body=False, clean_phone_glow=False):
    """Surgical studio charcoal matting with 2D polynomial BG fit, enclosed-pocket cleanup, and color decontamination."""
    h, w = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32)

    border_mask = np.zeros((h, w), dtype=bool)
    border_mask[:22, :] = True
    border_mask[-22:, :] = True
    border_mask[:, :22] = True
    border_mask[:, -22:] = True

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bx, by = xx[border_mask] / w, yy[border_mask] / h
    A_b = np.stack([np.ones_like(bx), bx, by, bx * bx, bx * by, by * by], axis=1)
    A_all = np.stack([np.ones(h * w), (xx / w).ravel(), (yy / h).ravel(),
                      ((xx / w) ** 2).ravel(), ((xx / w) * (yy / h)).ravel(), ((yy / h) ** 2).ravel()], axis=1)
    bg_model = np.zeros((h, w, 3), dtype=np.float32)
    for c in range(3):
        coef, _, _, _ = np.linalg.lstsq(A_b, rgb[:, :, c][border_mask], rcond=None)
        bg_model[:, :, c] = (A_all @ coef).reshape(h, w)

    diff = rgb - bg_model
    dist = np.sqrt(np.sum(diff * diff, axis=2))
    max_ch = np.max(np.abs(diff), axis=2)

    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    grad = np.sqrt(cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3) ** 2 + cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3) ** 2)

    # Tighter threshold for optimum_presenting (dark charcoal jacket near #2E2E2E!) so jacket never leaks!
    d_thr = 9.5 if protect_dark_body else 13.5
    m_thr = 7.2 if protect_dark_body else 10.0

    bg_cand = (dist < d_thr) & (max_ch < m_thr)
    if clean_phone_glow:
        # Remove subtle bluish-gray smartphone screen glow cast onto studio charcoal air between phone & chin!
        # Character face/skin has strong R > B (+18..+60), while cool gray air glow has |R-G|<10 and B >= R - 4 and dark lum < 92!
        lum = rgb.mean(axis=2)
        sat_warm = rgb[:, :, 0] - rgb[:, :, 2]
        glow_zone = (xx < 430) & (yy > 380) & (yy < 640) & (lum < 92.0) & (sat_warm < 6.0) & (grad < 18.0)
        bg_cand |= glow_zone
    num_l, labels = cv2.connectedComponents(bg_cand.astype(np.uint8), connectivity=4)
    # For bottom-cropped portraits (optimum_presenting), only seed from top/left/right border so bottom dark pants/jacket stay solid!
    seed_mask = border_mask.copy()
    if protect_dark_body:
        seed_mask[-22:, :] = False
        seed_mask[-22:, :180] = True
        seed_mask[-22:, -180:] = True
    border_labels = set(np.unique(labels[seed_mask])) - {0}
    bg_ext = np.isin(labels, list(border_labels))

    bg_pockets = np.zeros((h, w), dtype=bool)
    if not protect_dark_body:
        pocket_cand = (dist < 5.0) & (max_ch < 4.0) & (grad < 6.0) & (~bg_ext)
        p_num, p_lab, p_stats, p_cent = cv2.connectedComponentsWithStats(pocket_cand.astype(np.uint8), connectivity=4)
        for pid in range(1, p_num):
            area = p_stats[pid, cv2.CC_STAT_AREA]
            cx, cy = p_cent[pid]
            if area >= 24 and (cy < 540 or cx < 320 or cx > 700 or cy > 840):
                bg_pockets |= (p_lab == pid)

    bg_sure = bg_ext | bg_pockets

    # Close any tiny 1-2px dark interior pinholes inside the character silhouette
    fg_raw = (~bg_sure).astype(np.uint8)
    fn, flab, fstats, _ = cv2.connectedComponentsWithStats(fg_raw, connectivity=8)
    main_fg = np.argmax(fstats[1:, cv2.CC_STAT_AREA]) + 1
    keep_fg = (flab == main_fg)
    for fid in range(1, fn):
        if fstats[fid, cv2.CC_STAT_AREA] >= 120:
            keep_fg |= (flab == fid)
    bg_sure = ~keep_fg

    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    edge_band = (cv2.dilate(bg_sure.astype(np.uint8), k3, iterations=1) > 0) & (~bg_sure)

    alpha = np.where(bg_sure, 0.0, 1.0).astype(np.float32)
    soft_a = np.clip((dist - (4.0 if protect_dark_body else 5.5)) / (13.0 if protect_dark_body else 16.5), 0.0, 1.0)
    alpha = np.where(edge_band, soft_a, alpha)

    alpha_blur = cv2.GaussianBlur(alpha, (0, 0), 0.65)
    alpha = np.where(((alpha > 0.01) & (alpha < 0.99)) | edge_band, np.clip(alpha_blur, 0.0, 1.0), alpha)

    # Color decontamination on semi-transparent rim -> ZERO dark halo on bright yellow/mint/sky/white!
    fg_rgb = rgb.copy()
    decontam = (alpha > 0.02) & (alpha < 0.96)
    unpre = np.clip((rgb - (1.0 - alpha[:, :, None]) * bg_model) / np.maximum(alpha, 0.28)[:, :, None], 0.0, 255.0)
    fg_rgb = np.where(decontam[:, :, None], unpre, fg_rgb)
    fg_rgb = np.where((alpha <= 0.01)[:, :, None], 0.0, fg_rgb)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(np.round(fg_rgb), 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)

    # Tight crop with safe padding (keep bottom flush if protect_dark_body waist-up portrait)
    ys, xs = np.where(rgba[:, :, 3] > 12)
    y0 = max(0, int(ys.min()) - 14)
    y1 = h if protect_dark_body else min(h, int(ys.max()) + 15)
    x0 = max(0, int(xs.min()) - 14)
    x1 = min(w, int(xs.max()) + 15)
    return Image.fromarray(rgba[y0:y1, x0:x1], 'RGBA')


def make_procedural_blue_sky_clouds(w=1920, h=1440):
    """Crisp Pixar/Shinkai sunlit daylight sky with towering sculpted white cumulus clouds (1920x1440 for tilt-up!)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ny = yy / h
    # Rich cobalt zenith -> vibrant cerulean -> luminous pale horizon
    sky_top = np.array([26.0, 92.0, 184.0], dtype=np.float32)
    sky_mid = np.array([62.0, 142.0, 218.0], dtype=np.float32)
    sky_bot = np.array([154.0, 202.0, 240.0], dtype=np.float32)
    u1 = np.clip(ny * 1.18, 0.0, 1.0)
    u2 = np.clip((ny - 0.56) / 0.44, 0.0, 1.0)
    sky = sky_top * (1 - u1[:, :, None]) + sky_mid * u1[:, :, None]
    sky = sky * (1 - u2[:, :, None] * 0.62) + sky_bot * (u2[:, :, None] * 0.62)

    rng = np.random.default_rng(9123)
    # Build crisp sculpted cumulus heightfield using multi-octave billow FBM + directional dome silhouette
    fbm = np.zeros((h, w), dtype=np.float32)
    amp = 0.50
    for gw, gh in [(8, 6), (16, 12), (32, 24), (64, 48), (128, 96), (256, 192)]:
        n = rng.random((gh, gw)).astype(np.float32)
        up = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
        # Billow shaping: 1 - |2n - 1| creates crisp rounded cumulus puffs!
        billow = 1.0 - np.abs(2.0 * up - 1.0)
        fbm += billow * amp
        amp *= 0.52
    fbm = (fbm - fbm.min()) / (fbm.max() - fbm.min() + 1e-6)

    # Grand towering cumulus silhouette spanning lower 58% of frame (leaving crisp open blue sky at top for CTA!)
    dome = np.zeros((h, w), dtype=np.float32)
    peaks = [
        (0.15, 0.80, 0.24, 0.22, 1.02),
        (0.32, 0.74, 0.22, 0.20, 0.96),
        (0.55, 0.68, 0.28, 0.25, 1.08),
        (0.76, 0.58, 0.25, 0.24, 1.06),
        (0.90, 0.74, 0.24, 0.24, 1.02),
        (0.48, 0.94, 0.62, 0.24, 1.15),
    ]
    for px, py, rx, ry, st in peaks:
        d2 = ((xx / w - px) / rx) ** 2 + ((yy / h - py) / ry) ** 2
        dome = np.maximum(dome, st * np.exp(-d2 * 1.15))

    height = dome * 0.72 + fbm * 0.46
    # Sharp crisp cumulus edge threshold (Pixar/editorial daylight look — zero fuzzy halos!)
    alpha = np.clip((height - 0.62) * 9.5, 0.0, 1.0)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.3)

    # Crisp 3D normal-based directional sunlight shading from upper-left!
    gx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=5)
    gy = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=5)
    ndotl = np.clip(0.68 - gx * 1.65 - gy * 2.15 + (height - 0.62) * 0.48 - ny * 0.28, 0.0, 1.0)
    ndotl = cv2.GaussianBlur(ndotl, (0, 0), 2.5)

    c_sun  = np.array([255.0, 253.0, 249.0], dtype=np.float32)
    c_mid  = np.array([224.0, 234.0, 244.0], dtype=np.float32)
    c_shad = np.array([156.0, 178.0, 208.0], dtype=np.float32)
    c_col = np.where(
        (ndotl > 0.55)[:, :, None],
        c_mid * (1.0 - np.clip((ndotl - 0.55) / 0.45, 0, 1)[:, :, None]) + c_sun * np.clip((ndotl - 0.55) / 0.45, 0, 1)[:, :, None],
        c_shad * (1.0 - np.clip(ndotl / 0.55, 0, 1)[:, :, None]) + c_mid * np.clip(ndotl / 0.55, 0, 1)[:, :, None],
    )
    out = sky * (1.0 - alpha[:, :, None]) + c_col * alpha[:, :, None]
    out += rng.normal(0.0, 0.9, (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')


def make_procedural_warm_bookshelf_studio(w=1920, h=1080):
    """Photo-derived cozy shallow-DOF creator studio backdrop built from our real photographed studio desk + emerald/warm bokeh accents!"""
    desk = Image.open(os.path.join(BG_DIR, 'bg_warm_studio_desk.jpg')).convert('RGB')
    dw, dh = desk.size
    # Crop upper-left bookshelf + twilight window region cleanly and mirror-extend edges for symmetrical warm framing
    left_shelf = desk.crop((0, 0, int(dw * 0.52), int(dh * 0.80))).resize((w // 2, h), Image.LANCZOS)
    right_shelf = left_shelf.transpose(Image.FLIP_LEFT_RIGHT)
    comp = Image.new('RGB', (w, h))
    comp.paste(left_shelf, (0, 0))
    comp.paste(right_shelf, (w // 2, 0))
    arr = cv2.GaussianBlur(np.array(comp), (0, 0), 14.0).astype(np.float32) * 0.88

    # Subtle authentic Bin-Liu Shot #18 emerald banker lamp bokeh glow on left + warm cream orb globe glow bottom-right!
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g_em = np.exp(-(((xx - 295) / 145.0) ** 2 + ((yy - 640) / 115.0) ** 2))
    g_orb = np.exp(-(((xx - 1660) / 155.0) ** 2 + ((yy - 825) / 155.0) ** 2))
    g_top = np.exp(-(((xx - 1785) / 140.0) ** 2 + ((yy - 165) / 140.0) ** 2))
    arr += g_em[:, :, None]  * np.array([28, 175, 76], dtype=np.float32)
    arr += g_orb[:, :, None] * np.array([215, 168, 108], dtype=np.float32)
    arr += g_top[:, :, None] * np.array([180, 132, 74], dtype=np.float32)
    # Soft studio vignette framing center subject
    r2 = ((xx - w * 0.5) / (w * 0.62)) ** 2 + ((yy - h * 0.5) / (h * 0.62)) ** 2
    arr *= np.clip(1.0 - r2 * 0.30, 0.55, 1.0)[:, :, None]
    rng = np.random.default_rng(8831)
    arr += rng.normal(0.0, 1.4, (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB')


def make_checker(w, h, cell=20):
    yy, xx = np.mgrid[0:h, 0:w]
    c = np.where(((xx // cell) + (yy // cell)) % 2 == 0, 218, 176).astype(np.uint8)
    return Image.fromarray(np.repeat(c[:, :, None], 3, axis=2), 'RGB').convert('RGBA')


def main():
    # 1. Copy generated photographic backdrops into scratch\backdrops\
    for dst_name, src_path in BG_SOURCES.items():
        shutil.copy2(src_path, os.path.join(BG_DIR, dst_name))
        print(f"Copied backdrop -> {dst_name}")

    # 2. Generate crisp procedural backdrops for the 2 remaining scenes
    sky_im = make_procedural_blue_sky_clouds(1920, 1440)
    sky_im.save(os.path.join(BG_DIR, 'bg_blue_sky_clouds.jpg'), quality=95)
    studio_im = make_procedural_warm_bookshelf_studio(1920, 1080)
    studio_im.save(os.path.join(BG_DIR, 'bg_warm_bookshelf_studio.jpg'), quality=95)
    print("Generated procedural bg_blue_sky_clouds.jpg & bg_warm_bookshelf_studio.jpg")

    # 3. Extract surgical zero-halo RGBA cutouts for ALL 5 new character poses
    cutouts = {}
    for key, src_p in POSE_SOURCES.items():
        bgr = cv2.imread(src_p)
        rgba = extract_zero_halo_cutout(bgr, protect_dark_body=(key == 'optimum_presenting'), clean_phone_glow=(key == 'ronin_profile_phone'))
        out_p = os.path.join(CUT_DIR, f'{key}_rgba.png')
        rgba.save(out_p)
        cutouts[key] = rgba
        print(f"Cutout {key}: {rgba.size} -> {out_p}")

    # 4. Build Checkpoint 1 Verification Sheet (Row 1: 5 cutouts on bright/checkerboard; Row 2: 5 photo + 2 procedural backdrops!)
    W_s, H_s = 2000, 1080
    sheet = Image.new('RGBA', (W_s, H_s), (16, 14, 22, 255))
    f_lbl = ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf', 20)

    keys = list(POSE_SOURCES.keys())
    cw = W_s // 5
    for i, k in enumerate(keys):
        tile = make_checker(cw, 480, 16) if i % 2 == 0 else Image.new('RGBA', (cw, 480), (244, 240, 232, 255))
        im = cutouts[k].copy()
        im.thumbnail((cw - 24, 420), Image.LANCZOS)
        tile.alpha_composite(im, ((cw - im.width) // 2, 48 + (424 - im.height) // 2))
        sheet.alpha_composite(tile, (i * cw, 0))
        dr = ImageDraw.Draw(sheet)
        dr.rectangle([i * cw, 0, (i + 1) * cw, 34], fill=(12, 10, 18, 235))
        dr.text((i * cw + 10, 6), f"CUTOUT: {k}", font=f_lbl, fill=(250, 248, 255, 255))

    bg_list = [
        ('persian_rug', 'bg_persian_rug.jpg'),
        ('cyan_couch', 'bg_cyan_couch.jpg'),
        ('rooftop_city', 'bg_rooftop_city.jpg'),
        ('industrial_win', 'bg_industrial_window.jpg'),
        ('warm_desk', 'bg_warm_studio_desk.jpg'),
        ('bookshelf_studio', 'bg_warm_bookshelf_studio.jpg'),
        ('blue_sky_clouds', 'bg_blue_sky_clouds.jpg'),
    ]
    bw_tile, bh_tile = 500, 300
    for idx, (lbl, fn) in enumerate(bg_list):
        r, c = divmod(idx, 4)
        im = Image.open(os.path.join(BG_DIR, fn)).convert('RGBA')
        im = im.resize((bw_tile, bh_tile), Image.LANCZOS)
        x0, y0 = c * bw_tile, 480 + r * bh_tile
        sheet.alpha_composite(im, (x0, y0))
        dr = ImageDraw.Draw(sheet)
        dr.rectangle([x0, y0, x0 + bw_tile, y0 + 30], fill=(12, 10, 18, 225))
        dr.text((x0 + 10, y0 + 4), f"BG: {lbl}", font=f_lbl, fill=(250, 248, 255, 255))

    sheet_p = os.path.join(SCR, 'CHECKPOINT1_ALL_POSES_AND_BACKDROPS.jpg')
    sheet.convert('RGB').save(sheet_p, quality=94)
    print(f"Saved Checkpoint 1 verification board -> {sheet_p}")


if __name__ == '__main__':
    main()
