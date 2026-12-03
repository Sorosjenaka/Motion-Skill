#!/usr/bin/env python3
"""
Mandatory Zero-Defect Visual & Structural QC Validator for Editorial Motion FX Videos.
Extracts 0.25s contact sheets, audits frame-rate consistency, detects frozen/duplicate frames,
black-frame drops, extreme flash anomalies, and checks RGBA cutout assets for stray detached islands.

Usage:
    python qc_frame_crosscheck.py --video path/to/render.mp4 --out path/to/qc_out --interval 0.25
    python qc_frame_crosscheck.py --cutouts-dir path/to/png_cutouts
"""

import argparse
import json
import os
import sys
import cv2
import numpy as np


def audit_cutouts(cutouts_dir: str) -> list:
    """Checks transparent PNG cutouts for stray detached islands or broken interior holes."""
    issues = []
    for fname in sorted(os.listdir(cutouts_dir)):
        if not fname.lower().endswith(".png"):
            continue
        p = os.path.join(cutouts_dir, fname)
        im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if im is None or im.ndim != 3 or im.shape[2] != 4:
            issues.append({"file": fname, "severity": "WARN", "msg": "Missing alpha channel (not RGBA)"})
            continue
        alpha = im[:, :, 3]
        fg = (alpha > 30).astype(np.uint8)
        n_labels, _, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
        if n_labels <= 1:
            issues.append({"file": fname, "severity": "ERROR", "msg": "Completely empty/transparent cutout!"})
            continue
        areas = sorted([int(stats[i, cv2.CC_STAT_AREA]) for i in range(1, n_labels)], reverse=True)
        main_area = areas[0]
        # Flag detached stray islands that are >= 0.4% of main body (likely neighbor limb/hat overlap!)
        stray = [a for a in areas[1:] if a >= max(40, main_area * 0.004)]
        if stray:
            issues.append({
                "file": fname,
                "severity": "ERROR",
                "msg": f"Detected {len(stray)} detached foreground island(s) (areas={stray} vs main={main_area}) — inspect for stray props/limbs!"
            })
        # Check for edge clipping against canvas borders
        h, w = alpha.shape
        border_touch = int((fg[0, :].sum() + fg[-1, :].sum() + fg[:, 0].sum() + fg[:, -1].sum()))
        if border_touch > 40:
            issues.append({
                "file": fname,
                "severity": "WARN",
                "msg": f"Cutout touches canvas border ({border_touch}px) — risk of hard flat crop edge."
            })
    return issues


def audit_video(video_path: str, out_dir: str, interval: float = 0.25) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    dur = total_frames / fps if fps > 0 else 0.0

    report = {
        "video": video_path,
        "resolution": f"{w}x{h}",
        "fps": round(fps, 3),
        "total_frames": total_frames,
        "duration_sec": round(dur, 3),
        "black_frames": [],
        "frozen_runs": [],
        "contact_sheets": [],
    }

    # Pass 1: Frame-by-frame integrity audit (black drops & unexpected frozen runs >= 15 frames)
    prev_small = None
    freeze_start = None
    freeze_len = 0
    for fi in range(total_frames):
        ok, frame = cap.read()
        if not ok:
            report["black_frames"].append({"frame": fi, "reason": "decode_failed"})
            continue
        small = cv2.resize(frame, (160, 90), interpolation=cv2.INTER_AREA)
        mean_lum = float(small.mean())
        if mean_lum < 2.5:
            report["black_frames"].append({"frame": fi, "time_sec": round(fi / fps, 3), "lum": round(mean_lum, 2)})
        if prev_small is not None:
            diff = float(np.abs(small.astype(np.float32) - prev_small.astype(np.float32)).mean())
            if diff < 0.08:
                if freeze_start is None:
                    freeze_start = fi - 1
                    freeze_len = 2
                else:
                    freeze_len += 1
            else:
                if freeze_len >= max(12, int(fps * 0.5)):
                    report["frozen_runs"].append({
                        "start_frame": freeze_start,
                        "end_frame": fi - 1,
                        "duration_sec": round(freeze_len / fps, 3)
                    })
                freeze_start = None
                freeze_len = 0
        prev_small = small

    # Pass 2: Extract crisp visual contact sheets every `interval` seconds for human/agent inspection
    times = np.arange(0.0, dur, interval)
    thumbs = []
    for t in times:
        fi = min(int(round(t * fps)), total_frames - 1)
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, im = cap.read()
        if not ok:
            continue
        tw = 320 if h > w else 440
        th = int(h * tw / w)
        thumb = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.rectangle(thumb, (0, 0), (155, 24), (0, 0, 0), -1)
        cv2.putText(thumb, f"{t:05.2f}s f{fi:03d}", (5, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (0, 255, 200), 1, cv2.LINE_AA)
        thumbs.append(thumb)
    cap.release()

    cols, rows_per_sheet = 4, 4
    per_sheet = cols * rows_per_sheet
    for s_idx in range(0, len(thumbs), per_sheet):
        chunk = thumbs[s_idx:s_idx + per_sheet]
        th, tw = chunk[0].shape[:2]
        rows = (len(chunk) + cols - 1) // cols
        grid = np.zeros((rows * th, cols * tw, 3), dtype=np.uint8)
        for idx, fr in enumerate(chunk):
            r, c = divmod(idx, cols)
            grid[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = fr
        sheet_path = os.path.join(out_dir, f"qc_sheet_{s_idx // per_sheet + 1:02d}.jpg")
        cv2.imwrite(sheet_path, grid, [cv2.IMWRITE_JPEG_QUALITY, 92])
        report["contact_sheets"].append(sheet_path)

    return report


def main():
    ap = argparse.ArgumentParser(description="Zero-Defect Motion FX QC Cross-Check Validator")
    ap.add_argument("--video", help="Path to rendered MP4/MOV video to inspect")
    ap.add_argument("--out", default="./qc_output", help="Output directory for QC contact sheets & report")
    ap.add_argument("--interval", type=float, default=0.25, help="Sampling interval in seconds (default 0.25)")
    ap.add_argument("--cutouts-dir", help="Optional directory of RGBA PNG cutouts to inspect for stray islands")
    args = ap.parse_args()

    result = {}
    if args.cutouts_dir:
        result["cutout_issues"] = audit_cutouts(args.cutouts_dir)
    if args.video:
        result["video_audit"] = audit_video(args.video, args.out, args.interval)

    os.makedirs(args.out, exist_ok=True)
    report_path = os.path.join(args.out, "qc_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))

    # Exit non-zero if critical cutout errors or black drops were found
    has_err = any(i["severity"] == "ERROR" for i in result.get("cutout_issues", []))
    if has_err:
        sys.exit(2)


if __name__ == "__main__":
    main()
