---
videomd: 1
part: packaging
tokens: 640
---

## Packaging layer (subtitles / styled text / stickers / sound-effect hits)

- 11 subtitle lines (middle, up to 2 rows): black text, orange outline, keywords highlighted in yellow, line height 4.4%; entrance: hard in×9, scale pop×1, fade in×1; keywords change colour as they are spoken
- SFX hits on: subtitle in ×3, cut ×1
- Exports: `packaging/subtitles.srt`, `packaging/overlays.ass`, `packaging/timeline.json` (SRT is the subtitle timeline; ASS carries colour, outline, position and entrance animation, swap in the original font; timeline.json is the full timeline)

| Time | Kind | Text | Style | In / out | SFX |
|---|---|---|---|---|---|
| 3.00–6.10s | subtitle · follows an object | One place to manage collabs, ⏎ enter raf | black text, orange outline, line height 5.5% (about 39px) | hard in / hard out | — |
| 6.00–6.10s | subtitle | lace to manage collabs, ⏎ ffles,and trac | black text, orange outline, line height 5.6% (about 40px) | hard in / hard out | ding |
| 7.00–7.40s | subtitle | to enter raffles. | black text, keywords highlighted in yellow, line height 4.2% (about 30px) | hard in / hard out | pop |
| 8.50–12.10s | subtitle · follows an object | to enter raffles. | black text, orange outline, keywords highlighted in yellow, line height 3.6% (about 26px) | pop | — |
| 12.50–12.60s | subtitle | See | black text, orange outline, line height 4.6% (about 33px) | hard in / hard out | — |
| 12.50–12.60s | subtitle | a | black text, orange outline, line height 2.6% (about 19px) | hard in / hard out | — |
| 13.00–14.40s | subtitle | allocation mints. | black text, yellow outline, keywords highlighted in black, line height 3.5% (about 25px) | hard in / hard out | — |
| 19.00–19.10s | subtitle | Pitch a collab. | black text, orange outline, line height 4.4% (about 32px) | hard in / hard out | — |
| 19.50–24.60s | subtitle · follows an object | Pitch a collab. | black text, orange outline, line height 6.0% (about 43px) | fade in / fade out (bounces / changes colour midway) | click |
| 25.00–25.10s | subtitle | collab. | black text, orange outline, line height 5.6% (about 40px) | hard in / hard out | — |
| 31.50–31.60s | subtitle | @emperorjourn | black text, line height 3.5% (about 25px) | hard in / hard out | — |

Remake: burn subtitles and styled text in with `packaging/overlays.ass` (ffmpeg -vf ass=overlays.ass), or rebuild them from timeline.json in CapCut / Remotion; stickers and GIFs need matching assets (meme / GIF libraries), crops are under packaging/.
