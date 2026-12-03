---
name: openverse-media-sfx
description: >-
  Search and download real recorded CC0/public-domain sound effects (Freesound, Wikimedia Audio),
  royalty-free music (Jamendo), and openly-licensed stock images/props directly from the official
  WordPress/openverse public API (api.openverse.org/v1) with zero API key, automatic 48 kHz PCM WAV
  conversion via CPU-safe FFmpeg, and automatic attribution logging (openverse_credits.json).
  Use alongside earshot and real-sfx whenever a video needs authentic real-world foley (whistles,
  monsoon rain, thunder, coffee slurp, scooter engine, tire screech, crowd ambience, door chimes)
  instead of synthetic beeps.
---

# `openverse-media-sfx` — Real CC0 Sound FX & Open Media Pipeline (`WordPress/openverse`)

Uses the official **Openverse Public API (`https://api.openverse.org/v1/`)** (from [`WordPress/openverse`](https://github.com/WordPress/openverse)) to pull **real recorded CC0 / Public Domain sound effects** (Freesound & Wikimedia) and stock images without requiring an API key or cloning the 1.6 GB web monorepo.

## When to Use (Sound Design Trio)
Pair these three installed skills together on every video production:
1. **`earshot`** (`C:\Users\FATHUR\.tools\earshot\.venv\Scripts\earshot.exe`): Fast CPU-only generation of 922 foley, UI, impact, motion, and ambience designs + `earshot listen` quality check + `earshot build` layered foley recipes.
2. **`openverse-media-sfx`** (this skill): Pulls authentic real-world Freesound/Wikimedia **CC0 recordings** (e.g., real metal pea-whistle, tropical downpour, hot coffee slurp, scooter rev, tire screech, retail scanner) ready at `48 kHz` WAV.
3. **`real-sfx`** (from `Clipwing/skills`): Frame-accurate placement, 78 bundled CC0 UI sounds, and keeping voice + music clean while spotting SFX onto exact visual action peaks.

## Quick Commands

```powershell
# 1. Search real CC0 Freesound SFX (short clips <30s)
python "C:\Users\FATHUR\.gemini\config\skills\openverse-media-sfx\scripts\openverse_media.py" search-sfx "referee whistle" --source freesound --license cc0 --length shortest --limit 8

# 2. Download & convert directly to 48 kHz stereo WAV + log attribution in openverse_credits.json
python "C:\Users\FATHUR\.gemini\config\skills\openverse-media-sfx\scripts\openverse_media.py" download-sfx "referee whistle" -o "sfx/whistle.wav" --pick 1 --source freesound --license cc0 --max-dur 5

# 3. Search ambient rain / thunder (longer beds, allow cc0 or by)
python "C:\Users\FATHUR\.gemini\config\skills\openverse-media-sfx\scripts\openverse_media.py" search-sfx "heavy rain thunder" --source freesound --license cc0,by --limit 8

# 4. Search openly-licensed reference/prop images
python "C:\Users\FATHUR\.gemini\config\skills\openverse-media-sfx\scripts\openverse_media.py" search-image "vintage scooter" --license cc0,pdm --limit 6
```

## License & Monetization Safety Rules
- **Default to `--license cc0`** (Public Domain — zero attribution required, 100% safe for YouTube monetization & Shorts).
- If using `--license by` (CC-BY), copy the generated `attribution` line from `openverse_credits.json` into the YouTube video description.
- Never use `nc` (Non-Commercial) or `nd` (No-Derivatives) licenses for monetized YouTube videos.
- Always **listen (`read_file` or `earshot listen`)** to downloaded SFX before final mixing to verify cleanliness, transient alignment, and zero clipping.
