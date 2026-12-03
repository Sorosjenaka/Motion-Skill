#!/usr/bin/env python3
"""
Reusable Asset Cleanup & Matting Utility for `acid-lime-bento-zine-amv-3d-fx` V2.

Modes:
  1. --sword <in.png> <out.png>
     Removes dark-background matting fringe flecks along glowing neon-green/cyan weapon edges
     while mathematically enforcing `alpha_out <= alpha_orig` (never fills transparent interior gaps).

  2. --matte <in.jpg|png> <out.png> [--keep-wing-gap]
     Low-memory CPU BiRefNet matting (`enable_cpu_mem_arena=False`) with automatic interior
     body hole sealing (prevents bright silver duct-tape/white highlight punch-through) and
     bottom studio floor-shadow blob trimming.
"""
import argparse
import os
from collections import deque
import numpy as np
from PIL import Image, ImageFilter


def clean_sword_strict(in_path: str, out_path: str) -> None:
    im = Image.open(in_path).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]

    alpha_bin = Image.fromarray((a < 40).astype(np.uint8) * 255)
    near_bg = np.array(alpha_bin.filter(ImageFilter.MaxFilter(9))) > 0
    near_bg_tight = np.array(alpha_bin.filter(ImageFilter.MaxFilter(5))) > 0
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    is_green_glow = (g > r + 18) & (g > b + 8)
    green_dilated = (
        np.array(
            Image.fromarray((is_green_glow & (a > 120)).astype(np.uint8) * 255).filter(
                ImageFilter.MaxFilter(13)
            )
        )
        > 0
    )

    bad_blade_fringe = near_bg & green_dilated & (lum < 115) & (a > 0)
    bad_outer_halo = near_bg_tight & (a > 0) & (a < 210) & (lum < 85)

    arr_clean = arr.copy()
    arr_clean[bad_blade_fringe, 3] = 0.0
    arr_clean[bad_outer_halo, 3] = 0.0

    # Decontaminate remaining semi-transparent neon blade edge RGB
    semi_green_edge = near_bg & green_dilated & (arr_clean[:, :, 3] > 0) & (arr_clean[:, :, 3] < 245)
    arr_clean[semi_green_edge, 0] = np.maximum(arr_clean[semi_green_edge, 0], 155.0)
    arr_clean[semi_green_edge, 1] = np.maximum(arr_clean[semi_green_edge, 1], 248.0)
    arr_clean[semi_green_edge, 2] = np.maximum(arr_clean[semi_green_edge, 2], 145.0)

    cleaned_a = Image.fromarray(np.clip(arr_clean[:, :, 3], 0, 255).astype(np.uint8))
    smooth_a = np.array(cleaned_a.filter(ImageFilter.GaussianBlur(radius=0.8)), dtype=np.float32)
    mask_blend = near_bg & green_dilated & (a > 40)
    arr_clean[mask_blend, 3] = np.where(arr_clean[mask_blend, 3] < 230, smooth_a[mask_blend], arr_clean[mask_blend, 3])

    # Mathematical invariant: never turn previously transparent pixels opaque
    arr_clean[:, :, 3] = np.minimum(arr_clean[:, :, 3], a)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    Image.fromarray(np.clip(arr_clean, 0, 255).astype(np.uint8), "RGBA").save(out_path)
    print(f"[SWORD] Cleaned {in_path} -> {out_path} (removed {int(bad_blade_fringe.sum())} blade fringe px)")


def matte_vehicle_birefnet(in_path: str, out_path: str, keep_wing_gap: bool = False) -> None:
    import onnxruntime as ort
    from rembg import remove, new_session

    im = Image.open(in_path).convert("RGBA")
    so = ort.SessionOptions()
    so.enable_cpu_mem_arena = False
    so.enable_mem_pattern = False
    so.intra_op_num_threads = 8
    sess = new_session("birefnet-general-lite", sess_opts=so)
    cut = remove(im, session=sess)

    arr = np.array(cut, dtype=np.float32)
    raw_arr = np.array(im, dtype=np.float32)
    ch_h, ch_w = arr.shape[:2]

    # Flood-fill background from outer border so enclosed interior highlights (tape/chrome) stay 100% opaque
    is_bg = arr[:, :, 3] < 80
    vis = np.zeros((ch_h, ch_w), dtype=bool)
    q = deque()
    for x in range(ch_w):
        if is_bg[0, x]:
            vis[0, x] = True
            q.append((0, x))
        if is_bg[ch_h - 1, x]:
            vis[ch_h - 1, x] = True
            q.append((ch_h - 1, x))
    for y in range(ch_h):
        if is_bg[y, 0]:
            vis[y, 0] = True
            q.append((y, 0))
        if is_bg[y, ch_w - 1]:
            vis[y, ch_w - 1] = True
            q.append((y, ch_w - 1))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < ch_h and 0 <= nx < ch_w and not vis[ny, nx] and is_bg[ny, nx]:
                vis[ny, nx] = True
                q.append((ny, nx))

    arr[:, :, :3] = raw_arr[:, :, :3]
    hole_mask = (~vis) & is_bg
    if keep_wing_gap:
        hole_mask[: int(ch_h * 0.42), int(ch_w * 0.68) :] = False
    arr[hole_mask, 3] = 255.0

    # Trim residual pale floor shadow along bottom edge & gently decontaminate outer white studio fringe
    semi = (arr[:, :, 3] > 0) & (arr[:, :, 3] < 215)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    chroma = np.max(arr[:, :, :3], axis=2) - np.min(arr[:, :, :3], axis=2)
    bottom_band = np.zeros((ch_h, ch_w), dtype=bool)
    bottom_band[int(ch_h * 0.62) :, :] = True
    shadow_blob = bottom_band & (arr[:, :, 3] < 235) & (chroma < 16) & (lum > 110)
    arr[shadow_blob, 3] = 0.0
    arr[semi, :3] = np.clip(arr[semi, :3] * 0.80, 0, 255)

    cut_clean = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    ys, xs = np.where(arr[:, :, 3] > 25)
    pad = 12
    x0, x1 = max(0, xs.min() - pad), min(ch_w, xs.max() + pad)
    y0, y1 = max(0, ys.min() - pad), min(ch_h, ys.max() + pad)
    cut_final = cut_clean.crop((x0, y0, x1, y1))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    cut_final.save(out_path)
    print(f"[MATTE] Saved {out_path} {cut_final.size}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--sword", nargs=2, metavar=("IN_PNG", "OUT_PNG"))
    g.add_argument("--matte", nargs=2, metavar=("IN_IMG", "OUT_PNG"))
    p.add_argument("--keep-wing-gap", action="store_true")
    args = p.parse_args()
    if args.sword:
        clean_sword_strict(args.sword[0], args.sword[1])
    else:
        matte_vehicle_birefnet(args.matte[0], args.matte[1], keep_wing_gap=args.keep_wing_gap)
