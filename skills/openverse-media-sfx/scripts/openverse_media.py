"""Openverse Media & Real CC0 Sound FX CLI (powered by WordPress/openverse API v1).

Zero API key required! Searches & downloads openly-licensed real recorded SFX
(Freesound, Wikimedia Commons), music (Jamendo), and images via api.openverse.org,
converts audio cleanly to 48 kHz PCM WAV via FFmpeg (CPU-safe -threads 4), and
writes attribution metadata (`credits.json`) automatically.
"""
import argparse
import json
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

API_BASE = "https://api.openverse.org/v1"
HEADERS = {
    "User-Agent": "OpenverseMediaSFX/1.0 (+https://github.com/WordPress/openverse)",
    "Accept": "application/json",
}
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def api_get(endpoint: str, params: dict) -> dict:
    qs = urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    url = f"{API_BASE}/{endpoint}/?{qs}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def slugify(s: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", s.strip()).strip("_").lower()
    return s[:48] or "media"


def cmd_search_audio(args):
    params = {
        "q": args.query,
        "page_size": args.limit,
        "source": args.source,
        "license": args.license,
        "length": args.length,
    }
    data = api_get("audio", params)
    results = data.get("results", [])
    print(f"Found {data.get('result_count', 0)} audio hits (showing {len(results)}):")
    out = []
    for i, it in enumerate(results, 1):
        dur_s = (it.get("duration") or 0) / 1000.0
        row = {
            "idx": i,
            "id": it.get("id"),
            "title": it.get("title"),
            "creator": it.get("creator"),
            "license": it.get("license"),
            "source": it.get("source"),
            "duration_s": round(dur_s, 2),
            "url": it.get("url"),
            "foreign_landing_url": it.get("foreign_landing_url"),
            "attribution": it.get("attribution"),
        }
        out.append(row)
        print(f"[{i:2d}] {row['duration_s']:6.2f}s | {str(row['license']):6s} | {str(row['source']):10s} | {str(row['title'])[:48]}")
        print(f"     id={row['id']} | url={row['url']}")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2), encoding="utf-8")


def cmd_download_audio(args):
    params = {
        "q": args.query,
        "page_size": max(args.pick, 8),
        "source": args.source,
        "license": args.license,
        "length": args.length,
    }
    data = api_get("audio", params)
    results = data.get("results", [])
    if not results:
        raise SystemExit(f"No Openverse audio results for query='{args.query}' (source={args.source}, license={args.license})")

    # Filter by max_dur if provided
    if args.max_dur:
        filtered = [r for r in results if (r.get("duration") or 999999) / 1000.0 <= args.max_dur]
        if filtered:
            results = filtered

    idx = min(max(1, args.pick), len(results)) - 1
    item = results[idx]
    url = item.get("url")
    if not url:
        raise SystemExit("Selected Openverse item has no direct audio URL")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw_ext = Path(urllib.parse.urlparse(url).path).suffix or ".mp3"
    raw_tmp = out_path.with_suffix(f".raw{raw_ext}")

    req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
    with urllib.request.urlopen(req, timeout=45) as r:
        raw_tmp.write_bytes(r.read())

    # Convert cleanly to 48kHz WAV (or requested format) using CPU-safe FFmpeg
    ff_cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "4", "-i", str(raw_tmp)]
    if args.trim_dur:
        ff_cmd += ["-t", str(args.trim_dur)]
    if out_path.suffix.lower() == ".wav":
        ff_cmd += ["-ar", "48000", "-ac", str(args.channels), "-c:a", "pcm_s16le", str(out_path)]
    else:
        ff_cmd += ["-ar", "48000", "-ac", str(args.channels), str(out_path)]
    subprocess.run(ff_cmd, check=True, creationflags=CREATE_NO_WINDOW)
    raw_tmp.unlink(missing_ok=True)

    # Append attribution to credits.json next to output
    credits_p = out_path.parent / "openverse_credits.json"
    credits = json.loads(credits_p.read_text(encoding="utf-8")) if credits_p.exists() else {}
    credits[out_path.name] = {
        "query": args.query,
        "id": item.get("id"),
        "title": item.get("title"),
        "creator": item.get("creator"),
        "license": item.get("license"),
        "source": item.get("source"),
        "foreign_landing_url": item.get("foreign_landing_url"),
        "attribution": item.get("attribution"),
    }
    credits_p.write_text(json.dumps(credits, indent=2), encoding="utf-8")
    print(f"SAVED -> {out_path} | '{item.get('title')}' ({item.get('license')}, {item.get('source')})")


def cmd_search_image(args):
    params = {
        "q": args.query,
        "page_size": args.limit,
        "license": args.license,
    }
    data = api_get("images", params)
    results = data.get("results", [])
    print(f"Found {data.get('result_count', 0)} image hits (showing {len(results)}):")
    for i, it in enumerate(results, 1):
        print(f"[{i:2d}] {it.get('width')}x{it.get('height')} | {str(it.get('license')):6s} | {str(it.get('source')):12s} | {str(it.get('title'))[:45]}")
        print(f"     url={it.get('url')}")


def main():
    ap = argparse.ArgumentParser(description="Openverse Real CC0/CC-BY Sound FX & Media CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s_a = sub.add_parser("search-sfx", help="Search real recorded SFX/music on Openverse")
    s_a.add_argument("query")
    s_a.add_argument("--source", default="freesound", help="freesound, wikimedia_audio, jamendo, or empty for all")
    s_a.add_argument("--license", default="cc0", help="cc0, pdm, by, or comma-separated (default: cc0)")
    s_a.add_argument("--length", default="", help="shortest (<30s), short (30s-2m), medium, long")
    s_a.add_argument("--limit", type=int, default=10)
    s_a.add_argument("--json-out", default="")
    s_a.set_defaults(func=cmd_search_audio)

    d_a = sub.add_parser("download-sfx", help="Download top matching Openverse SFX & convert to 48kHz WAV")
    d_a.add_argument("query")
    d_a.add_argument("-o", "--out", required=True, help="Target .wav/.mp3 path")
    d_a.add_argument("--pick", type=int, default=1, help="1-based index from search results")
    d_a.add_argument("--source", default="freesound")
    d_a.add_argument("--license", default="cc0")
    d_a.add_argument("--length", default="shortest")
    d_a.add_argument("--max-dur", type=float, default=0.0, help="Prefer clips <= max_dur seconds")
    d_a.add_argument("--trim-dur", type=float, default=0.0, help="Trim exported audio to N seconds")
    d_a.add_argument("--channels", type=int, default=2)
    d_a.set_defaults(func=cmd_download_audio)

    s_i = sub.add_parser("search-image", help="Search openly-licensed images on Openverse")
    s_i.add_argument("query")
    s_i.add_argument("--license", default="cc0,pdm,by")
    s_i.add_argument("--limit", type=int, default=8)
    s_i.set_defaults(func=cmd_search_image)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
