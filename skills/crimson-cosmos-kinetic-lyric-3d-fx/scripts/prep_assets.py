import os
import sys
import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image
from rembg import new_session, remove
from scipy.ndimage import binary_fill_holes

OUT_DIR = r"D:\Video Experiment\optimum_cosmos_1\cutouts"
RAW_DIR = r"D:\Video Experiment\optimum_cosmos_1\raw_poses"
QC_DIR = r"D:\Video Experiment\optimum_cosmos_1\qc"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(QC_DIR, exist_ok=True)

DOCS_LOGO = r"D:\Video Experiment\Assets\Optimum_Official_Web\docs_logo_dark.png"

SOURCES = {
    "opt_galaxy_raw": os.path.join(RAW_DIR, "optimum_galaxy_float_1795892074082.jpg"),
    "soros_galaxy_raw": os.path.join(RAW_DIR, "soros_galaxy_drift_1795892083761.jpg"),
    "soros_editorial_raw": os.path.join(RAW_DIR, "soros_editorial_noir_1795892082191.jpg"),
    "opt_megaphone": r"D:\Video Experiment\shortform-9x16-studio\public\assets\amber_punk_squad\optimum_punk_megaphone.png",
    "soros_torn_stand": r"D:\Video Experiment\shortform-9x16-studio\public\assets\amber_punk_squad\soros_punk_torn_stand.png",
    "opt_leap": r"D:\Video Experiment\shortform-9x16-studio\public\assets\ios_optimum_sunday\optimum_leap_kick.png",
    "soros_dash": r"D:\Video Experiment\shortform-9x16-studio\public\assets\aurora_optimum_squad\soros_wind_dash.png",
    "opt_noir_watch": r"D:\Video Experiment\shortform-9x16-studio\public\assets\aurora_optimum_squad\optimum_noir_watch.png",
    "soros_peace": r"D:\Video Experiment\shortform-9x16-studio\public\assets\aurora_optimum_squad\soros_peace_gourd.png",
    "opt_katana": r"D:\Video Experiment\shortform-9x16-studio\public\assets\crimson_optimum_flash\optimum_katana_chad.png",
    "soros_skate": r"D:\Video Experiment\shortform-9x16-studio\public\assets\amber_punk_squad\soros_punk_skateboard.png",
    "opt_shoulder": r"D:\Video Experiment\shortform-9x16-studio\public\assets\aurora_optimum_squad\optimum_shoulder.png",
    "soros_katana_draw": r"D:\Video Experiment\shortform-9x16-studio\public\assets\cinematic_optimum_baster\soros_katana_draw.png",
}


def keep_clean_components(alpha: np.ndarray, min_rel_area: float = 0.08) -> np.ndarray:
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


def decontaminate_edges_rgba(rgba: np.ndarray, solid_thresh: int = 235) -> np.ndarray:
    out = rgba.copy()
    a = out[:, :, 3]
    solid = (a >= solid_thresh).astype(np.uint8)
    if np.count_nonzero(solid) == 0:
        return out
    inv = (1 - solid).astype(np.uint8)
    dist, labels = cv2.distanceTransformWithLabels(
        inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL
    )
    ys_src, xs_src = np.where(solid > 0)
    edge = (a > 0) & (a < solid_thresh) & (dist <= 7.0)
    ys_e, xs_e = np.where(edge)
    if len(ys_e) > 0:
        idx = labels[ys_e, xs_e] - 1
        valid = (idx >= 0) & (idx < len(ys_src))
        out[ys_e[valid], xs_e[valid], :3] = out[ys_src[idx[valid]], xs_src[idx[valid]], :3]
    return out


def tighten_crop_rgba(rgba: np.ndarray, pad: int = 24) -> np.ndarray:
    ys, xs = np.where(rgba[:, :, 3] > 16)
    if len(xs) == 0:
        return rgba
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    crop = rgba[y0:y1, x0:x1]
    h, w = crop.shape[:2]
    out = np.zeros((h + 2 * pad, w + 2 * pad, 4), dtype=np.uint8)
    out[pad : pad + h, pad : pad + w] = crop
    return out


def resize_height_rgba(rgba: np.ndarray, target_h: int = 920) -> np.ndarray:
    h, w = rgba.shape[:2]
    if h == target_h:
        return rgba
    scale = target_h / float(h)
    new_w = max(1, int(round(w * scale)))
    pil = Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA), mode="RGBA")
    resized = pil.resize((new_w, target_h), Image.Resampling.LANCZOS)
    return cv2.cvtColor(np.array(resized), cv2.COLOR_RGBA2BGRA)


def create_cpu_session():
    opts = ort.SessionOptions()
    opts.enable_cpu_mem_arena = False
    opts.enable_mem_pattern = False
    opts.intra_op_num_threads = 4
    return new_session(
        "birefnet-general-lite",
        sess_options=opts,
        providers=["CPUExecutionProvider"],
    )


def extract_matte_from_jpg(jpg_path: str, session, strip_neutral_shadow: bool = True) -> np.ndarray:
    bgr = cv2.imread(jpg_path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(jpg_path)
    pil_rgb = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), mode="RGB")
    out_pil = remove(pil_rgb, session=session, post_process_mask=True)
    alpha = np.array(out_pil.convert("RGBA"))[:, :, 3].copy()

    # Fill interior solid holes (e.g., white visor reflection)
    solid_holes = binary_fill_holes(alpha > 130)
    alpha = np.where(solid_holes & (alpha < 180), 255, alpha).astype(np.uint8)

    if strip_neutral_shadow:
        # Strip faint neutral studio grey shadow near the very bottom band if low chroma + mid brightness
        h, w = bgr.shape[:2]
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        sat = hsv[:, :, 1]
        val = hsv[:, :, 2]
        bottom_band = np.zeros_like(alpha, dtype=bool)
        bottom_band[int(h * 0.86) :, :] = True
        grey_fringe = bottom_band & (sat < 18) & (val > 175) & (val < 238) & (alpha < 210)
        alpha[grey_fringe] = 0

    alpha = keep_clean_components(alpha, min_rel_area=0.12)
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    alpha = cv2.erode(alpha, k3, iterations=1)
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.45)
    alpha = np.where(alpha < 30, 0, alpha).astype(np.uint8)
    alpha = keep_clean_components(alpha, min_rel_area=0.12)

    bgra = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA)
    bgra[:, :, 3] = alpha
    bgra = decontaminate_edges_rgba(bgra, solid_thresh=232)
    bgra = resize_height_rgba(tighten_crop_rgba(bgra, pad=20), 920)
    return bgra


def clean_existing_png(png_path: str, target_h: int = 920) -> np.ndarray:
    bgra = cv2.imread(png_path, cv2.IMREAD_UNCHANGED)
    if bgra is None or bgra.shape[2] != 4:
        raise ValueError(f"Expected 4-channel RGBA PNG: {png_path}")
    alpha = bgra[:, :, 3].copy()
    alpha = np.where(alpha < 20, 0, alpha).astype(np.uint8)
    alpha = keep_clean_components(alpha, min_rel_area=0.06)
    bgra[:, :, 3] = alpha
    bgra = decontaminate_edges_rgba(bgra, solid_thresh=232)
    return resize_height_rgba(tighten_crop_rgba(bgra, pad=20), target_h)


# ---------- PER-ACT VISUAL STYLE TRANSFORMS ----------

def style_2d_editorial_stamp(bgra: np.ndarray, ink_hex=(239, 231, 214), accent_hex=(200, 66, 69)) -> np.ndarray:
    """2D flat ivory-gold / coral editorial stamp look (Act I-A crisp graphic plate)."""
    out = bgra.copy()
    b, g, r, a = cv2.split(out)
    lum = (0.114 * b + 0.587 * g + 0.299 * r).astype(np.float32)
    # Two-tone thresholded graphic look with crisp edge shade
    gray_u8 = np.clip(lum, 0, 255).astype(np.uint8)
    edges = cv2.Canny(gray_u8, 60, 140)
    edges = cv2.dilate(edges, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))

    # Map luminance to warm paper ivory highlights, coral mids, charcoal shadows
    res = np.zeros_like(out[:, :, :3], dtype=np.float32)
    dark = np.array([34, 24, 27], dtype=np.float32)  # BGR
    mid = np.array([accent_hex[2], accent_hex[1], accent_hex[0]], dtype=np.float32)
    hi = np.array([ink_hex[2], ink_hex[1], ink_hex[0]], dtype=np.float32)

    t = np.clip(lum / 255.0, 0.0, 1.0)[..., None]
    w_mid = np.clip((t - 0.18) / 0.36, 0.0, 1.0)
    w_hi = np.clip((t - 0.54) / 0.28, 0.0, 1.0)
    res = dark * (1.0 - w_mid) + mid * w_mid
    res = res * (1.0 - w_hi) + hi * w_hi
    res[edges > 0] = dark
    out[:, :, :3] = np.clip(res, 0, 255).astype(np.uint8)
    return decontaminate_edges_rgba(out)


def style_3d_cosmic_rim(bgra: np.ndarray, rim_bgr=(254, 198, 122)) -> np.ndarray:
    """Act I-B full-color 3D cosmic render with crisp cyan/blue atmospheric rim highlight."""
    out = bgra.copy()
    rgb = out[:, :, :3].astype(np.float32)
    # Gentle contrast pop
    rgb = np.clip((rgb - 128.0) * 1.08 + 132.0, 0, 255)
    a = out[:, :, 3]
    solid = (a > 180).astype(np.uint8)
    dist = cv2.distanceTransform(solid, cv2.DIST_L2, 5)
    rim = np.exp(-np.square(dist / 7.5)) * (solid > 0)
    # Stronger on top-left facing cosmic rift
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dir_mask = np.clip(1.15 - (xx / max(1, w)) * 0.65 - (yy / max(1, h)) * 0.5, 0.25, 1.0)
    w_rim = (rim * dir_mask * 0.42)[..., None]
    rim_arr = np.array(rim_bgr, dtype=np.float32)
    rgb = rgb * (1.0 - w_rim) + rim_arr * w_rim
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    return decontaminate_edges_rgba(out)


def style_moonlit_cyan_silhouette(bgra: np.ndarray) -> np.ndarray:
    """Act II cool moonlit cyan-silver atmospheric render matching 3D Earth/Moon void."""
    out = bgra.copy()
    b, g, r, a = cv2.split(out)
    lum = (0.114 * b + 0.587 * g + 0.299 * r).astype(np.float32) / 255.0
    # Blend 55% graded cool-blue original + 45% moonlit cyan-silver tone
    orig = out[:, :, :3].astype(np.float32)
    deep_navy = np.array([46, 24, 14], dtype=np.float32)  # BGR
    icy_cyan = np.array([250, 224, 172], dtype=np.float32)  # BGR
    moon_tone = deep_navy + (icy_cyan - deep_navy) * (lum[..., None] ** 0.85)
    blended = orig * 0.45 + moon_tone * 0.55

    # Strong moonlit rim on inner border
    solid = (a > 180).astype(np.uint8)
    dist = cv2.distanceTransform(solid, cv2.DIST_L2, 5)
    rim = (np.exp(-np.square(dist / 6.0)) * (solid > 0) * 0.65)[..., None]
    blended = blended * (1.0 - rim) + np.array([255, 244, 214], dtype=np.float32) * rim
    out[:, :, :3] = np.clip(blended, 0, 255).astype(np.uint8)
    return decontaminate_edges_rgba(out)


def style_silver_gelatin_zine_sticker(bgra: np.ndarray, border_px: int = 6) -> np.ndarray:
    """Act III silver-gelatin B&W zine sticker with selective crimson/gold pop + 6px chalk outline."""
    # Expand canvas to make room for sticker border
    h, w = bgra.shape[:2]
    pad = border_px + 6
    canvas = np.zeros((h + 2 * pad, w + 2 * pad, 4), dtype=np.uint8)
    canvas[pad : pad + h, pad : pad + w] = bgra

    b, g, r, a = cv2.split(canvas)
    lum = 0.114 * b.astype(np.float32) + 0.587 * g.astype(np.float32) + 0.299 * r.astype(np.float32)
    # S-curve silver-gelatin contrast
    ln = np.clip(lum / 255.0, 0.0, 1.0)
    scurve = np.clip((ln - 0.5) * 1.24 + 0.52, 0.0, 1.0) * 255.0
    bw = np.stack([scurve, scurve * 0.99, scurve * 0.98], axis=-1)

    # Selective Crimson/Gold color lock so Soros coat/tassel or accents glow subtly in editorial zine
    rf, gf, bf = r.astype(np.float32), g.astype(np.float32), b.astype(np.float32)
    is_red = (rf > 95) & (rf > gf * 1.38) & (rf > bf * 1.25)
    orig = canvas[:, :, :3].astype(np.float32)
    rgb = np.where(is_red[..., None], orig * 0.85 + bw * 0.15, bw)

    # Build smooth chalk-ivory sticker border
    mask = (a > 90).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (border_px * 2 + 1, border_px * 2 + 1))
    dilated = cv2.dilate(mask, k)
    dilated_blur = cv2.GaussianBlur(dilated, (5, 5), 0.7)

    chalk_bgr = np.array([218, 232, 241], dtype=np.float32)  # #F1E8DA warm paper ivory in BGR
    fg_w = (a.astype(np.float32) / 255.0)[..., None]
    comp_rgb = rgb * fg_w + chalk_bgr * (1.0 - fg_w)
    comp_a = np.maximum(a, dilated_blur)

    out = np.zeros_like(canvas)
    out[:, :, :3] = np.clip(comp_rgb, 0, 255).astype(np.uint8)
    out[:, :, 3] = comp_a.astype(np.uint8)
    return tighten_crop_rgba(out, pad=16)


def style_crimson_gold_duotone(bgra: np.ndarray) -> np.ndarray:
    """Act IV rich wine-crimson + warm-gold comic/risograph duotone."""
    out = bgra.copy()
    b, g, r, a = cv2.split(out)
    lum = (0.114 * b + 0.587 * g + 0.299 * r).astype(np.float32) / 255.0
    orig = out[:, :, :3].astype(np.float32)

    shadow = np.array([32, 18, 68], dtype=np.float32)    # deep wine BGR
    mid = np.array([72, 70, 204], dtype=np.float32)      # coral crimson BGR
    gold = np.array([150, 205, 240], dtype=np.float32)   # warm gold highlight BGR

    t1 = np.clip(lum / 0.55, 0.0, 1.0)[..., None]
    t2 = np.clip((lum - 0.55) / 0.45, 0.0, 1.0)[..., None]
    duo = shadow * (1.0 - t1) + mid * t1
    duo = duo * (1.0 - t2) + gold * t2

    # 38% original details + 62% duotone grade so character identity stays 100% readable
    out[:, :, :3] = np.clip(orig * 0.38 + duo * 0.62, 0, 255).astype(np.uint8)
    return decontaminate_edges_rgba(out)


def style_golden_eclipse_backlit(bgra: np.ndarray) -> np.ndarray:
    """Act V golden solar-eclipse backlit silhouette + intense #FACC15 corona rim."""
    out = bgra.copy()
    orig = out[:, :, :3].astype(np.float32)
    a = out[:, :, 3]
    # Deep cinematic warm eclipse contrast
    graded = np.clip((orig - 110.0) * 1.15 + 78.0, 0, 255)
    graded[:, :, 2] = np.clip(graded[:, :, 2] * 1.12, 0, 255)  # boost warm R
    graded[:, :, 1] = np.clip(graded[:, :, 1] * 1.02, 0, 255)
    graded[:, :, 0] = np.clip(graded[:, :, 0] * 0.78, 0, 255)  # pull B down

    solid = (a > 180).astype(np.uint8)
    dist = cv2.distanceTransform(solid, cv2.DIST_L2, 5)
    rim = (np.exp(-np.square(dist / 8.5)) * (solid > 0) * 0.85)[..., None]
    gold_corona = np.array([45, 218, 255], dtype=np.float32)  # bright golden-yellow BGR
    final_rgb = graded * (1.0 - rim) + gold_corona * rim
    out[:, :, :3] = np.clip(final_rgb, 0, 255).astype(np.uint8)
    return decontaminate_edges_rgba(out)


def bake_wordmarks_and_emblem():
    img = cv2.imread(DOCS_LOGO, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(DOCS_LOGO)
    alpha = img[:, :, 3]
    ys, xs = np.where(alpha > 20)
    cropped = img[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]

    # Full wordmark variants at sharp 1400px wide
    h, w = cropped.shape[:2]
    tw = 1400
    th = int(round(h * (tw / float(w))))
    pil_full = Image.fromarray(cv2.cvtColor(cropped, cv2.COLOR_BGRA2RGBA), mode="RGBA").resize(
        (tw, th), Image.Resampling.LANCZOS
    )
    arr_full = cv2.cvtColor(np.array(pil_full), cv2.COLOR_RGBA2BGRA)

    for name, bgr_color in [
        ("optimum_wordmark_ivory.png", (214, 231, 239)),
        ("optimum_wordmark_gold.png", (124, 179, 217)),
        ("optimum_wordmark_white.png", (255, 255, 255)),
    ]:
        out = arr_full.copy()
        out[:, :, 0] = bgr_color[0]
        out[:, :, 1] = bgr_color[1]
        out[:, :, 2] = bgr_color[2]
        cv2.imwrite(os.path.join(OUT_DIR, name), out)

    # Extract leftmost pinched-peanut 'o' loop glyph from wordmark
    col_has = np.any(alpha > 20, axis=0)
    # Find first contiguous x-run
    runs = []
    in_run = False
    start = 0
    for x in range(len(col_has)):
        if col_has[x] and not in_run:
            in_run = True
            start = x
        elif not col_has[x] and in_run:
            in_run = False
            runs.append((start, x))
    if in_run:
        runs.append((start, len(col_has)))
    g_x0, g_x1 = runs[0]
    glyph = img[:, g_x0:g_x1]
    gys, gxs = np.where(glyph[:, :, 3] > 20)
    glyph = glyph[gys.min() : gys.max() + 1, gxs.min() : gxs.max() + 1]
    gh, gw = glyph.shape[:2]
    # Resize to 420px wide
    gtw = 420
    gth = int(round(gh * (gtw / float(gw))))
    pil_g = Image.fromarray(cv2.cvtColor(glyph, cv2.COLOR_BGRA2RGBA), mode="RGBA").resize(
        (gtw, gth), Image.Resampling.LANCZOS
    )
    arr_g = cv2.cvtColor(np.array(pil_g), cv2.COLOR_RGBA2BGRA)
    for name, bgr_color in [
        ("optimum_peanut_gold.png", (124, 179, 217)),
        ("optimum_peanut_ivory.png", (214, 231, 239)),
        ("optimum_peanut_white.png", (255, 255, 255)),
    ]:
        out = arr_g.copy()
        out[:, :, 0] = bgr_color[0]
        out[:, :, 1] = bgr_color[1]
        out[:, :, 2] = bgr_color[2]
        cv2.imwrite(os.path.join(OUT_DIR, name), out)
    print(f"Wordmarks & pinched-peanut emblem baked ({tw}x{th}, glyph {gtw}x{gth}).")


def build_qc_sheet(saved_items):
    cols = 4
    cell_w, cell_h = 460, 460
    rows = (len(saved_items) + cols - 1) // cols
    sheet = np.zeros((rows * cell_h, cols * cell_w, 3), dtype=np.uint8)
    crimson_bg = np.array([34, 23, 91], dtype=np.uint8)   # #5B1722 BGR
    obsidian_bg = np.array([9, 7, 5], dtype=np.uint8)     # #050709 BGR

    for idx, (fname, bgra) in enumerate(saved_items):
        r, c = divmod(idx, cols)
        y0, x0 = r * cell_h, c * cell_w
        tile = np.zeros((cell_h, cell_w, 3), dtype=np.uint8)
        tile[:, : cell_w // 2] = crimson_bg
        tile[:, cell_w // 2 :] = obsidian_bg

        ih, iw = bgra.shape[:2]
        scale = min((cell_w - 40) / float(iw), (cell_h - 70) / float(ih))
        nw, nh = max(1, int(round(iw * scale))), max(1, int(round(ih * scale)))
        resized = cv2.resize(bgra, (nw, nh), interpolation=cv2.INTER_AREA)
        ox = (cell_w - nw) // 2
        oy = 46 + (cell_h - 56 - nh) // 2
        a = (resized[:, :, 3:4].astype(np.float32)) / 255.0
        tile[oy : oy + nh, ox : ox + nw] = np.clip(
            resized[:, :, :3].astype(np.float32) * a
            + tile[oy : oy + nh, ox : ox + nw].astype(np.float32) * (1.0 - a),
            0,
            255,
        ).astype(np.uint8)
        cv2.rectangle(tile, (0, 0), (cell_w, 34), (18, 16, 20), -1)
        cv2.putText(
            tile, fname, (12, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (239, 231, 214), 1, cv2.LINE_AA
        )
        sheet[y0 : y0 + cell_h, x0 : x0 + cell_w] = tile

    out_qc = os.path.join(QC_DIR, "checkpoint1_cutouts_audit.jpg")
    cv2.imwrite(out_qc, sheet, [int(cv2.IMWRITE_JPEG_QUALITY), 94])
    print("Saved Checkpoint 1 QC sheet ->", out_qc)


def main():
    print("Starting CPU-safe BiRefNet-general-lite session...")
    sess = create_cpu_session()

    raw_opt_galaxy = extract_matte_from_jpg(SOURCES["opt_galaxy_raw"], sess, strip_neutral_shadow=False)
    raw_soros_galaxy = extract_matte_from_jpg(SOURCES["soros_galaxy_raw"], sess, strip_neutral_shadow=False)
    raw_soros_editorial = extract_matte_from_jpg(SOURCES["soros_editorial_raw"], sess, strip_neutral_shadow=True)

    outputs = [
        # Act I-A: 2D Editorial Stamp Silhouettes
        ("act1_opt_stamp.png", style_2d_editorial_stamp(clean_existing_png(SOURCES["opt_megaphone"]), (239, 231, 214), (200, 66, 69))),
        ("act1_soros_stamp.png", style_2d_editorial_stamp(clean_existing_png(SOURCES["soros_torn_stand"]), (217, 179, 124), (200, 66, 69))),
        # Act I-B: Full-Color 3D Cosmic Zero-G Drift
        ("act1b_opt_float.png", style_3d_cosmic_rim(raw_opt_galaxy)),
        ("act1b_soros_drift.png", style_3d_cosmic_rim(raw_soros_galaxy)),
        # Act II: Moonlit Cyan-Silver Atmospheric Action
        ("act2_opt_leap.png", style_moonlit_cyan_silhouette(clean_existing_png(SOURCES["opt_leap"]))),
        ("act2_soros_dash.png", style_moonlit_cyan_silhouette(clean_existing_png(SOURCES["soros_dash"]))),
        # Act III: Silver-Gelatin Editorial Zine Stickers
        ("act3_opt_editorial.png", style_silver_gelatin_zine_sticker(clean_existing_png(SOURCES["opt_noir_watch"]), border_px=7)),
        ("act3_soros_editorial.png", style_silver_gelatin_zine_sticker(raw_soros_editorial, border_px=7)),
        # Act IV: Crimson-Gold Duotone Postage Stamp & Party Over Earth
        ("act4_soros_stamp.png", style_crimson_gold_duotone(clean_existing_png(SOURCES["soros_peace"]))),
        ("act4_opt_katana.png", style_crimson_gold_duotone(clean_existing_png(SOURCES["opt_katana"]))),
        ("act4_soros_skate.png", style_crimson_gold_duotone(clean_existing_png(SOURCES["soros_skate"]))),
        # Act V: Golden Solar-Eclipse Backlit Duo Finale
        ("act5_opt_finale.png", style_golden_eclipse_backlit(clean_existing_png(SOURCES["opt_shoulder"]))),
        ("act5_soros_finale.png", style_golden_eclipse_backlit(clean_existing_png(SOURCES["soros_katana_draw"]))),
    ]

    for fname, bgra in outputs:
        p = os.path.join(OUT_DIR, fname)
        cv2.imwrite(p, bgra)
        print(f"Wrote {fname}: {bgra.shape[1]}x{bgra.shape[0]}")

    bake_wordmarks_and_emblem()
    build_qc_sheet(outputs)
    print("DONE prep_assets.py!")


if __name__ == "__main__":
    main()
