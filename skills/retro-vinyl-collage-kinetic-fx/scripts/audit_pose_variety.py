#!/usr/bin/env python3
"""Pre-render audit CLI enforcing varied multi-pose assets per recurring character across shots."""

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Tuple

HERO_PROP_NAMES = (
    "zineHero",
    "insetHero",
    "hero",
    "gridHero",
    "punchHero",
    "sunburstHero",
    "finderHero",
    "depthHero",
    "centerDisc",
    "orbitDisc",
    "miniLeft",
    "miniRight",
)

POSE_SUFFIX_PATTERN = re.compile(
    r"_(editorial|action|portrait|walk|stride|outro|katana|hype|chill|stand|jump|pose\d*)$",
    re.IGNORECASE,
)


def normalize_asset_and_character(raw_asset: str) -> Tuple[str, str]:
    """Return (pose_asset_stem, base_character_name) after stripping _disc/_sil and pose tags."""
    stem = os.path.splitext(os.path.basename(raw_asset.strip()))[0]
    pose_asset = re.sub(r"_(disc|sil)$", "", stem, flags=re.IGNORECASE)
    base = pose_asset
    while True:
        stripped = POSE_SUFFIX_PATTERN.sub("", base)
        if stripped == base:
            break
        base = stripped
    return pose_asset, base.lower()


def extract_from_tsx(tsx_text: str) -> List[Tuple[str, str, str]]:
    """Extract ordered (shot_id, prop_name, asset_stem) tuples from a Remotion TSX composition."""
    seq_splits = re.split(r"<Sequence\b", tsx_text)
    events: List[Tuple[str, str, str]] = []
    prop_pattern = re.compile(
        r"\b(" + "|".join(HERO_PROP_NAMES) + r")\s*(?:=|:)\s*[\"']([A-Za-z0-9_.\-/]+)[\"']"
    )
    for idx, block in enumerate(seq_splits[1:], start=1):
        shot_match = re.search(r"VINYL_SHOTS\.([A-Za-z0-9_]+)", block)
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
        panels = props.get("panels")
        if isinstance(panels, list):
            for panel in panels:
                if isinstance(panel, dict) and isinstance(panel.get("hero"), str):
                    events.append((shot_id, "panel.hero", panel["hero"].strip()))
    return events


def analyze_pose_variety(events: List[Tuple[str, str, str]]) -> Dict[str, Any]:
    """Group appearances by character and flag static single-pose reuse (>50% dominance or adjacent repeats)."""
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
    """CLI entrypoint for pre-render multi-pose diversity audit."""
    parser = argparse.ArgumentParser(
        description="Audit multi-pose variety across hero props in a Remotion TSX composition or JSON shot manifest."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--file", help="Path to Remotion .tsx composition file.")
    src.add_argument("--manifest", help="Path to JSON shot manifest.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any character fails pose-variety checks.")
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
