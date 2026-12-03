import os
import cv2
import numpy as np

OUT_DIR = r"D:\Video Experiment\optimum_cosmos_1\cutouts"
QC_DIR = r"D:\Video Experiment\optimum_cosmos_1\qc"
HF_CUTOUTS = r"C:\Users\FATHUR\.agent_repos\open-design\.od\projects\optimum-crimson-cosmos\.hyperframes-cache\cosmos\assets\cutouts"


def decontaminate_edges_rgba(rgba: np.ndarray, solid_thresh: int = 235) -> np.ndarray:
    out = rgba.copy()
    a = out[:, :, 3]
    solid = (a >= solid_thresh).astype(np.uint8)
    if np.count_nonzero(solid) == 0:
        return out
    inv = (1 - solid).astype(np.uint8)
    dist, labels = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys_src, xs_src = np.where(solid > 0)
    edge = (a > 0) & (a < solid_thresh) & (dist <= 7.0)
    ys_e, xs_e = np.where(edge)
    if len(ys_e) > 0:
        idx = labels[ys_e, xs_e] - 1
        valid = (idx >= 0) & (idx < len(ys_src))
        out[ys_e[valid], xs_e[valid], :3] = out[ys_src[idx[valid]], xs_src[idx[valid]], :3]
    return out


def clean_optimum_legs():
    p = os.path.join(OUT_DIR, "act1b_opt_float.png")
    bgra = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    h, w = bgra.shape[:2]
    b, g, r, a = cv2.split(bgra)
    lum = (0.114 * b + 0.587 * g + 0.299 * r)
    chroma = np.maximum(np.maximum(b, g), r).astype(np.int16) - np.minimum(np.minimum(b, g), r).astype(np.int16)

    # Target strictly the inner leg/thigh V-gap (y: 58%..84%, x: 35%..62%) where the white studio triangle sits
    roi = np.zeros((h, w), dtype=bool)
    roi[int(h * 0.58):int(h * 0.85), int(w * 0.34):int(w * 0.62)] = True
    pocket = roi & (a > 0) & (lum > 165) & (chroma < 38)

    # Slightly dilate pocket by 2px into anti-aliased bright fringe touching the dark charcoal pants
    k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    pocket_dil = cv2.dilate(pocket.astype(np.uint8), k5, iterations=1) > 0
    # Only erase the dilated fringe where pixel is still bright/grey (don't chew dark charcoal pants lum < 95)
    erase = pocket | (pocket_dil & (lum > 110) & (chroma < 42))

    n_erased = int(np.count_nonzero(erase))
    a_new = a.copy()
    a_new[erase] = 0
    # Soften just the newly cut edge
    edge_band = cv2.dilate(erase.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) > 0
    a_blur = cv2.GaussianBlur(a_new, (3, 3), 0.5)
    a_new[edge_band] = a_blur[edge_band]
    a_new = np.where(a_new < 30, 0, a_new).astype(np.uint8)

    bgra[:, :, 3] = a_new
    bgra = decontaminate_edges_rgba(bgra, solid_thresh=232)
    cv2.imwrite(p, bgra)
    print(f"Cleaned act1b_opt_float.png leg pocket: erased {n_erased} px")
    return bgra


def clean_soros_pockets():
    p = os.path.join(OUT_DIR, "act1b_soros_drift.png")
    bgra = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    h, w = bgra.shape[:2]
    b, g, r, a = cv2.split(bgra)
    lum = (0.114 * b + 0.587 * g + 0.299 * r)
    # Studio bg in act1b_soros_drift is bright cool-white/grey: r>195, g>195, b>195, and NOT warm pink/skin (r - b < 14)
    # Also remember Soros's warm skin/hair/ofuda/wood has R > B, whereas trapped studio grey has B >= R - 6!
    neutral_white = (a > 0) & (r > 192) & (g > 194) & (b > 196) & ((r.astype(np.int16) - b.astype(np.int16)) < 10)

    # Protect Soros's white smiling teeth in the center face area!
    # Find bounding box of teeth roughly around face center: y: 32%..50%, x: 35%..58%
    teeth_protect = np.zeros((h, w), dtype=bool)
    teeth_protect[int(h * 0.30):int(h * 0.50), int(w * 0.34):int(w * 0.58)] = True
    # Protect sandals/socks if any at bottom (y > 85%)
    bottom_protect = np.zeros((h, w), dtype=bool)
    bottom_protect[int(h * 0.86):, :] = True

    cand = neutral_white & (~teeth_protect) & (~bottom_protect)

    # Keep connected white pockets >= 25 px so we don't punch tiny specular highlights on bells/eyes
    n_l, lbl, st, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), connectivity=8)
    erase = np.zeros((h, w), dtype=bool)
    kept_blobs = []
    for i in range(1, n_l):
        area = int(st[i, cv2.CC_STAT_AREA])
        if area >= 25:
            erase |= (lbl == i)
            kept_blobs.append((area, int(st[i, cv2.CC_STAT_LEFT]), int(st[i, cv2.CC_STAT_TOP]), int(st[i, cv2.CC_STAT_WIDTH]), int(st[i, cv2.CC_STAT_HEIGHT])))

    # Expand 2px into bright grey anti-aliased fringe around each removed pocket
    k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    erase_dil = cv2.dilate(erase.astype(np.uint8), k5, iterations=1) > 0
    erase_full = erase | (erase_dil & (lum > 148) & ((r.astype(np.int16) - b.astype(np.int16)) < 16) & (~teeth_protect))

    a_new = a.copy()
    a_new[erase_full] = 0
    edge_band = cv2.dilate(erase_full.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) > 0
    a_blur = cv2.GaussianBlur(a_new, (3, 3), 0.5)
    a_new[edge_band] = a_blur[edge_band]
    a_new = np.where(a_new < 30, 0, a_new).astype(np.uint8)

    bgra[:, :, 3] = a_new
    bgra = decontaminate_edges_rgba(bgra, solid_thresh=232)
    cv2.imwrite(p, bgra)
    print(f"Cleaned act1b_soros_drift.png pockets ({len(kept_blobs)} blobs, total {int(np.count_nonzero(erase_full))} px):", kept_blobs)
    return bgra


def save_dark_audit(items, out_path):
    cell = 640
    sheet = np.zeros((cell, cell * len(items), 3), dtype=np.uint8)
    sheet[:, :] = np.array([14, 10, 7], dtype=np.uint8)
    for idx, (label, bgra) in enumerate(items):
        ih, iw = bgra.shape[:2]
        sc = min((cell - 32) / float(iw), (cell - 56) / float(ih))
        nw, nh = int(round(iw * sc)), int(round(ih * sc))
        rs = cv2.resize(bgra, (nw, nh), interpolation=cv2.INTER_AREA)
        x0 = idx * cell + (cell - nw) // 2
        y0 = 42 + (cell - 50 - nh) // 2
        a = rs[:, :, 3:4].astype(np.float32) / 255.0
        tile = sheet[y0:y0 + nh, x0:x0 + nw].astype(np.float32)
        sheet[y0:y0 + nh, x0:x0 + nw] = np.clip(rs[:, :, :3] * a + tile * (1 - a), 0, 255).astype(np.uint8)
        cv2.putText(sheet, label, (idx * cell + 14, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (239, 231, 214), 2, cv2.LINE_AA)
    cv2.imwrite(out_path, sheet, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
    print("Saved zoom audit ->", out_path)


if __name__ == "__main__":
    opt = clean_optimum_legs()
    soros = clean_soros_pockets()

    h_o, w_o = opt.shape[:2]
    h_s, w_s = soros.shape[:2]
    save_dark_audit(
        [
            ("Optimum Full", opt),
            ("Optimum Legs Zoom", opt[int(h_o * 0.48):, :]),
            ("Soros Full", soros),
            ("Soros Hat/Neck Zoom", soros[:int(h_s * 0.62), :]),
        ],
        os.path.join(QC_DIR, "fix_trapped_bg_zoom_audit.jpg"),
    )
