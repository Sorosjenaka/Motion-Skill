#!/usr/bin/env python3
"""Prepare crisp RGBA character cutouts, Xerox silhouettes, vinyl hub discs, and dual-background audits."""

import argparse
import glob
import json
import math
import os
import sys
from typing import Dict

import cv2
import numpy as np
from PIL import Image, ImageDraw


def load_clean_rgba(path: str, max_dim: int = 1024) -> np.ndarray:
    """Load RGBA cutout, strip stray floating specks, trim whitespace, add clean padding, and cap dimension."""
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    img = Image.open(path).convert("RGBA")
    arr = np.array(img, dtype=np.uint8)
    alpha = arr[:, :, 3]
    mask = (alpha > 16).astype(np.uint8)
    num, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if num > 1:
        areas = stats[1:, cv2.CC_STAT_AREA]
        max_area = float(np.max(areas)) if len(areas) else 0.0
        clean_mask = np.zeros_like(alpha)
        for idx in range(1, num):
            if stats[idx, cv2.CC_STAT_AREA] >= max(64, max_area * 0.03):
                clean_mask[labels == idx] = 255
        arr[:, :, 3] = np.minimum(alpha, clean_mask)
    ys, xs = np.where(arr[:, :, 3] > 16)
    if len(ys) == 0:
        raise RuntimeError(f"Empty alpha mask in {path}")
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    cropped = arr[y0:y1, x0:x1]
    pad = 16
    h, w = cropped.shape[:2]
    padded = np.zeros((h + pad * 2, w + pad * 2, 4), dtype=np.uint8)
    padded[pad : pad + h, pad : pad + w] = cropped
    ph, pw = padded.shape[:2]
    if max(ph, pw) > max_dim:
        sc = max_dim / float(max(ph, pw))
        nw, nh = max(1, int(round(pw * sc))), max(1, int(round(ph * sc)))
        padded = np.array(Image.fromarray(padded).resize((nw, nh), Image.LANCZOS))
    return padded


def make_halftone_silhouette(rgba: np.ndarray) -> np.ndarray:
    """Generate high-contrast 1980s Xerox espresso ink + cream rim silhouette for Module 3 walk strips."""
    rgb = rgba[:, :, :3].astype(np.float32)
    alpha = rgba[:, :, 3]
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    sil = np.zeros_like(rgba)
    sil[:, :, 0] = 30
    sil[:, :, 1] = 23
    sil[:, :, 2] = 18
    bright = lum > 152
    sil[bright, 0] = 224
    sil[bright, 1] = 223
    sil[bright, 2] = 224
    mid = (lum > 125) & (lum <= 152)
    sil[mid, 0] = 167
    sil[mid, 1] = 76
    sil[mid, 2] = 47
    sil[:, :, 3] = alpha
    return sil


def make_circular_disc(rgba: np.ndarray, size: int = 512) -> np.ndarray:
    """Create upper-bust square crop inside circular ochre hub with cream border for Module 4 turntable."""
    h, w = rgba.shape[:2]
    crop_h = max(int(round(h * 0.62)), min(h, int(round(w * 1.05))))
    upper = Image.fromarray(rgba[:crop_h, :])
    bg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    inner = Image.new("RGBA", (size, size), (205, 131, 52, 255))

    uw, uh = upper.size
    sc = (size * 0.92) / float(max(uw, uh))
    rw, rh = max(1, int(round(uw * sc))), max(1, int(round(uh * sc)))
    resized = upper.resize((rw, rh), Image.LANCZOS)
    ox = (size - rw) // 2
    oy = max(0, (size - rh) // 2 + int(size * 0.03))
    inner.alpha_composite(resized, (ox, oy))

    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    margin = max(8, int(round(size * 14 / 512)))
    draw.ellipse((margin, margin, size - margin, size - margin), fill=255)
    bg.paste(inner, (0, 0), mask)

    ring_draw = ImageDraw.Draw(bg)
    ring_width = max(4, int(round(size * 12 / 512)))
    ring_draw.ellipse((margin, margin, size - margin, size - margin), outline=(224, 223, 224, 255), width=ring_width)
    return np.array(bg, dtype=np.uint8)


def save_audit_sheet(out_dir: str, names: list[str], audit_out: str) -> str:
    """Render an Ochre (#CD8334) and Parchment (#CECBBF) checkerboard audit sheet of generated cutouts."""
    cols = 4
    cell = 280
    rows = max(1, math.ceil(len(names) / float(cols)))
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (205, 131, 52, 255))
    draw = ImageDraw.Draw(sheet)
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 1:
                draw.rectangle((c * cell, r * cell, (c + 1) * cell, (r + 1) * cell), fill=(206, 203, 191, 255))
    for i, name in enumerate(names):
        r, c = divmod(i, cols)
        p = os.path.join(out_dir, f"{name}.png")
        im = Image.open(p).convert("RGBA")
        im.thumbnail((cell - 28, cell - 46), Image.LANCZOS)
        ox = c * cell + (cell - im.width) // 2
        oy = r * cell + (cell - 20 - im.height) // 2
        sheet.alpha_composite(im, (ox, oy))
        draw.text((c * cell + 14, (r + 1) * cell - 24), name.upper(), fill=(26, 20, 16, 255))
    os.makedirs(os.path.dirname(os.path.abspath(audit_out)), exist_ok=True)
    sheet.convert("RGB").save(audit_out)
    return audit_out


def resolve_sources(input_dir: str | None, manifest: str | None) -> Dict[str, str]:
    """Collect pose stem -> source PNG paths from either a directory scan or JSON manifest."""
    sources: Dict[str, str] = {}
    if manifest:
        with open(manifest, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            raise ValueError("--manifest JSON must map pose stem names to file paths.")
        for stem, path in data.items():
            sources[str(stem)] = os.path.abspath(str(path))
        return sources

    if not input_dir or not os.path.isdir(input_dir):
        raise FileNotFoundError(f"Input directory not found: {input_dir}")
    for path in sorted(glob.glob(os.path.join(input_dir, "*.png"))):
        base = os.path.splitext(os.path.basename(path))[0]
        if base.endswith("_sil") or base.endswith("_disc") or "audit" in base.lower():
            continue
        sources[base] = os.path.abspath(path)
    return sources


def main() -> int:
    """CLI entrypoint for batch retro-vinyl character pose preparation."""
    parser = argparse.ArgumentParser(
        description="Prepare retro-vinyl clean cutouts, silhouettes (_sil.png), vinyl hub discs (_disc.png), and dual-background audit sheets."
    )
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--input-dir", help="Directory containing source transparent PNG cutouts (supports multi-pose naming).")
    src_group.add_argument("--manifest", help="Path to JSON mapping pose stems (e.g. soros_editorial) to source PNG paths.")
    parser.add_argument("--out-dir", required=True, help="Output directory for prepared <pose>.png, _sil.png, and _disc.png assets.")
    parser.add_argument("--audit-out", default=None, help="Output path for dual-background audit sheet (defaults inside --out-dir).")
    parser.add_argument("--max-dim", type=int, default=1024, help="Maximum pixel dimension for cleaned cutouts (default: 1024).")
    parser.add_argument("--disc-size", type=int, default=512, help="Square resolution for _disc.png vinyl hub portraits (default: 512).")
    args = parser.parse_args()

    sources = resolve_sources(args.input_dir, args.manifest)
    if not sources:
        print(json.dumps({"error": "No input PNG assets discovered."}), file=sys.stderr)
        return 1

    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    audit_out = os.path.abspath(args.audit_out) if args.audit_out else os.path.join(out_dir, "vinyl_cutout_audit.png")

    generated = []
    for name, src in sources.items():
        clean = load_clean_rgba(src, max_dim=args.max_dim)
        sil = make_halftone_silhouette(clean)
        disc = make_circular_disc(clean, size=args.disc_size)
        Image.fromarray(clean).save(os.path.join(out_dir, f"{name}.png"))
        Image.fromarray(sil).save(os.path.join(out_dir, f"{name}_sil.png"))
        Image.fromarray(disc).save(os.path.join(out_dir, f"{name}_disc.png"))
        generated.append(name)

    audit_path = save_audit_sheet(out_dir, generated, audit_out)
    print(json.dumps({"generated_poses": generated, "total_pngs": len(generated) * 3, "out_dir": out_dir, "audit_sheet": audit_path}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
