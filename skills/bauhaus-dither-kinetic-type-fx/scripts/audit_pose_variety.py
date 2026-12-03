#!/usr/bin/env python3
"""Pre-render multi-pose diversity audit for Bauhaus Dither & 3D Sticker Remotion compositions."""

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Tuple

HERO_PROP_NAMES = (
    "miniLeft",
    "miniRight",
    "hero",
    "depthHero",
    "zineHero",
    "gridHero",
    "insetHero",
    "sunburstHero",
    "punchHero",
    "finderHero",
    "centerDisc",
    "orbitDisc",
)

GENERIC_SUFFIX_PATTERN = re.compile(
    r"_(sticker|dither|disc|sil|mask)$",
    re.IGNORECASE,
)


def normalize_asset_and_character(raw_asset: str) -> Tuple[str, str]:
    """Return (canonical_pose_stem, base_character) grouped cleanly by first underscore token."""
    stem = os.path.splitext(os.path.basename(raw_asset.strip()))[0]
    pose_asset = stem
    while True:
        stripped = GENERIC_SUFFIX_PATTERN.sub("", pose_asset)
        if stripped == pose_asset:
            break
        pose_asset = stripped
    base_char = pose_asset.split("_")[0].lower()
    return pose_asset, base_char


def extract_from_tsx(tsx_text: str) -> List[Tuple[str, str, str]]:
    """Extract ordered (shot_id, prop_name, asset_stem) tuples from a Remotion TSX composition."""
    seq_splits = re.split(r"<Sequence\b", tsx_text)
    events: List[Tuple[str, str, str]] = []
    prop_pattern = re.compile(
        r"\b(" + "|".join(HERO_PROP_NAMES) + r")\s*(?:=|:)\s*[\"']([A-Za-z0-9_.\-/]+)[\"']"
    )
    for idx, block in enumerate(seq_splits[1:], start=1):
        shot_match = re.search(r"BAUHAUS_SHOTS\.([A-Za-z0-9_]+)", block)
        shot_id = shot_match.group(1) if shot_match else f"shot_{idx:02d}"
        for prop_name, asset_val in prop_pattern.findall(block):
            events.append((shot_id, prop_name, asset_val))
    if not events:
        for prop_name, asset_val in prop_pattern.findall(tsx_text):
            events.append(("composition", prop_name, asset_val))
    return events


def extract_from_manifest(manifest_obj: Any) -> List[Tuple[str, str, str]]:
    """Extract ordered (shot_id, prop_name, asset_stem) tuples from a JSON shot manifest."""
    shots = manifest_obj.get("shots", manifest_obj) if isinstance(manifest_obj, dict) else manifest_obj
    if not isinstance(shots, list):
        raise ValueError("Manifest JSON must contain a list of shots or {'shots': [...]}.")
    events: List[Tuple[str, str, str]] = []
    for idx, shot in enumerate(shots, start=1):
        if not isinstance(shot, dict):
            continue
        shot_id = str(shot.get("id") or shot.get("shot") or f"shot_{idx:02d}")
        props = shot.get("props", shot)
        if not isinstance(props, dict):
            continue
        for key in HERO_PROP_NAMES:
            val = props.get(key)
            if isinstance(val, str) and val.strip():
                events.append((shot_id, key, val.strip()))
    return events


def analyze_pose_variety(events: List[Tuple[str, str, str]]) -> Dict[str, Any]:
    """Flag static pose reuse (>50% dominance) or adjacent repeated poses across acts."""
    by_char: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for shot_id, prop_name, raw_asset in events:
        pose_asset, base_char = normalize_asset_and_character(raw_asset)
        by_char[base_char].append({"shot": shot_id, "prop": prop_name, "asset": raw_asset, "pose": pose_asset})

    summary: Dict[str, Any] = {}
    warnings: List[str] = []

    for char in sorted(by_char.keys()):
        items = by_char[char]
        poses = [it["pose"] for it in items]
        counts = Counter(poses)
        total = len(items)
        unique_count = len(counts)
        top_pose, top_count = counts.most_common(1)[0]
        dominance = top_count / float(total)

        adjacent_repeats = []
        for idx in range(1, len(items)):
            prev_it, curr_it = items[idx - 1], items[idx]
            if prev_it["shot"] != curr_it["shot"] and prev_it["pose"] == curr_it["pose"]:
                adjacent_repeats.append(f"{prev_it['shot']}->{curr_it['shot']} ({curr_it['pose']})")

        char_issues = []
        if total >= 2 and dominance > 0.5:
            char_issues.append(
                f"Static pose reuse: '{char}' uses '{top_pose}' in {top_count}/{total} appearances ({dominance * 100:.0f}% > 50%)."
            )
        if adjacent_repeats:
            char_issues.append(f"Back-to-back identical pose for '{char}': {', '.join(adjacent_repeats)}.")

        warnings.extend(char_issues)
        summary[char] = {
            "total_appearances": total,
            "unique_poses": unique_count,
            "pose_counts": dict(counts),
            "top_pose_share": round(dominance, 3),
            "adjacent_repeats": adjacent_repeats,
            "issues": char_issues,
            "appearances": items,
        }

    return {"passed": len(warnings) == 0, "warnings": warnings, "characters": summary}


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify multi-pose variety across Bauhaus Dither hero props.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--file", help="Path to Remotion .tsx composition file.")
    src.add_argument("--manifest", help="Path to JSON shot manifest.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any character repeats or overuses poses.")
    args = parser.parse_args()

    if args.file:
        with open(os.path.abspath(args.file), "r", encoding="utf-8") as fh:
            events = extract_from_tsx(fh.read())
    else:
        with open(os.path.abspath(args.manifest), "r", encoding="utf-8") as fh:
            events = extract_from_manifest(json.load(fh))

    report = analyze_pose_variety(events)
    print(json.dumps(report, indent=2))
    if args.strict and not report["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
