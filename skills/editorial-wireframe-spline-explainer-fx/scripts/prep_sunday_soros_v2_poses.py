"""Prepare 6 brand-new Sunday (brown coat) and Soros dynamic poses via birefnet-general-lite."""

import gc
import os
import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw
from rembg import new_session, remove

STUDIO_DIR = r"D:\Video Experiment\shortform-9x16-studio"
OUT_DIR = os.path.join(STUDIO_DIR, "public", "assets", "ios_optimum_sunday")
QA_DIR = os.path.join(STUDIO_DIR, "out", "qa")
BRAIN_DIR = r"C:\Users\FATHUR\.gemini\antigravity\brain\a6f85481-b240-4163-af7a-417c3e1c288b"

POSES = {
    "sunday_coat_conductor": {
        "src": os.path.join(BRAIN_DIR, "sunday_coat_conductor_final_1795650497512.jpg"),
        "min_rel_area": 0.06,
        "panel_bg": (232, 231, 232),
    },
    "sunday_coat_goggles_tip": {
        "src": os.path.join(BRAIN_DIR, "sunday_coat_goggles_tip_v2_1795650482031.jpg"),
        "min_rel_area": 0.06,
        "panel_bg": (59, 13, 20),
    },
    "sunday_coat_stride_leap": {
        "src": os.path.join(BRAIN_DIR, "sunday_coat_stride_leap_v2_1795650488439.jpg"),
        "min_rel_area": 0.06,
        "panel_bg": (200, 125, 32),  # Ochre #C87D20
    },
    "soros_wind_dash": {
        "src": os.path.join(BRAIN_DIR, "soros_wind_dash_v2_1795650499002.jpg"),
        "min_rel_area": 0.06,
        "panel_bg": (39, 34, 35),  # Charcoal #272223
    },
    "soros_peace_gourd": {
        "src": os.path.join(BRAIN_DIR, "soros_peace_gourd_v3_1795650517126.jpg"),
        "min_rel_area": 0.012,  # Preserve mid-air tossed sake gourd safely
        "panel_bg": (30, 27, 75),
    },
    "soros_air_spin_slash": {
        "src": os.path.join(BRAIN_DIR, "soros_air_spin_slash_v2_1795650499822.jpg"),
        "min_rel_area": 0.05,
        "panel_bg": (22, 20, 88),  # Indigo #161458
    },
}


def keep_clean_components(alpha: np.ndarray, min_rel_area: float = 0.06) -> np.ndarray:
    """Keep main foreground components cleanly without filling exterior pockets."""
    fg = (alpha > 24).astype(np.uint8)
    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if n_labels <= 1:
        return alpha
    areas = [int(stats[i, cv2.CC_STAT_AREA]) for i in range(1, n_labels)]
    max_area = max(areas)
    keep = np.zeros_like(alpha, dtype=bool)
    for i in range(1, n_labels):
        if stats[i, cv2.CC_STAT_AREA] >= max_area * min_rel_area:
            keep |= labels == i
    return np.where(keep, alpha, 0).astype(np.uint8)


def decontaminate_edges_rgba(bgra: np.ndarray, solid_thresh: int = 232) -> np.ndarray:
    """Replace semi-transparent rim RGB with nearest opaque interior color."""
    out = bgra.copy()
    a = out[:, :, 3]
    solid = (a >= solid_thresh).astype(np.uint8)
    if np.count_nonzero(solid) == 0:
        return out
    inv = (1 - solid).astype(np.uint8)
    _, labels = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    dist = cv2.distanceTransform(inv, cv2.DIST_L2, 5)
    ys_src, xs_src = np.where(solid > 0)
    edge = (a > 0) & (a < solid_thresh) & (dist <= 6.5)
    ys_e, xs_e = np.where(edge)
    if len(ys_e) > 0:
        idx = labels[ys_e, xs_e] - 1
        valid = (idx >= 0) & (idx < len(ys_src))
        out[ys_e[valid], xs_e[valid], :3] = out[ys_src[idx[valid]], xs_src[idx[valid]], :3]
    return out


def crop_pad_cap_bgra(bgra: np.ndarray, pad: int = 16, max_dim: int = 1024) -> np.ndarray:
    ys, xs = np.where(bgra[:, :, 3] > 16)
    if len(xs) == 0:
        raise RuntimeError("Empty alpha mask encountered.")
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    crop = bgra[y0:y1, x0:x1]
    h, w = crop.shape[:2]
    padded = np.zeros((h + 2 * pad, w + 2 * pad, 4), dtype=np.uint8)
    padded[pad : pad + h, pad : pad + w] = crop
    ph, pw = padded.shape[:2]
    if max(ph, pw) > max_dim:
        sc = max_dim / float(max(ph, pw))
        nw, nh = max(1, int(round(pw * sc))), max(1, int(round(ph * sc)))
        pil = Image.fromarray(cv2.cvtColor(padded, cv2.COLOR_BGRA2RGBA))
        resized = pil.resize((nw, nh), Image.Resampling.LANCZOS)
        padded = cv2.cvtColor(np.array(resized), cv2.COLOR_RGBA2BGRA)
    return padded


def rembg_matte_bgr(
    bgr: np.ndarray,
    session,
    fallback_session=None,
    min_rel_area: float = 0.06,
    trim_px: int = 1,
) -> np.ndarray:
    h0, w0 = bgr.shape[:2]
    if max(h0, w0) > 1080:
        sc = 1080.0 / float(max(h0, w0))
        bgr = cv2.resize(bgr, (int(round(w0 * sc)), int(round(h0 * sc))), interpolation=cv2.INTER_AREA)

    pil_rgb = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), mode="RGB")
    try:
        out_pil = remove(pil_rgb, session=session, post_process_mask=True)
    except Exception as exc:
        if fallback_session is None:
            raise exc
        print(f"Fallback session used ({exc})")
        out_pil = remove(pil_rgb, session=fallback_session, post_process_mask=True)

    alpha = np.array(out_pil.convert("RGBA"))[:, :, 3].copy()

    # Strip border-connected flat studio pixels cleanly without nibbling warm foreground edges
    corners = np.concatenate([
        bgr[:16, :16].reshape(-1, 3),
        bgr[:16, -16:].reshape(-1, 3),
        bgr[-16:, :16].reshape(-1, 3),
        bgr[-16:, -16:].reshape(-1, 3),
    ], axis=0)
    bg_med = np.median(corners, axis=0).astype(np.float32)
    dist_bg = np.linalg.norm(bgr.astype(np.float32) - bg_med, axis=2)
    flat_bg = (dist_bg < 14.0).astype(np.uint8)
    _, cc_labels, _, _ = cv2.connectedComponentsWithStats(flat_bg, connectivity=8)
    h, w = bgr.shape[:2]
    border_labels = set(np.unique(np.concatenate([
        cc_labels[0, :], cc_labels[h - 1, :], cc_labels[:, 0], cc_labels[:, w - 1]
    ])))
    border_labels.discard(0)
    if border_labels:
        outer_mask = np.isin(cc_labels, list(border_labels)) & (alpha < 128)
        alpha[outer_mask] = 0

    alpha = keep_clean_components(alpha, min_rel_area=min_rel_area)
    if trim_px > 0:
        k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        alpha = cv2.erode(alpha, k3, iterations=trim_px)
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.45)
    alpha = np.where(alpha < 28, 0, alpha).astype(np.uint8)
    alpha = keep_clean_components(alpha, min_rel_area=min_rel_area)

    bgra = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA)
    bgra[:, :, 3] = alpha
    bgra = decontaminate_edges_rgba(bgra, solid_thresh=232)
    return crop_pad_cap_bgra(bgra, pad=16, max_dim=1024)


def save_verification_sheet(items: list[tuple[str, tuple[int, int, int]]]) -> str:
    cell_w, cell_h = 340, 380
    rows = len(items)
    cols = 3  # Dark #16161B, Light #E8E7E8, Target panel color
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (22, 22, 27, 255))
    draw = ImageDraw.Draw(sheet)

    for r, (name, panel_bg) in enumerate(items):
        out_p = os.path.join(OUT_DIR, f"{name}.png")
        im = Image.open(out_p).convert("RGBA")
        bgs = [
            (22, 22, 27, 255),
            (232, 231, 232, 255),
            (panel_bg[0], panel_bg[1], panel_bg[2], 255),
        ]
        for c, bg in enumerate(bgs):
            x0, y0 = c * cell_w, r * cell_h
            draw.rectangle((x0, y0, x0 + cell_w, y0 + cell_h), fill=bg)
            thumb = im.copy()
            thumb.thumbnail((cell_w - 28, cell_h - 48), Image.Resampling.LANCZOS)
            ox = x0 + (cell_w - thumb.width) // 2
            oy = y0 + (cell_h - 32 - thumb.height) // 2
            sheet.alpha_composite(thumb, (ox, oy))
            lum = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
            txt_col = (20, 20, 24, 255) if lum > 140 else (244, 244, 248, 255)
            draw.text((x0 + 12, y0 + cell_h - 26), f"{name.upper()} ({thumb.size[0]}x{thumb.size[1]})", fill=txt_col)

    os.makedirs(QA_DIR, exist_ok=True)
    out_sheet = os.path.join(QA_DIR, "sunday_soros_v2_cutouts_check.jpg")
    sheet.convert("RGB").save(out_sheet, quality=93)
    return out_sheet


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    so = ort.SessionOptions()
    so.enable_cpu_mem_arena = False
    so.enable_mem_pattern = False
    so.intra_op_num_threads = 2

    session = new_session("birefnet-general-lite", sess_opts=so, providers=["CPUExecutionProvider"])
    fallback = new_session("u2net", sess_opts=so, providers=["CPUExecutionProvider"])

    items: list[tuple[str, tuple[int, int, int]]] = []
    for name, cfg in POSES.items():
        out_p = os.path.join(OUT_DIR, f"{name}.png")
        if name.startswith("soros_") and os.path.isfile(out_p):
            print(f"Skipping existing spotless cutout {out_p}")
            items.append((name, cfg["panel_bg"]))
            continue
        src = cfg["src"]
        if not os.path.isfile(src):
            raise FileNotFoundError(f"Missing source render: {src}")
        bgr = cv2.imread(src, cv2.IMREAD_COLOR)
        if bgr is None:
            raise RuntimeError(f"Failed to read {src}")
        clean = rembg_matte_bgr(
            bgr,
            session=session,
            fallback_session=fallback,
            min_rel_area=cfg["min_rel_area"],
            trim_px=1,
        )
        Image.fromarray(cv2.cvtColor(clean, cv2.COLOR_BGRA2RGBA)).save(out_p)
        print(f"Saved {out_p} ({clean.shape[1]}x{clean.shape[0]})")
        items.append((name, cfg["panel_bg"]))
        gc.collect()

    sheet_path = save_verification_sheet(items)
    print(f"Checkpoint 1 sheet -> {sheet_path}")


if __name__ == "__main__":
    main()
