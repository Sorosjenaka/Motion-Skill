#!/usr/bin/env python3
"""
CPU-safe Windows asset prep utilities for cinematic-ui-journal-amv-fx V2:
- repair-matte : Pure-NumPy/Pillow border flood-fill matting for light-colored hands/sleeves on uniform studio walls.
- clean-logo   : Keep largest foreground alpha component & smooth 3D PNG logo rim sparkles.
- master-audio : Extract & master full 48kHz stereo track with look-ahead limiter (< 0 dBFS) via ffmpeg -threads 4.
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter


def cmd_repair_matte(args: argparse.Namespace) -> int:
    img = Image.open(args.input).convert("RGBA")
    raw = np.array(img)
    h, w = raw.shape[:2]
    rgb = raw[:, :, :3].astype(np.float32)

    strip = max(8, min(30, w // 24))
    row_bg = np.median(np.hstack([rgb[:, :strip, :], rgb[:, -strip:, :]]), axis=1)
    diff = np.linalg.norm(rgb - row_bg[:, None, :], axis=2)
    chroma = np.max(rgb, axis=2) - np.min(rgb, axis=2)
    bg_cand = (diff < args.diff_tol) & (chroma < args.chroma_tol)

    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if bg_cand[0, x]:
            visited[0, x] = True
            q.append((0, x))
    for y in range(h):
        if bg_cand[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if bg_cand[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    fg = (~visited).astype(np.uint8) * 255
    eroded = Image.fromarray(fg, "L").filter(ImageFilter.MinFilter(3))
    blurred = eroded.filter(ImageFilter.GaussianBlur(0.9))
    alpha = np.clip((np.array(blurred, dtype=np.float32) - 40.0) * 1.25, 0, 255).astype(np.uint8)

    ys, xs = np.where(alpha > 8)
    if len(ys) == 0:
        print("Error: foreground mask collapsed cleanly to empty.", file=sys.stderr)
        return 1
    out = np.dstack([raw[ys.min():ys.max() + 1, xs.min():xs.max() + 1, :3], alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]])
    out_path = pathlib.Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out, "RGBA").save(out_path)
    print(f"Saved flood-repaired PNG: {out_path} shape={out.shape}")
    return 0


def cmd_clean_logo(args: argparse.Namespace) -> int:
    in_path = pathlib.Path(args.input)
    out_path = pathlib.Path(args.output or args.input)
    rgba = np.array(Image.open(in_path).convert("RGBA"))
    alpha = rgba[:, :, 3]
    fg = alpha > 40
    h, w = fg.shape

    vis = np.zeros((h, w), dtype=bool)
    best_comp: list[tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            if fg[y, x] and not vis[y, x]:
                comp: list[tuple[int, int]] = []
                q: deque[tuple[int, int]] = deque([(y, x)])
                vis[y, x] = True
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and not vis[ny, nx] and fg[ny, nx]:
                            vis[ny, nx] = True
                            q.append((ny, nx))
                if len(comp) > len(best_comp):
                    best_comp = comp

    clean_mask = np.zeros((h, w), dtype=np.uint8)
    for cy, cx in best_comp:
        clean_mask[cy, cx] = 255
    kept_alpha = np.where(clean_mask > 0, alpha, 0)
    a_img = Image.fromarray(kept_alpha, "L").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.75))
    rgba[:, :, 3] = np.clip((np.array(a_img, dtype=np.float32) - 24.0) * 1.25, 0, 255).astype(np.uint8)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(out_path)
    print(f"Cleaned 3D logo saved: {out_path} main_pixels={len(best_comp)} shape={rgba.shape}")
    return 0


def cmd_master_audio(args: argparse.Namespace) -> int:
    out_path = pathlib.Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fade_start = max(0.0, args.duration - args.fade_out)
    af = (
        f"aresample=48000,"
        f"alimiter=limit={args.limit}:attack=3:release=40:level=disabled,"
        f"afade=t=out:st={fade_start:.3f}:d={args.fade_out:.3f}"
    )
    cmd = [
        "ffmpeg", "-y", "-threads", "4",
        "-i", str(args.input), "-vn",
        "-af", af,
        "-t", f"{args.duration:.3f}",
        "-ar", "48000", "-ac", "2", "-b:a", "256k",
        str(out_path),
    ]
    res = subprocess.run(cmd, check=False)
    if res.returncode != 0:
        return res.returncode
    print(f"Mastered 48kHz stereo track: {out_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CPU-safe asset & audio prep for cinematic-ui-journal-amv-fx V2.")
    sub = parser.add_subparsers(dest="subcmd", required=True)

    p_rep = sub.add_parser("repair-matte", help="Flood-fill repair solid studio-wall cutouts (light limbs/hands)")
    p_rep.add_argument("input")
    p_rep.add_argument("output")
    p_rep.add_argument("--diff-tol", type=float, default=12.0)
    p_rep.add_argument("--chroma-tol", type=float, default=12.0)
    p_rep.set_defaults(func=cmd_repair_matte)

    p_logo = sub.add_parser("clean-logo", help="Keep largest foreground island & smooth 3D PNG logo edges")
    p_logo.add_argument("input")
    p_logo.add_argument("output", nargs="?", default=None)
    p_logo.set_defaults(func=cmd_clean_logo)

    p_aud = sub.add_parser("master-audio", help="Extract & normalize full original track to 48kHz stereo MP3")
    p_aud.add_argument("input")
    p_aud.add_argument("output")
    p_aud.add_argument("--duration", type=float, default=29.200)
    p_aud.add_argument("--limit", type=float, default=0.84)
    p_aud.add_argument("--fade-out", type=float, default=0.18)
    p_aud.set_defaults(func=cmd_master_audio)

    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
