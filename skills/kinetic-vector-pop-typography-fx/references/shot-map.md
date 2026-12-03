# Frame-Exact Shot Map & Beat Grid (`kinetic-vector-pop-typography-fx`)

Measured directly from reference `media_1795566973399_6671235e.mp4` (`2.mp4`: `576x576 @ 25fps`, `9.72s–9.80s`), verified across all `0.20s` tiles and audio onset flux (`0.390s` per beat = **`153.85 BPM`** double-time / **`77.1 BPM`** half-time).

---

## 1. Exact Beat & Shot Progression (`0.00s – 9.72s`)

| Shot | Time Range | Beats (`0.39s` grid) | Copy / Vocals | Visual Choreography & Geometry |
| :--- | :--- | :--- | :--- | :--- |
| **Shot #1** | `0.00–2.04s` | `0.50s` (`5`), `0.89s` (`6`), `1.28s` (`7`), `1.67s` (`8`) | `"5, 6, 7, 8"` | Solid `#FC3755` backdrop + micro corner text (`uhhh hi` TL, `what you doing` BR). Four white `#FFFFFF` squares enter at center-left (`0.2s–0.4s`), bounce on beat and flip sequentially into bold numerals `5`, `6`, `7`, `8`, while huge muted maroon numerals `#DA3147` sweep counter-clockwise around the corners. |
| **Shot #2** | `2.04–3.52s` | `2.06s`, `2.45s`, `2.84s`, `3.23s` | `"I'm ready to elevate"` | Coral canvas shrinks & tilts slightly onto `#FFFFFF` white background; bold white type pops inside the square line-by-line (`IM` -> `READY` -> `to` -> `ELEVATE`). Simultaneously, a large `#605D8C` slate-indigo vector smiley (`:)`, two circles + thick curved arc) swings behind top-right corner and rotates onto the square face before zooming clear. |
| **Shot #3** | `3.52–4.00s` | `3.62s` (`1`) | `"1"` | `#FC3755` quarter-circle sweeps across upper-right 75% leaving a clean white wedge bottom-left. Tilted double-stroked sticker numeral `1` (`#FFFFFF` fill + `#FC3755` + `#000000` outer border) pops center while lowercase `one` slides into bottom-left wedge. |
| **Shot #4** | `4.00–4.88s` | `4.01s` (`2`), `4.40s` (`3`), `4.79s` (`4`) | `"2, 3, 4"` | Same rotating quarter-arc language cycles rapidly `two / 2`, `three / 3`, `four / 4` every `0.39s` inside a nested square card framed by a deep `#B62B44` cherry border that progressively tightens inward before zooming away to pure white. |
| **Shot #5** | `4.88–5.68s` | `5.18s` (`drop`) | `"if you want"` | Pure `#FFFFFF` backdrop; organic `#FC3755` SVG liquid tentacles shoot diagonally from top-right & bottom-left + floating circular droplets. Centered bold uppercase `IF / YOU / WANT` outlined in coral springs forward revealing thick faux-3D `#FC3755`/`#FE687C` downward block extrusion. |
| **Shot #6a** | `5.68–6.48s` | `5.68–6.40s` | `"I'll give you more"` | Slanted coral ribbon swipe expands into a tight `3×3` matrix of `#FC3755` square tiles unfolding row-by-row: Row 1 (`I'LL`, `GI`, `VE` in `#000000`), Row 2 (`Y`, `O`, `U` in `#FFFFFF`), Row 3 (`M`, `OR`, `E` in `#000000`). |
| **Shot #6b–#8** | `6.48–8.40s` | `6.74s` (`5`), `7.13s` (`6`), `7.52s` (`7`), `7.91s` (`8`) | `"5, 6, 7, 8"` | Pixel-stepped / jagged white stamp frame over `#FC3755` margin: top band swaps black headers `FIVE -> SIX -> SEVEN -> EIGHT` using horizontal stretch-smear morphs (`6.92s`, `7.40s`), while the inner `#FC3755` window flips oversized white double digits `55 -> 66 -> 77 -> 88` cleanly on every `0.39s` downbeat. |
| **Shot #9** | `8.40–9.72s` | Hold out | Tagline / Beat tail | Clean cut to full solid `#FC3755` coral canvas with small understated white sans credit (`scrap edit` / brand handle) mid-left. For `30fps` zero-frozen-frame QA, add a subtle `0.6%` micro-breath scale or soft coral vignette fade. |

---

## 2. Beat Timing Conversion (`25fps` Reference -> `30fps` HD Master)

At **`0.390s`** per beat (`153.85 BPM`):
- `frame_30fps(beat_index, anchor=0.50) = round((anchor + beat_index * 0.390) * 30)`
- Example bar grid (`9.80s` = `294 frames` @ `30fps`):
  - `b0..b3` (`0.50..1.67s`): `f15, f27, f38, f50` (`5-6-7-8` squares)
  - `b4..b7` (`2.06..3.23s`): `f62, f74, f85, f97` (`IM READY to ELEVATE`)
  - `b8..b11` (`3.62..4.79s`): `f109, f120, f132, f144` (`1-2-3-4`)
  - `b12..b13` (`5.18..5.56s`): `f155, f167` (`IF YOU WANT`)
  - `b14..b15` (`5.68..6.48s`): `f170..f194` (`3×3` `I'LL GIVE YOU MORE`)
  - `b16..b19` (`6.74..7.91s`): `f202, f214, f226, f237` (`FIVE 55 -> EIGHT 88`)
  - `b20..out` (`8.40..9.80s`): `f252..f294` (Outro hold).

---

## 3. Aspect Ratio Adaptation Rules

- **`1:1` Native (`1080x1080`)**: Direct `1.875×` coordinate scale from reference. Keep outer margins >= `54px`.
- **`9:16` Vertical (`1080x1920`)**: Center the `1080x1080` square kinetic stage inside `Y: 420..1500`; use top/bottom negative-space bands for ambient micro-whispers (`uhhh hi`), repeating kinetic ticker bars, or clean 3D chibi cameos without touching central text.
- **`16:9` Widescreen (`1920x1080`)**: Center a square graphic card (`860x860`–`960x960`) OR expand the Swiss coral/white canvas horizontally while keeping hero typography clusters (`IM READY`, `IF YOU WANT`, `3×3` grid, `FIVE 55`) crisp within `X: 380..1540` and placing flanking chibi mascots or minimal metadata on `left/right` wings (`X: 120..360`, `X: 1560..1800`).
