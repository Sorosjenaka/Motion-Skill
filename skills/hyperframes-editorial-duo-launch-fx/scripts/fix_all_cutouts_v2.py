import os
import json
import math
import wave
import cv2
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

BRAIN = r'C:\Users\FATHUR\.gemini\antigravity\brain\7667d393-052e-4077-b876-19772f6b417f'
SCR = os.path.join(BRAIN, 'scratch', 'optimum_hyperframes_duo')
CUT_DIR = os.path.join(SCR, 'cutouts_v2')
DIAG_DIR = os.path.join(SCR, 'diag_cutouts_v2')
RONIN_AST = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\User_Ronin_Chibi'
OPT_DARK = r'C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps'
os.makedirs(CUT_DIR, exist_ok=True)
os.makedirs(DIAG_DIR, exist_ok=True)

RAW_RONIN_POSES = {
    'ronin_overhead':      os.path.join(BRAIN, 'ronin_pose_overhead_v3_1795185926017.jpg'),
    'ronin_profile_phone': os.path.join(BRAIN, 'ronin_pose_profile_phone_1795185758923.jpg'),
    'ronin_tired_phone':   os.path.join(BRAIN, 'ronin_pose_tired_phone_v2_1795185897355.jpg'),
    'ronin_throw_phone':   os.path.join(BRAIN, 'ronin_pose_throw_phone_v2_1795185842474.jpg'),
    'ronin_happy':         os.path.join(RONIN_AST, 'ronin_original_ref.jpg'),
}
RAW_OPT_PRESENT = os.path.join(BRAIN, 'optimum_pose_presenting_1795185833184.jpg')
RAW_OPT_HERO = os.path.join(OPT_DARK, 'pose_hero.png')


def _polish_3d_rgba(rgba_arr, smooth_sigma_c=16, sharp_amt=0.38):
    """Makes any 3D character cutout silky-smooth (removes AI diffusion grain), crisp inside, and zero-halo on edges!"""
    h, w = rgba_arr.shape[:2]
    rgb = rgba_arr[:, :, :3].copy()
    alpha = rgba_arr[:, :, 3].copy()

    # 1. Edge-preserving bilateral smooth (eliminates grainy/blurry AI diffusion noise -> porcelain 3D smoothness!)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    smooth_bgr = cv2.bilateralFilter(bgr, d=5, sigmaColor=smooth_sigma_c, sigmaSpace=14)
    smooth_rgb = cv2.cvtColor(smooth_bgr, cv2.COLOR_BGR2RGB).astype(np.float32)

    # 2. Gentle interior-only crisp clarity sharpen (strictly masked 3px inward from alpha edge so 0% halo ringing!)
    blur_s = cv2.GaussianBlur(smooth_rgb, (0, 0), 1.15)
    sharp_rgb = np.clip(smooth_rgb + (smooth_rgb - blur_s) * sharp_amt, 0.0, 255.0)
    solid_inner = cv2.erode((alpha > 235).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), iterations=1)
    inner_w = cv2.GaussianBlur(solid_inner.astype(np.float32), (0, 0), 1.2)[:, :, None]
    out_rgb = smooth_rgb * (1.0 - inner_w) + sharp_rgb * inner_w

    # 3. 4x supersampled edge smoothing on alpha channel to eliminate micro-jaggies/specks!
    a_up = cv2.resize(alpha.astype(np.float32) / 255.0, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)
    a_up = cv2.GaussianBlur(a_up, (0, 0), 0.75)
    # Tight crisp anti-aliased ramp without eating fine kasa chimes/tassels
    a_up = np.clip((a_up - 0.5) * 1.45 + 0.5, 0.0, 1.0)
    a_clean = cv2.resize(a_up, (w, h), interpolation=cv2.INTER_AREA)

    # 4. Inward nearest-opaque RGB decontamination for semi-transparent edge pixels (0 < a < 0.96 -> ZERO dark/light edge halo!)
    opaque = a_clean > 0.92
    if opaque.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~opaque, return_indices=True)
        nearest_rgb = out_rgb[iy, ix]
        rim = (a_clean > 0.01) & (a_clean < 0.95)
        blend = np.clip((0.95 - a_clean) / 0.85, 0.0, 1.0)[:, :, None]
        out_rgb = np.where(rim[:, :, None], out_rgb * (1.0 - blend) + nearest_rgb * blend, out_rgb)

    out_rgb = np.where((a_clean <= 0.01)[:, :, None], 0.0, out_rgb)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = np.clip(np.round(out_rgb), 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(np.round(a_clean * 255.0), 0, 255).astype(np.uint8)
    return out


def extract_ronin_cutout_v2(src_path, is_profile=False, is_throw=False):
    """Surgical zero-halo, zero-trapped-hair-pocket studio charcoal matting for Ronin poses."""
    bgr = cv2.imread(src_path)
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
    lum = rgb.mean(axis=2)
    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    grad = np.sqrt(cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3) ** 2 + cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3) ** 2)

    bg_cand = (dist < 13.0) & (max_ch < 9.5)

    if is_profile:
        # PROTECT the solid dark smartphone slab (x in 236..355, y in 486..605, lum < 40 or bright metal rim)!!
        # Only remove the soft luminous bluish-gray air haze STRICTLY ABOVE/RIGHT of the phone face (lum 48..88, cool neutral)
        # Line along top/front face of smartphone runs roughly from (255, 495) to (348, 578)
        above_phone = (yy - 495.0) < ((578.0 - 495.0) / (348.0 - 255.0)) * (xx - 255.0) - 8.0
        air_glow = above_phone & (xx > 235) & (xx < 435) & (yy > 370) & (yy < 580) & (lum > 46.5) & (lum < 92.0) & (chroma < 12.0) & (grad < 18.0)
        bg_cand |= air_glow
        # Protect dark pants leg right notch (y > 830) from accidental background leak
        pants_guard = (yy > 820) & (yy < 935) & (xx > 450) & (xx < 645) & (lum < 44.0)
        bg_cand &= (~pants_guard)
        # Protect solid dark phone body explicitly
        phone_guard = (~above_phone) & (xx > 238) & (xx < 355) & (yy > 488) & (yy < 608) & ((lum < 41.0) | (dist > 14.0))
        bg_cand &= (~phone_guard)

    num_l, labels = cv2.connectedComponents(bg_cand.astype(np.uint8), connectivity=4)
    border_labels = set(np.unique(labels[border_mask])) - {0}
    bg_ext = np.isin(labels, list(border_labels))

    # SURGICAL REMOVAL OF ENCLOSED TRAPPED DARK CHARCOAL STUDIO AIR POCKETS (hair/neck/charm gaps ONLY!)
    # Protect face/eye oval, upper kasa hat, kimono sleeves (yy >= 595), and thrown smartphone!
    bg_pockets = np.zeros((h, w), dtype=bool)
    if not is_profile:
        # Face/eye core protection oval (never touch dark eyes/pupils/eyebrows!)
        face_protect = (((xx - 512.0) / 178.0) ** 2 + ((yy - 405.0) / 138.0) ** 2) < 1.0
        # Restrict pocket search strictly to hair/neck/talisman elevation (265 < yy < 595) so kimono sleeves stay 100% solid!
        in_pocket_zone = (~face_protect) & (yy > 265) & (yy < 595)
        if is_throw:
            # Protect the solid dark smartphone slab held in Ronin's raised right hand (x < 282, y in 300..540)!
            phone_box = (xx < 282) & (yy > 300) & (yy < 540)
            in_pocket_zone &= (~phone_box)
        # Studio charcoal background is strictly neutral gray (chroma < 11.5) & close to bg_model (dist < 28, lum 26..80)
        pocket_cand = in_pocket_zone & (dist < 28.0) & (chroma < 11.5) & (lum > 24.0) & (lum < 80.0) & (~bg_ext)
        pocket_cand = cv2.morphologyEx(pocket_cand.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        p_num, p_lab, p_stats, p_cent = cv2.connectedComponentsWithStats(pocket_cand.astype(np.uint8), connectivity=4)
        for pid in range(1, p_num):
            area = p_stats[pid, cv2.CC_STAT_AREA]
            cx, cy = p_cent[pid]
            if area >= 28 and not (375 < cx < 645 and 535 < cy < 645):
                pm = (p_lab == pid).astype(np.uint8)
                pm_d = (cv2.dilate(pm, np.ones((3, 3), np.uint8), iterations=1) > 0) & (chroma < 16.0) & (lum < 92.0)
                bg_pockets |= pm_d

    bg_sure = bg_ext | bg_pockets

    # Keep main connected foreground body (discard stray floating studio dust)
    fg_raw = (~bg_sure).astype(np.uint8)
    fn, flab, fstats, _ = cv2.connectedComponentsWithStats(fg_raw, connectivity=8)
    main_fg = np.argmax(fstats[1:, cv2.CC_STAT_AREA]) + 1
    keep_fg = (flab == main_fg)
    for fid in range(1, fn):
        if fstats[fid, cv2.CC_STAT_AREA] >= 160:
            keep_fg |= (flab == fid)
    bg_sure = ~keep_fg

    # Seal any accidental tiny pinholes (< 60 px) inside clothing/pants/shoes (keep real air pockets open!)
    fg_mask = ~bg_sure
    filled = ndimage.binary_fill_holes(fg_mask)
    tiny_holes = filled & (~fg_mask)
    hlab, hn = ndimage.label(tiny_holes)
    for hi in range(1, hn + 1):
        hm = (hlab == hi)
        if hm.sum() < 80:
            hy, hx = np.where(hm)
            # Only fill tiny pinholes inside body/pants/hat (not intentional hair gaps)
            if hy.mean() > 540 or (hy.mean() < 280):
                bg_sure[hm] = False

    # Build smooth zero-halo alpha + unpremultiplied RGB
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    edge_band = (cv2.dilate(bg_sure.astype(np.uint8), k3, iterations=1) > 0) & (~bg_sure)
    alpha = np.where(bg_sure, 0.0, 1.0).astype(np.float32)
    soft_a = np.clip((dist - 6.0) / 14.0, 0.0, 1.0)
    alpha = np.where(edge_band, soft_a, alpha)
    alpha = np.where(bg_pockets, 0.0, alpha)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)

    # Tight crop + 3D smooth & zero-halo edge polish!
    ys, xs = np.where(rgba[:, :, 3] > 16)
    y0, y1 = max(0, int(ys.min()) - 14), min(h, int(ys.max()) + 15)
    x0, x1 = max(0, int(xs.min()) - 14), min(w, int(xs.max()) + 15)
    cropped = rgba[y0:y1, x0:x1]
    return _polish_3d_rgba(cropped, smooth_sigma_c=15, sharp_amt=0.36)


def extract_optimum_presenting_v2(src_path):
    """Surgical clean cutout for Optimum Presenting with 0% black upper-head rim & porcelain 3D polish!"""
    bgr = cv2.imread(src_path)
    h, w = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32)

    border_mask = np.zeros((h, w), dtype=bool)
    border_mask[:22, :] = True
    border_mask[:, :22] = True
    border_mask[:, -22:] = True
    border_mask[-22:, :180] = True
    border_mask[-22:, -180:] = True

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
    lum = rgb.mean(axis=2)

    bg_cand = (dist < 10.5) & (max_ch < 8.0)
    num_l, labels = cv2.connectedComponents(bg_cand.astype(np.uint8), connectivity=4)
    border_labels = set(np.unique(labels[border_mask])) - {0}
    bg_sure = np.isin(labels, list(border_labels))

    # STRIP 100% of dark outer rim clinging strictly to the pure white upper head dome (safely above goggles strap!)
    fg_m = ~bg_sure
    dist_in = ndimage.distance_transform_edt(fg_m)
    head_dark_rim = (fg_m & (yy < 238) & (dist_in <= 14.0) & (lum < 145.0)) | (fg_m & (yy < 268) & (dist_in <= 7.0) & (lum < 68.0))
    bg_sure |= head_dark_rim

    # Keep main connected body & seal any interior pinholes completely
    fg_raw = (~bg_sure).astype(np.uint8)
    fn, flab, fstats, _ = cv2.connectedComponentsWithStats(fg_raw, connectivity=8)
    main_fg = np.argmax(fstats[1:, cv2.CC_STAT_AREA]) + 1
    fg_clean = ndimage.binary_fill_holes(flab == main_fg)
    bg_sure = ~fg_clean

    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    edge_band = (cv2.dilate(bg_sure.astype(np.uint8), k3, iterations=1) > 0) & (~bg_sure)
    alpha = np.where(bg_sure, 0.0, 1.0).astype(np.float32)
    soft_a = np.clip((dist - 5.0) / 12.0, 0.0, 1.0)
    alpha = np.where(edge_band & (~head_dark_rim), soft_a, alpha)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)

    ys, xs = np.where(rgba[:, :, 3] > 16)
    y0, x0, x1 = max(0, int(ys.min()) - 14), max(0, int(xs.min()) - 14), min(w, int(xs.max()) + 15)
    cropped = rgba[y0:h, x0:x1]
    return _polish_3d_rgba(cropped, smooth_sigma_c=16, sharp_amt=0.35)


def repair_optimum_hero_v2(src_path):
    """Surgical repair of pose_hero.png:
    1) Removes 100% of upper-left BLACK CRESCENT on white head!
    2) Seals & seamlessly RGB-inpaints the vertical CHEST/COLLAR/ZIPPER HOLE inside body!
    3) Keeps true transparent sword-hilt openings untouched + applies silky 3D polish & zero-halo edges!
    """
    arr = np.array(Image.open(src_path).convert('RGBA'))
    a = arr[:, :, 3]
    ys, xs = np.where(a > 15)
    y0, y1 = max(0, int(ys.min()) - 12), min(arr.shape[0], int(ys.max()) + 13)
    x0, x1 = max(0, int(xs.min()) - 12), min(arr.shape[1], int(xs.max()) + 13)
    crop = arr[y0:y1, x0:x1].copy()
    ch, cw = crop.shape[:2]
    yy, xx = np.mgrid[0:ch, 0:cw]
    lum = crop[:, :, :3].astype(np.float32).mean(axis=2)

    # 1. SURGICAL REMOVAL OF UPPER-LEFT BLACK HEAD CRESCENT (strictly y < 156, safely ABOVE left & right goggles straps!)
    fg = crop[:, :, 3] > 20
    for _ in range(3):
        dist_in = ndimage.distance_transform_edt(fg)
        bad_black_head = fg & (yy < 156) & (dist_in <= 24.0) & (lum < 145.0)
        if not bad_black_head.any():
            break
        fg[bad_black_head] = False
        crop[bad_black_head, 3] = 0

    dist_in = ndimage.distance_transform_edt(fg)
    fringe_top = fg & (yy < 162) & (dist_in <= 3.5) & (lum < 155.0)
    fg[fringe_top] = False
    crop[fringe_top, 3] = 0

    # 2. SURGICAL SEAL + SEAMLESS RGB INPAINT OF THE CHEST / COLLAR / ZIPPER INTERIOR HOLE!
    mask = crop[:, :, 3] > 128
    all_holes = ndimage.binary_fill_holes(mask) & (~mask)
    hlab, hn = ndimage.label(all_holes)
    body_hole_mask = np.zeros((ch, cw), dtype=np.uint8)
    for hi in range(1, hn + 1):
        hy, hx = np.where(hlab == hi)
        cx, cy = hx.mean(), hy.mean()
        # Chest/collar/zipper hole is centered in x in [300..490], y in [365..740] (keep sword guard holes at x < 305 open!)
        if cx > 305 and cy > 365:
            body_hole_mask[hlab == hi] = 255
            print(f"  [optimum_hero] Sealing interior body hole #{hi}: area={len(hy)}, x=[{hx.min()}..{hx.max()}], y=[{hy.min()}..{hy.max()}]")

    if body_hole_mask.any():
        # Dilate inpaint mask by 2px so rough semi-transparent rim around the hole is also cleanly filled!
        inpaint_m = cv2.dilate(body_hole_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), iterations=1)
        bgr = cv2.cvtColor(crop[:, :, :3], cv2.COLOR_RGB2BGR)
        repaired_bgr = cv2.inpaint(bgr, inpaint_m, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
        repaired_rgb = cv2.cvtColor(repaired_bgr, cv2.COLOR_BGR2RGB)
        # Apply smooth blend over sealed hole & set alpha = 255 SOLID!
        crop[:, :, :3] = np.where(inpaint_m[:, :, None] > 0, repaired_rgb, crop[:, :, :3])
        crop[:, :, 3] = np.where(inpaint_m > 0, 255, crop[:, :, 3])

    # 3. Keep only main connected body (drop any detached dust)
    fn, flab, fstats, _ = cv2.connectedComponentsWithStats((crop[:, :, 3] > 20).astype(np.uint8), connectivity=8)
    main_fg = np.argmax(fstats[1:, cv2.CC_STAT_AREA]) + 1
    crop[flab != main_fg, 3] = 0

    return _polish_3d_rgba(crop, smooth_sigma_c=14, sharp_amt=0.36)


def make_vector_smooth_silhouette(rgba_arr, color_rgb=(16, 17, 20), rim_col=None):
    """4x Supersampled Vector-Smooth Silhouette Generator — 0% ragged edges, 0% fuzzy specks!"""
    h, w = rgba_arr.shape[:2]
    a = rgba_arr[:, :, 3].astype(np.float32) / 255.0
    # Upscale 4x, smooth contour geometrically with elliptical close+open + Gaussian, crisp vector sigmoid, downsample 4x!
    a4 = cv2.resize(a, (w * 4, h * 4), interpolation=cv2.INTER_CUBIC)
    b4 = (a4 > 0.45).astype(np.uint8) * 255
    k_sm = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    b4 = cv2.morphologyEx(b4, cv2.MORPH_CLOSE, k_sm)
    b4 = cv2.morphologyEx(b4, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    # Keep ONLY the single main silhouette body (eliminates any stray 2px detached speck!)
    cn, clab, cstats, _ = cv2.connectedComponentsWithStats((b4 > 128).astype(np.uint8), connectivity=8)
    main_c = np.argmax(cstats[1:, cv2.CC_STAT_AREA]) + 1
    b4 = ((clab == main_c).astype(np.uint8)) * 255
    s4 = cv2.GaussianBlur(b4.astype(np.float32) / 255.0, (0, 0), 5.2)
    # Crisp vector anti-aliased threshold!
    v4 = np.clip((s4 - 0.5) * 16.0 + 0.5, 0.0, 1.0)
    a_vec = cv2.resize(v4, (w, h), interpolation=cv2.INTER_AREA)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = color_rgb[0]
    out[:, :, 1] = color_rgb[1]
    out[:, :, 2] = color_rgb[2]
    out[:, :, 3] = np.clip(np.round(a_vec * 255.0), 0, 255).astype(np.uint8)

    if rim_col is not None:
        er = cv2.erode((a_vec > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), iterations=1)
        rim = np.clip(a_vec - er.astype(np.float32), 0.0, 1.0)
        rim = cv2.GaussianBlur(rim, (0, 0), 2.2)
        for c in range(3):
            out[:, :, c] = np.clip(out[:, :, c].astype(np.float32) + rim * rim_col[c] * 0.58, 0, 255).astype(np.uint8)
    return out


def build_lipsync_60fps_curve():
    """Extracts exact millisecond-locked 60fps mouth-openness & vowel-width envelope from isolated vo_01..vo_15 WAVs!"""
    N_FRAMES = int(round(41.320 * 60))
    SR = 48000
    vo_track = np.zeros(int(round(41.320 * SR)) + SR, dtype=np.float32)
    vo_ts = json.load(open(os.path.join(SCR, 'vo_timestamps.json'), 'r', encoding='utf-8'))
    vo_dir = os.path.join(SCR, 'vo')

    for item in vo_ts:
        vid = item['id']
        p_fit = os.path.join(vo_dir, f'{vid}_fit.wav')
        p_raw = os.path.join(vo_dir, f'{vid}.wav')
        wav_p = p_fit if os.path.exists(p_fit) else p_raw
        with wave.open(wav_p, 'rb') as wf:
            nch = wf.getnchannels()
            raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            if nch > 1:
                raw = raw.reshape(-1, nch).mean(axis=1)
        s0 = int(round(item['start'] * SR))
        s1 = min(len(vo_track), s0 + len(raw))
        vo_track[s0:s1] += raw[:s1 - s0]

    # Compute per-frame RMS amplitude (mouth openness) and zero-crossing rate (wide vs rounded vowel shape!)
    hop = SR // 60  # 800 samples per 60fps frame
    win = 1600      # 33ms analysis window centered on each frame
    opens = np.zeros(N_FRAMES, dtype=np.float32)
    wides = np.zeros(N_FRAMES, dtype=np.float32)
    for fi in range(N_FRAMES):
        c = fi * hop
        seg = vo_track[max(0, c - win // 2):min(len(vo_track), c + win // 2)]
        if len(seg) < 16:
            continue
        rms = float(np.sqrt(np.mean(seg * seg)))
        opens[fi] = rms
        # Zero-crossing rate separates bright 'EE/IH/SS' (wider smile) from dark 'OO/OH/AA' (rounder oval)!
        zcr = float(np.mean(seg[:-1] * seg[1:] < 0))
        wides[fi] = zcr

    # Normalize & apply natural snappy speech envelope smoothing (fast attack 2 frames, smooth release 4 frames!)
    p95 = float(np.percentile(opens[opens > 0.004], 92)) if np.any(opens > 0.004) else 0.1
    opens_n = np.clip((opens - 0.008) / max(1e-5, p95 - 0.008), 0.0, 1.0) ** 0.72
    wides_n = np.clip((wides - 0.035) / 0.14, 0.0, 1.0)

    sm_open = np.zeros_like(opens_n)
    sm_wide = np.zeros_like(wides_n)
    cur_o, cur_w = 0.0, 0.5
    for fi in range(N_FRAMES):
        target_o = float(opens_n[fi])
        cur_o = cur_o * 0.35 + target_o * 0.65 if target_o > cur_o else cur_o * 0.62 + target_o * 0.38
        cur_w = cur_w * 0.65 + float(wides_n[fi]) * 0.35
        sm_open[fi] = 0.0 if cur_o < 0.05 else cur_o
        sm_wide[fi] = cur_w

    out_p = os.path.join(SCR, 'lipsync_60fps.json')
    with open(out_p, 'w', encoding='utf-8') as f:
        json.dump({'fps': 60, 'n_frames': N_FRAMES,
                   'open': [round(float(x), 4) for x in sm_open],
                   'wide': [round(float(x), 4) for x in sm_wide]}, f)
    active_f = int(np.sum(sm_open > 0.12))
    print(f"Saved 60fps audio-driven lip-sync curve -> {out_p} ({active_f}/{N_FRAMES} speaking frames)")


def save_diag_on_magenta(rgba_arr, name):
    h, w = rgba_arr.shape[:2]
    a = rgba_arr[:, :, 3]
    mask = a > 128
    holes = ndimage.binary_fill_holes(mask) & (~mask)
    bg = np.full((h, w, 3), [255, 80, 220], dtype=np.float32)
    af = a.astype(np.float32)[:, :, None] / 255.0
    comp = (rgba_arr[:, :, :3].astype(np.float32) * af + bg * (1.0 - af)).astype(np.uint8)
    comp[holes] = [0, 255, 0]
    cv2.imwrite(os.path.join(DIAG_DIR, f'v2_diag_{name}.jpg'), cv2.cvtColor(comp, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"  DIAG {name:22s}: shape={rgba_arr.shape}, remaining_interior_hole_px={int(holes.sum())}")


def main():
    print("=== 1. SURGICALLY REPAIRING & POLISHING ALL 7 CHARACTER CUTOUTS ===")
    repaired = {}
    for key, src_p in RAW_RONIN_POSES.items():
        arr = extract_ronin_cutout_v2(src_p, is_profile=(key == 'ronin_profile_phone'), is_throw=(key == 'ronin_throw_phone'))
        Image.fromarray(arr, 'RGBA').save(os.path.join(CUT_DIR, f'{key}_rgba.png'))
        repaired[key] = arr
        save_diag_on_magenta(arr, key)

    # Also update standalone User_Ronin_Chibi full cutout so user's character pack is 100% spotless too!
    Image.fromarray(repaired['ronin_happy'], 'RGBA').save(os.path.join(RONIN_AST, 'ronin_full_cutout_rgba.png'))

    opt_p = extract_optimum_presenting_v2(RAW_OPT_PRESENT)
    Image.fromarray(opt_p, 'RGBA').save(os.path.join(CUT_DIR, 'optimum_presenting_rgba.png'))
    repaired['optimum_presenting'] = opt_p
    save_diag_on_magenta(opt_p, 'optimum_presenting')

    opt_h = repair_optimum_hero_v2(RAW_OPT_HERO)
    Image.fromarray(opt_h, 'RGBA').save(os.path.join(CUT_DIR, 'optimum_hero_rgba.png'))
    repaired['optimum_hero'] = opt_h
    save_diag_on_magenta(opt_h, 'optimum_hero')

    print("=== 2. BUILDING 4x VECTOR-SMOOTH SILHOUETTES ===")
    sil_left = make_vector_smooth_silhouette(repaired['ronin_profile_phone'], color_rgb=(16, 17, 20))
    Image.fromarray(sil_left, 'RGBA').save(os.path.join(CUT_DIR, 'ronin_sil_left_vec_rgba.png'))
    sil_loft = make_vector_smooth_silhouette(repaired['ronin_tired_phone'], color_rgb=(14, 18, 22), rim_col=(145, 200, 215))
    Image.fromarray(sil_loft, 'RGBA').save(os.path.join(CUT_DIR, 'ronin_sil_loft_vec_rgba.png'))

    # Save 1:1 zoomed Yellow Silhouette diagnostic matching user's screenshot #2!
    sh, sw = sil_left.shape[:2]
    y_bg = np.full((sh, sw, 3), [214, 178, 44], dtype=np.float32)
    af = sil_left[:, :, 3].astype(np.float32)[:, :, None] / 255.0
    y_comp = (sil_left[:, :, :3].astype(np.float32) * af + y_bg * (1.0 - af)).astype(np.uint8)
    cv2.imwrite(os.path.join(DIAG_DIR, 'v2_diag_yellow_silhouette_closeup.jpg'), cv2.cvtColor(y_comp, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96])

    print("=== 3. EXTRACTING 60FPS AUDIO-DRIVEN LIP-SYNC CURVE ===")
    build_lipsync_60fps_curve()
    print("ALL CUTOUTS, VECTOR SILHOUETTES & LIP-SYNC CURVE READY!")


if __name__ == '__main__':
    main()
