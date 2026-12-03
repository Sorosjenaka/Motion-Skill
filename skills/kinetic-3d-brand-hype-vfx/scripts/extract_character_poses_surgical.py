import os, sys
import cv2
import numpy as np
from PIL import Image

BRAIN = r"C:\Users\FATHUR\.gemini\antigravity\brain\1954b40c-e418-4f27-9f32-8ff40532e768"
ASSETS = r"C:\Users\FATHUR\Downloads\Video Experiment\Assets\Optimum_Dark_60fps"
WORK = os.path.join(BRAIN, "scratch", "optimum_kinetic_3d_60fps")
os.makedirs(WORK, exist_ok=True)


def flood_from_seeds(seeds_mask, passable_mask):
    num, labels = cv2.connectedComponents((passable_mask | seeds_mask).astype(np.uint8), connectivity=4)
    seed_labels = np.unique(labels[seeds_mask])
    seed_labels = seed_labels[seed_labels > 0]
    if len(seed_labels) == 0:
        return seeds_mask.copy()
    return np.isin(labels, seed_labels)


def border_seed_mask(h, w):
    m = np.zeros((h, w), dtype=bool)
    m[0, :] = m[-1, :] = m[:, 0] = m[:, -1] = True
    return m


def keep_largest_cc(fg_mask):
    num, labels, stats, _ = cv2.connectedComponentsWithStats(fg_mask.astype(np.uint8), connectivity=8)
    if num <= 1:
        return fg_mask
    best = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return labels == best


def decontaminate_edges(bgr, alpha_u8):
    out = bgr.astype(np.float32).copy()
    a = alpha_u8.astype(np.float32) / 255.0
    core = (alpha_u8 >= 235).astype(np.uint8)
    edge = (alpha_u8 > 5) & (alpha_u8 < 235)
    if np.any(edge):
        lum = 0.114 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.299 * out[:, :, 2]
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        near_hi = cv2.dilate((lum > 110).astype(np.uint8) * core, k) > 0
        lift_mask = edge & near_hi
        if np.any(lift_mask):
            k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            dil_bgr = np.stack([cv2.dilate(bgr[:, :, c] * core, k5) for c in range(3)], axis=2).astype(np.float32)
            w = np.clip((1.0 - a) * 0.95, 0.0, 0.90)[:, :, None]
            out[lift_mask] = out[lift_mask] * (1.0 - w[lift_mask]) + dil_bgr[lift_mask] * w[lift_mask]
    return np.clip(out, 0, 255).astype(np.uint8)


def extract_pose(src_fn, out_fn, visor_box, blade_box=None, guard_punch_box=None, punch_pockets=True):
    im = cv2.imread(os.path.join(BRAIN, src_fn))
    H, W = im.shape[:2]
    mx = im.max(axis=2).astype(np.float32)
    b, g, r = im[:, :, 0].astype(np.float32), im[:, :, 1].astype(np.float32), im[:, :, 2].astype(np.float32)
    lum = 0.114 * b + 0.587 * g + 0.299 * r
    sat = mx - np.minimum(np.minimum(b, g), r)

    # 1. Strict exterior #000000 flood-fill (mx <= 6.5) -> preserves dark charcoal jacket/pants 100%!
    bg = flood_from_seeds(border_seed_mask(H, W), mx <= 6.5)
    fg = ~bg

    # 2. Heal narrow dark cloth creases (<15px) in lower torso/pants band
    pants_band = np.zeros((H, W), dtype=bool)
    pants_band[int(H * 0.42):int(H * 0.88), :] = True
    fg_closed = cv2.morphologyEx((fg & pants_band).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))) > 0
    near_cloth = cv2.dilate((fg & (mx >= 10)).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0
    healed = fg_closed & (~fg) & pants_band & near_cloth
    if np.any(healed):
        tmp = im.copy()
        tmp[bg & (~healed)] = np.array([22, 20, 20], dtype=np.uint8)
        inp = cv2.inpaint(tmp, (healed.astype(np.uint8) * 255), 7, cv2.INPAINT_TELEA)
        im[healed] = np.clip(inp[healed], 14, 48).astype(np.uint8)
        fg = fg | healed
        bg = ~fg

    visor_prot = np.zeros((H, W), dtype=bool)
    vx0, vy0, vx1, vy1 = visor_box
    visor_prot[int(H * vy0):int(H * vy1), int(W * vx0):int(W * vx1)] = True

    bright_surf = ((lum > 140.0) | ((sat > 55.0) & (mx > 105.0))) & fg
    near_b5 = cv2.dilate(bright_surf.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))) > 0

    # 3. Punch trapped pitch-black background pockets adjacent to bright surfaces (when requested!)
    p_px = 0
    if punch_pockets:
        cand = fg & (mx <= 18.0) & (~visor_prot)
        if guard_punch_box is None:
            cand[int(H * 0.62):, :] = False
        else:
            gx0, gy0, gx1, gy1 = guard_punch_box
            gmask = np.zeros((H, W), dtype=bool)
            gmask[int(H * gy0):int(H * gy1), int(W * gx0):int(W * gx1)] = True
            cand[int(H * 0.62):, :] = cand[int(H * 0.62):, :] & gmask[int(H * 0.62):, :]
            cand = cand | (fg & gmask & (mx <= 34.0))

        num_p, lab_p, stats_p, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), connectivity=4)
        for cid in range(1, num_p):
            area = int(stats_p[cid, cv2.CC_STAT_AREA])
            if 20 <= area <= 22000:
                pm = (lab_p == cid)
                if np.any(pm & near_b5) and float(np.median(mx[pm])) <= 16.0:
                    pd = cv2.dilate(pm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) > 0
                    pf = pm | (pd & (mx < 42.0))
                    fg[pf] = False
                    bg[pf] = True
                    p_px += int(pf.sum())

    # 4. Bright-adjacent exterior black halo peel (flood-fill strictly from bg!)
    near_b12 = cv2.dilate(bright_surf.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))) > 0
    head_y = np.zeros((H, W), dtype=bool)
    head_y[:int(H * 0.46), :] = True
    shoe_y = np.zeros((H, W), dtype=bool)
    shoe_y[int(H * 0.72):, :] = True
    white_shoe = (lum > 155.0) & shoe_y & fg
    near_ws = cv2.dilate(white_shoe.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))) > 0

    halo = (near_b12 & head_y & (mx < 48.0) & (~visor_prot)) | (near_ws & (mx < 46.0))
    # Also peel bright fingers/hands cleanly
    very_bright = (lum > 160.0) & fg
    near_vb = cv2.dilate(very_bright.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))) > 0
    halo = halo | (near_vb & (mx < 54.0) & (~visor_prot))
    bg = flood_from_seeds(bg, halo)

    if blade_box is not None:
        bx0, by0, bx1, by1 = blade_box
        broi = np.zeros((H, W), dtype=bool)
        broi[int(H * by0):int(H * by1), int(W * bx0):int(W * bx1)] = True
        bg = flood_from_seeds(bg, broi & (mx < 78.0))

    fg = keep_largest_cc(~bg)
    alpha = cv2.GaussianBlur(fg.astype(np.float32) * 255.0, (3, 3), 0.65)
    alpha_u8 = np.clip(np.round(alpha), 0, 255).astype(np.uint8)
    alpha_u8[alpha_u8 < 18] = 0
    im_clean = decontaminate_edges(im, alpha_u8)

    ys, xs = np.where(alpha_u8 > 10)
    y0, y1 = max(0, int(ys.min()) - 10), min(H, int(ys.max()) + 11)
    x0, x1 = max(0, int(xs.min()) - 10), min(W, int(xs.max()) + 11)
    rgba = np.dstack([im_clean[y0:y1, x0:x1, 2], im_clean[y0:y1, x0:x1, 1], im_clean[y0:y1, x0:x1, 0], alpha_u8[y0:y1, x0:x1]])
    Image.fromarray(rgba, "RGBA").save(os.path.join(ASSETS, out_fn))
    print(f"[{out_fn}] shape={rgba.shape} | punched_px={p_px}")
    return rgba


def build_proof(r1, r2, r3):
    CYAN = np.array([36, 120, 150], dtype=np.float32)
    def on_cyan(rgba, W, H, crop=None):
        if crop is not None:
            x0, y0, x1, y1 = crop
            rgba = rgba[y0:y1, x0:x1]
        h, w = rgba.shape[:2]
        sc = min((W - 20) / float(w), (H - 20) / float(h))
        nw, nh = max(1, int(w * sc)), max(1, int(h * sc))
        rs = cv2.resize(rgba, (nw, nh), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
        c = np.broadcast_to(CYAN, (H, W, 3)).copy()
        ox, oy = (W - nw) // 2, (H - nh) // 2
        a = rs[:, :, 3:4] / 255.0
        c[oy:oy+nh, ox:ox+nw] = c[oy:oy+nh, ox:ox+nw] * (1.0 - a) + rs[:, :, :3] * a
        return np.clip(c, 0, 255).astype(np.uint8)

    PW, PH = 640, 640
    p1 = on_cyan(r1, PW, PH)
    p2 = on_cyan(r2, PW, PH)
    p3 = on_cyan(r3, PW, PH)
    # Bottom row: 250% macro zoom on tricky regions (Launch hand/shoe, Airkick kick-sole/head, Over-Shoulder hollow ∞ guard & blade!)
    h1, w1 = r1.shape[:2]
    h2, w2 = r2.shape[:2]
    h3, w3 = r3.shape[:2]
    p4 = on_cyan(r1, PW, PH, (int(w1*0.48), int(h1*0.28), w1, int(h1*0.65)))
    p5 = on_cyan(r2, PW, PH, (int(w2*0.48), int(h2*0.12), w2, int(h2*0.62)))
    p6 = on_cyan(r3, PW, PH, (int(w3*0.22), int(h3*0.58), w3, h3))
    grid = np.vstack([np.hstack([p1, p2, p3]), np.hstack([p4, p5, p6])])
    out_p = os.path.join(WORK, "CHECKPOINT1_3_NEW_POSES_CYAN_PROOF.jpg")
    cv2.imwrite(out_p, cv2.cvtColor(grid, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("Saved Checkpoint 1 proof ->", out_p)


if __name__ == "__main__":
    r1 = extract_pose("opt_pose_launch_1795140340238.jpg", "pose_launch.png", visor_box=(0.24, 0.23, 0.46, 0.39), punch_pockets=False)
    r2 = extract_pose("opt_pose_airkick_1795140322954.jpg", "pose_airkick.png", visor_box=(0.27, 0.21, 0.48, 0.36), punch_pockets=False)
    r3 = extract_pose("opt_pose_over_shoulder_1795140327815.jpg", "pose_over_shoulder.png",
                      visor_box=(0.57, 0.20, 0.74, 0.34),
                      blade_box=(0.60, 0.70, 0.98, 0.94),
                      guard_punch_box=(0.56, 0.67, 0.70, 0.84),
                      punch_pockets=True)
    build_proof(r1, r2, r3)
