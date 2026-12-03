#!/usr/bin/env python3
"""CPU-safe BiRefNet cutout, RGB edge decontamination, white die-cut sticker & 1-bit Bayer dither CLI."""

import argparse
import gc
import glob
import math
import os
from typing import List

import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw
from rembg import new_session, remove


def keep_clean_components(alpha: np.ndarray, min_rel_area: float = 0.06) -> np.ndarray:
    """Retain significant foreground components without blind hole-filling under hats or arms."""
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
    """Replace semi-transparent fringe RGB with nearest opaque interior color to prevent studio halos."""
    out = bgra.copy()
    a = out[:, :, 3]
    solid = (a >= solid_thresh).astype(np.uint8)
    if np.count_nonzero(solid) == 0:
        return out
    inv = (1 - solid).astype(np.uint8)
    dist, labels = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys_src, xs_src = np.where(solid > 0)
    edge = (a > 0) & (a < solid_thresh) & (dist <= 6.5)
    ys_e, xs_e = np.where(edge)
    if len(ys_e) > 0:
        idx = labels[ys_e, xs_e] - 1
        valid = (idx >= 0) & (idx < len(ys_src))
        out[ys_e[valid], xs_e[valid], :3] = out[ys_src[idx[valid]], xs_src[idx[valid]], :3]
    return out


def crop_pad_cap_bgra(bgra: np.ndarray, pad: int = 16, max_dim: int = 1024) -> np.ndarray:
    """Crop to visible alpha bounds, add uniform padding, and cap max dimension."""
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


def rembg_matte_bgr(bgr: np.ndarray, session, trim_px: int = 1, min_rel_area: float = 0.06) -> np.ndarray:
    """Run low-RAM CPU BiRefNet matting without binary_fill_holes so enclosed pockets stay transparent."""
    pil_rgb = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), mode="RGB")
    out_pil = remove(pil_rgb, session=session, post_process_mask=True)
    alpha = np.array(out_pil.convert("RGBA"))[:, :, 3].copy()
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


def make_sticker_bgra(bgra: np.ndarray, white_px: int = 10, black_px: int = 3) -> np.ndarray:
    """Add crisp black hairline inner rim + smooth white die-cut outer sticker contour."""
    margin = white_px + black_px + 6
    h, w = bgra.shape[:2]
    canvas = np.zeros((h + margin * 2, w + margin * 2, 4), dtype=np.uint8)
    canvas[margin : margin + h, margin : margin + w] = bgra

    alpha_bin = (canvas[:, :, 3] > 120).astype(np.uint8) * 255
    k_black = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (black_px * 2 + 1, black_px * 2 + 1))
    k_white = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE, ((black_px + white_px) * 2 + 1, (black_px + white_px) * 2 + 1)
    )
    black_mask = cv2.dilate(alpha_bin, k_black)
    white_mask = cv2.dilate(alpha_bin, k_white)

    sticker = np.zeros_like(canvas)
    white_soft = cv2.GaussianBlur(white_mask, (3, 3), 0.45)
    sticker[:, :, 0:3] = 255
    sticker[:, :, 3] = white_soft

    inner_rim = black_mask > 128
    sticker[inner_rim, 0:3] = 0
    sticker[inner_rim, 3] = 255

    fg_a = canvas[:, :, 3:4].astype(np.float32) / 255.0
    out_rgb = canvas[:, :, :3].astype(np.float32) * fg_a + sticker[:, :, :3].astype(np.float32) * (1.0 - fg_a)
    out_a = np.maximum(sticker[:, :, 3], canvas[:, :, 3])
    sticker[:, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    sticker[:, :, 3] = out_a
    return crop_pad_cap_bgra(sticker, pad=12, max_dim=1024)


def make_bayer_dither_bgra(bgra: np.ndarray, block_size: int = 3) -> np.ndarray:
    """Convert RGBA cutout into 1-bit 4x4 Bayer ordered-dither bitmap for Act 1 Bauhaus blocks."""
    h, w = bgra.shape[:2]
    b, g, r, a = cv2.split(bgra)
    lum = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.float32)
    lum = np.clip((lum - 115.0) * 1.45 + 128.0, 0, 255) / 255.0
    bayer4 = (
        np.array(
            [
                [0, 8, 2, 10],
                [12, 4, 14, 6],
                [3, 11, 1, 9],
                [15, 7, 13, 5],
            ],
            dtype=np.float32,
        )
        + 0.5
    ) / 16.0
    ys = (np.arange(h) // max(1, block_size)) % 4
    xs = (np.arange(w) // max(1, block_size)) % 4
    bits = (lum > bayer4[np.ix_(ys, xs)]).astype(np.uint8) * 255
    out = np.zeros_like(bgra)
    out[:, :, 0] = bits
    out[:, :, 1] = bits
    out[:, :, 2] = bits
    out[:, :, 3] = np.where(a > 120, 255, 0).astype(np.uint8)
    return out


def save_multi_bg_audit(png_paths: List[str], out_path: str) -> str:
    """Render composite proof sheet across Void Black, Hot Magenta & Signal Yellow."""
    cols = min(5, max(1, len(png_paths)))
    cell = 260
    rows = max(1, math.ceil(len(png_paths) / float(cols)))
    bgs = [(0, 0, 0, 255), (224, 0, 66, 255), (246, 198, 15, 255)]
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (0, 0, 0, 255))
    draw = ImageDraw.Draw(sheet)

    for r in range(rows):
        for c in range(cols):
            bg = bgs[(r + c) % len(bgs)]
            draw.rectangle((c * cell, r * cell, (c + 1) * cell, (r + 1) * cell), fill=bg)

    for idx, path in enumerate(png_paths):
        r, c = divmod(idx, cols)
        im = Image.open(path).convert("RGBA")
        im.thumbnail((cell - 24, cell - 42), Image.Resampling.LANCZOS)
        ox = c * cell + (cell - im.width) // 2
        oy = r * cell + (cell - 22 - im.height) // 2
        sheet.alpha_composite(im, (ox, oy))
        bg = bgs[(r + c) % len(bgs)]
        txt_col = (0, 0, 0, 255) if bg == (246, 198, 15, 255) else (255, 255, 255, 255)
        stem = os.path.splitext(os.path.basename(path))[0]
        draw.text((c * cell + 10, (r + 1) * cell - 22), stem.upper(), fill=txt_col)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.convert("RGB").save(out_path)
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare Bauhaus Dither cutouts, white stickers & 1-bit Bayer variants.")
    parser.add_argument("--input-dir", required=True, help="Directory of raw JPG/PNG studio character renders.")
    parser.add_argument("--output-dir", required=True, help="Destination directory for clean PNG / _sticker / _dither.")
    parser.add_argument("--audit-out", default="", help="Optional path for Void Black/Magenta/Yellow QA contact sheet.")
    parser.add_argument("--already-matted", action="store_true", help="Skip BiRefNet matting if inputs already have alpha.")
    parser.add_argument("--dither", action="store_true", help="Also emit _dither.png 1-bit Bayer variants.")
    parser.add_argument("--white-px", type=int, default=10, help="White die-cut border width (default 10).")
    parser.add_argument("--black-px", type=int, default=3, help="Inner black rim width (default 3).")
    parser.add_argument("--dither-block", type=int, default=3, help="Bayer pixel block size (default 3).")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    patterns = ("*.png", "*.jpg", "*.jpeg", "*.webp")
    files = sorted(p for pat in patterns for p in glob.glob(os.path.join(args.input_dir, pat)))
    if not files:
        raise FileNotFoundError(f"No image files found in {args.input_dir}")

    session = None
    if not args.already_matted:
        so = ort.SessionOptions()
        so.enable_cpu_mem_arena = False
        so.enable_mem_pattern = False
        so.intra_op_num_threads = 2
        session = new_session("birefnet-general-lite", sess_opts=so, providers=["CPUExecutionProvider"])

    sticker_outputs: List[str] = []
    for src in files:
        stem = os.path.splitext(os.path.basename(src))[0]
        if stem.endswith(("_sticker", "_dither")):
            continue
        if args.already_matted:
            bgra = cv2.imread(src, cv2.IMREAD_UNCHANGED)
            if bgra is None or bgra.shape[2] < 4:
                raise RuntimeError(f"Input missing alpha channel: {src}")
            clean = crop_pad_cap_bgra(decontaminate_edges_rgba(bgra), pad=16, max_dim=1024)
        else:
            bgr = cv2.imread(src, cv2.IMREAD_COLOR)
            if bgr is None:
                raise RuntimeError(f"Failed to read {src}")
            clean = rembg_matte_bgr(bgr, session=session, trim_px=1)

        clean_path = os.path.join(args.output_dir, f"{stem}.png")
        sticker_path = os.path.join(args.output_dir, f"{stem}_sticker.png")
        Image.fromarray(cv2.cvtColor(clean, cv2.COLOR_BGRA2RGBA)).save(clean_path)

        sticker = make_sticker_bgra(clean, white_px=args.white_px, black_px=args.black_px)
        Image.fromarray(cv2.cvtColor(sticker, cv2.COLOR_BGRA2RGBA)).save(sticker_path)
        sticker_outputs.append(sticker_path)

        if args.dither:
            dither = make_bayer_dither_bgra(clean, block_size=args.dither_block)
            dither_path = os.path.join(args.output_dir, f"{stem}_dither.png")
            Image.fromarray(cv2.cvtColor(dither, cv2.COLOR_BGRA2RGBA)).save(dither_path)

        gc.collect()

    if args.audit_out and sticker_outputs:
        save_multi_bg_audit(sticker_outputs, args.audit_out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
