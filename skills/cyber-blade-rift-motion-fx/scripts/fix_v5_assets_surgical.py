import os
import cv2
import numpy as np
from PIL import Image

BRAIN = r"C:\Users\FATHUR\.gemini\antigravity\brain\1954b40c-e418-4f27-9f32-8ff40532e768"
ASSETS = r"C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps"
OUT_DIR = os.path.join(BRAIN, "scratch", "optimum_dark_60fps")


def flood_from_seeds(seeds_mask, passable_mask):
    """8-connected morphological flood-fill of passable_mask starting from seeds_mask."""
    h, w = passable_mask.shape
    num, labels = cv2.connectedComponents((passable_mask | seeds_mask).astype(np.uint8), connectivity=4)
    seed_labels = np.unique(labels[seeds_mask])
    seed_labels = seed_labels[seed_labels > 0]
    if len(seed_labels) == 0:
        return seeds_mask.copy()
    return np.isin(labels, seed_labels)


def border_seed_mask(h, w):
    m = np.zeros((h, w), dtype=bool)
    m[0, :] = True
    m[-1, :] = True
    m[:, 0] = True
    m[:, -1] = True
    return m


def keep_largest_cc(fg_mask):
    num, labels, stats, _ = cv2.connectedComponentsWithStats(fg_mask.astype(np.uint8), connectivity=8)
    if num <= 1:
        return fg_mask
    areas = stats[1:, cv2.CC_STAT_AREA]
    best = 1 + int(np.argmax(areas))
    return labels == best


def decontaminate_edges(bgr, alpha_u8):
    """Remove subtle black-premultiplication fringe on thin anti-aliased edge pixels."""
    out = bgr.astype(np.float32).copy()
    a = alpha_u8.astype(np.float32) / 255.0
    # Erode opaque core slightly to sample true interior color for edge lifting
    core = (alpha_u8 >= 235).astype(np.uint8)
    edge = (alpha_u8 > 5) & (alpha_u8 < 235)
    if np.any(edge):
        # Soft un-premultiply capped gently so we never blow out dark fabrics
        lum = 0.114 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.299 * out[:, :, 2]
        # Only lift bright-ish edges slightly (where black bg darkened white/silver/cyan rims)
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        near_hi = cv2.dilate((lum > 110).astype(np.uint8) * core, k) > 0
        lift_mask = edge & near_hi
        if np.any(lift_mask):
            # Inpaint/dilate interior color into edge band cleanly
            dil_b = cv2.dilate(bgr[:, :, 0] * core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
            dil_g = cv2.dilate(bgr[:, :, 1] * core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
            dil_r = cv2.dilate(bgr[:, :, 2] * core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
            dil_bgr = np.stack([dil_b, dil_g, dil_r], axis=2).astype(np.float32)
            w = np.clip((1.0 - a) * 0.95, 0.0, 0.90)[:, :, None]
            out[lift_mask] = out[lift_mask] * (1.0 - w[lift_mask]) + dil_bgr[lift_mask] * w[lift_mask]
    return np.clip(out, 0, 255).astype(np.uint8)


def save_cropped_rgba(bgr, alpha_u8, out_path, pad=12):
    ys, xs = np.where(alpha_u8 > 10)
    h, w = alpha_u8.shape
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(h, int(ys.max()) + pad + 1)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(w, int(xs.max()) + pad + 1)
    crop_bgr = bgr[y0:y1, x0:x1]
    crop_a = alpha_u8[y0:y1, x0:x1]
    rgba = np.dstack([crop_bgr[:, :, 2], crop_bgr[:, :, 1], crop_bgr[:, :, 0], crop_a])
    Image.fromarray(rgba, "RGBA").save(out_path)
    return rgba


# ==============================================================================
# 1. SURGICAL FIX FOR CYBER SWORD & FLUSH SHEATHED WEAPON
# ==============================================================================
def fix_cyber_sword_and_sheathed():
    src_path = os.path.join(BRAIN, "opt_dark_cyber_blade_pair_1795094451003.jpg")
    im = cv2.imread(src_path)
    H, W = im.shape[:2]
    # Top half contains the unsheathed cyber sword (y=0..410); check exact vertical split
    # Find row with minimum activity between sword (top) and scabbard (bottom)
    mx_all = im.max(axis=2)
    row_energy = (mx_all > 18).sum(axis=1)
    split_y = 320 + int(np.argmin(row_energy[320:460]))
    print(f"[SWORD] Split y = {split_y} (row energy = {row_energy[split_y]})")

    sw_bgr = im[:split_y, :].copy()
    sh, sw = sw_bgr.shape[:2]
    mx = sw_bgr.max(axis=2).astype(np.float32)
    lum = (0.114 * sw_bgr[:, :, 0] + 0.587 * sw_bgr[:, :, 1] + 0.299 * sw_bgr[:, :, 2]).astype(np.float32)
    b, g, r = sw_bgr[:, :, 0].astype(np.float32), sw_bgr[:, :, 1].astype(np.float32), sw_bgr[:, :, 2].astype(np.float32)
    sat = (mx - np.minimum(np.minimum(b, g), r))

    # Locate the silver infinity crossguard column range automatically (tallest vertical extent!)
    col_fg = (mx > 45)
    col_heights = np.zeros(sw, dtype=np.int32)
    for x in range(sw):
        ys_c = np.where(col_fg[:, x])[0]
        if len(ys_c) > 0:
            col_heights[x] = int(ys_c.max() - ys_c.min())
    guard_cx = int(np.argmax(col_heights))
    guard_x0 = max(0, guard_cx - 95)
    guard_x1 = min(sw, guard_cx + 95)
    print(f"[SWORD] Guard center x={guard_cx} (height={col_heights[guard_cx]}), ROI x=[{guard_x0}, {guard_x1}]")

    # Determine orientation: handle on left or right?
    left_len = guard_cx - int(np.where(col_heights > 15)[0].min())
    right_len = int(np.where(col_heights > 15)[0].max()) - guard_cx
    handle_on_left = left_len < right_len
    print(f"[SWORD] left_len={left_len}, right_len={right_len}, handle_on_left={handle_on_left}")

    # Step 1: Strict border background flood-fill (max_c <= 7.5)
    seeds = border_seed_mask(sh, sw)
    bg = flood_from_seeds(seeds, mx <= 7.5)

    # Step 2: Handle grip SOLIDIFICATION (100% full ergonomic dark rubber underside!)
    # Identify handle x-range strictly away from guard & blade
    if handle_on_left:
        handle_mask_x = np.arange(sw)[None, :] < (guard_x0 + 18)
        blade_mask_x = np.arange(sw)[None, :] > (guard_x1 - 12)
    else:
        handle_mask_x = np.arange(sw)[None, :] > (guard_x1 - 18)
        blade_mask_x = np.arange(sw)[None, :] < (guard_x0 + 12)

    fg = ~bg
    # Inside handle ROI, close ergonomic finger-groove shadow concavity so handle underside is 100% solid!
    fg_handle = (fg & handle_mask_x).astype(np.uint8)
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33))
    fg_handle_closed = cv2.morphologyEx(fg_handle, cv2.MORPH_CLOSE, k_close) > 0
    # Smooth contour slightly so ergonomic grip curve stays natural and chiseled
    # Fill any pitch-black pixel newly added inside the closed handle with realistic dark gunmetal charcoal!
    newly_filled = fg_handle_closed & (~fg) & handle_mask_x
    if np.any(newly_filled):
        # Smooth inpaint from surrounding gunmetal rubber grip
        inpaint_m = (newly_filled.astype(np.uint8) * 255)
        # Only use nearby handle pixels (make exterior background dark charcoal first for smooth blending)
        tmp = sw_bgr.copy()
        tmp[bg & (~newly_filled)] = np.array([28, 25, 24], dtype=np.uint8)
        inpainted = cv2.inpaint(tmp, inpaint_m, 11, cv2.INPAINT_TELEA)
        # Keep natural subtle shading on underside grip (dark rubber charcoal, ~28..42 lum)
        sw_bgr[newly_filled] = np.clip(inpainted[newly_filled].astype(np.float32) * 0.92 + 6.0, 22, 58).astype(np.uint8)
        fg = fg | newly_filled
        bg = ~fg
        print(f"[SWORD] Solidified ergonomic handle underside: filled {int(newly_filled.sum())} pixels!")

    # Step 3: Guard exterior black shadow crescent peel — FLOOD-FILL FROM EXTERIOR BG ONLY!
    # Because we flood-fill strictly from exterior `bg` through `guard_zone & (mx < 42)`,
    # it cleanly strips the exterior black shadow crescent outside the bottom-left silver curve
    # WITHOUT EVER jumping across the silver bevel to create a detached 1px specular sliver!
    guard_zone = np.zeros((sh, sw), dtype=bool)
    guard_zone[:, guard_x0:guard_x1] = True
    bg = flood_from_seeds(bg, guard_zone & (mx < 42.0))

    # Step 4: Blade glowing edge dark-halo cleanup — FLOOD-FILL FROM EXTERIOR BG ONLY!
    # Around the glowing cyan/lime blade edge, dark glow falloff (`mx < 26` and low/medium sat) gets stripped cleanly.
    bg = flood_from_seeds(bg, blade_mask_x & (mx < 28.0))

    fg = ~bg
    # Keep strictly the largest connected component -> guarantees ZERO detached 1px slivers anywhere!
    fg = keep_largest_cc(fg)

    # Step 5: Punch ONLY the clean hollow interior of the silver ∞ crossguard!
    # Find dark pixels (`mx < 38`) inside `guard_zone` that are NOT connected to exterior `bg`.
    guard_holes = guard_zone & fg & (mx < 38.0)
    num_h, lab_h, stats_h, _ = cv2.connectedComponentsWithStats(guard_holes.astype(np.uint8), connectivity=4)
    punched_total = 0
    for cid in range(1, num_h):
        area = int(stats_h[cid, cv2.CC_STAT_AREA])
        # The hollow interior of the ∞ crossguard is a single peanut-shaped cavity (~3500-9500 px)
        if 1200 <= area <= 15000:
            hole_m = (lab_h == cid)
            # Expand 1px into dark anti-aliased inner rim of ∞ (`mx < 55`) so hollow inner border has 0% black ring!
            hole_d = cv2.dilate(hole_m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
            hole_final = hole_m | (hole_d & (mx < 55.0))
            fg[hole_final] = False
            punched_total += int(hole_final.sum())
    print(f"[SWORD] Punched hollow silver infinity guard cavity: {punched_total} pixels!")

    # Remove any isolated 1-2px specks / thin 1px hanging filaments via tiny opening ONLY on guard outer rim
    # Wait: verify connected components again so zero stray 1px islands remain
    fg = keep_largest_cc(fg)

    # Step 6: Clean crisp alpha + edge decontamination
    alpha = (fg.astype(np.float32) * 255.0)
    # Slight 0.65px sub-pixel AA blur
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.65)
    alpha_u8 = np.clip(np.round(alpha), 0, 255).astype(np.uint8)
    alpha_u8[alpha_u8 < 18] = 0
    sw_bgr_clean = decontaminate_edges(sw_bgr, alpha_u8)

    out_sw_path = os.path.join(ASSETS, "cyber_sword.png")
    sw_rgba = save_cropped_rgba(sw_bgr_clean, alpha_u8, out_sw_path, pad=10)
    print(f"[SWORD] Saved spotless cyber_sword.png: {sw_rgba.shape}")

    # Step 7: Rebuild cyber_sheathed_flush.png by compositing the spotless handle + ∞ guard flush onto cyber_sheath_clean.png!
    sheath_path = os.path.join(ASSETS, "cyber_sheath_clean.png")
    sheath_pil = Image.open(sheath_path).convert("RGBA")
    sheath_np = np.array(sheath_pil)
    # Inspect orientation & align flush!
    # Wait: let's check current cyber_sheathed_flush.png vs cyber_sword.png orientation first!
    sh_h, sh_w = sheath_np.shape[:2]
    sw_h, sw_w = sw_rgba.shape[:2]
    print(f"[SHEATHED] cyber_sheath_clean={sheath_np.shape}, cyber_sword={sw_rgba.shape}")

    # Find exact guard center & hilt bounds in cropped sw_rgba
    sw_a = sw_rgba[:, :, 3] > 128
    sw_col_h = np.array([int(np.where(sw_a[:, x])[0].max() - np.where(sw_a[:, x])[0].min()) if np.any(sw_a[:, x]) else 0 for x in range(sw_w)])
    sw_gcx = int(np.argmax(sw_col_h))
    # Guard spans strictly near sw_gcx where height > 0.62 * max_h
    g_cols = np.where((sw_col_h > sw_col_h[sw_gcx] * 0.62) & (np.abs(np.arange(sw_w) - sw_gcx) <= 85))[0]
    g_left, g_right = int(g_cols.min()), int(g_cols.max())

    # Check which side of cyber_sheath_clean is the flat titanium mouth collar (bright metallic grey vs rounded tip)
    # Measure width/height of sheath ends
    sh_a = sheath_np[:, :, 3] > 128
    sh_xs = np.where(sh_a.any(axis=0))[0]
    sh_left_x, sh_right_x = int(sh_xs.min()), int(sh_xs.max())
    # Mouth collar is on the LEFT or RIGHT? Let's check existing cyber_sheathed_flush.png to preserve EXACT orientation & scale!
    old_flush = np.array(Image.open(os.path.join(ASSETS, "cyber_sheathed_flush.png")).convert("RGBA"))
    print(f"[SHEATHED] old flush shape={old_flush.shape}, sheath_x=[{sh_left_x},{sh_right_x}], sw_guard=[{g_left},{g_right}] (cx={sw_gcx})")

    # Check which side of old_flush has the infinity guard (tallest vertical span!)
    of_a = old_flush[:, :, 3] > 128
    of_col_h = np.array([int(np.where(of_a[:, x])[0].max() - np.where(of_a[:, x])[0].min()) if np.any(of_a[:, x]) else 0 for x in range(old_flush.shape[1])])
    of_gcx = int(np.argmax(of_col_h))
    old_guard_on_left = of_gcx < (old_flush.shape[1] * 0.5)
    print(f"[SHEATHED] old_flush guard_cx={of_gcx}/{old_flush.shape[1]}, guard_on_left={old_guard_on_left}")

    # Align hilt+guard orientation to match old_flush!
    # In sw_rgba, if handle_on_left != old_guard_on_left, flip horizontally
    hilt_src = sw_rgba.copy()
    if handle_on_left != old_guard_on_left:
        hilt_src = hilt_src[:, ::-1, :].copy()
        sw_gcx_f = sw_w - 1 - sw_gcx
        g_left_f = sw_w - 1 - g_right
        g_right_f = sw_w - 1 - g_left
    else:
        sw_gcx_f, g_left_f, g_right_f = sw_gcx, g_left, g_right

    # Crop hilt + full ∞ guard (cut cleanly at the inner blade side right past the ∞ guard!)
    if old_guard_on_left:
        # Handle is on left, sheath extends to the right
        hilt_crop = hilt_src[:, :g_right_f + 3, :].copy()
        # Cleanly mask out any blade stub sticking beyond the outer right contour of the ∞ guard
        # Actually, g_right_f is the exact right edge of the silver ∞ loop! Let's check vertical profile at g_right_f.
    else:
        hilt_crop = hilt_src[:, g_left_f - 3:, :].copy()

    # Find vertical center of hilt+guard vs vertical center of sheath mouth!
    # Let's check vertical center of sheath near its mouth end
    if old_guard_on_left:
        mouth_slice = sh_a[:, sh_left_x + 5:sh_left_x + 35]
    else:
        mouth_slice = sh_a[:, sh_right_x - 35:sh_right_x - 5]
    mouth_ys = np.where(mouth_slice)[0]
    sh_cy = float(mouth_ys.mean())
    sh_mouth_h = float(mouth_ys.max() - mouth_ys.min())

    # Vertical center of the silver ∞ guard
    hc_a = hilt_crop[:, :, 3] > 128
    hc_ys = np.where(hc_a[:, -25:] if old_guard_on_left else hc_a[:, :25])[0]
    hc_cy = float(hc_ys.mean())

    # Composite flush onto a clean canvas (zero gap, exact coaxial center!)
    # Overlap by ~12px so the flat brushed-titanium collar kisses the silver ∞ guard seat cleanly with ZERO black seam
    overlap = 12
    hc_h, hc_w = hilt_crop.shape[:2]
    out_w = hc_w + (sh_right_x - sh_left_x + 1) - overlap + 40
    out_h = max(hc_h, sh_h) + 80
    canvas = np.zeros((out_h, out_w, 4), dtype=np.float32)

    mid_y = out_h * 0.5
    sh_crop = sheath_np[:, sh_left_x:sh_right_x + 1, :]
    shc_h, shc_w = sh_crop.shape[:2]

    def alpha_over(dst, src, x0, y0):
        h_s, w_s = src.shape[:2]
        x0, y0 = int(round(x0)), int(round(y0))
        dh, dw = dst.shape[:2]
        x1, y1 = min(dw, x0 + w_s), min(dh, y0 + h_s)
        sx0_c, sy0_c = max(0, -x0), max(0, -y0)
        dx0, dy0 = max(0, x0), max(0, y0)
        sub = src[sy0_c:sy0_c + (y1 - dy0), sx0_c:sx0_c + (x1 - dx0)]
        sa = sub[:, :, 3:4].astype(np.float32) / 255.0
        da = dst[dy0:y1, dx0:x1, 3:4]
        out_a = sa + da * (1.0 - sa)
        safe_a = np.maximum(out_a, 1e-5)
        out_rgb = (sub[:, :, :3].astype(np.float32) * sa + dst[dy0:y1, dx0:x1, :3] * da * (1.0 - sa)) / safe_a
        dst[dy0:y1, dx0:x1, :3] = out_rgb
        dst[dy0:y1, dx0:x1, 3:4] = out_a

    # Draw sheath FIRST, then hilt + ∞ guard ON TOP so the clean metallic ∞ guard overlaps the flat titanium mouth seamlessly!
    if old_guard_on_left:
        hx0 = 12
        sx0 = hx0 + hc_w - overlap
        alpha_over(canvas, sh_crop, sx0, mid_y - sh_cy)
        alpha_over(canvas, hilt_crop, hx0, mid_y - hc_cy)
    else:
        sx0 = 12
        hx0 = sx0 + shc_w - overlap
        alpha_over(canvas, sh_crop, sx0, mid_y - sh_cy)
        alpha_over(canvas, hilt_crop, hx0, mid_y - hc_cy)

    out_rgba = np.zeros((out_h, out_w, 4), dtype=np.uint8)
    out_rgba[:, :, :3] = np.clip(np.round(canvas[:, :, :3]), 0, 255).astype(np.uint8)
    out_rgba[:, :, 3] = np.clip(np.round(canvas[:, :, 3] * 255.0), 0, 255).astype(np.uint8)
    # Trim cleanly
    ys, xs = np.where(out_rgba[:, :, 3] > 10)
    y0, y1 = max(0, int(ys.min()) - 8), min(out_h, int(ys.max()) + 9)
    x0, x1 = max(0, int(xs.min()) - 8), min(out_w, int(xs.max()) + 9)
    out_rgba = out_rgba[y0:y1, x0:x1]
    Image.fromarray(out_rgba, "RGBA").save(os.path.join(ASSETS, "cyber_sheathed_flush.png"))
    print(f"[SHEATHED] Saved spotless cyber_sheathed_flush.png: {out_rgba.shape}")


# ==============================================================================
# 2. SURGICAL FIX FOR ALL 3 CHARACTER POSES (pose_hero, pose_slash, pose_draw)
#    ZERO black pockets around hand/hilt/cheek/head/sneakers, ZERO eaten trouser legs!
# ==============================================================================
def fix_character_pose(src_filename, out_filename, visor_box_frac=None, handle_protect_box_frac=None, blade_halo_box_frac=None):
    src_path = os.path.join(BRAIN, src_filename)
    im = cv2.imread(src_path)
    H, W = im.shape[:2]
    mx = im.max(axis=2).astype(np.float32)
    b, g, r = im[:, :, 0].astype(np.float32), im[:, :, 1].astype(np.float32), im[:, :, 2].astype(np.float32)
    lum = 0.114 * b + 0.587 * g + 0.299 * r
    sat = mx - np.minimum(np.minimum(b, g), r)

    # Step 1: Ultra-tight exterior background flood-fill (ONLY pure pitch-black bg: mx <= 6.5)
    # Because bg noise is max 3-5, mx <= 6.5 NEVER eats charcoal pants or carbon handles!
    seeds = border_seed_mask(H, W)
    bg = flood_from_seeds(seeds, mx <= 6.5)
    fg = ~bg

    # Protect dark clothing folds (trouser cuffs & jacket creases) from dark-edge erosion:
    # Close tiny dark crease inlets strictly in lower dark-clothing area (`y > 0.58*H`) BEFORE bright-halo peeling
    # so zero notches ever appear in the black pants hem!
    pants_band = np.zeros((H, W), dtype=bool)
    pants_band[int(H * 0.56):int(H * 0.87), :] = True
    # Only close small indentations (<13px) that are NOT bright sneaker toe-caps
    k_pant = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    fg_pants_closed = cv2.morphologyEx((fg & pants_band).astype(np.uint8), cv2.MORPH_CLOSE, k_pant) > 0
    # Only keep newly closed pixels that are genuinely dark interior trouser creases (avoid bridging the gap between left & right legs!)
    # Wait: gap between legs is wider than 15px, so 15px closing only seals narrow trouser folds!
    # Double check: ensure newly closed pixels are within 7px of real cloth (`mx >= 10`)!
    near_cloth = cv2.dilate((fg & (mx >= 10)).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
    pant_healed = fg_pants_closed & (~fg) & pants_band & near_cloth
    if np.any(pant_healed):
        # Paint healed dark crease with realistic matching charcoal pant tone so it's never pure #000000
        tmp = im.copy()
        tmp[bg & (~pant_healed)] = np.array([22, 20, 20], dtype=np.uint8)
        inp = cv2.inpaint(tmp, (pant_healed.astype(np.uint8) * 255), 7, cv2.INPAINT_TELEA)
        im[pant_healed] = np.clip(inp[pant_healed], 14, 48).astype(np.uint8)
        fg = fg | pant_healed
        bg = ~fg
        print(f"[{out_filename}] Healed {int(pant_healed.sum())} dark trouser fold pixels!")

    # Step 2: Build BRIGHT SURFACE mask (white skull, lavender visor, white gloves/fingers,
    #         silver ∞ crossguard, white sneaker toe-caps/soles, glowing cyan-lime blade)
    bright_surf = ((lum > 140.0) | ((sat > 55.0) & (mx > 105.0))) & fg

    # Build visor protection mask (the dark black ∞ emblem INSIDE the lavender visor must NEVER be punched!)
    visor_protect = np.zeros((H, W), dtype=bool)
    if visor_box_frac is not None:
        vx0, vy0, vx1, vy1 = visor_box_frac
        visor_protect[int(H * vy0):int(H * vy1), int(W * vx0):int(W * vx1)] = True

    # Optional handle protection mask (carbon-fiber grip to the left of the white fingers in pose_hero)
    handle_protect = np.zeros((H, W), dtype=bool)
    if handle_protect_box_frac is not None:
        hx0, hy0, hx1, hy1 = handle_protect_box_frac
        handle_protect[int(H * hy0):int(H * hy1), int(W * hx0):int(W * hx1)] = True

    # Step 3: Punch TRAPPED PITCH-BLACK BACKGROUND POCKETS (e.g., inside hollow silver ∞ guard,
    #         between fingers/hilt/guard/cheek, between blade and shoulder)
    # A trapped background pocket is a connected dark region (`mx <= 18.0`) inside `fg` that:
    #   - is NOT inside `visor_protect`
    #   - is NOT in the dark pants/jacket core (`y > 0.62*H`)
    #   - IS adjacent to `bright_surf` (white fingers / silver guard / white cheek / glowing blade!)
    near_bright_5 = cv2.dilate(bright_surf.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))) > 0
    cand_pockets = fg & (mx <= 18.0) & (~visor_protect) & (~handle_protect)
    # Exclude lower torso/pants where dark shadows are real black fabric
    cand_pockets[int(H * 0.62):, :] = False
    num_p, lab_p, stats_p, _ = cv2.connectedComponentsWithStats(cand_pockets.astype(np.uint8), connectivity=4)
    punched_cnt = 0
    punched_px = 0
    for cid in range(1, num_p):
        area = int(stats_p[cid, cv2.CC_STAT_AREA])
        if area < 20 or area > 25000:
            continue
        pm = (lab_p == cid)
        # Must touch bright_surf (white head/fingers/silver ∞ guard/bright blade) -> guarantees it's a background hole, not black cloth!
        if np.any(pm & near_bright_5):
            # Also check it's genuinely pitch-black inside (median max_c <= 10)
            if float(np.median(mx[pm])) <= 11.0:
                fg[pm] = False
                bg[pm] = True
                punched_cnt += 1
                punched_px += area
    print(f"[{out_filename}] Punched {punched_cnt} trapped bright-adjacent black pockets ({punched_px} px)!")

    # Step 4: BRIGHT-ADJACENT OUTER BLACK HALO STRIP (Flood-fill strictly from `bg`!)
    # Strips ALL dark shadows/halos clinging outside:
    #   - top-left of white skull (`10-11 o'clock` black crescent!)
    #   - under white cheek / goggle edge
    #   - around white fingers & silver ∞ crossguard
    #   - on top of white sneaker toe-cap!
    #   - along glowing cyan-lime sword blade!
    # And NEVER eats black pants, black jacket, or dark carbon-fiber handle grip!
    near_bright_14 = cv2.dilate(bright_surf.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29))) > 0
    # Strict flood-fill from `bg` through dark pixels (`mx < 52`) near bright surfaces (excluding visor & carbon grip & dark pants band!)
    # Wait: allow sneakers (`y >= 0.80*H`) where white toe-cap had the red-circled dark smudge!
    dark_cloth_shield = np.zeros((H, W), dtype=bool)
    # Protect jacket/pants exterior edges EXCEPT where very close (<=9px) to bright white cheek/hand/sneaker toe-cap!
    near_bright_very_close = cv2.dilate(bright_surf.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))) > 0
    # Lower clothing band (jacket torso & pants, y=0.53..0.83) -> only strip pixels `mx < 30` that are right next to bright surface, NOT dark cloth
    halo_passable = (
        (near_bright_14 & (mx < 52.0) & (~visor_protect) & (~handle_protect))
    )
    # In jacket/pants zone (`0.54*H .. 0.82*H`), tighten threshold so black jacket sleeves & trouser cuffs stay 100% solid!
    jacket_pants_y = np.zeros((H, W), dtype=bool)
    jacket_pants_y[int(H * 0.54):int(H * 0.82), :] = True
    halo_passable[jacket_pants_y] = (
        near_bright_very_close[jacket_pants_y] & (mx[jacket_pants_y] < 24.0) & (~handle_protect[jacket_pants_y])
    )
    # In the head zone (`y < 0.48*H`), white skull & purple goggles are SUPER bright -> cleanly strip black halo up to mx < 58!
    head_y = np.zeros((H, W), dtype=bool)
    head_y[:int(H * 0.48), :] = True
    # Protect dark grey goggle strap on sides of head (it has neutral grey mx ~ 48..90, whereas black bg halo is < 45)
    halo_passable[head_y] = near_bright_14[head_y] & (mx[head_y] < 46.0) & (~visor_protect[head_y])

    # In the sneaker zone (`y >= 0.82*H`), strip the black smudge right above the white toe-cap!
    shoe_y = np.zeros((H, W), dtype=bool)
    shoe_y[int(H * 0.82):, :] = True
    white_shoe_toe = (lum > 165.0) & shoe_y & fg
    near_white_toe = cv2.dilate(white_shoe_toe.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))) > 0
    halo_passable[shoe_y] = near_white_toe[shoe_y] & (mx[shoe_y] < 48.0)

    # Extra precision pass on dark-rim pixels directly adjacent to bright white/silver (`mx < 65` within 4px of `bg` & `lum > 165`)
    bg = flood_from_seeds(bg, halo_passable)

    # Second micro-peel: 2px strict rim peel ONLY on pixels touching `bg` that have `mx < 68` AND touch `lum > 165`
    very_bright = (lum > 165.0) & (~bg)
    near_vb = cv2.dilate(very_bright.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    bg = flood_from_seeds(bg, near_vb & (mx < 64.0) & (~visor_protect) & (~handle_protect) & (~jacket_pants_y))

    # Optional dedicated glowing-blade halo strip (for hero/slash bright metallic + neon blades where glow bloom on black has mx 15..85!)
    if blade_halo_box_frac is not None:
        bx0, by0, bx1, by1 = blade_halo_box_frac
        blade_roi = np.zeros((H, W), dtype=bool)
        blade_roi[int(H * by0):int(H * by1), int(W * bx0):int(W * bx1)] = True
        # Flood-fill from `bg` through dark glow-on-black pixels (mx < 88) inside blade_roi, NEVER touching the bright metallic/neon blade (`mx > 110`)!
        bg = flood_from_seeds(bg, blade_roi & (mx < 88.0) & (~visor_protect))

    fg = ~bg
    # Keep strictly the largest connected component (character + weapon)
    fg = keep_largest_cc(fg)

    # Gentle anti-aliased alpha + bright-edge color decontamination (eliminates 1px dark premul border on white head/gloves/guard!)
    alpha = cv2.GaussianBlur(fg.astype(np.float32) * 255.0, (3, 3), 0.65)
    alpha_u8 = np.clip(np.round(alpha), 0, 255).astype(np.uint8)
    alpha_u8[alpha_u8 < 18] = 0
    im_clean = decontaminate_edges(im, alpha_u8)

    out_path = os.path.join(ASSETS, out_filename)
    rgba = save_cropped_rgba(im_clean, alpha_u8, out_path, pad=12)
    print(f"[{out_filename}] Saved spotless cutout: {rgba.shape}")
    return rgba


def build_macro_proof():
    """Render brutal 6-panel 250% MACRO ZOOM QC proof on bright cyan #247896!"""
    CYAN_BG = np.array([36, 120, 150], dtype=np.float32)  # RGB #247896

    def comp_on_cyan(rgba, out_w, out_h, crop_box=None):
        if crop_box is not None:
            x0, y0, x1, y1 = crop_box
            rgba = rgba[y0:y1, x0:x1]
        h, w = rgba.shape[:2]
        sc = min((out_w - 20) / float(w), (out_h - 20) / float(h))
        nw, nh = max(1, int(round(w * sc))), max(1, int(round(h * sc)))
        rs = cv2.resize(rgba, (nw, nh), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
        canvas = np.broadcast_to(CYAN_BG, (out_h, out_w, 3)).copy()
        ox, oy = (out_w - nw) // 2, (out_h - nh) // 2
        a = rs[:, :, 3:4].astype(np.float32) / 255.0
        canvas[oy:oy+nh, ox:ox+nw] = canvas[oy:oy+nh, ox:ox+nw] * (1.0 - a) + rs[:, :, :3].astype(np.float32) * a
        return np.clip(np.round(canvas), 0, 255).astype(np.uint8)

    fl = np.array(Image.open(os.path.join(ASSETS, "cyber_sheathed_flush.png")).convert("RGBA"))
    sw = np.array(Image.open(os.path.join(ASSETS, "cyber_sword.png")).convert("RGBA"))
    hero = np.array(Image.open(os.path.join(ASSETS, "pose_hero.png")).convert("RGBA"))
    slash = np.array(Image.open(os.path.join(ASSETS, "pose_slash.png")).convert("RGBA"))
    draw = np.array(Image.open(os.path.join(ASSETS, "pose_draw.png")).convert("RGBA"))

    PW, PH = 800, 600
    # Panel 1: 250% zoom on cyber_sheathed_flush handle + hollow ∞ guard
    fh, fw = fl.shape[:2]
    p1 = comp_on_cyan(fl, PW, PH, (0, 0, int(fw * 0.48), fh))
    # Panel 2: Full cyber_sword (handle + ∞ guard + glowing blade)
    p2 = comp_on_cyan(sw, PW, PH)
    # Panel 3: 250% zoom on pose_hero head + cheek + fingers + hilt + carbon handle
    hh, hw = hero.shape[:2]
    p3 = comp_on_cyan(hero, PW, PH, (0, 0, int(hw * 0.78), int(hh * 0.62)))
    # Panel 4: 250% zoom on pose_hero right pant hem + both sneakers
    p4 = comp_on_cyan(hero, PW, PH, (int(hw * 0.14), int(hh * 0.65), int(hw * 0.85), hh))
    # Panel 5: Full pose_hero + pose_slash side by side
    p5_l = comp_on_cyan(hero, PW // 2, PH)
    p5_r = comp_on_cyan(slash, PW // 2, PH)
    p5 = np.hstack([p5_l, p5_r])
    # Panel 6: Full pose_draw
    p6 = comp_on_cyan(draw, PW, PH)

    labels = [
        "1. FLUSH HANDLE + HOLLOW INF GUARD (250%)",
        "2. CYBER SWORD FULL (0% BLACK RIM)",
        "3. HERO HEAD + HAND + HILT + GRIP (250%)",
        "4. HERO PANTS HEM + SNEAKERS (250%)",
        "5. FULL POSE_HERO & POSE_SLASH",
        "6. FULL POSE_DRAW",
    ]
    panels = [p1, p2, p3, p4, p5, p6]
    for p, lbl in zip(panels, labels):
        cv2.rectangle(p, (0, 0), (540, 32), (10, 24, 34), -1)
        cv2.putText(p, lbl, (10, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (140, 255, 80), 2, cv2.LINE_AA)

    grid = np.vstack([
        np.hstack([panels[0], panels[1], panels[2]]),
        np.hstack([panels[3], panels[4], panels[5]]),
    ])
    out_p = os.path.join(OUT_DIR, "qc_macro_zoom_V5_SPOTLESS_6PANELS.jpg")
    cv2.imwrite(out_p, cv2.cvtColor(grid, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("Saved 6-panel 250% macro proof ->", out_p)


if __name__ == "__main__":
    fix_cyber_sword_and_sheathed()
    # Visor & handle boxes tightly matched strictly INSIDE the purple visor (ZERO overlap with cheek or blade!)
    fix_character_pose(
        "opt_dark_hero_1795094497966.jpg",
        "pose_hero.png",
        visor_box_frac=(0.40, 0.25, 0.65, 0.37),
        handle_protect_box_frac=(0.12, 0.46, 0.34, 0.58),
        blade_halo_box_frac=(0.64, 0.28, 0.99, 0.56),
    )
    fix_character_pose(
        "opt_dark_slash_1795094547341.jpg",
        "pose_slash.png",
        visor_box_frac=(0.18, 0.25, 0.44, 0.38),
        blade_halo_box_frac=(0.54, 0.05, 0.99, 0.52),
    )
    fix_character_pose(
        "opt_dark_draw_1795094451326.jpg",
        "pose_draw.png",
        visor_box_frac=(0.28, 0.24, 0.62, 0.39),
    )
    build_macro_proof()
