# Shot Map & Aspect-Ratio Adaptation (`retro-vinyl-collage-kinetic-fx` V2)

Verified against `3.mp4` (`768×576` `4:3`, `20.0fps`, `339 frames`, `16.95s` / `16.997s` muxed audio) and production-verified across the **510-frame (`17.00s @ 30fps`, `1080×1080`)** `OptimumRetroVinyl6Squad1x1` master.

---

## 1. Exact 17-Shot / 2-Cycle Forensic Reference (`3.mp4`, `20fps`)

| Shot | Time (`20fps`) | Module | Visual Events & Copy | Primary Layering |
| :--- | :--- | :--- | :--- | :--- |
| **#01** | `0.00–0.95s` (`f0–18`) | M1: Poster + Rolled Zine | Ochre `#D2822D` + crimson pill blobs + condensed `'BUT YOU / Wanna BE'` -> 3D rolled magazine curls open from right | Code/Motion template + zine cutout |
| **#02** | `0.95–2.15s` (`f19–42`) | M2 Collage → M3 Walk Strips | Hairline-bordered inset zooms out into 3 staggered print columns -> cuts at `1.70s` to 6-column sliced walk silhouettes + `'U'`, `'S'` glyphs | Code template + cutouts |
| **#03** | `2.15–2.60s` (`f43–51`) | M3b: Piano-Key Slit Wipe | Undulating vertical cream piano-key slit bars wave across `#C78437` canvas | Pure code/vector motion wipe |
| **#04** | `2.60–3.35s` (`f52–66`) | M4a: 3×3 Grid + Inset | Warm-tinted clip behind crisp white `3×3` hairline grid + crimson margin type | Character/footage + CSS SVG grid |
| **#05** | `3.35–4.00s` (`f67–79`) | M4b: Vinyl Turntable Grid | Spinning black 12" LP disc with circular portrait hub, curved crimson S-ribbon, stickers, `'HELLO my name is'` badge | Code vector board + photo disc |
| **#06** | `4.00–4.35s` (`f80–86`) | M5a: Sawtooth Corner Punch | Rapid zoom bordered by jagged ochre sawtooth perimeter spikes + 2 tiny corner cards | Cutout + SVG evenodd border |
| **#07** | `4.35–5.10s` (`f87–101`) | M5b: Radial Sunburst Ring | Rotating `#AB4330` & `#727C7B` starburst wheel isolates hero inside white circle ring + tilted placard -> whip exit | Action pose + SVG sunburst |
| **#08a** | `5.10–6.25s` (`f102–124`) | M6: Sepia Finder & Depth Type | Pixel-stretch slit open into sepia wireframe finder + stamp -> cuts to giant tilted condensed words behind foreground hero cutout | Concert/vignette + layered cutout |
| **#08b** | `6.25–8.20s` (`f125–163`) | M7: Cream Parchment Lyrics | Diagonal razor wipe onto `#CECBBF` parchment stamping amber/crimson tape-strip lyrics -> dissolves cleanly into Cycle 2 | Pure kinetic parchment + tape |
| **#09** | `8.20–8.90s` (`f164–177`) | M1 (Cycle 2 Repeat) | Ochre poster + 3D rolled magazine cylinder entering from right | Mirrors Shot #01 |
| **#10** | `8.90–10.10s` (`f178–201`) | M2–M3 (Cycle 2 Repeat) | Framed inset -> 3 staggered collage columns -> 6-strip walk silhouettes | Mirrors Shot #02 |
| **#11** | `10.10–10.55s` (`f202–210`) | Solid Beat Flash | High-impact slanted split metric reset bridging into Cycle 2 grid | Pure color beat cut |
| **#12** | `10.55–11.30s` (`f211–225`) | M4a (Cycle 2 Repeat) | Warm footage/character under fixed white `3×3` Swiss grid + margin type | Mirrors Shot #04 |
| **#13** | `11.30–11.95s` (`f226–238`) | M4b (Cycle 2 Repeat) | Ochre turntable with spinning vinyl LP, portrait disc, S-ribbon, tags, creator badge | Mirrors Shot #05 |
| **#14** | `11.95–12.30s` (`f239–245`) | M5a (Cycle 2 Repeat) | Fast 0.35s zoom punch-in framed by sawtooth ochre spikes + mini corner cards | Mirrors Shot #06 |
| **#15** | `12.30–13.05s` (`f246–260`) | M5b (Cycle 2 Repeat) | Rotating crimson-teal sunburst wheel isolating hero in white circular aperture | Mirrors Shot #07 |
| **#16** | `13.05–15.60s` (`f261–311`) | M6 → M7 (Cycle 2 Climax) | Sepia stage wireframe -> giant slanted background type behind hero -> diagonal wipe onto climax parchment tape lyrics | Mirrors Shot #08 |
| **#17** | `15.60–16.95s` (`f312–338`) | Outro Hold / Squad Finale | Pitch black hold (`3.mp4` original) OR **Module 8: 6-Hero Squad Outro** (recommended for brand showcases) | Solid / Ensemble finale |

---

## 2. Converting Native `20fps` to Modern `30fps` Targets

| Target Format | Dimensions | Safe Layout Adjustments |
| :--- | :--- | :--- |
| **Square Feed (`1:1`)** | `1080×1080 @ 30fps` | `3×3` grid exact `360px` cells; collage cards `310×610` centered vertically; `HELLO my name is` padded `54px` bottom-left. |
| **Widescreen (`16:9`)** | `1920×1080 @ 30fps` | Widen Module 1 ochre padding, expand Module 2 staggered collage to 4 columns (`+1` card), keep vinyl LP centered at `left: 50%`. |
| **Vertical (`9:16`)** | `1080×1920 @ 30fps` | Stack Module 1 condensed headline above/below zine cover; center Module 4 turntable inside `y: 32%–68%` (respecting platform `top >= 180px`, `bottom >= 260px` safe zones). |

---

## 3. Production-Verified 15-Shot 30fps Blueprint (`510 frames = 17.00s`)

Recommended timeline blueprint with strict **per-character pose rotation** (so zero characters repeat an identical static pose across appearances):

| Sequence | Frames (`30fps`) | Time (`s`) | Copy Budget (100% English) | Required Hero & Pose Variant |
| :--- | :--- | :--- | :--- | :--- |
| `m01PosterZine1` | `0–29` (`29f`) | `0.00–0.97` | 3 short left lines + zine header/sub/footer (`2–4 words`) | Hero A **`_editorial`** inside 3D zine |
| `m02CollageWalk1` | `29–65` (`36f`) | `0.97–2.17` | 1 inset pill + 3 card tags (`1 word`) / subs (`2 words`) | Inset Hero B **`_portrait`**; 3 Collage Heroes **`_editorial`/`_action`/`_portrait`**; 6 Walk **`_walk_sil`** |
| `m03PianoWipe1` | `65–78` (`13f`) | `2.17–2.60` | Pure visual motion wipe | *(none)* |
| `m04GridVinyl1` | `78–120` (`42f`) | `2.60–4.00` | 1 side metric + 2 tags (`1 word`) + `HELLO my name is` | Grid Hero C **`_portrait`**; LP Hub A **`_portrait_disc`**; Orbit B **`_editorial_disc`** |
| `m05Sunburst1` | `120–153` (`33f`) | `4.00–5.10` | 1 bottom-right placard (`1–2 words`) | Punch Hero D **`_action`** + twin mini cards; Sunburst Hero E **`_action`** |
| `m06SepiaDepth1` | `153–188` (`35f`) | `5.10–6.27` | 1 script stamp + 2 bg words + 1 stacked crimson badge | Finder Hero B **`_action`**; Foreground Depth Hero D **`_editorial`** |
| `m07ParchmentTape1` | `188–246` (`58f`) | `6.27–8.20` | `line1` (`<=11 chars`), crimson tape `tapeWord`, `bottomLine` | *(pure kinetic typography)* |
| `m08PosterZine2` | `246–267` (`21f`) | `8.20–8.90` | 3 short left lines + proof zine cover | Hero E **`_editorial`** (different character or pose from Cycle 1!) |
| `m09CollageWalk2` | `267–303` (`36f`) | `8.90–10.10` | 1 inset pill + 3 proof cards (`92.8%`, `2.1×`, `3.4M`) | Inset Hero **`_portrait`**; 3 Collage **`_action`/`_editorial`**; 6 Walk **`_walk_sil`** |
| `m10BeatFlash2` | `303–317` (`14f`) | `10.10–10.57` | Single bold metric flash (`2.1× SPREAD`) | *(pure kinetic flash)* |
| `m11GridVinyl2` | `317–359` (`42f`) | `10.57–11.97` | 1 wrapped metric + 2 vinyl tags | Grid Hero F **`_portrait`**; LP Hub D **`_portrait_disc`**; Orbit C **`_action_disc`** |
| `m12Sunburst2` | `359–392` (`33f`) | `11.97–13.07` | 1 placard (`NO FORK`) | Punch Hero B **`_action`**; Sunburst Hero A **`_action`** (e.g. `_katana` or weapon pose!) |
| `m13SepiaDepth2` | `392–428` (`36f`) | `13.07–14.27` | 1 script stamp + 2 stacked bg words + 1 badge | Finder Hero C **`_action`**; Depth Hero F **`_editorial`** |
| `m14ParchmentTape2` | `428–468` (`40f`) | `14.27–15.60` | Climax CTA (`USE OPTIMUM` / `RIGHT NOW` / domain) | *(pure kinetic typography)* |
| `m15RetroSquadOutro` | `468–510` (`42f`) | `15.60–17.00` | Domain + tech pill + CTA + metric strip + roster roll call | Up to 6 Squad Heroes in **`_outro`** / distinct lineup poses grounded flush |
