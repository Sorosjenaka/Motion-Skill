#!/usr/bin/env python3
"""
Pre-render strict audit for V2 cinematic-ui-journal-amv-fx compositions:
1) Extracts every hero pose prop and guarantees 100% unique pose assignments (0% reuse).
2) Blocks any explicitly excluded poses (--forbid-poses).
3) Scans composition & modules for leftover reference template copy ('thanks for 1k', '>1000<', 'eg lords', 'rhdwerha', '>joel<').
4) Verifies every hero pose PNG and static asset referenced exists inside --assets-dir.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

DEFAULT_FORBIDDEN_STRINGS = [
    "thanks for 1k",
    ">1000<",
    "eg lords",
    "rhdwerha",
    ">joel<",
]

HERO_PROP_RE = re.compile(
    r'(?:[A-Za-z0-9_]*Hero|polaroid\d+|grid[A-Z][A-Za-z0-9_]*)\s*=\s*"([^"]+)"'
)
STATIC_FILE_LITERAL_RE = re.compile(r"staticFile\(\s*['\"]([^'\"]+)['\"]\s*\)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit V2 cinematic-ui-journal-amv-fx composition and assets.")
    parser.add_argument("--comp", required=True, help="Path to Remotion composition TSX file")
    parser.add_argument("--modules", required=True, nargs="+", help="Path(s) to modules TSX files to scan")
    parser.add_argument("--assets-dir", required=True, help="Directory holding hero PNGs & environment plates")
    parser.add_argument("--forbid-poses", default="", help="Comma-separated disallowed hero filenames (without .png)")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any issue or zero heroes detected")
    args = parser.parse_args()

    comp_path = pathlib.Path(args.comp)
    assets_dir = pathlib.Path(args.assets_dir)
    forbid_poses = {p.strip().lower() for p in args.forbid_poses.split(",") if p.strip()}

    comp_text = comp_path.read_text(encoding="utf-8")
    heroes = HERO_PROP_RE.findall(comp_text)

    seen: dict[str, int] = {}
    for h in heroes:
        seen[h] = seen.get(h, 0) + 1
    duplicates = {k: v for k, v in seen.items() if v > 1}
    forbidden_pose_hits = [h for h in heroes if h.lower() in forbid_poses]

    # Check every hero cutout exists on disk
    missing_files: list[str] = []
    for h in sorted(set(heroes)):
        candidate = assets_dir / f"{h}.png"
        if not candidate.is_file():
            missing_files.append(str(candidate))

    # Check literal staticFile assets that point inside assets/<subpath>
    public_root = assets_dir.parent.parent if assets_dir.parent.name == "assets" else None
    all_texts = [(comp_path, comp_text)]
    for m_str in args.modules:
        mp = pathlib.Path(m_str)
        all_texts.append((mp, mp.read_text(encoding="utf-8")))

    forbidden_string_hits: list[dict[str, str]] = []
    for fpath, txt in all_texts:
        low = txt.lower()
        for needle in DEFAULT_FORBIDDEN_STRINGS:
            if needle in low:
                forbidden_string_hits.append({"file": str(fpath), "match": needle})
        if public_root is not None:
            for lit in STATIC_FILE_LITERAL_RE.findall(txt):
                asset_p = public_root / lit
                if not asset_p.is_file():
                    missing_files.append(str(asset_p))

    passed = (
        len(heroes) > 0
        and len(duplicates) == 0
        and len(forbidden_pose_hits) == 0
        and len(forbidden_string_hits) == 0
        and len(missing_files) == 0
    )

    report = {
        "passed": passed,
        "hero_count": len(heroes),
        "unique_count": len(seen),
        "heroes": heroes,
        "duplicates": duplicates,
        "forbidden_pose_hits": forbidden_pose_hits,
        "forbidden_string_hits": forbidden_string_hits,
        "missing_files": missing_files,
    }
    print(json.dumps(report, indent=2))
    if args.strict and not passed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
