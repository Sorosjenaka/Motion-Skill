import argparse
import os
import cv2
import numpy as np
from PIL import Image


def parse_hex_rgb(hex_color: str) -> tuple[int, int, int]:
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Expected 6-digit hex color (e.g. #0044E5), got '{hex_color}'")
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def derive_duotone_stops(mid_rgb: tuple[int, int, int]) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
    """Derive deep ink shadow and bright paper highlight around a target mid-tone RGB."""
    r, g, b = mid_rgb
    shadow = (max(2, int(r * 0.14)), max(6, int(g * 0.18)), max(16, int(b * 0.42)))
    highlight = (min(255, int(232 + r * 0.08)), min(255, int(236 + g * 0.08)), min(255, int(242 + b * 0.05)))
    return shadow, mid_rgb, highlight


def clean_alpha_pad(rgba: np.ndarray, pad: int = 24) -> np.ndarray:
    """Pad transparent margin, shave 1px halo fringe, and drop detached stray alpha islands."""
    h, w = rgba.shape[:2]
    padded = np.zeros((h + 2 * pad, w + 2 * pad, 4), dtype=np.uint8)
    padded[pad:pad + h, pad:pad + w] = rgba
    alpha = padded[:, :, 3]

    alpha = np.where(alpha < 28, 0, alpha).astype(np.uint8)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    eroded = cv2.erode(alpha, kernel, iterations=1)
    alpha = cv2.GaussianBlur(eroded, (3, 3), 0.45)
    alpha = np.where(alpha < 24, 0, alpha).astype(np.uint8)

    fg = (alpha > 30).astype(np.uint8)
    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if n_labels > 1:
        areas = [int(stats[i, cv2.CC_STAT_AREA]) for i in range(1, n_labels)]
        max_area = max(areas)
        keep_mask = np.zeros_like(alpha, dtype=bool)
        for i in range(1, n_labels):
            if stats[i, cv2.CC_STAT_AREA] >= max_area * 0.003:
                keep_mask |= (labels == i)
        alpha = np.where(keep_mask, alpha, 0).astype(np.uint8)

    padded[:, :, 3] = alpha
    return padded


def make_halftone_cutout(src_path: str, dst_path: str, dot_period: int = 7, pad: int = 24) -> None:
    im = cv2.imread(src_path, cv2.IMREAD_UNCHANGED)
    if im is None or im.shape[2] != 4:
        raise RuntimeError(f"Expected 4-channel RGBA PNG at {src_path}")
    im = clean_alpha_pad(im, pad=pad)
    h, w = im.shape[:2]
    b, g, r, a = cv2.split(im)
    gray = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.float32)
    gray_norm = np.clip((gray - 42.0) / 175.0, 0.0, 1.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx + yy) * 0.70710678
    v = (-xx + yy) * 0.70710678
    screen = 0.5 + 0.25 * (
        np.cos(2.0 * np.pi * u / dot_period) + np.cos(2.0 * np.pi * v / dot_period)
    )
    bw = np.where(gray_norm > screen * 0.92 + 0.04, 1.0, 0.0)
    bw = np.where(gray_norm < 0.16, 0.0, bw)
    bw = np.where(gray_norm > 0.84, 1.0, bw)

    bw_aa = cv2.GaussianBlur(bw.astype(np.float32), (3, 3), 0.55)
    out_r = np.clip(10 + bw_aa * (246 - 10), 0, 255).astype(np.uint8)
    out_g = np.clip(12 + bw_aa * (248 - 12), 0, 255).astype(np.uint8)
    out_b = np.clip(18 + bw_aa * (252 - 18), 0, 255).astype(np.uint8)

    cv2.imwrite(dst_path, cv2.merge([out_b, out_g, out_r, a]))


def make_duotone_cutout(
    src_path: str,
    dst_path: str,
    mid_rgb: tuple[int, int, int],
    pad: int = 24,
) -> None:
    shadow_rgb, mid_rgb, hi_rgb = derive_duotone_stops(mid_rgb)
    im = cv2.imread(src_path, cv2.IMREAD_UNCHANGED)
    if im is None:
        raise RuntimeError(f"Failed to read image at {src_path}")

    has_alpha = im.ndim == 3 and im.shape[2] == 4
    if has_alpha:
        im = clean_alpha_pad(im, pad=pad)
        b, g, r, a = cv2.split(im)
    else:
        pil_im = Image.open(src_path).convert("RGBA")
        bg = Image.new("RGBA", pil_im.size, (238, 238, 240, 255))
        comp = np.array(Image.alpha_composite(bg, pil_im).convert("RGB"))
        r, g, b = comp[:, :, 0], comp[:, :, 1], comp[:, :, 2]
        a = np.full(r.shape, 255, dtype=np.uint8)

    lum = np.clip((0.299 * r + 0.587 * g + 0.114 * b) / 255.0, 0.0, 1.0)
    lum = np.clip((lum - 0.12) / 0.78, 0.0, 1.0)
    lum = lum * lum * (3.0 - 2.0 * lum)

    t1 = np.clip(lum * 2.0, 0.0, 1.0)
    t2 = np.clip((lum - 0.5) * 2.0, 0.0, 1.0)

    out_rgb = np.zeros((lum.shape[0], lum.shape[1], 3), dtype=np.uint8)
    for c in range(3):
        low = shadow_rgb[c] + t1 * (mid_rgb[c] - shadow_rgb[c])
        high = mid_rgb[c] + t2 * (hi_rgb[c] - mid_rgb[c])
        out_rgb[:, :, c] = np.clip(np.where(lum < 0.5, low, high), 0, 255).astype(np.uint8)

    if has_alpha:
        out_bgr = cv2.cvtColor(out_rgb, cv2.COLOR_RGB2BGR)
        cv2.imwrite(dst_path, np.dstack([out_bgr, a]))
    else:
        Image.fromarray(out_rgb, mode="RGB").save(dst_path, optimize=True)


def make_sticker_from_halftone(halftone_path: str, dst_path: str, border_px: int = 17) -> None:
    im = cv2.imread(halftone_path, cv2.IMREAD_UNCHANGED)
    if im is None or im.shape[2] != 4:
        raise RuntimeError(f"Expected RGBA halftone at {halftone_path}")
    alpha = im[:, :, 3]
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (border_px, border_px))
    dilated = cv2.dilate(alpha, k, iterations=1)
    sticker = np.zeros_like(im)
    sticker[:, :, 0:3] = 250
    sticker[:, :, 3] = dilated

    alpha_f = (alpha.astype(np.float32) / 255.0)[:, :, None]
    sticker[:, :, 0:3] = np.clip(
        im[:, :, 0:3].astype(np.float32) * alpha_f
        + sticker[:, :, 0:3].astype(np.float32) * (1.0 - alpha_f),
        0,
        255,
    ).astype(np.uint8)
    cv2.imwrite(dst_path, sticker)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Bake spotless ZRESIN halftone, duotone, and die-cut sticker RGBA cutouts with halo/island cleanup."
    )
    parser.add_argument("--input", required=True, help="Source character/portrait PNG (RGBA preferred)")
    parser.add_argument("--out-dir", required=True, help="Output folder for baked PNG cutouts")
    parser.add_argument(
        "--mode",
        choices=["halftone", "duotone", "sticker", "all"],
        default="all",
        help="Which cutout variants to generate (default: all)",
    )
    parser.add_argument("--tint", default="#0044E5", help="Hex tint color for duotone mode (default: #0044E5)")
    parser.add_argument("--dot-period", type=int, default=7, help="Halftone screen cell size in px (default: 7)")
    parser.add_argument("--pad", type=int, default=24, help="Transparent edge safety padding in px (default: 24)")
    parser.add_argument("--name", default=None, help="Output base filename (defaults to input stem)")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    stem = args.name or os.path.splitext(os.path.basename(args.input))[0]
    tint_rgb = parse_hex_rgb(args.tint)

    halftone_path = os.path.join(args.out_dir, f"{stem}_halftone.png")
    if args.mode in ("halftone", "sticker", "all"):
        make_halftone_cutout(args.input, halftone_path, dot_period=args.dot_period, pad=args.pad)
        print(f"Wrote halftone -> {halftone_path}")

    if args.mode in ("sticker", "all"):
        sticker_path = os.path.join(args.out_dir, f"{stem}_sticker.png")
        make_sticker_from_halftone(halftone_path, sticker_path)
        print(f"Wrote sticker  -> {sticker_path}")

    if args.mode in ("duotone", "all"):
        duotone_path = os.path.join(args.out_dir, f"{stem}_duotone.png")
        make_duotone_cutout(args.input, duotone_path, mid_rgb=tint_rgb, pad=args.pad)
        print(f"Wrote duotone  -> {duotone_path}")


if __name__ == "__main__":
    main()
